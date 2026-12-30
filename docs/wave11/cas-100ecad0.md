# Relatório de análise – `FUN_100ecad0`

## Nome provável
**`AplicarFatoresDeSegmentosDeVértices`** *(inferência)*  
Função folha (sem chamadas a outras funções no código analisado) que percorre segmentos de uma malha e multiplica atributos de vértices por fatores selecionados em tabelas globais.

## Assinatura observada
```c
void FUN_100ecad0(
    int param_1,              // ponteiro/base de buffer de floats de vértices
    int *param_2,             // tabela/índices auxiliares
    void *param_3,            // estrutura de malha/superfície
    undefined4 *param_4,      // usado inicialmente como índice numérico; depois reatribuído
    undefined4 *param_5,      // seleciona tabelas de fatores
    int *param_6              // modo/índices opcionais; NULL altera seleção
);
```

## Parâmetros e papéis inferidos
| Parâmetro | Papel inferido |
|---|---|
| `param_1` | Base de um buffer de `float`, tratado como ponteiro de bytes nas expressões `param_1 + ... * 4`. |
| `param_2` | Array de `int` com índices/segmentos e deslocamentos. |
| `param_3` | Estrutura da malha/superfície com campos em offsets fixos. |
| `param_4` | **Inferência:** seu valor numérico inicial é usado como índice (`iVar7`) nas tabelas globais; depois é reatribuído para uma tabela de fatores (`fVar2`). |
| `param_5` | Seleciona qual par de tabelas de fatores usar; depois reatribuído para tabela de fatores (`fVar1`). |
| `param_6` | Se não for `NULL`, ativa modo baseado em `param_3 + 0x0c` bit 0; se `NULL`, usa tabelas padrão. |

## Estrutura inferida de `param_3`
| Offset | Uso |
|---|---|
| `+0x0c` | Flags; bit 0 usado quando `param_6 != NULL`. |
| `+0x10` | Tipo/modo; valor `2` ativa caminho segmentado complexo. |
| `+0x14` | Deslocamento base subtraído de índices em `param_2`. |
| `+0x30`..`+0x38` | 3 `int` lidos no caminho `tipo == 2`. |
| `+0x3c` | Índice inicial em tabelas globais (`DAT_1011fe38`, `DAT_1011fe94`). |

## Buffer de vértices (`param_1`)
- Arrays paralelos separados por `0x240` floats (`0x900` bytes).
- Em blocos com stride 3: processa `x,y,z` e grava o mesmo fator no atributo paralelo `+0x240`.
- Em blocos extras: processa escalares com stride 1, também com paralelo `+0x240`.
- **Inferência:** posições/normais e/ou atributos escalares paralelos.

## Tabelas globais usadas
| Global | Papel inferido |
|---|---|
| `DAT_1011fe38 + iVar7*0x48 + idx` | Base/offset de vértices para segmentos. |
| `DAT_1011fe94 + iVar7*0x48 + idx` | Contagem de vértices por segmento. |
| `DAT_1011feec + iVar7*0x48 + idx` | Bases usadas no caminho `tipo == 2`. |
| `DAT_1011ff1c + iVar7*0x120` | Base do bloco final no caminho `tipo == 2`. |
| `DAT_1011ff54 + iVar7*0x120` | Contagem do bloco final no caminho `tipo == 2`. |
| `DAT_1011fee8 + iVar7*0x120` | Contagem do bloco final no caminho normal. |
| `DAT_1014885c`, `DAT_1014889c`, `DAT_101488dc`, `DAT_1014891c`, `DAT_1014895c`, `DAT_101489dc`, `DAT_10148a5c`, `DAT_10148adc` | Tabelas de fatores float selecionadas conforme modo. |

## Passo a passo
1. Calcula `iVar7 = (int)param_4` inicial e `iVar12 = iVar7 * 0x120`.
2. Seleciona tabelas de fatores:
   - Se `param_6 == NULL`: escolhe entre dois pares padrão conforme `param_5 == NULL`.
   - Se `param_6 != NULL`: usa `param_3 + 0x0c & 1` para escolher entre dois pares alternativos.
   - `param_5` passa a apontar para fatores primários; `param_4` para fatores secundários.
3. Se `param_3->tipo == 2`:
   - Define `bVar14 = (param_3->offset_0x14 != 0)`.
   - Lê 3 segmentos de `param_3 + 0x30`.
   - Para cada segmento com índice `< 12`, processa entradas da tabela `DAT_1011feec`, multiplicando faixas de vértices com stride 3.
   - Processa bloco final usando `param_2 + 0x84 + ...`, `DAT_1011ff1c` e `DAT_1011ff54`.
   - Se `bVar14` continuar verdadeiro, processa segmentos extras de `param_3 + 0x3c` usando `DAT_1011fe38` e `DAT_1011fe94`, com stride 1.
4. Caso contrário (`tipo != 2`):
   - Processa segmentos a partir de `param_3 + 0x3c` usando `DAT_1011fe38` e `DAT_1011fe94`, com stride 1.
   - Processa bloco final indicado por `param_2 + 0x50` e `DAT_1011fee8`.
5. Retorna.

## Regra importante de salto
- Índice `7` em `param_2` significa **não aplicar fatores**: apenas avança o offset de vértices pela contagem correspondente.

## Chamadas importantes
- Nenhuma chamada de função externa identificada; apenas leitura/escrita de memória e aritmética de ponteiros.

