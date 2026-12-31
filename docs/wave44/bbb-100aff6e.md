# Relatório de tradução — `FUN_100aff6e`

## Nome provável (inferência)
`AplicarJanelaDeMixagem` / `BuildCrossfadeEnvelope` — função que monta/modifica um buffer de floats aplicando zeros, multiplicação por curvas/envelopes e zeros finais.

## Assinatura provável
```c
void ApplyWindowedMix(
    float *outBuffer,          // param_1
    void **sourceTable,        // param_2: tabela de ponteiros para arrays float
    int *lengthTable,          // param_3: tabela de tamanhos/índices int
    uint indexA,               // param_4
    uint primaryIndex,         // param_5
    uint indexB                // param_6
);
```

## Parâmetros
- `outBuffer`: buffer de saída em floats, modificado in-place.
- `sourceTable`: base de uma tabela de ponteiros; `sourceTable[i]` aponta para um array float usado como envelope/curva.
- `lengthTable`: base de uma tabela de inteiros; `lengthTable[i]` fornece tamanhos/posições usados nos cálculos.
- `indexA`: índice secundário usado quando `primaryIndex != 0`.
- `primaryIndex`: índice principal; também seleciona o tamanho total em `lengthTable[primaryIndex]`. Se for `0`, os índices secundários são forçados para `0`.
- `indexB`: segundo índice secundário usado quando `primaryIndex != 0`.

## Passo a passo
1. Lê o tamanho total `total = lengthTable[primaryIndex]`.
2. Se `primaryIndex != 0`, usa `indexA` e `indexB` como índices secundários; caso contrário usa `0` para ambos.
3. Lê `lenA = lengthTable[indexSecundárioA]` e `lenB = lengthTable[indexSecundárioB]`.
4. Calcula:
   - `prefixZeros = total/4 - lenA/4`
   - `fadeInEnd = lenA/2 + prefixZeros`
   - `fadeOutStart = total/4*3 - lenB/4` (equivalente a `3*total/4 - lenB/4`)
   - `fadeOutCount = lenB/2`
   - `fadeOutEnd = fadeOutStart + fadeOutCount`
5. Zera a região inicial `[0, prefixZeros)` do buffer.
6. Na região `[prefixZeros, fadeInEnd)`, multiplica cada elemento por valores do envelope A, lidos do início: `sourceA[0..lenA/2-1]`.
7. Na região `[fadeOutStart, fadeOutEnd)`, multiplica cada elemento por valores do envelope B, lidos em ordem reversa na primeira metade: `sourceB[lenB/2-1 .. 0]`.
8. A região entre `fadeInEnd` e `fadeOutStart` não é alterada.
9. Zera a região final `[fadeOutEnd, total)`.

## Globais / estruturas (offsets)
- `param_3 + param_5*4`: acesso a `lengthTable[primaryIndex]` (offset em bytes, 4 bytes por int).
- `param_3 + (primaryIndex? indexA : 0)*4`: acesso a `lengthTable[indexSecundárioA]`.
- `param_3 + (primaryIndex? indexB : 0)*4`: acesso a `lengthTable[indexSecundárioB]`.
- `param_2 + (primaryIndex? indexA : 0)*4`: acesso a `sourceTable[indexSecundárioA]`, ponteiro para array float.
- `param_2 + (primaryIndex? indexB : 0)*4`: acesso a `sourceTable[indexSecundárioB]`, ponteiro para array float.
- `param_1 + i`: elemento float `i` do buffer de saída.
- Não há variáveis globais explícitas no trecho; apenas tabelas passadas por parâmetro.

## Chamadas importantes
- Nenhuma chamada de função externa no trecho.
- Apenas leituras/escritas de memória e aritmética inteira/float.

## Pseudocódigo limpo
```c
void ApplyWindowedMix(float *out, void **srcTable, int *lenTable,
                      uint indexA, uint primaryIndex, uint indexB)
{
    int total = lenTable[primaryIndex];

    uint secA = (primaryIndex != 0) ? indexA : 0;
    uint secB = (primaryIndex != 0) ? indexB : 0;

    int lenA = lenTable[secA];
    int lenB = lenTable[secB];

    float *envA = (float *)srcTable[secA];
    float *envB = (float *)srcTable[secB];

    int prefixZeros = total / 4 - lenA / 4;
    int fadeInEnd   = lenA / 2 + prefixZeros;

    int fadeOutStart = 3 * total / 4 - lenB / 4;
    int fadeOutCount = lenB / 2;
    int fadeOutEnd   = fadeOutStart + fadeOutCount;

    int i = 0;

    // Zera prefixo
    if (prefixZeros > 0) {
        for (i = 0; i < prefixZeros; i++)
            out[i] = 0.0f;
    }

    // Fade-in com envelope A, lido do início
    for (int k = 0; i < fadeInEnd; i++, k++)
        out[i] *= envA[k];

    // Fade-out com envelope B, lido em ordem reversa na primeira metade
    int bIndex = lenB / 2;
    for (int k = 0; k < fadeOutCount; k++) {
        bIndex--;
        out[fadeOutStart + k] *= envB[bIndex];
    }

    // Zera sufixo
    for (i = fadeOutEnd; i < total; i++)
        out[i] = 0.0f;
}
```

Observação: o pseudocódigo assume índices válidos e tamanhos coerentes (`lenA`, `lenB` não maiores que o necessário e regiões dentro de `total`). A ordem exata de atualização de `iVar10` no original foi simplificada para clareza, mas preserva o comportamento observado. (inferência)