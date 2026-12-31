# Relatório de tradução — `FUN_100b2aa0`

## Nome provável (inferência)
`AplicarFlagsDeTexturaParaDescritor` / `AtualizarFormatoDeSuperficie` — função que propaga flags e campos de uma estrutura de origem (`param_1`, provável textura/brush/material) para um descritor de destino (`param_2`, provável pixmap/superfície), ajustando modo, profundidade e pitch.

## Parâmetros
- `param_1`: `int`/ponteiro para estrutura de origem com flags e campos de configuração.
- `param_2`: `int *`/ponteiro para descritor de destino, acessado como array de `int` e também por offsets de byte/short.

## Passo a passo
1. Se a flag `0x10` estiver ativa em `param_1 + 0x71`:
   - Se o byte de modo em `param_2 + 0x19` for `3`:
     - Recalcula esse modo para `2` ou `6`, conforme `param_1 + 0x11a` seja zero ou não.
     - Força o byte em `param_2 + 0x18` (offset de índice 6) para `8`.
   - Caso contrário:
     - Se `param_1 + 0x11a != 0`, ativa o bit `0x04` no modo de `param_2 + 0x19`.
     - Se o byte em `param_2 + 0x18` for menor que `8`, força para `8`.
   - Zera o short em `param_2 + 0x16`.
2. Se a flag `0x80` estiver ativa em `param_1 + 0x70`:
   - Limpa o bit `0x04` do modo em `param_2 + 0x19`.
   - Zera o short em `param_2 + 0x16`.
   - Copia `param_1 + 0x138`, `param_1 + 0x13c` e `param_1 + 0x140` para `param_2 + 0x5a`, `param_2 + 0x5e` e `param_2 + 0x62`.
3. Se a flag `0x20` estiver ativa em `param_1 + 0x71`:
   - Copia `param_1 + 0x15c` para `param_2[10]`.
   - Copia `param_1 + 0x234` para `param_2[0x3f]`.
4. Se a flag `0x04` estiver ativa em `param_1 + 0x71` e o byte em `param_2 + 0x18` for `0x10`:
   - Força esse byte para `8`.
5. Se a flag `0x40` estiver ativa em `param_1 + 0x70`, o modo de `param_2 + 0x19` for `2` ou `6`, `param_1 + 0x1ec != 0` e o byte em `param_2 + 0x18` for `8`:
   - Define o modo de `param_2 + 0x19` para `3`.
6. Se a flag `0x04` estiver ativa em `param_1 + 0x70` e o byte em `param_2 + 0x18` for menor que `8`:
   - Força esse byte para `8`.
7. Se a flag `0x40` estiver ativa em `param_1 + 0x71`:
   - Ativa o bit `0x02` no modo de `param_2 + 0x19`.
8. Se as flags `0x60` estiverem ativas em `param_1 + 0x72`:
   - Limpa o bit `0x02` do modo de `param_2 + 0x19`.
9. Define o byte em `param_2 + 0x1d`:
   - `1` se o modo for `3` ou não tiver o bit `0x02`.
   - `3` caso contrário.
10. Se a flag `0x04` estiver ativa em `param_1 + 0x72`:
    - Limpa o bit `0x04` do modo de `param_2 + 0x19`.
11. Se o modo resultante tiver o bit `0x04`:
    - Incrementa o byte em `param_2 + 0x1d`.
12. Se a flag `0x80` estiver ativa em `param_1 + 0x71` e o modo for `2` ou `0`:
    - Incrementa o byte em `param_2 + 0x1d`.
13. Se a flag `0x10` estiver ativa em `param_1 + 0x72`:
    - Aplica mínimos: byte em `param_2 + 0x18` não pode ser menor que `param_1 + 0x64`; byte em `param_2 + 0x1d` não pode ser menor que `param_1 + 0x65`.
14. Calcula:
    - `param_2 + 0x1e = (byte)param_2[6] * (byte)(param_2 + 0x1d)`.
    - `param_2[3] = ((uint)resultado * param_2[0] + 7) >> 3`.

## Globais/estruturas e offsets

### Estrutura de origem (`param_1`)
| Offset | Tipo | Uso |
|---|---:|---|
| `0x64` | byte | mínimo para `param_2 + 0x18` (inferência) |
| `0x65` | byte | mínimo para `param_2 + 0x1d` (inferência) |
| `0x70` | byte | flags A: bits `0x80`, `0x40`, `0x04` |
| `0x71` | byte | flags B: bits `0x10`, `0x20`, `0x04`, `0x40`, `0x80` |
| `0x72` | byte | flags C: bits `0x60`, `0x04`, `0x10` |
| `0x11a` | short | condição de modo/alpha (inferência) |
| `0x138` | int | copiado para `param_2 + 0x5a` |
| `0x13c` | int | copiado para `param_2 + 0x5e` |
| `0x140` | short | copiado para `param_2 + 0x62` |
| `0x15c` | int | copiado para `param_2[10]` |
| `0x1ec` | int | condição para promover modo a `3` |
| `0x234` | int | copiado para `param_2[0x3f]` |

