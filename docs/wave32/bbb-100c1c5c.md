# Relatório de `FUN_100c1c5c`

## Nome provável
`PNG_UnfilterScanline` / desfiltragem de linha PNG com filtro adaptativo (inferência), pois implementa os filtros 0 a 4 típicos de PNG.

## Assinatura inferida
```c
void FUN_100c1c5c(
    void *param_1,          // contexto/objeto usado apenas no caminho de erro (inferência)
    void *param_2,          // estrutura de linha/imagem
    unsigned char *param_3, // linha atual, modificada in place
    unsigned char *param_4, // linha anterior reconstruída
    int param_5             // tipo de filtro: 0,1,2,3,4
);
```

## Parâmetros
- `param_1`: contexto passado para a rotina de erro quando o filtro é inválido (inferência).
- `param_2`: estrutura cujos campos usados são:
  - `param_2 + 0x04`: `uint`, quantidade de bytes da linha (inferência).
  - `param_2 + 0x0b`: `byte`, bits por pixel (inferência).
- `param_3`: buffer da linha atual; entra com bytes filtrados e sai reconstruído.
- `param_4`: buffer da linha anterior já reconstruída, usado nos filtros 2, 3 e 4.
- `param_5`: tipo de filtro adaptativo.

## Passo a passo
1. Se `param_5 == 0` (`None`): não altera a linha.
2. Se `param_5 == 1` (`Sub`):
   - calcula `bytesPerPixel = (bitsPerPixel + 7) >> 3`;
   - avança `param_3` por `bytesPerPixel`;
   - para os bytes restantes, soma o byte `bytesPerPixel` posições atrás.
3. Se `param_5 == 2` (`Up`):
   - para cada byte da linha, soma o byte correspondente da linha anterior.
4. Se `param_5 == 3` (`Average`):
   - nos primeiros `bytesPerPixel` bytes, soma `linhaAnterior / 2`;
   - nos demais bytes, soma `(byteEsquerdo + linhaAnterior) / 2`.
5. Se `param_5 == 4` (`Paeth`):
   - nos primeiros `bytesPerPixel` bytes, soma o byte correspondente da linha anterior;
   - nos demais bytes, aplica o preditor de Paeth usando `esquerdo`, `acima` e `acima-esquerdo`.
6. Se `param_5` for outro valor:
   - chama `FUN_100bf773(param_1, s_Ignoring_bad_adaptive_filter_typ_100f90dc)`;
   - zera `*param_3`.

## Globais / estruturas e offsets
- `param_2 + 0x04`: `uint`, tamanho da linha em bytes (inferência).
- `param_2 + 0x0b`: `byte`, bits por pixel (inferência).
- `0x100f90dc`: string usada na mensagem de filtro inválido (`s_Ignoring_bad_adaptive_filter_typ_...`).
- Nenhuma variável global adicional é acessada diretamente além dessa string.

## Chamadas importantes
- `FUN_100bf773(param_1, s_Ignoring_bad_adaptive_filter_typ_100f90dc)` no caso de filtro inválido.

## Pseudocódigo limpo
```c
void FUN_100c1c5c(void *ctx, RowInfo *info, unsigned char *row,
                   unsigned char *prevRow, int filterType)
{
    unsigned int rowSize = info->size;          // inferência: offset +0x04
    unsigned int bitsPerPixel = info->bpp;       // inferência: offset +0x0b
    unsigned int bytesPerPixel = (bitsPerPixel + 7) >> 3;

    if (filterType == 0) {
        return;
    }

    if (filterType == 1) { // Sub
        unsigned char *dst = row + bytesPerPixel;
        unsigned char *left = row;
        unsigned int remaining = rowSize - bytesPerPixel;

        if (bytesPerPixel < rowSize) {
            for (; remaining != 0; remaining--) {
                *dst += *left;
                dst++;
                left++;
            }
        }
    }
    else if (filterType == 2) { // Up
        unsigned int i = 0;
        for (; i < rowSize; i++) {
            row[i] += prevRow[i];
        }
    }
    else if (filterType == 3) { // Average
        unsigned char *dst = row;
        unsigned int first = bytesPerPixel;
        unsigned int rest = rowSize - bytesPerPixel;

        for (; first != 0; first--) {
            *dst += (unsigned char)(prevRow[0] >> 1); // prevRow avança junto
            prevRow++;
            dst++;
        }

        for (; rest != 0; rest--) {
            unsigned char left = *row;   // byte já reconstruído à esquerda
            unsigned char up = *prevRow;
            *dst += (unsigned char)(((unsigned int)left + (unsigned int)up) / 2);
            row++;
            prevRow++;
            dst++;
        }
    }
    else if (filterType == 4) { // Paeth
        unsigned char *dst = row;
        unsigned char *up = prevRow;
        unsigned char *aboveLeft = prevRow;
        unsigned int first = bytesPerPixel;
        unsigned int rest = rowSize - bytesPerPixel;

        for (; first != 0; first--) {
            *dst += *up;
            up++;
            dst++;
        }

        for (; rest != 0; rest--) {
            unsigned char b = *up;          // acima
            unsigned char c = *aboveLeft;   // acima-esquerdo
            unsigned char a = *row;         // esquerdo já reconstruído

            int pa = (int)b - (int)c;
            int pb = (int)a - (int)c;
            int pc = pa + pb;

            int absPa = pa < 0 ? -pa : pa;
            int absPb = pb < 0 ? -pb : pb;
            int absPc = pc < 0 ? -pc : pc;

            unsigned char predictor = a;
            if (absPb < absPa || absPc < absPa) {
                predictor = b;
                if (absPc < absPb) {
                    predictor = c;
                }
            }

            *dst += predictor;

            up++;
            aboveLeft++;
            dst++;
            row++;
        }
    }
    else {
        FUN_100bf773(ctx, "Ignoring bad adaptive filter type...");
        *row = 0;
    }
}
```