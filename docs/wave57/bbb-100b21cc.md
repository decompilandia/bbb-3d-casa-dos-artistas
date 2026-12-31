# Relatório de tradução — `FUN_100b21cc`

## Nome provável (inferência)
`AplicarTabelaFloatComReamostragem` — multiplica elementos de um array de saída por valores de uma tabela global de `float`, redistribuindo índices da tabela ao longo do intervalo de saída por um esquema de acumulador/DDA.

## Parâmetros inferidos
| Parâmetro original | Nome sugerido | Tipo | Papel |
|---|---|---|---|
| `param_1` | `outStart` | `int` | índice inicial no array de saída |
| `param_2` | `outEnd` | `int` | índice final/exclusivo no array de saída |
| `param_3` | `srcStart` | `int` | índice inicial na tabela global `DAT_100f5e40` |
| `param_4` | `srcEnd` | `int` | índice final/exclusivo na tabela global; internamente vira `srcEnd - srcStart` |
| `param_5` | `outArray` | `int`/ponteiro | ponteiro base para array de `float` de saída |

## Passo a passo
1. Calcula `outLen = outEnd - outStart`.
2. Calcula `srcLen = srcEnd - srcStart`.
3. Obtém `absSrcLen = FUN_10004d83(srcLen)`; uso sugere valor absoluto inteiro (inferência).
4. Calcula passo base `step = srcLen / outLen` (divisão inteira).
5. Calcula passo alternativo:
   - `stepAlt = step - 1` se `srcLen < 0`;
   - `stepAlt = step + 1` se `srcLen >= 0`.
6. Zera acumulador de erro.
7. Calcula `absStepBase = FUN_10004d83(step * outLen)`.
8. Posiciona ponteiro na tabela global em `&DAT_100f5e40[srcStart]`.
9. Multiplica `outArray[outStart]` pelo valor atual da tabela.
10. Se houver mais posições (`outStart + 1 < outEnd`), percorre os índices restantes:
    - acumula `absSrcLen - absStepBase`;
    - usa `step` como avanço padrão;
    - se o acumulador for `>= outLen`, subtrai `outLen` e usa `stepAlt`;
    - avança o ponteiro da tabela por esse valor;
    - multiplica `outArray[i]` pelo valor atual da tabela.

## Globais / estruturas
- `DAT_100f5e40`: tabela global de `float`, acessada com offset `índice * 4`.
- `param_5`/`outArray`: array de `float`, acessado com offset `índice * 4`.
- Não há estrutura nomeada confirmada no trecho; apenas aritmética de ponteiros sobre arrays de `float`.

## Chamadas importantes
- `FUN_10004d83`: chamada com inteiro; no contexto parece funcionar como valor absoluto inteiro (inferência), mas a semântica exata não é confirmada pelo trecho.

## Observações
- A função assume `outLen != 0`; caso contrário ocorre divisão por zero (inferência).
- O acumulador redistribui o resto da divisão `srcLen / outLen`, fazendo o ponteiro da tabela avançar `step` ou `stepAlt` por elemento de saída.
- Os parâmetros são inteiros, mas `param_5` é usado como ponteiro para `float`.

## Pseudocódigo limpo
```c
void AplicarTabelaFloatComReamostragem(
    int outStart,
    int outEnd,
    int srcStart,
    int srcEnd,
    float *outArray)
{
    int outLen = outEnd - outStart;
    int srcLen = srcEnd - srcStart;

    int absSrcLen = AbsInteiro(srcLen);          // inferência
    int step = srcLen / outLen;                  // divisão inteira
    int stepAlt = (srcLen >= 0) ? step + 1 : step - 1;

    int accumulator = 0;
    int absStepBase = AbsInteiro(step * outLen); // inferência

    float *tablePtr = &DAT_100f5e40[srcStart];

    outArray[outStart] *= tablePtr[0];

    if (outStart + 1 < outEnd) {
        int remaining = outEnd - (outStart + 1);
        float *outPtr = &outArray[outStart + 1];

        do {
            accumulator += absSrcLen - absStepBase;

            int advance = step;
            if (accumulator >= outLen) {
                accumulator -= outLen;
                advance = stepAlt;
            }

            tablePtr += advance;
            *outPtr *= *tablePtr;

            outPtr++;
            remaining--;
        } while (remaining != 0);
    }
}
```