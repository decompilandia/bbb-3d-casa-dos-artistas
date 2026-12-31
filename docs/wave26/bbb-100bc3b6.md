# Relatório de tradução — `FUN_100bc3b6`

## Nome provável (inferência)
**Aplicar cor-chave/máscara a um buffer de imagem** (equivalente provável a `MaskImage`/conversão para formato com alfa).  
A função converte buffers de imagem de formatos sem alfa para formatos com canal alfa, usando uma cor de máscara informada por `param_3`.

## Assinatura
```c
void FUN_100bc3b6(int *param_1, int param_2, int param_3);
```

- `param_1`: ponteiro para descritor/estrutura da imagem (inferência).
- `param_2`: ponteiro para o buffer de pixels de entrada/saída (inferência).
- `param_3`: ponteiro para descritor da cor de máscara; pode ser `0`/`NULL`, caso em que não gera alfa (inferência).

## Estrutura inferida de `param_1`

| Offset | Campo | Tipo | Uso observado |
|---|---:|---|---|
| `+0` | `pixelCount` / largura em pixels | `int` | `iVar3 = *param_1` |
| `+4` | `stride` / bytes do buffer | `int` | `param_1[1]` |
| `+8` | `mode` / formato atual | `char` | valores observados: `0`, `2`, `4`, `6` |
| `+9` | `bitsPerPixel` | `byte` | valores observados: `1`, `2`, `4`, `8`, `16` |
| `+10` | campo auxiliar | `byte` | recebe `2` ou `4` |
| `+11` | `bitsPerPixel` após conversão | `byte` | recebe `8`, `16`, `32` ou `64` |

## Estrutura inferida de `param_3` (cor de máscara)

| Offset | Tipo | Uso observado |
|---|---:|---|
| `+2` | `ushort` | componente comparada em modo 2, 8 bits |
| `+4` | `ushort` | componente comparada em modo 2, 8 bits |
| `+6` | `ushort` | componente comparada em modo 2, 8 bits |
| `+8` | `ushort` | cor-chave empacotada usada nos modos 0 e 1/2 bits |

## Passo a passo

1. Lê `iVar3 = *param_1`, ou seja, a quantidade de pixels.
2. Guarda `iVar8 = param_2`, ponteiro original do buffer.
3. Se `param_1[2] == 0` (modo 0, formato sem alfa):
   - Obtém a cor-chave empacotada:
     - se `param_3 == 0`, `uVar6 = 0`;
     - senão `uVar6 = *(ushort *)(param_3 + 8)`.
   - Lê `bVar9 = param_1[9]` (bits por pixel).
   - Se `bVar9 < 8`, desempacota para 8 bits no próprio buffer:
     - `1 bit`: multiplica a cor-chave por `0xFF`; expande bits para bytes `0x00`/`0xFF`.
     - `2 bits`: multiplica a cor-chave por `0x55`; expande 2 bits para byte replicando o padrão.
     - `4 bits`: multiplica a cor-chave por `0x11`; expande 4 bits para byte duplicando o nibble.
   - Após desempacotamento:
     - `param_1[9] = 8`
     - `param_1[11] = 8`
     - `param_1[1] = iVar3`
   - Se `param_3 == 0`, retorna (sem gerar alfa).
   - Se `param_1[9] == 8`:
     - Converte cada pixel de 1 byte para 2 bytes: byte original + byte de alfa.
     - Se o pixel for igual à cor-chave, alfa = `0`; senão alfa = `0xFF`.
   - Se `param_1[9] == 16`:
     - Converte cada pixel de 2 bytes para 4 bytes: 2 bytes originais + 2 bytes de alfa.
     - Se o pixel empacotado de 16 bits for igual à cor-chave, alfa = `0`; senão `0xFF`.
   - Atualiza descritor:
     - `param_1[2] = 4`
     - `param_1[10] = 2`
     - `bVar9 = param_1[9] << 1`
4. Senão, se `param_1[2] == 2` (modo 2, formato RGB sem alfa):
   - Se `param_3 == 0`, retorna.
   - Se `param_1[9] == 8`:
     - Converte cada pixel de 3 bytes para 4 bytes: 3 bytes originais + 1 byte de alfa.
     - Compara os 3 bytes com `*(ushort *)(param_3+2)`, `*(ushort *)(param_3+4)` e `*(ushort *)(param_3+6)`.
     - Se todos forem iguais, alfa = `0`; senão alfa = `0xFF`.
   - Se `param_1[9] == 16`:
     - Converte cada pixel de 6 bytes para 8 bytes: 6 bytes originais + 2 bytes de alfa.
     - Compara três valores de 16 bits com os campos em `param_3+2`, `param_3+4` e `param_3+6`.
     - Se todos forem iguais, alfa = `0`; senão `0xFF`.
   - Atualiza descritor:
     - `param_1[2] = 6`
     - `param_1[10] = 4`
     - `bVar9 = param_1[9] << 2`
