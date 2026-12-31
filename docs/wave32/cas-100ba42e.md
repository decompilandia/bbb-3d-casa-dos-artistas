# Relatório de tradução — `FUN_100ba42e`

## Nome provável (inferência)
`CopiarPixelsMascarados` / rotina de cópia de pixels de uma imagem/fonte para um buffer de destino, aplicando uma máscara de bits.

## Assinatura provável
```c
void CopiarPixelsMascarados(void *img, byte *dst, uint mask);
```

- `img` (`param_1`): ponteiro para estrutura de imagem/fonte (inferência).
- `dst` (`param_2`): buffer de destino.
- `mask` (`param_3`): máscara de bits usada para selecionar quais pixels/posições serão copiados.

## Campos/offsets observados na estrutura de `img`
| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x72` | `byte` flags | Bit 0 define a ordem/direção de leitura dos bits dentro do byte (inferência). |
| `+0xc8` (200) | `int` | Quantidade de pixels a processar (`count`). |
| `+0xec` | `int` | Ponteiro para dados de pixels da fonte; o código usa `+1` byte a partir desse ponteiro. |
| `+0x10b` | `byte` | Bits por pixel (`bpp`): tratado especialmente para `1`, `2` e `4`; caso contrário usa `bpp >> 3` bytes por pixel. |

## Chamadas importantes
- `FUN_10099c40(dest, src, size)`: comportamento compatível com cópia de bytes (`memcpy`-like) (inferência).

## Passo a passo
1. Lê `bpp = img[0x10b]`.
2. Se `mask == 0xFF`, copia o bloco inteiro da fonte para o destino com `FUN_10099c40`, usando tamanho `(bpp * count + 7) >> 3`.
3. Caso contrário, seleciona o modo conforme `bpp`:
   - `bpp == 1`: cópia bit a bit, 8 pixels por byte.
   - `bpp == 2`: cópia em grupos de 2 bits, 4 pixels por byte.
   - `bpp == 4`: cópia em grupos de 4 bits, 2 pixels por byte.
   - outros valores: cópia por pixel, com `bpp >> 3` bytes por pixel.
4. O bit 0 de `img[0x72]` escolhe se a leitura/escrita dos bits ocorre do bit mais significativo para o menos significativo ou no sentido inverso.
5. Para cada um dos `count` pixels:
   - Testa o bit atual da máscara (`mask & cursor`), onde o cursor percorre `0x80, 0x40, ..., 0x01` e reinicia em `0x80`.
   - Se o bit estiver ativo, copia o pixel da fonte para o destino.
   - Avança os ponteiros de fonte/destino conforme a profundidade de bits.
6. Em modos de 1, 2 ou 4 bpp, a máscara seleciona posições dentro de grupos de 8 pixels; em modos maiores, seleciona pixels inteiros em grupos de 8.

## Pseudocódigo limpo
```c
void CopiarPixelsMascarados(void *img, byte *dst, uint mask)
{
    byte bpp = ((byte *)img)[0x10b];
    int count = *(int *)((byte *)img + 0xc8);
    byte *src = (byte *)(*(int *)((byte *)img + 0xec) + 1);

    if (mask == 0xFF) {
        int size = (bpp * count + 7) >> 3;
        FUN_10099c40(dst, src, size);
        return;
    }

    if (bpp == 1) {
        byte *pSrc = src;
        byte *pDst = dst;
        uint bitCursor = 0x80;

        int startBit, endBit, step;
        if ((((byte *)img)[0x72] & 1) == 0) {
            endBit = 0;
            startBit = 7;
            step = -1;
        } else {
            endBit = 7;
            startBit = 0;
            step = 1;
        }

        int bit = startBit;
        for (int i = 0; i < count; i++) {
            if (bitCursor & mask) {
                byte srcBit = (pSrc[0] >> bit) & 1;
                pDst[0] = (pDst[0] & ~(1 << bit)) | (srcBit << bit);
            }

            if (bit == endBit) {
                pSrc++;
                pDst++;
                bit = startBit;
            } else {
                bit += step;
            }

            bitCursor = (bitCursor == 1) ? 0x80 : (bitCursor >> 1);
        }
    }
    else if (bpp == 2) {
        byte *pSrc = src;
        byte *pDst = dst;
        uint bitCursor = 0x80;

        int startBit, endBit, step;
        if ((((byte *)img)[0x72] & 1) == 0) {
            endBit = 0;
            startBit = 6;
            step = -2;
        } else {
            endBit = 6;
            startBit = 0;
            step = 2;
        }

        int bit = startBit;
        for (int i = 0; i < count; i++) {
            if (bitCursor & mask) {
                byte srcBits = (pSrc[0] >> bit) & 3;
                pDst[0] = (pDst[0] & ~(3 << bit)) | (srcBits << bit);
            }

            if (bit == endBit) {
                pSrc++;
                pDst++;
                bit = startBit;
            } else {
                bit += step;
            }

            bitCursor = (bitCursor == 1) ? 0x80 : (bitCursor >> 1);
        }
    }
    else if (bpp == 4) {
        byte *pSrc = src;
        byte *pDst = dst;
        uint bitCursor = 0x80;

        int startBit, endBit, step;
        if ((((byte *)img)[0x72] & 1) == 0) {
            endBit = 0;
            startBit = 4;
            step = -4;
        } else {
            endBit = 4;
            startBit = 0;
            step = 4;
        }

        int bit = startBit;
        for (int i = 0; i < count; i++) {
            if (bitCursor & mask) {
                byte srcNibble = (pSrc[0] >> bit) & 0x0F;
                pDst[0] = (pDst[0] & ~(0x0F << bit)) | (srcNibble << bit);
            }

            if (bit == endBit) {
                pSrc++;
                pDst++;
                bit = startBit;
            } else {
                bit += step;
            }

            bitCursor = (bitCursor == 1) ? 0x80 : (bitCursor >> 1);
        }
    }
    else {
        int bytesPerPixel = bpp >> 3;
        byte *pSrc = src;
        byte *pDst = dst;
        byte bitCursor = 0x80;

        for (int i = 0; i < count; i++) {
            if (bitCursor & (byte)mask) {
                FUN_10099c40(pDst, pSrc, bytesPerPixel);
            }
            pSrc += bytesPerPixel;
            pDst += bytesPerPixel;

            bitCursor = (bitCursor == 1) ? 0x80 : (bitCursor >> 1);
        }
    }
}
```