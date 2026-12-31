# Relatório de função `FUN_100bbe2f`

## Nome provável
`RemapearPixels` / `ConverterPixels` (inferência). A função remapeia, in-place, os valores de pixels de uma superfície/textura usando tabelas de consulta (LUT), conforme formato e profundidade informados no descritor.

## Assinatura
```c
void FUN_100bbe2f(
    int *param_1,      // descritor da superfície/pixel buffer
    byte *param_2,     // buffer de pixels, modificado in-place
    uint param_3,      // base de LUT para casos de 8 bits ou menos / componentes 8 bits
    byte *param_4,     // base de tabelas para casos de 16 bits
    byte param_5       // deslocamento usado para indexar tabelas de 16 bits
);
```

## Estrutura inferida de `param_1`
| Offset | Tipo | Nome provável | Uso na função |
|---|---|---|---|
| `+0` | `int` | `count` | Número de pixels/grupos processados. |
| `+4` | `int` | não referenciado | Não usado nesta função; pode ser largura/tamanho (inferência). |
| `+8` | `char` (baixo de `int`) | `format` | `0`=indexado, `2`=3 componentes, `4`=2 componentes, `6`=4 componentes com RGB. |
| `+9` | `byte` | `bits` | Profundidade por índice/componente: `2`, `4`, `8` ou `16`. |

## Parâmetros e tabelas
- `param_3`: usado como ponteiro-base para LUT de bytes quando `bits <= 8`.
- `param_4`: usado como ponteiro para vetor de ponteiros `int*`; cada entrada aponta para uma tabela de `uint16` usada nos casos de 16 bits.
- `param_5`: deslocamento aplicado ao byte alto do pixel 16 bits para selecionar a sub-tabela em `param_4`.

## Condição de execução
A função só processa se:
- `bits < 9` e `param_3 != 0`; ou
- `bits == 16` e `param_4 != NULL`.

## Passo a passo
1. Lê `count = *param_1`, `format = (char)param_1[2]` e `bits = *(byte*)(param_1 + 9)`.
2. Se a condição de execução for falsa, retorna sem alterar o buffer.
3. Se `format == 0` (indexado):
   - Se `bits == 2`, reempacota cada byte contendo quatro índices de 2 bits, remapeando cada índice via `param_3`.
   - Reatribui `format = bits` para selecionar o caminho de profundidade.
   - Se `bits == 4`, remapeia dois índices de 4 bits por byte.
   - Se `bits == 8`, remapeia cada byte por `param_3[*pixel]`.
   - Se `bits == 16`, remapeia cada pixel de 2 bytes usando `param_4` e `param_5`.
4. Se `format == 2` (3 componentes, ex.: RGB):
   - Se `bits == 8`, remapeia 3 bytes por pixel via `param_3`.
   - Se `bits == 16`, remapeia 3 valores de 16 bits por grupo de 6 bytes via `param_4`.
5. Se `format == 4` (2 componentes):
   - Se `bits == 8`, remapeia 1 byte a cada 2 bytes.
   - Se `bits == 16`, remapeia 1 valor de 16 bits a cada 4 bytes.
6. Se `format == 6` (4 componentes, RGB + componente preservado):
   - Se `bits == 8`, remapeia 3 bytes a cada 4 bytes.
   - Se `bits == 16`, remapeia 3 valores de 16 bits a cada 8 bytes.
7. Retorna.

## Observações importantes
- Não há chamadas de função internas; a rotina faz apenas leituras/escritas de memória.
- No caso `bits == 2`, `param_4` é sobrescrito localmente com `param_2` para servir de cursor.
- No caso 16 bits, a tabela tem estrutura de dois níveis: `param_4[highIndex]` é um ponteiro para tabela de `uint16`, indexada pelo byte baixo do pixel.
- O componente extra em formatos de 4 componentes não é remapeado; apenas os 3 primeiros componentes são processados.