5. Se o modo não for `0` nem `2`, retorna sem alterar.
6. Ao final da conversão com alfa:
   - `param_1[11] = bVar9`
   - `param_1[1] = (bVar9 * iVar3) >> 3`

## Chamadas importantes
Nenhuma chamada de função externa/interna aparece no corpo. A rotina opera diretamente sobre memória e campos do descritor.

## Pseudocódigo limpo

```c
void FUN_100bc3b6(ImageDesc *img, void *buffer, MaskColor *mask)
{
    int pixelCount = img->pixelCount;   // offset 0
    void *src = buffer;

    if (img->mode == 0) {              // offset 8
        ushort packedMask = mask ? mask->packedColor : 0; // offset +8

        if (img->bitsPerPixel < 8) {   // offset +9
            if (img->bitsPerPixel == 1) {
                packedMask *= 0xFF;
                /* desempacota 1 bit -> 8 bits */
            } else if (img->bitsPerPixel == 2) {
                packedMask *= 0x55;
                /* desempacota 2 bits -> 8 bits */
            } else if (img->bitsPerPixel == 4) {
                packedMask *= 0x11;
                /* desempacota 4 bits -> 8 bits */
            }
            img->bitsPerPixel = 8;      // offset +9
            img->field_0xb = 8;         // offset +11
            img->stride = pixelCount;   // offset +4
        }

        if (mask == NULL) return;

        if (img->bitsPerPixel == 8) {
            /* 1 byte/pixel -> 2 bytes/pixel: cor + alfa */
            for (i = pixelCount; i > 0; i--) {
                unsigned char c = src8[i-1];
                dst16[2*i-1] = (c == packedMask) ? 0 : 0xFF; // alfa
                dst16[2*i-2] = c;                            // cor
            }
        } else if (img->bitsPerPixel == 16) {
            /* 2 bytes/pixel -> 4 bytes/pixel: cor + alfa */
            for (i = pixelCount; i > 0; i--) {
                ushort c = src16[i-1];
                if (c == packedMask) {
                    dst32[4*i-1] = 0; dst32[4*i-2] = 0;
                } else {
                    dst32[4*i-1] = 0xFF; dst32[4*i-2] = 0xFF;
                }
                dst32[4*i-3] = lowByte(c);
                dst32[4*i-4] = highByte(c);
            }
        }

        img->mode = 4;                 // offset +8
        img->field_0xa = 2;            // offset +10
        unsigned char newBpp = img->bitsPerPixel << 1;
        img->field_0xb = newBpp;       // offset +11
        img->stride = (newBpp * pixelCount) >> 3; // offset +4
        return;
    }

    if (img->mode != 2) return;        // offset +8
    if (mask == NULL) return;

    if (img->bitsPerPixel == 8) {      // offset +9
        /* 3 bytes/pixel -> 4 bytes/pixel: RGB + alfa */
        for (i = pixelCount; i > 0; i--) {
            unsigned char r = src[i*3-3];
            unsigned char g = src[i*3-2];
            unsigned char b = src[i*3-1];

            int isMask =
                (r == mask->comp0) &&   // offset +2
                (g == mask->comp1) &&   // offset +4
                (b == mask->comp2);     // offset +6

            dst[i*4-1] = isMask ? 0 : 0xFF; // alfa
            dst[i*4-2] = b;
            dst[i*4-3] = g;
            dst[i*4-4] = r;
        }
    } else if (img->bitsPerPixel == 16) {
        /* 6 bytes/pixel -> 8 bytes/pixel: RGB(16x3) + alfa(16) */
        for (i = pixelCount; i > 0; i--) {
            ushort r = src16[i*3-3];
            ushort g = src16[i*3-2];
            ushort b = src16[i*3-1];

            int isMask =
                (r == mask->comp0) &&   // offset +2
                (g == mask->comp1) &&   // offset +4
                (b == mask->comp2);     // offset +6

            if (isMask) {
                dst16[i*4-1] = 0; dst16[i*4-2] = 0;
            } else {
                dst16[i*4-1] = 0xFFFF; dst16[i*4-2] = 0xFFFF; // observado como 0xFF em bytes
            }
            /* copia os 6 bytes originais para as posições anteriores */
        }
    }

    img->mode = 6;                     // offset +8
    img->field_0xa = 4;                // offset +10
    unsigned char newBpp = img->bitsPerPixel << 2;
    img->field_0xb = newBpp;           // offset +11
    img->stride = (newBpp * pixelCount) >> 3; // offset +4
}
```