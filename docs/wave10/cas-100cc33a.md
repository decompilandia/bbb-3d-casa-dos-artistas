# Relatório de reversão — `FUN_100cc33a`

## Nome provável
**Inicialização do subsistema de áudio DirectSound** (inferência: cria/configura dispositivo e buffer primário de áudio).  
Retorno: `1` em sucesso, `0` em falha. Código de erro global provável: `DAT_101337d8`.

## Parâmetros
- `param_1` (`int`): taxa de amostragem desejada para o buffer primário (ex.: 22050/44100). Inferência: usado para montar `WAVEFORMATEX` PCM estéreo 16-bit.

## Passo a passo
1. Chama `FUN_100cbf92()` (pré-inicialização, inferência).
2. Obtém/cria handle/objeto em `DAT_1015b1c0 = FUN_100ce9ae()`.
3. Chama `FUN_100c3127()`.
4. Verifica ponteiro global de estado `PTR_DAT_1011b8c4`; se `+0xa4 == 0`, define erro `DAT_101337d8 = 3` e retorna `0`.
5. Se `DAT_10138b90 == 0`, chama `(*DAT_10100424)(0)` e marca `DAT_10138b90 = 1` (inferência: inicialização COM/DirectSound).
6. Seleciona callback de enumeração/criação:
   - prioridade `DAT_10138ba4`;
   - fallback `DAT_10138bac`.
7. Se houver callback, prepara ponteiro de dispositivo:
   - se `*(PTR+0xa0) < 0` → `NULL`;
   - senão → `&DAT_10138980 + index*0x10`.
8. Invoca callback `(devicePtr, &DAT_10138b80, 0)`; espera `0` (sucesso).
9. Obtém `HWND` de foco:
   - `iVar3 = *(PTR+0x18)`;
   - se zero, `iVar3 = (*DAT_10100310)()` (inferência: `GetForegroundWindow`/similar).
10. Define nível cooperativo do dispositivo:
    - `(*DAT_10138b80 vtable +0x18)(DAT_10138b80, hwnd, 2)`; espera `0`.
11. Consulta capacidades (`DSCAPS`, tamanho `0x60`):
    - `memset(local_a0,0,0x60); local_a0=0x60;`
    - chamada vtable `+0x10`.
    - Campos lidos: `local_74`, `local_9c`, `local_98`, `local_94`, `local_60`.
12. Ajusta modo hardware/software:
    - se `local_74==0 || local_74>200 || (local_9c & 0x20)` → `**(PTR)=0`.
    - `DAT_1011d6d0 = local_98`; `DAT_1011d6d4 = local_94`.
    - se `(local_9c & 0x20)` → `PTR[0xc]=1`.
    - se dispositivo válido e `DAT_1011d6cc < 8`, chama `FUN_100cc14d()` e grava resultado em `**(PTR)`.
13. Configura parâmetros globais:
    - `*(PTR+0xae0)=0x20`
    - `*(PTR+0xadc)=local_60`
    - `*(PTR+0xaec)=0x10`
    - se `*(PTR+0xadc)==0` → `DAT_10138b94=1`
    - se `**(PTR)==0` → `*(PTR+0xadc)=0`
    - se `*(*(PTR)+4)==0` → `*(PTR+0xae0)=0`
    - se `DAT_10138b94 !=0` → `*(PTR+0xadc)=0x20`
14. Cria buffer primário (`DSBUFFERDESC`):
    - `memset(local_40,0,0x24); local_40=0x24; local_3c=1; local_38=0; local_30=0;`
    - se `DAT_1011d6cc < 8` → `local_40=0x14`
    - se `*(PTR+0xadc)!=0` → `local_3c=0x11`
    - chamada vtable `+0xc` de `DAT_10138b80` com saída `&local_8`.
    - se falha (`<0`) → erro `DAT_101337d8=8`.
