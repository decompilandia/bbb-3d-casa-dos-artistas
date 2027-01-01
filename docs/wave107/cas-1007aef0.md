# Relatório de função `FUN_1007aef0`

## Nome provável
`RotateLeft` / rotação à esquerda em árvore binária com nó sentinela (inferência). Pode fazer parte de uma árvore de busca balanceada (RB/splay/AVL), mas o trecho isolado só confirma a rotação.

## Assinatura observada
```c
void __thiscall FUN_1007aef0(int param_1, int param_2)
```
- `this`/`param_1`: ponteiro para objeto/estrutura contendo a árvore (inferência).
- `param_2`: nó a ser rotacionado para baixo/à esquerda, cujo filho direito sobe (inferência).

## Passo a passo
1. Obtém `piVar1 = nó->direito` (offset `+8`).
2. Move o filho esquerdo de `piVar1` para o filho direito de `param_2`.
3. Se esse filho não for o sentinela global `DAT_1013261c`, atualiza seu pai para `param_2`.
4. Define o pai de `piVar1` como o pai antigo de `param_2`.
5. Se `param_2` for a raiz da árvore:
   - atualiza a raiz via sentinela/header em `*(param_1 + 4)` no offset `+4`;
   - faz `param_2` virar filho esquerdo de `piVar1`;
   - define o pai de `param_2` como `piVar1`.
6. Caso contrário, obtém o pai `piVar2 = param_2->pai` (offset `+4`):
   - se `param_2` for filho esquerdo do pai (`*piVar2`), atualiza `pai->esquerdo = piVar1`;
   - senão, trata como filho direito e atualiza `pai->direito = piVar1` (offset `+8`);
   - em ambos os casos, faz `param_2` virar filho esquerdo de `piVar1` e define seu pai como `piVar1`.

## Globais e estruturas (offsets observados)
- `DAT_1013261c`: sentinela global/nil usado para comparar filhos (inferência).
- Objeto `param_1`:
  - `+4`: ponteiro para nó sentinela/header da árvore (inferência).
- Nó sentinela/header apontado por `*(param_1 + 4)`:
  - `+4`: ponteiro para a raiz atual da árvore (inferência).
- Nó de árvore (`param_2`, `piVar1`, `piVar2`):
  - `+0`: filho esquerdo (`*nó`).
  - `+4`: pai (`nó->pai`).
  - `+8`: filho direito (`nó[2]`).

## Chamadas importantes
- Nenhuma chamada de função observada.
- Apenas manipulação direta de ponteiros e comparação com o sentinela global `DAT_1013261c`.

## Pseudocódigo limpo
```c
void RotateLeft(Tree* tree, Node* x) {
    Node* y = x->right;          // +8

    x->right = y->left;          // +8
    if (y->left != NIL) {        // DAT_1013261c
        y->left->parent = x;     // +4
    }

    y->parent = x->parent;       // +4

    // x é a raiz?
    if (x == tree->sentinel->root) { // *(tree + 4) + 4
        tree->sentinel->root = y;
        y->left = x;             // +0
        x->parent = y;           // +4
        return;
    }

    Node* p = x->parent;         // +4
    if (x == p->left) {          // +0
        p->left = y;
    } else {
        p->right = y;            // +8
    }

    y->left = x;                 // +0
    x->parent = y;               // +4
}
```