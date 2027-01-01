# Relatório de função decompilada

## Nome provável
`RotateLeft` / rotação à esquerda em árvore binária (inferência). A função não altera cores ou alturas, então pode ser apenas a rotação estrutural usada por uma árvore binária de busca, AVL ou vermelho-preta (inferência).

## Assinatura observada
```c
void __thiscall FUN_100b3f3a(int param_1, int param_2)
```
- `param_1`: provável ponteiro `this`/objeto que contém a árvore (inferência).
- `param_2`: nó a ser rotacionado à esquerda (inferência).

## Parâmetros e papéis
| Parâmetro | Papel provável |
|---|---|
| `param_1` | Objeto contendo a estrutura da árvore (inferência) |
| `param_2` | Nó raiz local da rotação, cujo filho direito sobe (inferência) |

## Passo a passo
1. Obtém `piVar1 = param_2->right` (filho direito do nó).
2. Faz `param_2->right = piVar1->left`, movendo o filho esquerdo de `piVar1` para a direita de `param_2`.
3. Se `piVar1->left` não for o sentinela global `DAT_1011e8a0`, atualiza o pai desse filho para `param_2`.
4. Define o pai de `piVar1` como o antigo pai de `param_2`.
5. Se `param_2` for a raiz da árvore, atualiza a raiz para `piVar1`.
6. Caso contrário, localiza o pai de `param_2` e substitui a referência ao filho (`left` ou `right`) por `piVar1`.
7. Define `piVar1->left = param_2`.
8. Define `param_2->parent = piVar1`.

## Globais e estruturas (offsets)
| Símbodo/offset | Interpretação provável |
|---|---|
| `DAT_1011e8a0` | Nó sentinela/`nil` global (inferência) |
| `param_1 + 0x04` | Ponteiro para estrutura/header da árvore (inferência) |
| `*(param_1 + 0x04) + 0x04` | Raiz da árvore (inferência) |
| Nó `+0x00` | Filho esquerdo (`left`) (inferência) |
| Nó `+0x04` | Pai (`parent`) (inferência) |
| Nó `+0x08` | Filho direito (`right`) (inferência) |

## Chamadas importantes
- Nenhuma chamada de função observada.
- Apenas manipulação direta de ponteiros e comparação com o sentinela global `DAT_1011e8a0`.

## Pseudocódigo limpo
```c
void RotateLeft(void *treeOwner, Node *x)
{
    Node *y = x->right;          // filho direito sobe

    // move subárvore esquerda de y para a direita de x
    x->right = y->left;
    if (y->left != NIL_SENTINEL) {
        y->left->parent = x;
    }

    // y herda o pai de x
    y->parent = x->parent;

    // atualiza raiz ou referência no pai
    if (x == treeOwner->tree->root) {
        treeOwner->tree->root = y;
    } else {
        Node *p = x->parent;
        if (x == p->left) {
            p->left = y;
        } else {
            p->right = y;
        }
    }

    // completa a rotação
    y->left = x;
    x->parent = y;
}
```