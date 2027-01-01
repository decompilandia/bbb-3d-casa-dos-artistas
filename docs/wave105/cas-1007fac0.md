# Relatório de decompilação — `FUN_1007fac0`

## Nome provável
`LeftRotate` / rotação à esquerda de árvore binária (provavelmente árvore rubro-negra com sentinela) — **inferência**.

## Assinatura
```c
void __thiscall LeftRotate(void* this, Node* x);
```
- `this` (`param_1`): objeto/estrutura de árvore — **inferência**.
- `x` (`param_2`): nó a ser rotacionado — **inferência**.

## Visão geral
A função implementa uma rotação à esquerda padrão em árvore binária de busca. Ela promove o filho direito de `x` (`y`) para a posição de `x`, reorganizando os ponteiros de filhos e pais. Usa um sentinela global (`DAT_101328d4`) para representar nó nulo/folha — **inferência**.

## Passo a passo
1. Obtém `y = x->right` (offset `+8`).
2. Move o filho esquerdo de `y` para ser o filho direito de `x`: `x->right = y->left`.
3. Se `y->left` não for o sentinela global, atualiza seu pai para `x`.
4. Define o pai de `y` como o pai de `x`.
5. Se `x` for a raiz atual (caso detectado via `this + 4` → sentinela → campo `+4`), atualiza a raiz para `y`.
6. Caso contrário, obtém o pai de `x`:
   - Se `x` for filho esquerdo do pai, substitui `pai->left` por `y`.
   - Se `x` for filho direito do pai, substitui `pai->right` por `y`.
7. Define `y->left = x`.
8. Define `x->parent = y`.

## Globais / estruturas e offsets
- `DAT_101328d4`: sentinela global de nó nulo/folha — **inferência**.
- Nó (estrutura inferida):
  - offset `+0`: filho esquerdo (`left`) — **inferência**.
  - offset `+4`: pai (`parent`), ou, no sentinela, campo usado para raiz atual — **inferência**.
  - offset `+8`: filho direito (`right`) — **inferência**.
- Objeto de árvore (`this`):
  - offset `+4`: ponteiro para o sentinela global — **inferência**.
  - sentinela `+4`: raiz atual da árvore — **inferência**.

## Chamadas importantes
Nenhuma chamada de função é realizada; apenas manipulação de ponteiros e comparação com o sentinela global.

## Pseudocódigo limpo
```c
void LeftRotate(Tree* tree, Node* x)
{
    Node* y = x->right;                 // +8

    x->right = y->left;                 // +8 = +0
    if (y->left != SENTINEL) {          // DAT_101328d4
        y->left->parent = x;            // +4
    }

    y->parent = x->parent;              // +4

    // x é a raiz atual?
    if (x == tree->sentinel->root) {    // *( *(tree + 4) + 4 )
        tree->sentinel->root = y;
        y->left = x;                    // +0
        x->parent = y;                  // +4
        return;
    }

    Node* parent = x->parent;           // +4

    if (x == parent->left) {            // +0
        parent->left = y;               // +0
    } else {
        parent->right = y;              // +8
    }

    y->left = x;                        // +0
    x->parent = y;                      // +4
}
```