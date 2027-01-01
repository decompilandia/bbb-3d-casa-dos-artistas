# Relatório de função decompilada

## Nome provável
`FUN_1004dde0` — avanço/contagem de distância entre iteradores de árvore binária ordenada (provável `std::_Tree` / contêiner associativo estilo `std::map`/`std::set`) (inferência).

## Parâmetros
- `param_1`: ponteiro para nó atual do iterador (`undefined4 *`).
- `param_2`: ponteiro para nó alvo/fim (`undefined4 *`).
- `param_3`: ponteiro para contador inteiro (`int *`), incrementado a cada passo.

## Comportamento passo a passo
1. Se `param_1 == param_2`, não faz nada.
2. Enquanto `param_1 != param_2`:
   - Incrementa `*param_3`.
   - Obtém o filho direito do nó atual em `param_1[2]`.
   - Se o filho direito for o sentinela global `DAT_1012bba4`:
     - Obtém o pai em `param_1[1]`.
     - Se o nó atual for o filho direito do pai, sobe na árvore enquanto o nó atual continuar sendo filho direito do seu pai.
     - Ao final, se o filho direito do nó atual não for igual ao pai obtido, move o iterador para o pai.
   - Caso contrário, possui filho direito:
     - Vai para o filho direito.
     - Em seguida desce sempre pelo filho esquerdo até encontrar o sentinela, obtendo o sucessor in-order mínimo da subárvore direita.
   - Atualiza `param_1` para o próximo nó.
3. Retorna quando `param_1 == param_2`.

## Globais / estruturas
- `DAT_1012bba4`: sentinela/cabeçalho global da árvore, usado como fim/`end()` (inferência).
- Estrutura de nó inferida:
  - offset `0`: filho esquerdo (`left`)
  - offset `1`: pai (`parent`)
  - offset `2`: filho direito (`right`)
- A função não chama outras funções; apenas manipula ponteiros e o contador.

## Chamadas importantes
- Nenhuma chamada de função identificada no corpo.

## Pseudocódigo limpo

```c
void advance_tree_iterator_count(undefined4 *cur,
                                undefined4 *target,
                                int *count)
{
    if (cur == target)
        return;

    while (cur != target) {
        (*count)++;

        undefined4 *right = (undefined4 *)cur[2];

        if (right == SENTINEL) {
            undefined4 *parent = (undefined4 *)cur[1];

            if (cur == (undefined4 *)parent[2]) {
                do {
                    cur = parent;
                    parent = (undefined4 *)cur[1];
                } while (cur == (undefined4 *)parent[2]);
            }

            if ((undefined4 *)cur[2] != parent)
                cur = parent;
        } else {
            undefined4 *node = right;
            for (undefined4 *left = (undefined4 *)node[0];
                 left != SENTINEL;
                 left = (undefined4 *)left[0]) {
                node = left;
            }
            cur = node;
        }
    }
}
```