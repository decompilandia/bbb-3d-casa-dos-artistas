# Relatório de tradução — `FUN_100be3a8`

## Nome provável
`FUN_100be3a8` — provável inicializador de uma estrutura auxiliar associada ao objeto base (inferência: pode ser preparação de dados de colisão/malha ou de uma estrutura de renderização; o nome exato do subsistema não é recuperável apenas deste trecho).

## Assinatura observada
```c
void FUN_100be3a8(int param_1, char param_2)
```

- `param_1`: ponteiro para objeto base (inferência: malha/entidade/objeto do motor), contendo vtable/allocator em `+0x04`, contadores em `+0x24`, ponteiro para bloco de itens em `+0xc4`, flag em `+0xc8` (200 decimal) e campo de estrutura auxiliar em `+0x188`.
- `param_2`: flag de modo. `0` segue o caminho de alocação de buffers fixos; valor diferente de `0` segue o caminho de processamento por item/superfície.
- Retorno: `void`.

## Passo a passo

1. Guarda `param_1` em `iVar8`.
2. Obtém a vtable/allocator em `*(param_1 + 0x04)`.
3. Aloca uma estrutura de `0x74` bytes chamando o método 0 da vtable:  
   `(*(vtable[0]))(param_1, 1, 0x74)`.
4. Armazena o ponteiro alocado em `param_1 + 0x188`.
5. Inicializa campos da estrutura:
   - `+0x00`: `LAB_100be4a0`
   - `+0x08`: `LAB_100be4f6`
   - `+0x70` (`[0x1c]`): `0`
6. Se `param_2 == 0`:
   1. Aloca um bloco de `0x500` bytes chamando o método 1 da vtable:  
      `vtable[1](param_1, 1, 0x500)`.
   2. Preenche 10 ponteiros em `estrutura + 0x20` (`puVar3 + 8`), cada um apontando para fatias de `0x80` bytes do bloco alocado.
   3. Define:
      - `estrutura + 0x04`: `FUN_100acdf0`
      - `estrutura + 0x0c`: `FUN_100be533`
      - `estrutura + 0x10`: `0`
7. Se `param_2 != 0`:
   1. Lê o contador em `param_1 + 0x24`.
   2. Obtém o bloco base em `*(param_1 + 0xc4)`, depois avança `+0x0c` para o primeiro item.
   3. Prepara ponteiro de saída em `estrutura + 0x48` (`puVar3 + 0x12`).
   4. Para cada item, até o contador:
      - Lê `iVar5 = item[+0x0c]`.
      - Calcula `iVar6 = iVar5`; se `*(char *)(param_1 + 200) != 0`, então `iVar6 = iVar5 * 3`.
      - Chama `FUN_100bb185(item[+0x20], iVar5, iVar6)`.
      - Chama `FUN_100bb185(item[+0x1c], item[+0x08], resultado_anterior)`.
      - Chama o método 5 da vtable do objeto base (`vtable + 0x14`):  
        `vtable[5](param_1, 1, 1, resultado_anterior)`.
      - Armazena o resultado em `estrutura + 0x48 + i`.
      - Avança o ponteiro de item em `0x54` bytes.
   5. Define:
      - `estrutura + 0x04`: `FUN_100be70e`
      - `estrutura + 0x0c`: `FUN_100be8c3`
      - `estrutura + 0x10`: `estrutura + 0x48`

## Estruturas e offsets

### Objeto base (`param_1`)
| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x04` | ponteiro | vtable/allocator; métodos chamados em `+0x00`, `+0x04`, `+0x14` |
| `+0x24` | `int` | contador de itens no modo `param_2 != 0` |
| `+0xc4` | ponteiro | ponteiro para bloco cujo campo `+0x0c` aponta para o primeiro item (inferência) |
| `+0xc8` (`200`) | `char` | flag; se não zero, multiplica `iVar5` por 3 |
| `+0x188` | ponteiro | recebe a estrutura auxiliar alocada |

### Item/superfície processado no modo `param_2 != 0`
O ponteiro inicial é `*(param_1 + 0xc4) + 0x0c`. Cada item ocupa `0x54` bytes (inferência). Campos usados:

| Offset relativo ao item | Uso |
|---:|---|
| `+0x08` | argumento de `FUN_100bb185` |
| `+0x0c` | `iVar5` |
| `+0x1c` | argumento de `FUN_100bb185` |
| `+0x20` | argumento de `FUN_100bb185` |

### Estrutura auxiliar alocada (`0x74` bytes)
| Offset | Campo | Uso |
|---:|---|---|
| `+0x00` | ponteiro de função | `LAB_100be4a0` |
| `+0x04` | ponteiro de função | modo 0: `FUN_100acdf0`; modo 1: `FUN_100be70e` |
| `+0x08` | ponteiro de função | `LAB_100be4f6` |
| `+0x0c` | ponteiro de função | modo 0: `FUN_100be533`; modo 1: `FUN_100be8c3` |
| `+0x10` | ponteiro | modo 0: `0`; modo 1: `estrutura + 0x48` |
| `+0x20` a `+0x44` | 10 ponteiros | apenas modo 0; fatias do bloco `0x500` |
| `+0x48` | array de resultados | apenas modo 1; `puVar3 + 0x12` |
| `+0x70` | `int` | inicializado com `0` |

## Chamadas importantes

- `vtable[0](param_1, 1, 0x74)` — alocação da estrutura auxiliar.
- `vtable[1](param_1, 1, 0x500)` — alocação do bloco de 10 fatias no modo 0.
- `FUN_100bb185(...)` — chamada duas vezes por item no modo 1; provável transformação/criação de recurso intermediário (inferência).
- `vtable[5](param_1, 1, 1, resultado)` — chamada por item no modo 1; provável finalização/alocação associada ao objeto base (inferência).
- `LAB_100be4a0`, `LAB_100be4f6` — atribuídas como callbacks/ponteiros de método da estrutura.
- `FUN_100acdf0`, `FUN_100be533`, `FUN_100be70e`, `FUN_100be8c3` — atribuídas conforme o modo.

## Pseudocódigo limpo

```c
void FUN_100be3a8(Base *obj, char mode)
{
    VTable *vt = *(VTable **)(obj + 4);

    Aux *aux = vt->alloc0(obj, 1, 0x74);
    *(Aux **)(obj + 0x188) = aux;

    aux->fn0 = LAB_100be4a0;
    aux->fn2 = LAB_100be4f6;
    aux->field_70 = 0;

    if (mode == 0) {
        void *block = vt->alloc1(obj, 1, 0x500);

        for (int i = 0; i < 10; i++) {
            aux->chunks[i] = (char *)block + i * 0x80;
        }

        aux->fn1 = FUN_100acdf0;
        aux->fn3 = FUN_100be533;
        aux->field_10 = NULL;
    } else {
        int count = *(int *)(obj + 0x24);
        Item *item = (Item *)(*(int *)(obj + 0xc4) + 0x0c);
        Result *out = (Result *)(aux + 0x12);

        for (int i = 0; i < count; i++) {
            int value = item->field_0c;
            int scaled = value;

            if (*(char *)(obj + 200) != 0) {
                scaled = value * 3;
            }

            void *tmp = FUN_100bb185(item->field_20, value, scaled);
            tmp = FUN_100bb185(item->field_1c, item->field_08, tmp);
            tmp = vt->method5(obj, 1, 1, tmp);

            out[i] = tmp;
            item = (Item *)((char *)item + 0x54);
        }

        aux->fn1 = FUN_100be70e;
        aux->fn3 = FUN_100be8c3;
        aux->field_10 = out;
    }
}
```