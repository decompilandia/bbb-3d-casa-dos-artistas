# Relatório de tradução — `FUN_100b30fc`

## Nome provável
`FUN_100b30fc` parece ser uma rotina de **conversão/normalização in-place de buffer de pixels/canais** (inferência). Ela calcula deslocamentos por canal a partir de `param_3`, zera deslocamentos não positivos, e aplica deslocamentos/máscaras ao buffer `param_2` conforme a profundidade em bits (`2`, `4`, `8` ou `16`).

## Assinatura observada
```c
byte *FUN_100b30fc(int *param_1, byte *param_2, byte *param_3)
```

## Parâmetros
- `param_1`: ponteiro para descritor/estrutura de formato (inferência). Campos usados:
  - offset `0` (`*param_1`): inteiro usado como multiplicador de canais em caminhos de 8/16 bits.
  - offset `4` (`param_1[1]`): inteiro usado como quantidade de unidades em caminhos de 2/4 bits.
  - offset `8` (`*(byte *)(param_1 + 2)`): byte de formato/flags.
  - offset `9` (`*(byte *)((int)param_1 + 9)`): byte de profundidade/bits por pixel, comparado com `2`, `4`, `8`, `16`.
- `param_2`: buffer de bytes processado in-place.
- `param_3`: tabela/parâmetros de canais, com pelo menos 5 bytes (`param_3[0..4]`).

## Estruturas e offsets relevantes
### Descritor apontado por `param_1`
| Offset | Tipo observado | Uso |
|---|---:|---|
| `0` | `int` | `iVar9`; usado em `iVar9 * uStack_24` nos casos 8/16 bits |
| `4` | `int` | `param_1[1]`; usado como contador nos casos 2/4 bits |
| `8` | `byte` | formato/flags (`bVar2`) |
| `9` | `byte` | profundidade/bpp (`uVar5`) |

### Flags em `param_1[2]` (offset 8)
- Se igual a `3`: função não processa o buffer e retorna cedo (inferência: formato já tratado/sem conversão).
- Bit `2` (`& 2`): se limpo, usa 1 canal a partir de `param_3[3]`; se setado, usa 3 canais a partir de `param_3[0..2]`.
- Bit `4` (`& 4`): se setado, adiciona 1 canal extra a partir de `param_3[4]`.

### Tabela `param_3`
| Índice | Uso |
|---|---|
| `0` | base do canal 0 quando flag bit 2 está setado |
| `1` | base do canal 1 quando flag bit 2 está setado |
| `2` | base do canal 2 quando flag bit 2 está setado |
| `3` | base do único canal quando flag bit 2 está limpo |
| `4` | base do canal extra quando flag bit 4 está setado |

### Variáveis locais
- `local_14`: array de inteiros com pelo menos 4 posições; armazena deslocamentos por canal.
- `uStack_24`: quantidade de canais ativos (`1`, `3` ou `4`).
- `bVar1`: indica se existe ao menos um deslocamento positivo.

## Passo a passo
1. Lê `bVar2 = *(byte *)(param_1 + 2)`.
2. Se `bVar2 == 3`, retorna sem processar o buffer.
3. Lê `iVar9 = *param_1`.
4. Calcula deslocamentos iniciais:
   - Se bit 2 limpo: `shift[0] = param_1[9] - param_3[3]`; canais = 1.
   - Se bit 2 setado: `shift[0..2] = param_1[9] - param_3[0..2]`; canais = 3.
5. Se bit 4 setado: adiciona `shift[canais] = param_1[9] - param_3[4]`; canais++.
6. Para cada canal:
   - Se deslocamento `< 1`, zera esse deslocamento.
   - Caso contrário, marca que há processamento (`bVar1 = true`).
