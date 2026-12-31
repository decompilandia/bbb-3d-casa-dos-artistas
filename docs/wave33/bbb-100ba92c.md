# Relatório de tradução — `FUN_100ba92c`

## Nome provável (inferência)

`ConvertLuminanceToRGB` / `ExpandLuminancePixels` — converte pixels de luminância (1 componente) ou luminância+alfa (2 componentes) para RGB/RGBA, replicando o componente de luminância nos canais R, G e B.

## Parâmetros

| Parâmetro | Tipo | Uso |
|---|---|---|
| `param_1` | `int *` | Ponteiro para estrutura de metadados da textura/imagem |
| `param_2` | `int`/ponteiro | Ponteiro para o buffer de pixels a ser convertido **in-place** |

## Estrutura inferida em `param_1`

| Offset | Campo | Tipo | Descrição |
|---|---:|---|---|
| `+0` | `pixelCount` | `int` | Quantidade de pixels processados (`iVar2`) |
| `+4` | `byteSize` | `int` | Tamanho em bytes do buffer após conversão (`param_1[1]`) |
| `+8` | `formatFlags` | `byte` | Flags/formato; bit 1 indica “já convertido”; valores base observados: `0` ou `4` |
| `+9` | `bitsPerComponent` | `byte` | Bits por componente; casos observados: `8` ou `16` |
| `+10` | `componentCount` | `byte` | Componentes por pixel; inicialmente `1` ou `2`, aumenta em `2` |
| `+11` | `bitsPerPixel` | `byte` | Bits por pixel final = `bitsPerComponent * componentCount` |

## Passo a passo

1. Lê `bitsPerComponent` do offset `+9`.
2. Lê `formatFlags` do offset `+8`.
3. Lê `pixelCount` do offset `+0`.
4. Só executa se `bitsPerComponent > 7` e o bit 1 de `formatFlags` estiver limpo.
5. Se `formatFlags == 0` (1 componente: luminância):
   - Se `bitsPerComponent == 8`: cada byte é replicado 3 vezes.
   - Caso contrário (provavelmente 16 bits): cada par de bytes é replicado 3 vezes.
6. Se `formatFlags == 4` (2 componentes: luminância + alfa):
   - Se `bitsPerComponent == 8`: cada par de bytes vira 4 bytes: luminância replicada 3 vezes + alfa.
   - Caso contrário (provavelmente 16 bits): cada grupo de 4 bytes vira 8 bytes: primeiro componente replicado 3 vezes + segundo componente.
7. A conversão é feita de trás para frente, evitando sobrescrever dados ainda não processados.
8. Atualiza metadados:
   - `componentCount += 2`
   - `formatFlags |= 2`
   - `bitsPerPixel = bitsPerComponent * componentCount`
   - `byteSize = (bitsPerPixel * pixelCount + 7) >> 3`

## Chamadas importantes

Nenhuma chamada de função externa. A rotina opera diretamente sobre memória.

## Pseudocódigo limpo

```c
void ConvertLuminanceToRGB(Texture *tex, void *pixels)
{
    uint8_t bits = tex->bitsPerComponent;   // +9
    uint8_t flags = tex->formatFlags;        // +8
    int count = tex->pixelCount;             // +0

    if (bits > 7 && !(flags & 2)) {
        unsigned char *src;
        unsigned char *dst;

        if (flags == 0) { // 1 componente -> 3 componentes
            if (bits == 8) {
                src = (unsigned char *)pixels + count - 1;
                dst = src + count * 2;
                for (int i = count; i != 0; i--) {
                    dst[0] = src[0];
                    dst[-1] = src[0];
                    dst[-2] = src[0];
                    dst -= 3;
                    src -= 1;
                }
            } else {
                src = (unsigned char *)pixels + count * 2 - 1;
                dst = src + count * 4;
                for (int i = count; i != 0; i--) {
                    dst[0] = src[0];
                    dst[-1] = src[-1];
                    dst[-2] = src[0];
                    dst[-3] = src[-1];
                    dst[-4] = src[0];
                    dst[-5] = src[-1];
                    dst -= 6;
                    src -= 2;
                }
            }
        } else if (flags == 4) { // 2 componentes -> 4 componentes
            if (bits == 8) {
                src = (unsigned char *)pixels + count * 2 - 1;
                dst = src + count * 2;
                for (int i = count; i != 0; i--) {
                    dst[0] = src[0];
                    dst[-1] = src[-1];
                    dst[-2] = src[-1];
                    dst[-3] = src[-1];
                    dst -= 4;
                    src -= 2;
                }
            } else {
                src = (unsigned char *)pixels + count * 4 - 1;
                dst = src + count * 4;
                for (int i = count; i != 0; i--) {
                    dst[0] = src[0];
                    dst[-1] = src[-1];
                    dst[-2] = src[-2];
                    dst[-3] = src[-3];
                    dst[-4] = src[-2];
                    dst[-5] = src[-3];
                    dst[-6] = src[-2];
                    dst[-7] = src[-3];
                    dst -= 8;
                    src -= 4;
                }
            }
        }

        tex->componentCount += 2;                 // +10
        tex->formatFlags |= 2;                    // +8
        tex->bitsPerPixel = bits * tex->componentCount; // +11
        tex->byteSize = ((uint32_t)tex->bitsPerPixel * count + 7) >> 3; // +4
    }
}
```