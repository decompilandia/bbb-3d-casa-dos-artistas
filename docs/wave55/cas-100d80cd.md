# Relatório de função `FUN_100d80cd`

## Nome provável
`Sound_DecodeToPCM` / decodificador-conversor de áudio comprimido para PCM (inferência).

## Assinatura observada
```c
undefined4 FUN_100d80cd(
    undefined4 *param_1,   // objeto/estrutura de som (inferência)
    undefined4 param_2,    // fonte de dados comprimidos (inferência)
    uint param_3,          // tamanho da fonte em bytes (inferência)
    undefined4 param_4,    // destino PCM (inferência)
    int *param_5           // tamanho de saída, entrada/saída (inferência)
);
```

## Parâmetros
- `param_1`: ponteiro para estrutura de som. Campo `+0x00` aponta para um cabeçalho curto (formato WAV-like); campo `+0x04` pode apontar para um objeto secundário (inferência).
- `param_2`: ponteiro/identificador dos dados de entrada (inferência).
- `param_3`: tamanho dos dados de entrada em bytes (inferência).
- `param_4`: ponteiro/destino dos dados PCM (inferência).
- `param_5`: ponteiro para `int`; recebe o tamanho PCM calculado e pode ser atualizado pela etapa do objeto secundário (inferência).

## Estruturas e offsets observados

### Objeto apontado por `param_1`
| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x00` | `short *` | ponteiro para cabeçalho de formato |
| `+0x04` | ponteiro | objeto secundário opcional; se não for `0`, executa etapa adicional |

### Cabeçalho de formato (`psVar2`, array de `short`)
| Índice | Offset em bytes | Uso |
|---:|---:|---|
| `[0]` | `+0x00` | tag de formato; aceita `0x11` ou `0x69` |
| `[1]` | `+0x02` | número de canais (`uVar3`); valores observados: `1` ou `2` |
| `[6]` | `+0x0C` | alinhamento de bloco (`uVar5`) |
| `[9]` | `+0x12` | valor usado no cálculo de saída (`sVar1`); caso especial quando igual a `0x40` |

### Estrutura temporária de `0x54` bytes (`local_58`)
| Offset | Campo | Uso |
|---:|---|---|
| `0x00` | `local_58[0]` | tamanho da estrutura, definido como `0x54` |
| `0x0C` | `local_4c` | fonte de dados (`param_2`) |
| `0x10` | `local_48` | tamanho (`param_3`, possivelmente alterado) |
| `0x1C` | `local_3c` | destino (`param_4`) |
| `0x20` | `local_38` | tamanho calculado antes da etapa secundária (`*param_5`) |
| `0x24` | `local_34` | tamanho resultante retornado por `FUN_100ef692` |

## Passo a passo
1. Obtém `psVar2 = (short *)*param_1`.
2. Se `psVar2` for válido e `*psVar2` for `0x11` ou `0x69`:
   - `uVar3 = psVar2[1]` (canais).
   - `uVar5 = psVar2[6]` (alinhamento de bloco).
   - `uVar4 = param_3 / uVar5` (quantidade de blocos, inferência).
   - `sVar1 = psVar2[9]`.
   - Se `sVar1 == 0x40`: recalcula `param_3 = ((param_3 << 6) / 0x24) << 1` e chama `FUN_100c6730(param_4, param_2, param_3, 0x10, 0x400000, uVar3)`.
   - Senão, se `uVar3 == 1`: chama `FUN_100da3f6(param_2, param_4, uVar4, uVar5, sVar1, 1)`.
   - Senão, se `uVar3 == 2`: chama `FUN_100da514(param_2, param_4, uVar4, uVar5, sVar1)`.
   - Define `*param_5 = psVar2[9] * uVar4 * uVar3 * 2` (tamanho PCM em bytes, inferência de amostras 16-bit).
3. Se `param_1[1] != 0`:
   - Zera estrutura temporária de `0x54` bytes.
   - Preenche fonte, tamanho, destino e tamanho calculado.
   - Define tamanho da estrutura como `0x54`.
   - Chama `FUN_100ef698(param_1[1], estrutura, 0)`.
   - Chama `FUN_100ef692(param_1[1], estrutura, 0)`.
   - Atualiza `*param_5 = local_34`.
   - Chama `FUN_100ef68c(param_1[1], estrutura, 0)`.
4. Retorna `1`.

## Chamadas importantes
- `FUN_100c6730`: caminho especial quando `psVar2[9] == 0x40` (inferência: conversão/decodificação específica).
- `FUN_100da3f6`: caminho para áudio mono (`canais == 1`) (inferência).
- `FUN_100da514`: caminho para áudio estéreo (`canais == 2`) (inferência).
- `FUN_100ef698`, `FUN_100ef692`, `FUN_100ef68c`: operações sobre objeto secundário em `param_1[1]`; papéis exatos não confirmados (inferência: preparar/processar/liberar).

## Pseudocódigo limpo
```c
int Sound_DecodeToPCM(Sound *sound, void *src, uint srcSize, void *dst, int *outSize)
{
    short *fmt = (short *)sound->format;

    if (fmt != NULL && (fmt[0] == 0x11 || fmt[0] == 0x69)) {
        uint channels = (uint)(unsigned short)fmt[1];
        uint blockAlign = (uint)(unsigned short)fmt[6];
        uint blockCount = srcSize / blockAlign;
        short framesPerBlock = fmt[9];

        if (framesPerBlock == 0x40) {
            uint convertedSize = ((srcSize << 6) / 0x24) << 1;
            FUN_100c6730(dst, src, convertedSize, 0x10, 0x400000, channels);
        } else if (channels == 1) {
            FUN_100da3f6(src, dst, blockCount, blockAlign, framesPerBlock, 1);
        } else if (channels == 2) {
            FUN_100da514(src, dst, blockCount, blockAlign, framesPerBlock);
        }

        *outSize = (unsigned short)fmt[9] * blockCount * channels * 2;
    }

    if (sound->secondary != NULL) {
        unsigned char temp[0x54];
        memset(temp, 0, 0x54);

        *(void **)(temp + 0x0C) = src;
        *(uint *)(temp + 0x10) = srcSize;          // param_3, possivelmente alterado
        *(void **)(temp + 0x1C) = dst;
        *(int *)(temp + 0x20) = *outSize;
        *(uint *)(temp + 0x00) = 0x54;

        FUN_100ef698(sound->secondary, temp, 0);
        FUN_100ef692(sound->secondary, temp, 0);
        *outSize = *(int *)(temp + 0x24);
        FUN_100ef68c(sound->secondary, temp, 0);
    }

    return 1;
}
```