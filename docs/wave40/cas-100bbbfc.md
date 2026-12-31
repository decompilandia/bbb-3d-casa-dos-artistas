# Relatório de tradução — `FUN_100bbbfc`

## Nome provável
`InicializarOuAlocarCanaisDeAudio` (inferência), possivelmente rotina de preparação de buffers/canais de áudio a partir de duas listas encadeadas.

## Assinatura
```c
void FUN_100bbbfc(int param_1);
```
- `param_1`: ponteiro para objeto/gerenciador de áudio (inferência).

## Visão geral
A função percorre duas listas encadeadas associadas a `param_1`, calcula totais de tamanho/memória para nós ainda não inicializados (`*nó == 0`), consulta uma rotina de alocação/capacidade e, se houver espaço, inicializa cada nó chamando rotinas específicas para cada lista. Também ajusta um fator de escala (`local_8`) quando a capacidade disponível é menor que o total solicitado.

## Estruturas e offsets observados

### Objeto principal
| Offset | Tipo | Uso |
|---|---:|---|
| `param_1 + 0x04` | `int*` | ponteiro para contexto/estado de áudio (inferência) |

### Contexto (`iVar1 = *(param_1 + 4)`)
| Offset | Tipo | Uso |
|---|---:|---|
| `+0x44` | `int**` | cabeça da lista A |
| `+0x48` | `int**` | cabeça da lista B |
| `+0x4c` | `undefined4` | limite/capacidade passado para `FUN_100bdd76` |
| `+0x50` | `int` | valor copiado para `nó[5]` |

### Nó de lista (ponteiro `piVar2`, tratado como `int*`)
| Offset em bytes | Índice int | Campo | Uso observado |
|---:|---:|---|---|
| `0x00` | `[0]` | status/handle | `0` indica nó livre/não inicializado; recebe retorno de alocação |
| `0x04` | `[1]` | `campo1` | usado em totais e cálculo de redução |
| `0x08` | `[2]` | `campo2` | multiplicador nos totais e chamadas |
| `0x0C` | `[3]` | `campo3` | divisor no cálculo de redução |
| `0x10` | `[4]` | `campo4` | tamanho/quantidade efetivamente alocada |
| `0x14` | `[5]` | `campo5` | recebe `contexto+0x50` |
| `0x18` | `[6]` | `campo6` | zerado |
| `0x1C` | `[7]` | `campo7` | zerado |
| `0x21` | byte | flag A | zerado após inicialização |
| `0x22` | byte | flag B | setado para `1` quando ocorre redução |
| `0x24` | `[9]` | `next` | próximo nó da lista |
| `0x28` | `[10]` | buffer/metadados | endereço passado para `FUN_100bdd7b` |

## Passo a passo

1. Obtém o contexto em `iVar1 = *(param_1 + 4)`.
2. Inicializa acumuladores:
   - `iVar4 = 0` (total ponderado por `campo3`);
   - `iVar3 = 0` (total ponderado por `campo1`).
3. Percorre a lista A (`contexto + 0x44`):
   - Para cada nó com `*nó == 0`:
     - `iVar4 += nó[3] * nó[2]`;
     - `iVar3 += nó[1] * nó[2]`.
4. Percorre a lista B (`contexto + 0x48`):
   - Para cada nó com `*nó == 0`:
     - `iVar4 += nó[3] * nó[2] * 0x80`;
     - `iVar3 += nó[1] * nó[2] * 0x80`.
5. Se `iVar4 > 0`:
   - Chama `FUN_100bdd76(param_1, iVar4, iVar3, *(contexto + 0x4c))`, armazenando em `local_8`.
   - Se `local_8 < iVar3`:
     - `local_8 = local_8 / iVar4`;
     - se `local_8 < 1`, define `local_8 = 1`.
   - Caso contrário:
     - `local_8 = 1000000000`.
6. Repercorre a lista A:
   - Apenas nós com `*nó == 0`.
   - Se `local_8 < ceil(nó[1] / nó[3])`:
     - `nó[4] = nó[3] * local_8`;
     - chama `FUN_100bdd7b(param_1, nó + 10, nó[2] * nó[1])`;
     - seta byte em `nó + 0x22 = 1`.
   - Senão:
     - `nó[4] = nó[1]`.
   - `*nó = FUN_100bb9fe(param_1, 1, nó[2], nó[4])`;
   - `nó[5] = *(contexto + 0x50)`;
   - byte em `nó + 0x21 = 0`;
   - `nó[6] = 0`;
   - `nó[7] = 0`.