15. Configura formato do buffer primário:
    - `memset(local_1c,0,0x12)` (WAVEFORMATEX, 18 bytes)
    - `wFormatTag=1` (`local_1c=1`)
    - `nChannels=2` (`local_1a=2`)
    - `nSamplesPerSec=param_1` (`local_18`)
    - `nAvgBytesPerSec=param_1<<2` (`local_14`)
    - `nBlockAlign=4` (`local_10=4`)
    - `wBitsPerSample=16` (`local_e=0x10`)
    - `cbSize=0` (`local_c=0`)
    - chama `(*local_8 vtable +0x38)(local_8,&local_1c)` (inferência: `SetFormat`).
16. Se sucesso (`==0`):
    - se `*(PTR+0xadc)!=0`, chama `(*local_8)(local_8,&DAT_101035b0,&DAT_10138b84)` (inferência: `QueryInterface` para interface estendida/GUID em `DAT_101035b0`).
    - chama `(*local_8 vtable +8)(local_8)` (inferência: `Release` ou operação final do buffer primário).
    - retorna `1`.
17. Se falha na configuração → erro `DAT_101337d8=6`.
18. Se nível cooperativo falhar → erro `DAT_101337d8=7`.
19. Se callback ausente/falhar → erro `DAT_101337d8=3`.
20. Em qualquer falha após inicialização parcial:
    - `FUN_100ce9fd(DAT_1015b1c0)`
    - `DAT_1015b1c0 = 0`
    - retorna `0`.

## Globais / estruturas (offsets inferidos)
- `PTR_DAT_1011b8c4`: ponteiro para estrutura global de áudio/dispositivo.
  - `+0x18`: handle/janela (`HWND`) usada para cooperative level.
  - `+0xa0`: índice do dispositivo selecionado (ou `-1`).
  - `+0xa4`: flag de disponibilidade/inicialização do subsistema.
  - `+0xadc`: parâmetro de buffer/capacidade (provável tamanho/overhead).
  - `+0xae0`: valor fixo `0x20` (inferência: número de canais/mix buffers).
  - `+0xaec`: valor fixo `0x10`.
  - `[0]` (`**PTR`): ponteiro/flag de hardware mixing.
  - `[0]+4`: campo adicional do dispositivo (inferência: verificação de capacidade).
  - `[0xc]`: flag software (`1` se `DSCAPS` indica software).
- `DAT_10138b80`: interface do dispositivo DirectSound (inferência).
- `DAT_10138b90`: flag de inicialização única.
- `DAT_10138b94`: flag auxiliar de fallback de buffer.
- `DAT_10138ba4` / `DAT_10138bac`: callbacks de criação/enumeração de dispositivo.
- `DAT_10138980`: tabela de dispositivos, entrada de `0x10` bytes.
- `DAT_1011d6cc`: contador/limite de tentativas ou índice de formato.
- `DAT_1011d6d0`, `DAT_1011d6d4`: capacidades retornadas (`local_98`, `local_94`).
- `DAT_1015b1c0`: handle/objeto criado por `FUN_100ce9ae`.
- `DAT_101337d8`: código de erro global do módulo de áudio.
- `DAT_10100424`, `DAT_10100310`: ponteiros de função importados (inferência: init e obtenção de janela).
- `DAT_101035b0`: GUID para `QueryInterface` (inferência).
- `DAT_10138b84`: interface estendida retornada.

## Chamadas importantes
- `FUN_100cbf92()` — pré-init.
- `FUN_100ce9ae()` — criação de objeto/handle.
- `FUN_100c3127()` — init auxiliar.
- `FUN_100cc14d()` — teste/seleção de capacidade de hardware.
- `FUN_100ce9fd()` — liberação/cleanup em falha.
- Callbacks de dispositivo (`DAT_10138ba4`/`DAT_10138bac`).
- Vtable DirectSound: `+0x10` GetCaps, `+0x18` SetCooperativeLevel, `+0x0c` CreateSoundBuffer.
- Vtable do buffer primário: `+0x38` SetFormat, `+0x00` QueryInterface, `+0x08` Release/Finish.

## Pseudocódigo limpo

