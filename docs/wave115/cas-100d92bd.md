# Relatório de função decompilada

## Nome provável
`AppendToList` / `ListAppend` — anexa um nó ao final de uma lista ligada simples (inferência).

## Assinatura provável
```c
uint AppendToList(int **listHead, int node);
```
- `param_1` (`int *`): ponteiro para a cabeça da lista; na prática funciona como `int **`, pois `*param_1` é o primeiro nó.
- `param_2` (`int`): nó/elemento a ser anexado.

## Comportamento passo a passo
1. Chama `FUN_100ce919()` e guarda o resultado em `uVar2`.
2. Se o valor em `*(uint *)(PTR_DAT_1011b8c4 + 0x1c)` for igual a `uVar2`, zera `DAT_101337d8`.
3. Valida os parâmetros:
   - Se `param_1 == NULL` ou `param_2 == 0`, define `DAT_101337d8 = 0x0E` e retorna `uVar2 & 0xFFFFFF00`.
4. Obtém o primeiro nó: `piVar3 = *param_1`.
5. Se houver lista não vazia, percorre o campo `next` (offset `0` de cada nó) até encontrar o último nó, cujo `next` é `NULL`.
6. Se encontrou um último nó, define `ultimo->next = param_2`.
7. Se a lista estava vazia, define `*param_1 = param_2`.
8. Retorna `CONCAT31((piVar3 >> 8), 1)`, ou seja, preserva os 3 bytes superiores de `piVar3` e força o byte baixo para `1` (inferência: em ponteiros alinhados equivale a `1`).

## Globais / estruturas e offsets
- `PTR_DAT_1011b8c4`: ponteiro para uma estrutura/contexto global (inferência).
  - Offset `+0x1c`: campo `uint` comparado com o retorno de `FUN_100ce919()`.
- `DAT_101337d8`: código de status/erro global (inferência).
  - `0`: estado limpo/sem erro.
  - `0x0E`: parâmetros inválidos.
- Estrutura de nó da lista (inferência):
  - Offset `0`: `next` (`int *`), ponteiro para o próximo nó.
- `param_1` aponta para a cabeça da lista; `*param_1` é o primeiro nó.

## Chamadas importantes
- `FUN_100ce919()`: obtém um identificador/contexto atual (inferência), usado na comparação com `PTR_DAT_1011b8c4 + 0x1c`.

## Pseudocódigo limpo
```c
uint AppendToList(int **listHead, int node)
{
    uint current = GetCurrentContextId(); // FUN_100ce919 (inferência)

    if (*(uint *)((char *)g_context + 0x1C) == current) {
        g_status = 0; // DAT_101337d8
    }

    if (listHead == NULL || node == 0) {
        g_status = 0x0E;
        return current & 0xFFFFFF00;
    }

    int *tail = *listHead;

    if (tail != NULL) {
        while (*(int **)tail != NULL) { // campo next no offset 0
            tail = *(int **)tail;
        }
        *(int *)tail = node; // tail->next = node
    } else {
        *listHead = (int *)node;
    }

    // Retorno conforme decompilado: preserva bytes superiores de tail e força byte baixo = 1
    return (tail & 0xFFFFFF00) | 1;
}
```