# Relatório de função

## Nome provável (inferência)
`ListInsertSortedByPriority` / inserção ordenada de nó em lista duplamente encadeada.

## Assinatura observada
```c
void FUN_100d28fc(int *param_1, int *param_2, int param_3)
```

## Parâmetros
- `param_1`: ponteiro para cabeçalho/sentinela de uma lista duplamente encadeada (inferência).
- `param_2`: ponteiro para o nó a ser inserido.
- `param_3`: valor de ordenação/prioridade do nó; se negativo, é ajustado para `0`.

## Comportamento passo a passo
1. Chama `FUN_100ce919()` e compara o resultado com o inteiro em `PTR_DAT_1011b8c4 + 0x1c`.
2. Se forem iguais, lê o byte em `PTR_DAT_1011b8c4 + 0x6d` e, enquanto ele for diferente de zero, chama `FUN_100d6c26(1)` e relê esse byte. Isso parece uma espera ativa por liberação de um estado/flag global (inferência).
3. Se `param_3 < 0`, define `param_3 = 0`.
4. Armazena `param_3` em `param_2[5]`, ou seja, no campo de prioridade/ordem do nó, no offset `5 * sizeof(int)` = `20` bytes (inferência).
5. Remove `param_2` da lista em que estiver atualmente:
   - `*(int *)param_2[1] = *param_2;`
   - `*(int *)(*param_2 + 4) = param_2[1];`
   - torna `param_2` auto-referenciado: `param_2[1] = param_2` e `*param_2 = param_2`.
6. Obtém o primeiro nó da lista via `*param_1`.
7. Se a lista não estiver vazia, percorre os nós enquanto:
   - o nó atual não for o sentinela `param_1`; e
   - `prioridade_do_no_atual <= param_3`.
8. Insere `param_2` imediatamente antes do nó encontrado, atualizando os ponteiros `next`/`prev` da lista duplamente encadeada.

## Estruturas e offsets observados
Nó de lista duplamente encadeada, com campos inteiros:
- offset `0`: ponteiro `next` (`*param_2`)
- offset `4`: ponteiro `prev` (`param_2[1]`)
- offset `20`: campo de prioridade/ordem (`param_2[5]`)

Cabeçalho/sentinela:
- `*param_1`: primeiro nó da lista (inferência).

Global `PTR_DAT_1011b8c4`:
- offset `+0x1c`: inteiro comparado com retorno de `FUN_100ce919()` (inferência: identificador de contexto/thread/estado).
- offset `+0x6d`: byte usado como flag de espera (inferência).

## Chamadas importantes
- `FUN_100ce919()`: obtém valor comparado com estado global.
- `FUN_100d6c26(1)`: chamada repetida enquanto a flag global em `+0x6d` for não zero.

## Pseudocódigo limpo
```c
void ListInsertSortedByPriority(int *list, int *node, int priority)
{
    int currentId = FUN_100ce919();

    if (*(int *)(PTR_DAT_1011b8c4 + 0x1c) == currentId) {
        while (PTR_DAT_1011b8c4[0x6d] != 0) {
            FUN_100d6c26(1);
        }
    }

    if (priority < 0) {
        priority = 0;
    }

    node[5] = priority;

    // Remove o nó da lista atual.
    *(int *)node[1] = node[0];
    *(int *)(node[0] + 4) = node[1];
    node[1] = (int)node;
    node[0] = (int)node;

    int *it = (int *)list[0];

    if (it != NULL) {
        while (it != list && it[5] <= priority) {
            it = (int *)it[0];
        }

        node[1] = it[1];
        node[0] = (int)it;
        it[1] = (int)node;
        *(int **)node[1] = node;
    }
}
```