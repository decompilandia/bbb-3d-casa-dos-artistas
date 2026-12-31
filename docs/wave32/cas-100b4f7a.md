# Relatório de tradução — `FUN_100b4f7a`

## Nome provável (inferência)
`ConverterImagemPaletizadaParaRGB` / `ExpandirPixelsPaletizados`  
Função de conversão in-place de uma imagem paletizada (1/2/4/8 bits por pixel) para RGB (24 bits) ou RGBA (32 bits), atualizando o descritor da imagem.

## Parâmetros
| Parâmetro | Tipo | Papel provável |
|---|---|---|
| `param_1` | `uint *` | Descritor/cabeçalho da imagem (campos por offset abaixo) |
| `param_2` | `int`/ponteiro | Buffer de pixels de entrada e saída (expansão in-place, escrita do fim para o início) |
| `param_3` | `int`/ponteiro | Paleta de cores, organizada em triplas RGB (`palette[index*3 + 0..2]`) |
| `param_4` | `int`/ponteiro | Tabela de alfa por índice, ou `0`/`NULL` para modo RGB sem alfa |
| `param_5` | `int` | Limite/quantidade de índices com alfa válido; índices `>= param_5` recebem alfa `0xFF` |

## Estrutura inferida de `param_1`
Offsets observados no código:

| Offset | Acesso | Significado provável |
|---:|---|---|
| `+0` | `uint` | Quantidade total de pixels (`uVar2`) |
| `+4` | `uint` | Tamanho em bytes do buffer de pixels após conversão |
| `+8` | `byte` (baixo de `uint[2]`) | Tipo/formato da imagem: `3` = paletizada; vira `2` = RGB ou `6` = RGBA |
| `+9` | `byte` | Bits por pixel de entrada/paleta: `1`, `2`, `4` ou `8` |
| `+10` | `byte` | Número de canais: `3` (RGB) ou `4` (RGBA) |
| `+11` | `byte` | Bits por pixel de saída: `8`, `0x18` (24) ou `0x20` (32) |

## Passo a passo
1. Lê `pixelCount = param_1[0]`.
2. Só processa se o tipo da imagem for `3` (paletizada).
3. Se os bits por pixel forem `1`, `2` ou `4`, desempacota os índices paletizados para um byte por pixel, escrevendo no mesmo buffer de trás para frente.
   - `1 bit`: 8 índices por byte.
   - `2 bits`: 4 índices por byte.
   - `4 bits`: 2 índices por byte.
4. Após desempacotamento, marca a imagem como 8 bits por pixel (`+9 = 8`, `+11 = 8`) e define `param_1[1] = pixelCount`.
5. Se a imagem estiver em 8 bits por pixel, converte cada índice em cor:
   - Se `param_4 == 0`: expande para 3 bytes por pixel usando a paleta em `param_3`; define tipo `2`, canais `3`, saída `24 bits`, tamanho `pixelCount * 3`.
   - Se `param_4 != 0`: expande para 4 bytes por pixel; RGB da paleta e alfa de `param_4[index]` se `index < param_5`, senão `0xFF`; define tipo `6`, canais `4`, saída `32 bits`, tamanho `pixelCount * 4`.
6. A expansão é feita do fim para o início para não sobrescrever dados ainda não lidos.

## Chamadas importantes
Nenhuma chamada de função externa. Toda a lógica é inline.

## Pseudocódigo limpo

```c
void ConverterImagemPaletizadaParaRGB(
    uint *img,
    unsigned char *pixels,
    const unsigned char *palette,
    const unsigned char *alphaTable,
    int alphaCount)
{
    uint pixelCount = img[0];

    /* Tipo 3 = imagem paletizada */
    if (((unsigned char *)img)[8] == 3) {
        unsigned char bpp = ((unsigned char *)img)[9];

        /* Desempacota 1/2/4 bits por pixel para 8 bits por pixel */
        if (bpp < 8) {
            switch (bpp) {
                case 1: {
                    unsigned char *dst = pixels + pixelCount - 1;
                    unsigned char *src = pixels + ((pixelCount - 1) >> 3);
                    int shift = 7 - ((pixelCount - 1) & 7);

                    for (uint i = pixelCount; i != 0; i--) {
                        *dst = (*src >> shift) & 1;
                        if (shift == 7) {
                            shift = 0;
                            src--;
                        } else {
                            shift++;
                        }
                        dst--;
                    }
                    break;
                }
                case 2: {
                    unsigned char *dst = pixels + pixelCount - 1;
                    unsigned char *src = pixels + ((pixelCount - 1) >> 2);
                    int shift = (3 - ((pixelCount - 1) & 3)) * 2;

                    for (uint i = pixelCount; i != 0; i--) {
                        *dst = (*src >> shift) & 3;
                        if (shift == 6) {
                            shift = 0;
                            src--;
                        } else {
                            shift += 2;
                        }
                        dst--;
                    }
                    break;
                }
                case 4: {
                    unsigned char *dst = pixels + pixelCount - 1;
                    unsigned char *src = pixels + ((pixelCount - 1) >> 1);
                    int shift = (pixelCount & 1) << 2;

                    for (uint i = pixelCount; i != 0; i--) {
                        *dst = (*src >> shift) & 0x0F;
                        if (shift == 4) {
                            shift = 0;
                            src--;
                        } else {
                            shift += 4;
                        }
                        dst--;
                    }
                    break;
                }
            }

            ((unsigned char *)img)[9] = 8;
            ((unsigned char *)img)[11] = 8;
            img[1] = pixelCount;
        }

        /* Converte índices de 8 bits para RGB ou RGBA */
        if (((unsigned char *)img)[9] == 8) {
            unsigned char *src = pixels + pixelCount - 1;

            if (alphaTable == NULL) {
                unsigned char *dst = pixels + pixelCount * 3 - 1;

                for (uint i = pixelCount; i != 0; i--) {
                    unsigned char idx = *src--;

                    *dst     = palette[idx * 3 + 2];
                    dst[-1]  = palette[idx * 3 + 1];
                    dst[-2]  = palette[idx * 3 + 0];
                    dst -= 3;
                }

                ((unsigned char *)img)[9] = 8;
                ((unsigned char *)img)[11] = 0x18; /* 24 bits */
                img[1] = pixelCount * 3;
                ((unsigned char *)img)[8] = 2;     /* tipo RGB */
                ((unsigned char *)img)[10] = 3;    /* 3 canais */
            } else {
                unsigned char *dst = pixels + pixelCount * 4 - 1;

                for (uint i = pixelCount; i != 0; i--) {
                    unsigned char idx = *src--;

                    if (idx < alphaCount) {
                        *dst = alphaTable[idx];
                    } else {
                        *dst = 0xFF;
                    }

                    dst[-1] = palette[idx * 3 + 2];
                    dst[-2] = palette[idx * 3 + 1];
                    dst[-3] = palette[idx * 3 + 0];
                    dst -= 4;
                }

                ((unsigned char *)img)[9] = 8;
                ((unsigned char *)img)[11] = 0x20; /* 32 bits */
                img[1] = pixelCount * 4;
                ((unsigned char *)img)[8] = 6;     /* tipo RGBA */
                ((unsigned char *)img)[10] = 4;    /* 4 canais */
            }
        }
    }
}
```