## Pseudocódigo limpo
```c
typedef struct {
    int count;          // +0
    int unused;         // +4, não usado aqui
    signed char format; // +8: 0, 2, 4, 6
    unsigned char bits; // +9: 2, 4, 8, 16
} PixelSurface;

void RemapearPixels(PixelSurface *s, byte *pixels,
                    uint lut8, byte *lut16tab, byte shift)
{
    int n = s->count;

    if (!((s->bits < 9 && lut8 != 0) ||
          (s->bits == 16 && lut16tab != NULL)))
        return;

    switch (s->format) {
    case 0: // indexado
        if (s->bits == 2) {
            byte *p = pixels;
            uint groups = (n + 3) >> 2;
            while (groups--) {
                byte x = *p;
                uint a = x & 0xc0;
                uint b = x & 0x30;
                uint c = x & 0x0c;
                uint d = x & 0x03;

                *p = (byte)(
                    ((*(byte *)((((c << 2) | c) << 2 | (c >> 2) | c) + lut8) & 0xcf) |
                    (*(byte *)((((d << 2) | d) << 2 | d) << 2 | d) + lut8) >> 2
                ) >> 2 |
                    ((*(byte *)((((b >> 2) | b) >> 2 | (b << 2) | b) + lut8) & 0xc3) >> 2) |
                    (*(byte *)((((a >> 2) | a) >> 2 | (a >> 2) | a) + lut8) & 0xc0)
                );
                p++;
            }
        }

        if (s->bits == 4) {
            uint groups = (n + 1) >> 1;
            while (groups--) {
                byte x = *pixels;
                byte hi = x & 0xf0;
                byte lo = x & 0x0f;
                *pixels = (byte)((*(byte *)(((hi >> 4) | hi) + lut8) & 0xf0) |
                                 (*(byte *)((lo << 4) | lo) + lut8) >> 4);
                pixels++;
            }
        } else if (s->bits == 8) {
            while (n--) {
                *pixels = *(byte *)(*pixels + lut8);
                pixels++;
            }
        } else if (s->bits == 16) {
            while (n--) {
                uint16_t v = *(uint16_t *)(
                    *(int *)(lut16tab + (pixels[1] >> shift) * 4) +
                    pixels[0] * 2
                );
                pixels[1] = (byte)v;
                pixels[0] = (byte)(v >> 8);
                pixels += 2;
            }
        }
        break;

    case 2: // 3 componentes
        if (s->bits == 8) {
            while (n--) {
                pixels[0] = *(byte *)(pixels[0] + lut8);
                pixels[1] = *(byte *)(pixels[1] + lut8);
                pixels[2] = *(byte *)(pixels[2] + lut8);
                pixels += 3;
            }
        } else if (s->bits == 16) {
            while (n--) {
                for (int c = 0; c < 3; c++) {
                    uint16_t v = *(uint16_t *)(
                        *(int *)(lut16tab + (pixels[c*2+1] >> shift) * 4) +
                        pixels[c*2] * 2
                    );
                    pixels[c*2+1] = (byte)v;
                    pixels[c*2] = (byte)(v >> 8);
                }
                pixels += 6;
            }
        }
        break;

    case 4: // 2 componentes
        if (s->bits == 8) {
            while (n--) {
                pixels[0] = *(byte *)(pixels[0] + lut8);
                pixels += 2;
            }
        } else if (s->bits == 16) {
            while (n--) {
                uint16_t v = *(uint16_t *)(
                    *(int *)(lut16tab + (pixels[1] >> shift) * 4) +
                    pixels[0] * 2
                );
                pixels[1] = (byte)v;
                pixels[0] = (byte)(v >> 8);
                pixels += 4;
            }
        }
        break;

    case 6: // 4 componentes, RGB remapeado, 4º preservado
        if (s->bits == 8) {
            while (n--) {
                pixels[0] = *(byte *)(pixels[0] + lut8);
                pixels[1] = *(byte *)(pixels[1] + lut8);
                pixels[2] = *(byte *)(pixels[2] + lut8);
                pixels += 4;
            }
        } else if (s->bits == 16) {
            while (n--) {
                for (int c = 0; c < 3; c++) {
                    uint16_t v = *(uint16_t *)(
                        *(int *)(lut16tab + (pixels[c*2+1] >> shift) * 4) +
                        pixels[c*2] * 2
                    );
                    pixels[c*2+1] = (byte)v;
                    pixels[c*2] = (byte)(v >> 8);
                }
                pixels += 8;
            }
        }
        break;
    }
}
```