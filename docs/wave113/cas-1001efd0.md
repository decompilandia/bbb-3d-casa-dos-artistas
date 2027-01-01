# FUN_1001efd0 — rotação à direita em árvore binária (inferência)

## Nome provável
`RotateRight` / rotação à direita de um nó em árvore binária balanceada (inferência).

## Assinatura
```c
void __thiscall RotateRight(void *this, Node *node);
```
- `this` = `param_1`: objeto/contêiner da árvore (inferência).
- `node` = `param_2`: nó a ser rotacionado para a direita (inferência).

## Parâmetros
- `param_1`: contêiner da árvore; em `param_1 + 4` há ponteiro para o nó sentinela/nil (inferência).
- `param_2`: nó cujo filho esquerdo subirá para o lugar do nó (inferência).

## Globais / estruturas (offsets)
- `DAT_1012b63c`: nó sentinela/nil global (inferência).
- `param_1 + 4`: ponteiro para o sentinela (inferência).
- Nó, offsets:
  - `+0`: filho esquerdo (`left`)
  - `+4`: pai (`parent`)
  - `+8`: filho direito (`right`)
- Sentinela, offset `+4`: usado como ponteiro para a raiz (`parent` do sentinela aponta para a raiz) (inferência).

## Passo a passo
1. `iVar1 = node->left`: obtém o filho esquerdo do nó.
2. `node->left = iVar1->right`: move a subárvore direita de `iVar1` para a esquerda de `node`.
3. Se `iVar1->right` não for o sentinela, atualiza seu pai para `node`.
4. `iVar1->parent = node->parent`: `iVar1` herda o pai de `node`.
5. Se `node` for a raiz (comparação com `sentinel->parent`):
   - atualiza `sentinel->parent = iVar1`;
   - `iVar1->right = node`;
   - `node->parent = iVar1`;
   - retorna.
6. Caso contrário, obtém `parent = node->parent`.
7. Se `node` era filho direito de `parent`:
   - `parent->right = iVar1`;
8. Caso contrário, assume que era filho esquerdo:
   - `parent->left = iVar1`;
9. `iVar1->right = node`;
10. `node->parent = iVar1`.

## Chamadas importantes
- Nenhuma chamada de função importante; apenas manipulação de ponteiros/campos (inferência).

## Pseudocódigo limpo
```c
typedef struct Node {
    struct Node *left;   // +0
    struct Node *parent; // +4
    struct Node *right;  // +8
} Node;

typedef struct Tree {
    /* ... */
    Node *nil;           // +4, sentinela (inferência)
} Tree;

void RotateRight(Tree *tree, Node *node)
{
    Node *left = node->left;

    node->left = left->right;
    if (left->right != tree->nil) {
        left->right->parent = node;
    }

    left->parent = node->parent;

    if (node == tree->nil->parent) {          // node era raiz (inferência)
        tree->nil->parent = left;
        left->right = node;
        node->parent = left;
        return;
    }

    Node *parent = node->parent;

    if (node == parent->right) {
        parent->right = left;
    } else {
        parent->left = left;
    }

    left->right = node;
    node->parent = left;
}
```