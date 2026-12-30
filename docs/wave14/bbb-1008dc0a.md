# Relatório de análise – `FUN_1008dc0a`

> Inferência: provável rotina de abertura/inicialização de áudio do runtime Blitz3D (`bbOpenAudio` ou equivalente). A função monta um `WAVEFORMATEX` PCM 16 bits, escolhe mono/estéreo conforme o modo de vídeo e abre um dispositivo de saída de áudio.

## 1. Nome provável

- **`bbOpenAudio` / `OpenAudioDevice`** (inferência)
- Assinatura provável: `uint OpenAudio(int sampleRate)`  
  - `param_1` = taxa de amostragem em Hz (ex.: 22050, 44100), inferência.

## 2. Parâmetros

| Parâmetro | Tipo | Uso inferido |
|---|---|---|
| `param_1` | `int` | Taxa de amostragem (`nSamplesPerSec` do `WAVEFORMATEX`). |

## 3. Visão geral passo a passo

1. Inicializa/entra em seção crítica via `FUN_100884a6()` (inferência).
2. Verifica se o áudio está disponível:
   - Se `*(g + 0x98) == 0`, considera que não há dispositivo de áudio.
   - Define `DAT_100feaf4 = 3`.
   - Retorna o ponteiro global com o byte baixo zerado.
3. Se o áudio estiver disponível:
   - Garante inicialização única via `DAT_1010aa0c`:
     - Se ainda não inicializado, chama `DAT_100d1408(0)` e marca `DAT_1010aa0c = 1`.
   - Determina número de canais:
     - Padrão: `2` (estéreo).
     - Se `FUN_10088ccd()` retornar `9` ou `8`, usa `1` (mono) (inferência: modos de vídeo específicos).
   - Monta uma estrutura `WAVEFORMATEX` de 18 bytes na pilha:
     - `wFormatTag = 1` (PCM)
     - `nChannels = canais`
     - `nSamplesPerSec = param_1`
     - `nBlockAlign = (canais * 16) / 8`
     - `nAvgBytesPerSec = nBlockAlign * param_1`
     - `wBitsPerSample = 16`
   - Obtém o ID do dispositivo em `g + 0x94`:
     - Se for negativo, usa `-1` (inferência: `WAVE_MAPPER`).
   - Chama `DAT_100d1360(&DAT_1010aa08, deviceId, &formato, 0, 0, 0)` (inferência: `waveOutOpen` ou equivalente).
   - Se o retorno for `0` (tratado como falha neste código):
     - Zera campos internos do objeto global.
     - Zera `g + 0xac4` e `g + 0xac8`.
     - Retorna ponteiro global com byte baixo `1`.
   - Caso contrário:
     - Define `DAT_100feaf4 = 3 + (retorno == 4)`.
     - Retorna o valor retornado com o byte baixo zerado.

## 4. Globais e estruturas (offsets)

| Símbolo / offset | Tipo inferido | Descrição |
|---|---|---|
| `PTR_DAT_100e885c` | ponteiro para struct global | Objeto principal do runtime (inferência). |
| `PTR_DAT_100e885c + 0x94` | `int` | ID do dispositivo de áudio; negativo ⇒ mapper (-1). |
| `PTR_DAT_100e885c + 0x98` | `int` | Flag de disponibilidade de áudio; `0` ⇒ sem dispositivo. |
| `PTR_DAT_100e885c + 0xac4` | `int` / ponteiro | Campo de áudio zerado em falha (inferência). |
| `PTR_DAT_100e885c + 0xac8` | `int` / ponteiro | Campo de áudio zerado em falha (inferência). |
| `*(int *)PTR_DAT_100e885c` | ponteiro para struct interna | Estrutura auxiliar cujos campos `+0` e `+4` são zerados em falha. |
| `DAT_100feaf4` | `int` | Status/modo de áudio; recebe `3` ou `4`. |
| `DAT_1010aa0c` | `int` | Flag de inicialização única do subsistema de áudio. |
| `DAT_1010aa08` | handle de áudio | Recebe o handle do dispositivo aberto (inferência: `HWAVEOUT`). |
| `DAT_100d1408` | ponteiro de função | Função de inicialização de áudio chamada uma vez com `0`. |
| `DAT_100d1360` | ponteiro de função | Função de abertura do dispositivo, 6 parâmetros (inferência: `waveOutOpen`). |
| `FUN_100884a6` | função | Possível lock/inicialização de seção crítica (inferência). |
| `FUN_10088ccd` | função | Retorna modo atual; valores `8`/`9` indicam mono (inferência). |

