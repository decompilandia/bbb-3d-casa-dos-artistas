# Relatório de tradução — `FUN_100baa48`

## Nome provável
`PNG_UnfilterRow` / `AplicarFiltroAdaptativoPNG` (inferência): reconstrói uma linha de imagem PNG a partir do tipo de filtro adaptativo.

## Parâmetros
- `param_1`: contexto/objeto de log ou decodificador (inferência); usado apenas na mensagem de erro.
- `param_2`: ponteiro para estrutura de metadados da imagem/linha (inferência).
  - `+0x04`: tamanho da linha em bytes (inferência).
  - `+0x0b`: bits por pixel (inferência), usado para calcular bytes por pixel.
- `param_3`: ponteiro para a linha atual a ser reconstruída (`byte *`).
- `param_4`: ponteiro para a linha anterior (`byte *`), usado nos filtros que dependem da linha acima.
- `param_5`: tipo de filtro PNG (`0=None`, `1=Sub`, `2=Up`, `3=Average`, `4=Paeth`).

## Passo a passo
1. Se `param_5 == 0`, não faz nada (filtro `None`).
2. Se `param_5 == 1` (`Sub`):
   - Calcula bytes por pixel: `(bits_por_pixel + 7) >> 3`.
   - Avança `param_3` por essa quantidade.
   - Para o restante da linha, soma o byte correspondente `bytes_por_pixel` posições à esquerda.
3. Se `param_5 == 2` (`Up`):
   - Para cada byte da linha, soma o byte da mesma coluna na linha anterior.
4. Se `param_5 == 3` (`Average`):
   - Nos primeiros bytes por pixel, soma metade do byte correspondente da linha anterior.
   - Nos demais bytes, soma a média entre o byte à esquerda já reconstruído e o byte da linha anterior.
5. Se `param_5 == 4` (`Paeth`):
   - Nos primeiros bytes por pixel, soma o byte correspondente da linha anterior.
   - Nos demais bytes, calcula o preditor de Paeth usando esquerda, acima e acima-esquerda, então soma o preditor escolhido.
6. Se `param_5` for outro valor:
   - Chama `FUN_100b8557(param_1, "Ignoring bad adaptive filter type...")` (inferência de mensagem).
   - Define `*param_3 = 0`.

## Globais/estruturas (offsets)
- `param_2 + 0x04`: quantidade de bytes da linha (inferência).
- `param_2 + 0x0b`: bits por pixel (inferência).
- `FUN_100b8557`: função de log/aviso (inferência).

## Chamadas importantes
- `FUN_100b8557(param_1, mensagem)`: aviso de tipo de filtro inválido.

## Pseudocódigo limpo

```c
void PNG_UnfilterRow(void *ctx, RowInfo *info, byte *row, byte *prevRow, int filterType)
{
    int bppBytes = (info->bitsPerPixel + 7) >> 3;
    int rowBytes = info->rowBytes;

    if (filterType == 0) {
        return; // None
    }

    if (filterType == 1) { // Sub
        row += bppBytes;
        byte *left = row - bppBytes;
        int remaining = rowBytes - bppBytes;
        while (remaining--) {
            *row += *left;
            row++;
            left++;
        }
    }
    else if (filterType == 2) { // Up
        for (uint i = 0; i < rowBytes; i++) {
            row[i] += prevRow[i];
        }
    }
    else if (filterType == 3) { // Average
        byte *p = row;
        for (int i = 0; i < bppBytes; i++) {
            *p += prevRow[i] >> 1;
            prevRow++;
            p++;
        }
        int remaining = rowBytes - bppBytes;
        while (remaining--) {
            *p += (byte)(((uint)*row + (uint)*prevRow) / 2);
            row++;
            prevRow++;
            p++;
        }
    }
    else if (filterType == 4) { // Paeth
        byte *p = row;
        byte *above = prevRow;
        for (int i = 0; i < bppBytes; i++) {
            *p += *above;
            above++;
            p++;
        }
        int remaining = rowBytes - bppBytes;
        while (remaining--) {
            byte left = *row;
            byte aboveVal = *above;
            byte upperLeft = *prevRow;

            row++;
            above++;
            prevRow++;

            int dAbove = (int)aboveVal - (int)upperLeft;
            int dLeft = (int)left - (int)upperLeft;
            int dSum = dAbove + dLeft;

            if (dAbove < 0) dAbove = -dAbove;
            if (dLeft < 0) dLeft = -dLeft;
            if (dSum < 0) dSum = -dSum;

            byte predictor = aboveVal;
            if ((dLeft < dAbove || dSum < dAbove) && (dSum < dLeft)) {
                predictor = upperLeft;
            } else if (dLeft < dAbove || dSum < dAbove) {
                // mantém aboveVal
            } else {
                predictor = left;
            }

            *p += predictor;
            p++;
        }
    }
    else {
        LogWarning(ctx, "Ignoring bad adaptive filter type...");
        *row = 0;
    }
}
```