7. Se não houver deslocamento positivo, não aplica transformação ao buffer.
8. Se houver deslocamento positivo, lê `bpp = param_1[9]` e processa:
   - `bpp == 2`: para `param_1[1]` bytes, faz `byte = (byte >> 1) & 0x55`.
   - `bpp == 4`: calcula máscara `((0xF0 >> shift0) & 0xF0) | (0x0F >> shift0)`; para `param_1[1]` bytes, faz `byte = (byte >> shift0) & máscara`.
   - `bpp == 8`: processa `iVar9 * canais` bytes; cada byte é deslocado à direita pelo deslocamento do canal correspondente (`i % canais`).
   - `bpp == 16`: processa `iVar9 * canais` palavras de 16 bits; cada palavra é deslocada à direita pelo deslocamento do canal correspondente (`i % canais`), em formato big-endian observado no código (`byte0 << 8 | byte1`).
9. Retorna ponteiro/valor final produzido pelo fluxo (o tipo `byte *` pode ser artefato do decompilador; em vários caminhos o valor retornado parece ser contador/índice, não ponteiro válido — inferência).

## Chamadas importantes
- Nenhuma chamada de função externa é observada.
- Operações centrais: deslocamentos de bits (`>>`), máscaras (`0x55`, `0xF0`, `0x0F`) e processamento in-place do buffer.

## Pseudocódigo limpo
```c
// Inferência: desc = descritor de formato; buf = buffer in-place; chan = tabela de canais
byte *FUN_100b30fc(int *desc, byte *buf, byte *chan)
{
    byte format = (byte)desc[2];          // offset 8
    if (format == 3) {
        return (byte *)3;                 // sem processamento
    }

    bool anyPositive = false;
    int iVar9 = desc[0];
    int shifts[4] = { 0, 0, 0, 0 };
    int channelCount = 0;
    int firstShift;

    if ((format & 2) == 0) {
        firstShift = (byte)desc[9] - chan[3];
        shifts[0] = firstShift;
        channelCount = 1;
    } else {
        firstShift = (byte)desc[9] - chan[0];
        shifts[0] = firstShift;
        shifts[1] = (byte)desc[9] - chan[1];
        shifts[2] = (byte)desc[9] - chan[2];
        channelCount = 3;
    }

    if ((format & 4) != 0) {
        shifts[channelCount] = (byte)desc[9] - chan[4];
        channelCount++;
    }

    // zera deslocamentos não positivos
    for (int i = 0; i < channelCount; i++) {
        if (shifts[i] < 1) {
            shifts[i] = 0;
        } else {
            anyPositive = true;
        }
    }
    firstShift = shifts[0];

    if (!anyPositive) {
        return /* ponteiro/valor final do fluxo */;
    }

    int bpp = (byte)desc[9];
    int units = desc[1];

    if (bpp == 2) {
        for (int i = 0; i < units; i++) {
            buf[i] = (buf[i] >> 1) & 0x55;
        }
    } else if (bpp == 4) {
        byte sh = (byte)firstShift;
        byte mask = (byte)(((0xF0 >> sh) & 0xF0) | (0x0F >> sh));
        for (int i = 0; i < units; i++) {
            buf[i] = (buf[i] >> sh) & mask;
        }
    } else if (bpp == 8) {
        int total = iVar9 * channelCount;
        for (int i = 0; i < total; i++) {
            buf[i] >>= (shifts[i % channelCount] & 0x1F);
        }
    } else if (bpp == 16) {
        int total = iVar9 * channelCount;
        byte *p = buf;
        for (int i = 0; i < total; i++) {
            unsigned short v = ((unsigned short)p[0] << 8) | p[1];
            v >>= (shifts[i % channelCount] & 0x1F);
            p[0] = (byte)(v >> 8);
            p[1] = (byte)v;
            p += 2;
        }
    }

    return /* ponteiro/valor final do fluxo */;
}
```

## Observações de inferência
- Os nomes de campos e o propósito exato da estrutura não são confirmados pelo código; apenas offsets e usos são observáveis.
- O valor de retorno pode não ser um ponteiro útil em todos os caminhos; a assinatura `byte *` pode ser imprecisa no decompilador.
- A interpretação de `param_3` como tabela de bases de canais é inferência baseada no cálculo `profundidade - param_3[...]`.