### Descritor de destino (`param_2`)
| Offset | Tipo | Uso |
|---|---:|---|
| `0x00` (`[0]`) | int | largura usada no cálculo final (inferência) |
| `0x0c` (`[3]`) | int | pitch/stride calculado |
| `0x16` | short | zerado em vários casos |
| `0x18` (`[6]` low byte) | byte | profundidade/bits base; mínimo `8` em vários casos (inferência) |
| `0x19` | byte | modo/flags de formato |
| `0x1d` | byte | multiplicador de bits |
| `0x1e` | byte | bits por pixel resultante (produto) |
| `0x28` (`[10]`) | int | copiado de `param_1 + 0x15c` |
| `0x5a` | int | copiado de `param_1 + 0x138` |
| `0x5e` | int | copiado de `param_1 + 0x13c` |
| `0x62` | short | copiado de `param_1 + 0x140` |
| `0xfc` (`[0x3f]`) | int | copiado de `param_1 + 0x234` |

## Chamadas importantes
- Nenhuma chamada de função externa é feita; a rotina é puramente de manipulação de memória/flags.

## Pseudocódigo limpo

```c
void FUN_100b2aa0(int *src, int *dst)
{
    unsigned char mode;
    unsigned char depth;
    unsigned char mult;
    unsigned char bpp;

    /* src = param_1; dst = param_2 */

    if (src[0x71] & 0x10) {
        if (((unsigned char *)dst)[0x19] == 3) {
            ((unsigned char *)dst)[0x19] =
                (((*(short *)((char *)src + 0x11a)) == 0) - 1U & 4) + 2;
            ((unsigned char *)dst)[0x18] = 8;
        } else {
            if (*(short *)((char *)src + 0x11a) != 0) {
                ((unsigned char *)dst)[0x19] |= 0x04;
            }
            if (((unsigned char *)dst)[0x18] < 8) {
                ((unsigned char *)dst)[0x18] = 8;
            }
        }
        *(unsigned short *)((char *)dst + 0x16) = 0;
    }

    if (src[0x70] & 0x80) {
        ((unsigned char *)dst)[0x19] &= ~0x04;
        *(unsigned short *)((char *)dst + 0x16) = 0;
        *(int *)((char *)dst + 0x5a) = *(int *)((char *)src + 0x138);
        *(int *)((char *)dst + 0x5e) = *(int *)((char *)src + 0x13c);
        *(unsigned short *)((char *)dst + 0x62) = *(unsigned short *)((char *)src + 0x140);
    }

    if (src[0x71] & 0x20) {
        dst[10] = *(int *)((char *)src + 0x15c);
        dst[0x3f] = *(int *)((char *)src + 0x234);
    }

    if ((src[0x71] & 0x04) && ((unsigned char)dst[6] == 0x10)) {
        ((unsigned char *)dst)[0x18] = 8;
    }

    if ((src[0x70] & 0x40) &&
        ((((unsigned char *)dst)[0x19] == 2) || (((unsigned char *)dst)[0x19] == 6)) &&
        (*(int *)((char *)src + 0x1ec) != 0) &&
        ((unsigned char)dst[6] == 8)) {
        ((unsigned char *)dst)[0x19] = 3;
    }

    if ((src[0x70] & 0x04) && (((unsigned char *)dst)[0x18] < 8)) {
        ((unsigned char *)dst)[0x18] = 8;
    }

    if (src[0x71] & 0x40) {
        ((unsigned char *)dst)[0x19] |= 0x02;
    }

    if (src[0x72] & 0x60) {
        ((unsigned char *)dst)[0x19] &= ~0x02;
    }

    mode = ((unsigned char *)dst)[0x19];
    if (mode == 3 || !(mode & 0x02)) {
        ((unsigned char *)dst)[0x1d] = 1;
    } else {
        ((unsigned char *)dst)[0x1d] = 3;
    }

    if (src[0x72] & 0x04) {
        ((unsigned char *)dst)[0x19] &= ~0x04;
    }

    mode = ((unsigned char *)dst)[0x19];
    if (mode & 0x04) {
        ((unsigned char *)dst)[0x1d]++;
    }

    if ((src[0x71] & 0x80) && (mode == 2 || mode == 0)) {
        ((unsigned char *)dst)[0x1d]++;
    }

    if (src[0x72] & 0x10) {
        depth = ((unsigned char *)dst)[0x18];
        if (depth < *(unsigned char *)((char *)src + 0x64)) {
            ((unsigned char *)dst)[0x18] = *(unsigned char *)((char *)src + 0x64);
        }
        mult = ((unsigned char *)dst)[0x1d];
        if (mult < *(unsigned char *)((char *)src + 0x65)) {
            ((unsigned char *)dst)[0x1d] = *(unsigned char *)((char *)src + 0x65);
        }
    }

    depth = (unsigned char)dst[6];
    mult = ((unsigned char *)dst)[0x1d];
    bpp = depth * mult;

    ((unsigned char *)dst)[0x1e] = bpp;
    dst[3] = ((unsigned int)bpp * (unsigned int)dst[0] + 7) >> 3;
}
```