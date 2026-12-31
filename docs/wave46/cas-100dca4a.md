# Relatório da função `FUN_100dca4a`

## Nome provável (inferência)
Rotina de **blend/mistura de buffers de floats** (possivelmente vértices/atributos), aplicando pesos quadráticos entre um buffer principal e um buffer secundário, e escalando buffers restantes.

## Assinatura inferida
```c
void FUN_100dca4a(
    float **dstBuffers,      // param_1
    int   *srcBuffers,       // param_2 (ponteiros armazenados como int)
    int    lenDst,           // param_3
    int    lenSrc,           // param_4
    int    pairedCount,      // param_5
    int    totalCount,       // param_6
    float *weightDst,        // param_7
    float *weightSrc         // param_8
);
```

## Parâmetros
- `param_1` (`dstBuffers`): array de ponteiros para arrays de `float` de destino.
- `param_2` (`srcBuffers`): array paralelo de ponteiros (armazenados como `int`) para arrays de `float` de origem.
- `param_3` (`lenDst`): quantidade de floats a processar no buffer principal.
- `param_4` (`lenSrc`): quantidade de floats a processar no buffer secundário.
- `param_5` (`pairedCount`): quantidade de itens iniciais que possuem par origem/destino.
- `param_6` (`totalCount`): quantidade total de itens em `dstBuffers`.
- `param_7` (`weightDst`): array de pesos associado ao caso `lenDst <= lenSrc`.
- `param_8` (`weightSrc`): array de pesos associado ao caso `lenSrc < lenDst`.

## Passo a passo
1. Escolhe o menor entre `lenDst` e `lenSrc` como quantidade de floats processados (`blendCount`).
2. Escolhe o array de pesos correspondente ao lado do menor comprimento:
   - se `lenSrc < lenDst`: usa `lenSrc` e `weightSrc`;
   - caso contrário: usa `lenDst` e `weightDst`.
3. Processa os primeiros `pairedCount` itens, parando imediatamente se atingir `totalCount`.
4. Para cada item emparelhado:
   - obtém `dst = dstBuffers[i]`;
   - obtém `src = (float *)srcBuffers[i]`;
   - para `k = 0..blendCount-1`:
     - `w = weight[k]`;
     - `w2 = w * w`;
     - `dst[k] = w2 * dst[k] + (1.0f - w2) * src[k]`.
5. Se ainda houver itens após os emparelhados (`i < totalCount`):
   - processa os itens restantes;
   - para cada um, escala apenas o buffer de destino:
     - `dst[k] = (weight[k] * weight[k]) * dst[k]`.
6. Retorna.

## Globais / estruturas / offsets
- Não há globais explícitas no trecho.
- Acesso a arrays paralelos por índice `i`, com passo de `4` bytes por elemento, pois `param_1` e `param_2` são tratados como arrays de ponteiros/ints de 4 bytes.
- Acesso aos floats de cada buffer por índice `k`, com passo de `4` bytes (`sizeof(float)`).
- Acesso aos pesos por índice `k`, com passo de `4` bytes.
- Estrutura inferida: dois arrays paralelos de ponteiros (`dstBuffers`, `srcBuffers`) e arrays de pesos paralelos aos buffers processados.

## Chamadas importantes
- Nenhuma chamada de função externa no trecho.
- Apenas aritmética de ponteiros, leituras/escritas de memória e operações de ponto flutuante.

## Pseudocódigo limpo
```c
void blend_buffers(float **dstBuffers, int *srcBuffers,
                   int lenDst, int lenSrc,
                   int pairedCount, int totalCount,
                   float *weightDst, float *weightSrc)
{
    float *weight;
    int blendCount;

    if (lenSrc < lenDst) {
        blendCount = lenSrc;
        weight = weightSrc;
    } else {
        blendCount = lenDst;
        weight = weightDst;
    }

    int i = 0;
    float **pDst = dstBuffers;

    while (i < pairedCount) {
        if (i >= totalCount) {
            return;
        }

        float *dst = *pDst;
        float *src = (float *)srcBuffers[i];

        if (blendCount > 0) {
            for (int k = 0; k < blendCount; k++) {
                float w = weight[k];
                float w2 = w * w;
                dst[k] = w2 * dst[k] + (1.0f - w2) * src[k];
            }
        }

        i++;
        pDst++;
    }

    if (i < totalCount) {
        int remaining = totalCount - i;
        pDst = dstBuffers + i;

        while (remaining-- > 0) {
            float *dst = *pDst++;

            if (blendCount > 0) {
                for (int k = 0; k < blendCount; k++) {
                    float w = weight[k];
                    dst[k] = (w * w) * dst[k];
                }
            }
        }
    }
}
```