### Estrutura local `WAVEFORMATEX` (18 bytes)

| Offset local | Campo | Valor |
|---:|---|---|
| `local_18` (+0) | `wFormatTag` | `1` (PCM) |
| `local_16` (+2) | `nChannels` | `1` ou `2` |
| `local_14` (+4) | `nSamplesPerSec` | `param_1` |
| `local_10` (+8) | `nAvgBytesPerSec` | `blockAlign * param_1` |
| `local_c` (+12) | `nBlockAlign` | `(canais * 16) / 8` |
| `local_a` (+14) | `wBitsPerSample` | `0x10` (16 bits) |
| `+16` | `cbSize` | `0` (zerado pelo `memset`) |

## 5. Chamadas importantes

- `FUN_100884a6()` – preparação/lock do subsistema (inferência).
- `FUN_10088ccd()` – obtém modo atual para decidir mono/estéreo (inferência).
- `DAT_100d1408(0)` – inicialização única do áudio (inferência).
- `DAT_100d1360(...)` – abertura do dispositivo de saída de áudio (inferência: `waveOutOpen`).
- Manipulação direta de campos da struct global em caso de falha.

## 6. Pseudocódigo limpo

```c
uint OpenAudio(int sampleRate)
{
    EnterAudioLock(); // FUN_100884a6, inferência

    if (g->audioAvailable == 0) { // offset +0x98
        g_audioStatus = 3; // DAT_100feaf4
        return (uint)g & ~0xFF;
    }

    if (!g_audioInitialized) { // DAT_1010aa0c
        audioInit(0); // DAT_100d1408, inferência
        g_audioInitialized = 1;
    }

    int channels = 2;
    int mode = GetCurrentMode(); // FUN_10088ccd, inferência
    if (mode == 9 || mode == 8) {
        channels = 1;
    }

    WAVEFORMATEX fmt;
    memset(&fmt, 0, sizeof(fmt));
    fmt.wFormatTag = WAVE_FORMAT_PCM;
    fmt.nChannels = channels;
    fmt.nSamplesPerSec = sampleRate;
    fmt.nBlockAlign = (channels * 16) / 8;
    fmt.nAvgBytesPerSec = fmt.nBlockAlign * sampleRate;
    fmt.wBitsPerSample = 16;

    int deviceId = g->audioDeviceId; // offset +0x94
    if (deviceId < 0) {
        deviceId = -1; // inferência: WAVE_MAPPER
    }

    void *result = openAudioDevice(
        &g_hWaveOut,      // DAT_1010aa08, inferência
        deviceId,
        &fmt,
        0, 0, 0
    ); // DAT_100d1360, inferência: waveOutOpen

    if (result == NULL) {
        // Falha: limpa estado interno
        g->inner->field0 = 0;
        g->inner->field4 = 0;
        g->field_ac4 = 0; // offset +0xac4
        g->field_ac8 = 0; // offset +0xac8
        return (uint)g | 1;
    }

    g_audioStatus = (result == (void *)4) ? 4 : 3;
    return (uint)result & ~0xFF;
}
```

## 7. Observações

- O código usa o byte baixo do valor retornado como indicador de estado: `... | 1` para falha e `... & ~0xFF` para sucesso/retorno normal (inferência).
- Os nomes exatos das funções globais (`DAT_100d1360`, `DAT_100d1408`, `FUN_100884a6`, `FUN_10088ccd`) não estão disponíveis no decompilado; foram descritos por comportamento.
- A identificação de `DAT_100d1360` como `waveOutOpen` é inferência baseada na assinatura de 6 parâmetros e no uso de `WAVEFORMATEX`.