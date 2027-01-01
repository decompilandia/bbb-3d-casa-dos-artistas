# Relatório de decompilação — `FUN_1002eee0`

## Nome provável
- Avanço/contagem de passos entre nós de uma árvore binária ordenada (possivelmente distância entre iteradores de `std::map`/`std::set` ou equivalente) — **inferência**.

## Assinatura provável
```c
void FUN_1002eee0(Node *it, Node *end, int *count);
```
- `it` (`param_1`): nó/iterador inicial.
- `end` (`param_2`): nó/iterador final.
- `count` (`param_3`): ponteiro para contador de passos.

## Parâmetros
| Parâmetro | Tipo decompilado | Interpretação provável |
|---|---|---|
| `param_1` | `undefined4 *` | Nó atual da árvore (`Node *`) |
| `param_2` | `undefined4 *` | Nó final (`Node *`) |
| `param_3` | `int *` | Contador de incrementos |

## Globais e estruturas
- `DAT_1012b77c`: nó sentinela/`nil` global da árvore — **inferência**.
- Layout provável do nó, com offsets em unidades de `undefined4`:
  - offset `0` (`param_1[0]`): filho esquerdo — **inferência**.
  - offset `1` (`param_1[1]`): pai — **inferência**.
  - offset `2` (`param_1[2]`): filho direito — **inferência**.
- `param_3`: contador externo incrementado a cada passo.

## Passo a passo
1. Se `it == end`, retorna sem alterar o contador.
2. Enquanto `it != end`:
   1. Incrementa `*count`.
   2. Obtém o filho direito de `it`.
   3. Se o filho direito for o sentinela:
      - sobe para o pai;
      - enquanto `it` for filho direito do pai, continua subindo;
      - se o filho direito de `it` não for o pai recém-calculado, define `it = pai`.
   4. Caso contrário:
      - desce para o filho direito;
      - em seguida desce sempre pelo filho esquerdo até encontrar o sentinela.
   5. Repete a comparação com `end`.

## Chamadas importantes
- Nenhuma chamada de função explícita no código decompilado.
- Apenas acesso ao global `DAT_1012b77c`.

## Pseudocódigo limpo
```c
void advance_tree_iterator(Node *it, Node *end, int *count)
{
    if (it == end)
        return;

    while (it != end) {
        (*count)++;

        Node *right = it->right;

        if (right == NIL) {
            Node *parent = it->parent;

            if (it == parent->right) {
                do {
                    it = parent;
                    parent = it->parent;
                } while (it == parent->right);
            }

            if (it->right != parent)
                it = parent;
        } else {
            Node *node = right;
            while (node->left != NIL) {
                node = node->left;
            }
            it = node;
        }
    }
}
```