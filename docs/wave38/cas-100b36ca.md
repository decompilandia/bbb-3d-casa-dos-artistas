# Relatório de `FUN_100b36ca`

## Nome provável
`ExpandirScanlineDeImagem` / `ConverterBufferDePixels` (inferência). A função parece expandir, in-place, os pixels de uma linha/buffer de imagem, aumentando o número de canais em 2.

## Parâmetros
- `param_1`: `int *` — ponteiro para uma estrutura de imagem/scanline (inferência).
- `param_2`: `int` — tratado como ponteiro para o buffer de bytes dos pixels (inferência).

## Passo a passo
1. Lê `bitsPorCanal` em `param_1 + 9` (offset `+9`).
2. Lê a quantidade de pixels/largura em `*param_1` (offset `+0`).
3. Lê o formato/flags em `*(byte *)(param_1 + 2)` (offset `+8`).
4. Só executa se `bitsPorCanal > 7` e o bit 1 do formato estiver limpo (`(formato & 2) == 0`), ou seja, ainda não convertido.
5. Se `formato == 0` (inferência: 1 canal):
   - Se `bitsPorCanal == 8`: cada byte é triplicado (`byte -> 3 bytes iguais`).
   - Caso contrário (inferência: 16 bits): cada par de bytes é triplicado (`2 bytes -> 6 bytes`).
6. Se `formato == 4` (inferência: 2 canais):
   - Se `bitsPorCanal == 8`: cada par de bytes vira 4 bytes (`src0, src1, src1, src1`).
   - Caso contrário (inferência: 16 bits): cada 4 bytes viram 8 bytes (`src0, src1, src2, src3, src2, src3, src2, src3`).
7. A expansão é feita de trás para frente para não sobrescrever dados ainda não lidos.
8. Atualiza metadados:
   - `canais` (offset `+10`) += 2.
   - `formato` (offset `+8`) recebe bit 1 (`|= 2`).
   - `bitsPorPixel` (offset `+11`) = `bitsPorCanal * canais`.
   - `bytesPorLinha` (offset `+4`) = `(bitsPorPixel * largura + 7) >> 3`.

## Globais / estrutura (offsets)
- `+0` (`int`): largura/quantidade de pixels (inferência).
- `+4` (`int`): tamanho em bytes da linha/buffer calculado.
- `+8` (`byte`): formato/flags; `0` ou `4` inicialmente; bit 1 indica conversão já realizada.
- `+9` (`byte`): bits por canal; esperado `8` ou valor não-8 (inferência: 16).
- `+10` (`byte`): número de canais; incrementado em 2.
- `+11` (`byte`): bits por pixel = `bitsPorCanal * canais`.

## Chamadas importantes
Nenhuma chamada externa identificada; função folha, operando apenas com ponteiros e aritmética.

## Pseudocódigo limpo

```c
void ExpandirScanlineDeImagem(Imagem *img, unsigned char *buf)
{
    unsigned char bitsPorCanal = img->bitsPorCanal;   // +9
    int n = img->largura;                            // +0
    unsigned char formato = img->formato;            // +8

    if (bitsPorCanal > 7 && !(formato & 2)) {
        if (formato == 0) {
            if (bitsPorCanal == 8) {
                unsigned char *src = buf + n - 1;
                unsigned char *dst = src + 2 * n;
                for (int i = n; i != 0; --i) {
                    dst[0] = src[0];
                    dst[-1] = src[0];
                    dst[-2] = src[0];
                    dst -= 3;
                    src -= 1;
                }
            } else {
                unsigned char *src = buf + 2 * n - 1;
                unsigned char *dst = src + 4 * n;
                for (int i = n; i != 0; --i) {
                    dst[0]  = src[0];
                    dst[-1] = src[-1];
                    dst[-2] = src[0];
                    dst[-3] = src[-1];
                    dst[-4] = src[0];
                    dst[-5] = src[-1];
                    dst -= 6;
                    src -= 2;
                }
            }
        } else if (formato == 4) {
            if (bitsPorCanal == 8) {
                unsigned char *src = buf + 2 * n - 1;
                unsigned char *dst = src + 2 * n;
                for (int i = n; i != 0; --i) {
                    dst[0]  = src[0];
                    dst[-1] = src[-1];
                    dst[-2] = src[-1];
                    dst[-3] = src[-1];
                    dst -= 4;
                    src -= 2;
                }
            } else {
                unsigned char *src = buf + 4 * n - 1;
                unsigned char *dst = src + 4 * n;
                for (int i = n; i != 0; --i) {
                    dst[0]  = src[0];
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

        img->canais += 2;                 // +10
        img->formato |= 2;                // +8
        img->bitsPorPixel = img->bitsPorCanal * img->canais; // +11
        img->bytesPorLinha = (img->bitsPorPixel * n + 7) >> 3; // +4
    }
}
```