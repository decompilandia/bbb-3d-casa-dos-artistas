# Relatório de função `FUN_100b1fcc`

## Nome provável
`SwapRedBlueChannels` / `ConverterBGRParaRGB` (inferência) — troca os canais vermelho e azul de um buffer de pixels no local.

## Assinatura provável
```c
void FUN_100b1fcc(int *imageInfo, unsigned char *pixels);
```

## Parâmetros
- `param_1` (`int *`): ponteiro para uma pequena estrutura/descritor de imagem (inferência).
- `param_2` (`unsigned char *`): ponteiro para o buffer de pixels a ser modificado.

## Comportamento passo a passo
1. Lê um byte de flags/formato em `*(byte *)(param_1 + 2)`, ou seja, no offset `8` da estrutura.
2. Se o bit de valor `2` não estiver ativo (`(flags & 2) == 0`), a função retorna sem alterar o buffer.
3. Lê a quantidade de pixels/elementos em `*param_1` (offset `0`).
4. Lê a profundidade de bits por canal em `*(char *)((int)param_1 + 9)` (offset `9`), aceitando `8` ou `16`.
5. Se a profundidade for `8`:
   - Se `flags == 2`: processa pixels de 3 bytes, trocando o byte 0 com o byte 2.
   - Se `flags == 6`: processa pixels de 4 bytes, trocando o byte 0 com o byte 2 e mantendo o byte 3 (alfa, inferência).
6. Se a profundidade for `16`:
   - Se `flags == 2`: processa pixels de 6 bytes, trocando o primeiro word de 16 bits com o terceiro word.
   - Se `flags == 6`: processa pixels de 8 bytes, trocando o primeiro word com o terceiro word e mantendo os demais canais/alfa.
7. Avança o ponteiro conforme o tamanho do pixel e repete até consumir a quantidade informada.

## Campos/estrutura inferidos em `param_1`
| Offset | Tipo | Uso |
|---|---:|---|
| `0` | `int` | Quantidade de pixels/elementos a processar |
| `8` | `byte` | Flags/formato; bit `2` habilita a conversão; bit `4` indica presença de alfa (inferência) |
| `9` | `char` | Bits por canal: `8` ou `16` |

## Chamadas importantes
Nenhuma chamada de função é feita; a operação é feita diretamente no buffer.

## Pseudocódigo limpo
```c
void SwapRedBlueChannels(ImageInfo *info, unsigned char *pixels)
{
    unsigned char flags = *(unsigned char *)((char *)info + 8);

    if ((flags & 2) == 0)
        return;

    int count = info->count;
    signed char bits = *(signed char *)((char *)info + 9);

    if (bits == 8) {
        if (flags == 2) {                 // 3 bytes por pixel: RGB/BGR
            for (; count != 0; count--) {
                unsigned char tmp = pixels[0];
                pixels[0] = pixels[2];
                pixels[2] = tmp;
                pixels += 3;
            }
        } else if (flags == 6) {          // 4 bytes por pixel: RGBA/BGRA
            for (; count != 0; count--) {
                unsigned char tmp = pixels[0];
                pixels[0] = pixels[2];
                pixels[2] = tmp;
                pixels += 4;
            }
        }
    } else if (bits == 16) {
        if (flags == 2) {                 // 6 bytes por pixel: 3 canais de 16 bits
            if (count != 0) {
                pixels += 1;
                do {
                    unsigned char tmp = pixels[-1];
                    pixels[-1] = pixels[3];
                    pixels[3] = tmp;

                    tmp = pixels[0];
                    pixels[0] = pixels[4];
                    pixels[4] = tmp;

                    pixels += 6;
                    count--;
                } while (count != 0);
            }
        } else if (flags == 6) {          // 8 bytes por pixel: 4 canais de 16 bits
            if (count != 0) {
                pixels += 1;
                do {
                    unsigned char tmp = pixels[-1];
                    pixels[-1] = pixels[3];
                    pixels[3] = tmp;

                    tmp = pixels[0];
                    pixels[0] = pixels[4];
                    pixels[4] = tmp;

                    pixels += 8;
                    count--;
                } while (count != 0);
            }
        }
    }
}
```