## Pseudocódigo limpo

```c
void ProcessVertexSegments(
    int vertexBuffer,          // param_1
    int *aux,                 // param_2
    MeshInfo *mesh,           // param_3
    float *primaryFactors,     // param_5 após seleção
    float *secondaryFactors,   // param_4 após seleção
    int *optionalMode         // param_6
)
{
    int meshIndex = (int)originalParam4;   // inferência
    int wideStride = meshIndex * 0x120;

    /* seleção das tabelas de fatores omitida aqui; ver passo 2 */

    if (mesh->type == 2) {
        bool doExtra = (mesh->field_14 != 0);
        int *segmentPtr = (int *)(mesh + 0x30);

        for (int seg = 0; seg < 3; seg++) {
            int segIndex = *segmentPtr;
            if (segIndex > 3) doExtra = false;

            if (segIndex < 12) {
                int i = segIndex * 3;
                int *baseTable = (int *)(DAT_1011feec + meshIndex * 0x48 + segIndex);

                while (i < 0x24) {
                    int factorIndex = aux[((i - mesh->field_14) + seg)];
                    if (factorIndex != 7) {
                        float f1 = primaryFactors[factorIndex];
                        float f2 = secondaryFactors[factorIndex];
                        int count = baseTable[0x0e];
                        float *p = (float *)(vertexBuffer + (baseTable[0] + seg) * 4);

                        for (int k = 0; k < count; k++) {
                            float old = *p;
                            *p = old * f1;
                            p[0x240] = old * f2;
                            p += 3;
                        }
                    }
                    i += 3;
                    baseTable += 1;
                }
            }

            int finalIndex = aux[0x84 / 4 + (seg - mesh->field_14)];
            int finalCount = *(int *)(DAT_1011ff54 + wideStride);
            if (finalIndex != 7) {
                float f1 = primaryFactors[finalIndex];
                float f2 = secondaryFactors[finalIndex];
                int base = *(int *)(DAT_1011ff1c + wideStride);
                float *p = (float *)(vertexBuffer + (base + seg) * 4);

                for (int k = 0; k < finalCount; k++) {
                    float old = *p;
                    *p = old * f1;
                    p[0x240] = old * f2;
                    p += 3;
                }
            }

            segmentPtr++;
        }

        if (doExtra) {
            int start = mesh->field_3c;
            int vertexOffset = ((int *)DAT_1011fe38)[meshIndex * 0x48 + start];
            if (start < 8) {
                int *idxPtr = aux + start;
                int *countPtr = (int *)(DAT_1011fe94 + meshIndex * 0x48 + start);
                int remaining = 8 - start;

                for (int k = 0; k < remaining; k++) {
                    int factorIndex = *idxPtr;
                    int count = *countPtr;

                    if (factorIndex == 7) {
                        vertexOffset += count;
                    } else {
                        float f1 = primaryFactors[factorIndex];
                        float f2 = secondaryFactors[factorIndex];
                        if (count > 0) {
                            float *p = (float *)(vertexBuffer + vertexOffset * 4);
                            vertexOffset += count;
                            for (int n = 0; n < count; n++) {
                                float old = *p;
                                *p = old * f1;
                                p[0x240] = old * f2;
                                p += 1;
                            }
                        }
                    }
                    idxPtr++;
                    countPtr++;
                }
            }
        }
    } else {
        int start = mesh->field_3c;
        int vertexOffset = ((int *)DAT_1011fe38)[meshIndex * 0x48 + start];

        if (start < 0x15) {
            int *idxPtr = aux + start;
            int *countPtr = (int *)(DAT_1011fe94 + meshIndex * 0x48 + start);
            int remaining = 0x15 - start;

            for (int k = 0; k < remaining; k++) {
                int factorIndex = *idxPtr;
                int count = *countPtr;

                if (factorIndex == 7) {
                    vertexOffset += count;
                } else {
                    float f1 = primaryFactors[factorIndex];
                    float f2 = secondaryFactors[factorIndex];
                    if (count > 0) {
                        float *p = (float *)(vertexBuffer + vertexOffset * 4);
                        vertexOffset += count;
                        for (int n = 0; n < count; n++) {
                            float old = *p;
                            *p = old * f1;
                            p[0x240] = old * f2;
                            p += 1;
                        }
                    }
                }
                idxPtr++;
                countPtr++;
            }
        }

        int finalIndex = aux[0x50 / 4];
        if (finalIndex != 7) {
            float f1 = primaryFactors[finalIndex];
            float f2 = secondaryFactors[finalIndex];
            int finalCount = *(int *)(DAT_1011fee8 + wideStride);
            if (finalCount > 0) {
                float *p = (float *)(vertexBuffer + vertexOffset * 4);
                for (int k = 0; k < finalCount; k++) {
                    float old = *p;
                    *p = old * f1;
                    p[0x240] = old * f2;
                    p += 1;
                }
            }
        }
    }
}
```

## Inferências e incertezas
- Os nomes de campos de `param_3` (`type`, `field_14`, `field_3c`) são inferidos, não nomes originais.
- O uso inicial de `param_4` como índice numérico sugere tipagem imprecisa no decompilador ou convenção interna; isso é uma inferência.
- A interpretação de `param_1` como buffer com arrays paralelos a `+0x240` floats é inferida pela aritmética observada.
- A semântica exata dos índices (por exemplo, por que `7` significa “pular”) não pode ser confirmada apenas pelo código.