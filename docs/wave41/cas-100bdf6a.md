# Relatório de tradução — `FUN_100bdf6a`

## Nome provável
`AtualizarBuffersDeAnimacaoOuAudio` (inferência; símbodo original não recuperável do decompilado).

## Assinatura / parâmetros
```c
void FUN_100bdf6a(int param_1)  // param_1: ponteiro para objeto/estrutura principal (inferência)
```
Não há parâmetros adicionais visíveis.

## Visão geral
A função percorre `*(param_1 + 0x24)` entradas (inferência: superfícies/trilhas/canais). Para cada entrada, calcula um tamanho `iVar8`, copia blocos de `float`/`undefined4` de um buffer-fonte para dois buffers, troca dois blocos adjacentes de tamanho `2*iVar8` e, por fim, replica o primeiro elemento de um dos buffers para `iVar8` posições anteriores ao seu início. Não há chamadas de função externas; é manipulação direta de memória.

## Passo a passo
1. `iVar7 = param_1`.
2. `iVar1 = *(param_1 + 0x118)`.
3. `iVar2 = *(param_1 + 0x184)`.
4. Se `*(param_1 + 0x24) <= 0`, retorna.
5. `piVar10 = *(param_1 + 0xc4) + 0xc` (início da tabela de entradas, stride inferido de `0x15` ints).
6. `local_14 = iVar2 + 8` (ponteiro para tabela de ponteiros-fonte, inferência).
7. Para `local_c = 0` até `*(iVar7 + 0x24) - 1`:
   - `iVar8 = (piVar10[6] * piVar10[0]) / iVar1`.
   - `puVar3 = (*(iVar2 + 0x38))[local_c]`.
   - `puVar4 = (*(iVar2 + 0x3c))[local_c]`.
   - `iVar5 = local_14[local_c]` (buffer-fonte).
   - `local_10 = (iVar1 + 2) * iVar8`.
   - Se `local_10 > 0`: copia `local_10` valores de `iVar5` para `puVar4` e também para `puVar3`.
   - Se `iVar8 * 2 > 0`: em `puVar4`, troca o bloco `[(iVar1-2)*iVar8, iVar1*iVar8 - 1]` com o bloco `[iVar1*iVar8, (iVar1+2)*iVar8 - 1]` usando `iVar5` como origem auxiliar.
   - Se `iVar8 > 0`: para `t = 0..iVar8-1`, escreve `puVar3[0]` em `puVar3[t - iVar8]`.
   - Avança `local_c`, `local_14 += 1`, `piVar10 += 0x15`.

## Globais / estruturas e offsets
| Offset | Uso inferido |
|---|---|
| `param_1 + 0x24` | quantidade de entradas a processar |
| `param_1 + 0xc4` | ponteiro para tabela de descritores; `+0xc` é o início usado |
| `param_1 + 0x118` | divisor/base de cálculo (`iVar1`) |
| `param_1 + 0x184` | ponteiro para estrutura de dados (`iVar2`) |
| `iVar2 + 0x08` | tabela de ponteiros-fonte (`iVar5`) |
| `iVar2 + 0x38` | tabela de ponteiros para `puVar3` |
| `iVar2 + 0x3c` | tabela de ponteiros para `puVar4` |
| descritor em `piVar10` | stride `0x15` ints; usa índice `0` e índice `6` |
| `puVar3`, `puVar4`, `iVar5` | buffers de valores de 4 bytes (float/undefined4), inferência |

## Chamadas importantes
Nenhuma chamada de função é visível no decompilado. A rotina consiste apenas em leituras, escritas e cópias de blocos de memória.

## Pseudocódigo limpo
```c
void FUN_100bdf6a(int obj)  // nome original desconhecido
{
    int n = *(int *)(obj + 0x118);
    void *data = *(void **)(obj + 0x184);

    if (*(int *)(obj + 0x24) <= 0)
        return;

    int *desc = *(int **)(obj + 0xc4) + 3;          // +0xc / sizeof(int)
    int **srcTable = (int **)((char *)data + 8);     // inferência

    for (int i = 0; i < *(int *)(obj + 0x24); i++) {
        int m = (desc[6] * desc[0]) / n;

        float *buf3 = ((float **) ((char *)data + 0x38))[i];
        float *buf4 = ((float **) ((char *)data + 0x3c))[i];
        float *src  = (float *)srcTable[i];

        int firstCount = (n + 2) * m;

        // 1) copia firstCount valores de src para buf4 e buf3
        for (int k = 0; k < firstCount; k++) {
            buf4[k] = src[k];
            buf3[k] = src[k];
        }

        // 2) troca dois blocos adjacentes de tamanho 2*m em buf4
        if (m * 2 > 0) {
            for (int t = 0; t < m * 2; t++) {
                buf4[(n - 2) * m + t] = src[n * m + t];
                buf4[n * m + t]       = src[(n - 2) * m + t];
            }
        }

        // 3) replica buf3[0] para m posições anteriores a buf3
        if (m > 0) {
            for (int t = 0; t < m; t++) {
                buf3[t - m] = buf3[0];
            }
        }

        desc += 0x15;  // stride inferido
    }
}
```