# Relatório de tradução — `FUN_100bc19f`

## Nome provável
`ConverterImagemPaletizadaParaRGB` / `ConverterImagemPaletizadaParaRGBA` (inferência): converte, no próprio buffer, uma imagem paletizada de 1/2/4/8 bits por pixel para RGB (3 bytes) ou RGBA (4 bytes), usando uma paleta e, opcionalmente, uma tabela de alfa.

## Parâmetros
| Parâmetro | Tipo | Papel provável |
|---|---|---|
| `param_1` | `uint *` | Ponteiro para descritor/cabeçalho da imagem. |
| `param_2` | `int`/ponteiro | Buffer de pixels de entrada e saída, modificado in place. |
| `param_3` | `int`/ponteiro | Paleta de cores, organizada em triplas RGB (`R,G,B`). |
| `param_4` | `int`/ponteiro | Tabela de alfa opcional; se `0`, saída é RGB. |
| `param_5` | `int` | Limite/quantidade válida na tabela de alfa; índices `>= param_5` recebem alfa `0xFF`. |

## Passo a passo
1. Lê `uVar2 = *param_1`, interpretado como quantidade de pixels.
2. Verifica se o formato em `param_1[2]` (byte no offset `+8`) é `3`, ou seja, imagem paletizada (inferência).
3. Se a profundidade em bits (`+9`) for menor que 8:
   - Para `1`, `2` ou `4` bits por pixel, desempacota os pixels para 1 byte por pixel.
   - A descompactação é feita de trás para frente no mesmo buffer.
   - Atualiza o descritor para 8 bits por pixel.
4. Se a profundidade passou a ser 8 bits:
   - Se `param_4 == 0`, converte cada índice em 3 bytes RGB usando `param_3`.
   - Se `param_4 != 0`, converte cada índice em 4 bytes RGBA; o alfa vem de `param_4[idx]` se `idx < param_5`, senão `0xFF`.
   - Atualiza tamanho, formato, canais e profundidade total no descritor.
5. Retorna sem chamadas externas.

## Globais / estrutura (offsets)
Não há globais identificáveis na função; ela opera sobre a estrutura apontada por `param_1`.

Campos inferidos do descritor `param_1`:

| Offset | Tipo | Nome provável | Observação |
|---:|---|---|---|
| `+0` | `uint` | `pixel_count` | Quantidade de pixels. |
| `+4` | `uint` | `data_size` | Tamanho em bytes do buffer de pixels. |
| `+8` | `byte` | `format` | `3` = paletizada; após conversão `2` = RGB ou `6` = RGBA (inferência). |
| `+9` | `byte` | `bits_per_pixel` | `1`, `2`, `4` ou `8`. |
| `+10` | `byte` | `channels` | `3` para RGB, `4` para RGBA. |
| `+11` | `byte` | `total_bits` | `0x18` (24) ou `0x20` (32). |

Observação: `param_1[2]` é um `uint` cujos bytes correspondem aos offsets `+8`, `+9`, `+10` e `+11`.

## Chamadas importantes
Nenhuma chamada de função externa. A função realiza apenas leitura/escrita de memória e manipulação de bits.

## Pseudocódigo limpo

```c
void ConverterImagemPaletizadaParaRGB(
    ImageDesc *img,
    unsigned char *buffer,
    const unsigned char *palette,
    const unsigned char *alphaTable,
    int alphaLimit)
{
    uint pixelCount = img->pixel_count;
    unsigned char bpp = img->bits_per_pixel;

    /* Desempacota 1/2/4 bits para 8 bits por pixel */
    if (img->format == 3 && bpp < 8) {
        if (bpp == 1) {
            unsigned char *dst = buffer + pixelCount - 1;
            unsigned char *src = buffer + ((pixelCount - 1) >> 3);
            int shift = 7 - ((pixelCount - 1) & 7);

            for (uint i = pixelCount; i != 0; i--) {
                *dst = (*src >> shift) & 1;
                if (shift == 7) {
                    src--;
                    shift = 0;
                } else {
                    shift++;
                }
                dst--;
            }
        } else if (bpp == 2) {
            unsigned char *dst = buffer + pixelCount - 1;
            unsigned char *src = buffer + ((pixelCount - 1) >> 2);
            int shift = (3 - ((pixelCount - 1) & 3)) * 2;

            for (uint i = pixelCount; i != 0; i--) {
                *dst = (*src >> shift) & 3;
                if (shift == 6) {
                    src--;
                    shift = 0;
                } else {
                    shift += 2;
                }
                dst--;
            }
        } else if (bpp == 4) {
            unsigned char *dst = buffer + pixelCount - 1;
            unsigned char *src = buffer + ((pixelCount - 1) >> 1);
            int shift = (pixelCount & 1) << 2;

            for (uint i = pixelCount; i != 0; i--) {
                *dst = (*src >> shift) & 0x0F;
                if (shift == 4) {
                    src--;
                    shift = 0;
                } else {
                    shift += 4;
                }
                dst--;
            }
        }

        img->bits_per_pixel = 8;
        img->total_bits = 8;
        img->data_size = pixelCount;
    }

    /* Converte índice de 8 bits para RGB ou RGBA */
    if (img->bits_per_pixel == 8) {
        unsigned char *srcIndex = buffer + pixelCount - 1;

        if (alphaTable == NULL) {
            uint outSize = pixelCount * 3;
            unsigned char *dst = buffer + outSize - 1;

            for (uint i = pixelCount; i != 0; i--) {
                unsigned char idx = *srcIndex;
                *dst     = palette[idx * 3 + 2];
                dst[-1]  = palette[idx * 3 + 1];
                dst[-2]  = palette[idx * 3];
                dst -= 3;
                srcIndex--;
            }

            img->format = 2;          /* inferência: RGB */
            img->total_bits = 0x18;
            img->data_size = outSize;
            img->channels = 3;
        } else {
            uint outSize = pixelCount * 4;
            unsigned char *dst = buffer + outSize - 1;

            for (uint i = pixelCount; i != 0; i--) {
                unsigned char idx = *srcIndex;

                if (idx < alphaLimit) {
                    *dst = alphaTable[idx];
                } else {
                    *dst = 0xFF;
                }

                dst[-1] = palette[idx * 3 + 2];
                dst[-2] = palette[idx * 3 + 1];
                dst[-3] = palette[idx * 3];
                dst -= 4;
                srcIndex--;
            }

            img->format = 6;          /* inferência: RGBA */
            img->total_bits = 0x20;
            img->data_size = outSize;
            img->channels = 4;
        }

        img->bits_per_pixel = 8;
    }
}
```