```c
int InitAudio(int sampleRate)
{
    FUN_100cbf92();
    DAT_1015b1c0 = FUN_100ce9ae();
    FUN_100c3127();

    if (g_audio->field_a4 == 0) {
        g_audioError = 3;
        return 0;
    }

    if (!g_audioInitialized) {
        g_initFunc(0);
        g_audioInitialized = 1;
    }

    code *createDev = g_createDeviceFn ? g_createDeviceFn : g_createDeviceFn2;
    if (!createDev) {
        g_audioError = 3;
        goto cleanup;
    }

    void *devPtr = (g_audio->deviceIndex < 0) ? NULL : &g_deviceTable[g_audio->deviceIndex * 0x10];
    if (createDev(devPtr, &g_pDS, 0) != 0) {
        g_audioError = 3;
        goto cleanup;
    }

    HWND hwnd = g_audio->hwnd;
    if (!hwnd) hwnd = g_getWindowFunc();

    if (g_pDS->lpVtbl->SetCooperativeLevel(g_pDS, hwnd, 2) != 0) {
        g_audioError = 7;
        goto cleanup;
    }

    DSCAPS caps;
    memset(&caps, 0, sizeof(caps));
    caps.dwSize = sizeof(caps);
    g_pDS->lpVtbl->GetCaps(g_pDS, &caps);

    if (caps.dwTotalHardwareMixingBuffers == 0 ||
        caps.dwTotalHardwareMixingBuffers > 200 ||
        (caps.dwFlags & 0x20)) {
        g_audio->hwMixing = 0;
    }

    g_minSecondaryBytes = caps.dwMinSecondarySampleRate; // inferência
    g_maxSecondaryBytes = caps.dwMaxSecondarySampleRate; // inferência

    if (caps.dwFlags & 0x20) g_audio->softwareFlag = 1;

    if (g_audio->hwMixing && g_formatIndex < 8) {
        g_audio->hwMixing = FUN_100cc14d();
    }

    g_audio->field_ae0 = 0x20;
    g_audio->field_adc = caps.dwPlayCpuOverhead; // inferência
    g_audio->field_aec = 0x10;

    if (g_audio->field_adc == 0) g_audioFallback = 1;
    if (g_audio->hwMixing == 0) g_audio->field_adc = 0;
    if (g_audio->hwMixing && g_audio->hwMixing->field_4 == 0) g_audio->field_ae0 = 0;
    if (g_audioFallback) g_audio->field_adc = 0x20;

    DSBUFFERDESC desc;
    memset(&desc, 0, sizeof(desc));
    desc.dwSize = sizeof(desc);
    desc.dwFlags = 1;
    desc.dwBufferBytes = 0;
    desc.lpwfxFormat = NULL;

    if (g_formatIndex < 8) desc.dwSize = 0x14;
    if (g_audio->field_adc != 0) desc.dwFlags = 0x11;

    IDirectSoundBuffer *primary = NULL;
    if (g_pDS->lpVtbl->CreateSoundBuffer(g_pDS, &desc, &primary, NULL) < 0) {
        g_audioError = 8;
        goto cleanup;
    }

    WAVEFORMATEX wfx;
    memset(&wfx, 0, sizeof(wfx));
    wfx.wFormatTag = WAVE_FORMAT_PCM;
    wfx.nChannels = 2;
    wfx.nSamplesPerSec = sampleRate;
    wfx.nAvgBytesPerSec = sampleRate << 2;
    wfx.nBlockAlign = 4;
    wfx.wBitsPerSample = 16;
    wfx.cbSize = 0;

    if (primary->lpVtbl->SetFormat(primary, &wfx) != 0) {
        g_audioError = 6;
        goto cleanup;
    }

    if (g_audio->field_adc != 0) {
        primary->lpVtbl->QueryInterface(primary, &g_guid, &g_pExtended); // inferência
    }
    primary->lpVtbl->Release(primary); // inferência

    return 1;

cleanup:
    FUN_100ce9fd(DAT_1015b1c0);
    DAT_1015b1c0 = 0;
    return 0;
}
```

Observação: nomes de campos e semântica exata de offsets são inferências baseadas em padrões DirectSound e no decompilado; `DAT_101337d8` é tratado como código de erro global.