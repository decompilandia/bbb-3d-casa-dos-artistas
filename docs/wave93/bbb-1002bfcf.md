# Relatório de tradução — `FUN_1002bfcf`

## Nome provável
`InicializarObjetoComListaGlobal` (inferência), possivelmente rotina de criação/alocação de um objeto e inserção em uma lista global de objetos.

## Assinatura
```c
void __fastcall FUN_1002bfcf(int param_1)
```
- `param_1`: ponteiro para estrutura/objeto a ser inicializado (inferência).

## Passo a passo
1. Aloca um bloco de `0x14` bytes (20 bytes) em `local_8`.
2. Define `local_8[1] = 0`.
3. Define `local_8[4] = 1`.
4. Chama `FUN_100694b4()` (provável início de seção crítica/alocação protegida; inferência).
5. Se a lista global `DAT_100faf78` estiver vazia:
   - torna `local_8` a cabeça da lista;
   - define `*local_8 = 0`;
   - descarta a referência local (`local_8 = 0`);
   - define `DAT_100faf78[2] = 0`.
6. Incrementa o contador global `_DAT_100faf7c`.
7. Chama `FUN_10069550()` (provável fim da seção crítica; inferência).
8. Se `local_8` ainda não for nulo, chama `FUN_10069565(local_8)` (provável liberação do bloco não usado; inferência).
9. Obtém `puVar1 = DAT_100faf78`.
10. Aloca outro bloco de `0x14` bytes em `pvVar2`.
11. Define `pvVar2[1] = puVar1` (offset `+4`).
12. Define `pvVar2[4] = 0` (offset `+0x10`).
13. Armazena `pvVar2` em `param_1 + 4`.
14. Define `param_1 + 0xc = 0`.
15. Define `*pvVar2 = pvVar2` (offset `0`).
16. Define `pvVar2[2] = param_1 + 4` (offset `+8`), ou seja, aponta para o próprio nó recém-criado indiretamente via `param_1 + 4`.
17. Retorna.

## Globais e estruturas

### Globais
- `DAT_100faf78`: `undefined4 *`, ponteiro global para cabeça de lista/registro de objetos (inferência).
- `_DAT_100faf7c`: contador global incrementado a cada chamada (inferência).

### Chamadas importantes
- `FUN_100694b4()`: provável entrada em seção crítica ou preparação de alocação (inferência).
- `FUN_10069550()`: provável saída da seção crítica (inferência).
- `FUN_10069565(ptr)`: provável liberação de memória (inferência).
- `operator_new(0x14)`: alocação de 20 bytes.

### Estrutura de 20 bytes (`local_8` / primeiro bloco)
| Offset | Campo | Observação |
|---|---:|---|
| `+0` | `*local_8` | ponteiro/next; zerado quando vira cabeça |
| `+4` | `local_8[1]` | definido como `0` |
| `+8` | `local_8[2]` | definido como `0` quando vira cabeça |
| `+12` | `local_8[3]` | não explicitamente inicializado no trecho |
| `+16` | `local_8[4]` | definido como `1` |

### Estrutura de 20 bytes (`pvVar2` / segundo bloco)
| Offset | Campo | Observação |
|---|---:|---|
| `+0` | `*pvVar2` | definido como `pvVar2` (auto-referência) |
| `+4` | `pvVar2[1]` | recebe `DAT_100faf78` |
| `+8` | `pvVar2[2]` | definido como `param_1 + 4` |
| `+12` | `pvVar2[3]` | não explicitamente inicializado no trecho |
| `+16` | `pvVar2[4]` | definido como `0` |

### Estrutura apontada por `param_1`
| Offset | Campo | Observação |
|---|---:|---|
| `+4` | ponteiro para `pvVar2` | nó/lista associado ao objeto |
| `+12` | valor inteiro | definido como `0` |

## Pseudocódigo limpo
```c
void __fastcall FUN_1002bfcf(int param_1)
{
    undefined4 *node = (undefined4 *)operator_new(0x14);

    node[1] = 0;
    node[4] = 1;

    FUN_100694b4(); // inferência: lock/início de proteção

    if (DAT_100faf78 == NULL) {
        DAT_100faf78 = node;
        *node = 0;
        node = NULL;
        DAT_100faf78[2] = 0;
    }

    _DAT_100faf7c++;

    FUN_10069550(); // inferência: unlock/fim de proteção

    if (node != NULL) {
        FUN_10069565(node); // inferência: liberação
    }

    undefined4 *head = DAT_100faf78;

    void *objNode = operator_new(0x14);
    *(undefined4 **)((int)objNode + 4) = head;
    *(undefined4 *)((int)objNode + 0x10) = 0;

    *(void **)(param_1 + 4) = objNode;
    *(undefined4 *)(param_1 + 0xc) = 0;

    *(void **)objNode = objNode;
    *(int *)(*(int *)(param_1 + 4) + 8) = *(int *)(param_1 + 4);
}
```