7. Repercorre a lista B com lógica análoga, usando fator `0x80`:
   - Se redução necessária:
     - `nó[4] = nó[3] * local_8`;
     - chama `FUN_100bdd7b(param_1, nó + 10, nó[2] * nó[1] * 0x80)`;
     - seta byte em `nó + 0x22 = 1`.
   - Senão:
     - `nó[4] = nó[1]`.
   - `*nó = FUN_100bba96(param_1, 1, nó[2], nó[4])`;
   - `nó[5] = *(contexto + 0x50)`;
   - byte em `nó + 0x21 = 0`;
   - `nó[6] = 0`;
   - `nó[7] = 0`.
8. Retorna.

## Chamadas importantes
- `FUN_100bdd76(param_1, iVar4, iVar3, limite)`: consulta/aloca capacidade com base nos totais calculados (inferência).
- `FUN_100bdd7b(param_1, nó + 10, tamanho)`: operação auxiliar sobre buffer/metadados do nó, possivelmente liberação/preparação (inferência).
- `FUN_100bb9fe(param_1, 1, nó[2], nó[4])`: inicializa/aloca nó da lista A (inferência).
- `FUN_100bba96(param_1, 1, nó[2], nó[4])`: inicializa/aloca nó da lista B (inferência).

## Pseudocódigo limpo

```c
void FUN_100bbbfc(int param_1)
{
    Contexto *ctx = *(Contexto **)(param_1 + 4);

    int totalPonderado3 = 0; // iVar4
    int totalPonderado1 = 0; // iVar3

    // Totais da lista A
    for (No *n = ctx->listaA; n != NULL; n = n->next) {
        if (n->status == 0) {
            totalPonderado3 += n->campo3 * n->campo2;
            totalPonderado1 += n->campo1 * n->campo2;
        }
    }

    // Totais da lista B
    for (No *n = ctx->listaB; n != NULL; n = n->next) {
        if (n->status == 0) {
            totalPonderado3 += n->campo3 * n->campo2 * 0x80;
            totalPonderado1 += n->campo1 * n->campo2 * 0x80;
        }
    }

    if (totalPonderado3 > 0) {
        int capacidade = FUN_100bdd76(param_1, totalPonderado3, totalPonderado1, ctx->limite);

        int fator; // local_8
        if (capacidade < totalPonderado1) {
            fator = capacidade / totalPonderado3;
            if (fator < 1) fator = 1;
        } else {
            fator = 1000000000;
        }

        // Inicializa lista A
        for (No *n = ctx->listaA; n != NULL; n = n->next) {
            if (n->status == 0) {
                int limiteReducao = (n->campo1 - 1) / (unsigned)n->campo3 + 1;

                if (fator < limiteReducao) {
                    n->campo4 = n->campo3 * fator;
                    FUN_100bdd7b(param_1, n + 10, n->campo2 * n->campo1);
                    n->flagB = 1;
                } else {
                    n->campo4 = n->campo1;
                }

                n->status = FUN_100bb9fe(param_1, 1, n->campo2, n->campo4);
                n->campo5 = ctx->valor50;
                n->flagA = 0;
                n->campo6 = 0;
                n->campo7 = 0;
            }
        }

        // Inicializa lista B
        for (No *n = ctx->listaB; n != NULL; n = n->next) {
            if (n->status == 0) {
                int limiteReducao = (n->campo1 - 1) / (unsigned)n->campo3 + 1;

                if (fator < limiteReducao) {
                    n->campo4 = n->campo3 * fator;
                    FUN_100bdd7b(param_1, n + 10, n->campo2 * n->campo1 * 0x80);
                    n->flagB = 1;
                } else {
                    n->campo4 = n->campo1;
                }

                n->status = FUN_100bba96(param_1, 1, n->campo2, n->campo4);
                n->campo5 = ctx->valor50;
                n->flagA = 0;
                n->campo6 = 0;
                n->campo7 = 0;
            }
        }
    }
}
```