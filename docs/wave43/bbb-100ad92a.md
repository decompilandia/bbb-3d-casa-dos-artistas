# Relatório de função decompilada

## Nome provável (inferência)
`CreateSoundBuffer3D` / rotina interna de criação de buffer DirectSound 3D com formato de fallback.

## Assinatura provável
```c
int FUN_100ad92a(IDirectSound *device, void **outBuffer);
```
- `param_1`: ponteiro para objeto com vtable, provavelmente `IDirectSound*` (inferência).
- `param_2`: ponteiro de saída para interface obtida via `QueryInterface` (inferência).
- Retorno: `HRESULT`/código de status.

## Objetivo (inferência)
Tentar criar um buffer DirectSound com vários formatos PCM comuns até obter sucesso. Em caso de sucesso, consultar uma interface adicional identificada por `DAT_100d3430` e devolvê-la em `param_2`.

## Estruturas e offsets observados

### `DSBUFFERDESC` em `&local_68`
| Campo | Variável local | Valor inicial |
|---|---:|---:|
| `dwSize` | `local_68` | `0x24` (36) |
| `dwFlags` | `local_64` | `0x14` |
| `dwBufferBytes` | `local_60` | `4` |
| `dwReserved` | `local_5c` | `0` |
| `lpwfxFormat` | `local_58` | `&local_44` |
| `guid3DAlgorithm` | região após `local_58` | não explicitamente inicializada no trecho |

### `WAVEFORMATEX` em `&local_44`
| Campo | Variável local |
|---|---:|
| `wFormatTag` | `local_44` = `1` (`WAVE_FORMAT_PCM`, inferência) |
| `nChannels` | `local_42` |
| `nSamplesPerSec` | `local_40` |
| `nAvgBytesPerSec` | `local_3c` |
| `nBlockAlign` | `local_38` |
| `wBitsPerSample` | `local_36` |
| `cbSize` | `local_34` = `0` |

### Tabelas de tentativa
- Taxas de amostragem (`local_30`): `8000`, `0x2b11` (11025), `0x5622` (22050), `0xac44` (44100).
- Profundidades de bits (`local_20[0..1]`): `8`, `0x10` (16).
- Canais (`local_20[2..3]`): `1`, `2`.

## Passo a passo
1. Inicializa `local_18 = NULL`, `local_5c = 0`, `local_34 = 0`, `local_14 = 0`.
2. Monta a estrutura `DSBUFFERDESC` com tamanho `0x24`, flags `0x14`, 4 bytes de buffer, reservado `0` e ponteiro para `WAVEFORMATEX`.
3. Monta o formato base PCM em `&local_44`.
4. Loop externo sobre canais: `1`, depois `2`.
5. Loop intermediário sobre taxas: `8000`, `11025`, `22050`, `44100`.
6. Loop interno sobre bits: `8`, `16`.
7. Para cada combinação:
   - calcula `nBlockAlign = (bits * canais) / 8`;
   - calcula `nAvgBytesPerSec = nBlockAlign * sampleRate`;
   - chama `param_1->vtable[0xc](param_1, &local_68, &local_18, 0)`, provavelmente `IDirectSound::CreateSoundBuffer`.
8. Se o retorno for `>= 0`, interrompe todos os loops.
9. Se houve sucesso, chama `local_18->vtable[0](local_18, &DAT_100d3430, param_2)`, provavelmente `QueryInterface` para a GUID em `DAT_100d3430`.
10. Se `local_18 != NULL`, chama `local_18->vtable[8](local_18)`, provavelmente `Release`.
11. Retorna `iVar2`.

## Chamadas importantes
- `(**(code **)(*param_1 + 0xc))` em `param_1`: provável `IDirectSound::CreateSoundBuffer` (inferência).
- `(**(code **)*local_18)` em `local_18`: provável `QueryInterface` usando `DAT_100d3430` (inferência).
- `(**(code **)(*local_18 + 8))` em `local_18`: provável `Release` (inferência).

## Globais/constantes
- `DAT_100d3430`: GUID usada no `QueryInterface`; nome exato não recuperável neste trecho. Provavelmente interface 3D, como `IID_IDirectSound3DBuffer` ou equivalente (inferência).

## Pseudocódigo limpo
```c
int FUN_100ad92a(IDirectSound *device, void **outInterface)
{
    IDirectSoundBuffer *buffer = NULL;
    HRESULT hr = 0;

    DSBUFFERDESC desc;
    WAVEFORMATEX fmt;

    int sampleRates[4] = { 8000, 11025, 22050, 44100 };
    ushort bitDepths[2] = { 8, 16 };
    ushort channelsList[2] = { 1, 2 };

    desc.dwSize = 0x24;
    desc.dwFlags = 0x14;
    desc.dwBufferBytes = 4;
    desc.dwReserved = 0;
    desc.lpwfxFormat = &fmt;
    /* guid3DAlgorithm segue na estrutura */

    fmt.wFormatTag = 1;      /* PCM */
    fmt.cbSize = 0;

    ushort *pChannels = channelsList;

    for (int ci = 0; ci < 2; ci++) {
        fmt.nChannels = *pChannels;

        for (int ri = 0; ri < 4; ri++) {
            fmt.nSamplesPerSec = sampleRates[ri];

            ushort *pBits = bitDepths;
            for (int bi = 0; bi < 2; bi++) {
                fmt.wBitsPerSample = *pBits;
                fmt.nBlockAlign = (fmt.wBitsPerSample * fmt.nChannels) / 8;
                fmt.nAvgBytesPerSec = fmt.nBlockAlign * fmt.nSamplesPerSec;

                hr = device->CreateSoundBuffer(&desc, &buffer, NULL);
                if (hr >= 0) goto success;

                pBits++;
            }
            if (hr >= 0) goto success;
        }
        if (hr >= 0) goto success;

        pChannels++;
    }

success:
    if (hr >= 0) {
        hr = buffer->QueryInterface(&DAT_100d3430, outInterface);
    }

    if (buffer != NULL) {
        buffer->Release();
    }

    return hr;
}
```