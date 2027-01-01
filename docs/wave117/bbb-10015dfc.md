# Relatório de tradução — `FUN_10015dfc`

## Nome provável
Rotina de liberação/destruição de objeto (inferência: provável `Free...`/`Delete...` de entidade ou recurso associado).

## Assinatura
```c
void __fastcall FUN_10015dfc(int param_1);
```
- `param_1`: ponteiro para estrutura/objeto a ser liberado (inferência).

## Parâmetros
| Parâmetro | Tipo | Papel inferido |
|---|---|---|
| `param_1` | `int` / ponteiro | Objeto/recurso cuja estrutura interna será liberada e cujos campos serão zerados. |

## Passo a passo
1. Guarda `param_1` em `local_8`.
2. Chama `FUN_1001675d(&local_8, **(param_1 + 4), *(param_1 + 4))`.
   - Interpretação inferida: processa/remove o primeiro elemento de uma lista/estrutura apontada por `param_1 + 4`, usando `&local_8` como contexto/variável corrente.
3. Libera o bloco apontado por `*(param_1 + 4)` via `FUN_10069565`.
4. Zera `*(param_1 + 4)`.
5. Zera `*(param_1 + 0xc)`.
6. Chama `FUN_100694b4()` (inferência: entrada em seção crítica/bloqueio ou preparação de estado global).
7. Lê o global `DAT_100faab0` em `iVar1`.
8. Decrementa o contador global `_DAT_100faab4`.
9. Se o contador chegar a zero:
   - zera `DAT_100faab0`;
   - guarda o valor antigo em `iVar2` para liberação posterior.
10. Chama `FUN_10069550()` (inferência: saída da seção crítica/desbloqueio).
11. Se `iVar2 != 0`, libera esse bloco via `FUN_10069565(iVar2)`.

## Globais e estruturas (offsets)
| Símbolo/Offset | Papel inferido |
|---|---|
| `param_1 + 0x04` | Ponteiro para lista/bloco interno do objeto; liberado e zerado. |
| `param_1 + 0x0c` | Campo associado à lista/bloco; zerado após liberação. |
| `DAT_100faab0` | Ponteiro/buffer global anterior, possivelmente cache ou contexto ativo. |
| `_DAT_100faab4` | Contador de referências/uso do recurso global acima. |
| `local_8` | Cópia local de `param_1`, passada por endereço para rotina auxiliar. |

## Chamadas importantes
| Chamada | Papel inferido |
|---|---|
| `FUN_1001675d` | Processa/remove elemento inicial de estrutura/lista associada ao objeto. |
| `FUN_10069565` | Liberação de memória/bloco. |
| `FUN_100694b4` | Entrada em seção crítica ou preparação de estado global. |
| `FUN_10069550` | Saída da seção crítica ou restauração de estado global. |

## Pseudocódigo limpo
```c
void __fastcall FUN_10015dfc(Object *obj)
{
    void **internalList = (void **)obj->field_04; // inferência

    // Processa/remove o primeiro item da estrutura interna.
    FUN_1001675d(&obj, *internalList, internalList);

    // Libera a estrutura interna.
    FUN_10069565(internalList);
    obj->field_04 = NULL;
    obj->field_0c = 0;

    // Atualiza estado global com contagem de referências.
    FUN_100694b4();
    void *savedGlobal = g_100faab0;
    g_count_100faab4--;

    void *toFree = NULL;
    if (g_count_100faab4 == 0) {
        g_100faab0 = NULL;
        toFree = savedGlobal;
    }

    FUN_10069550();

    if (toFree != NULL) {
        FUN_10069565(toFree);
    }
}
```