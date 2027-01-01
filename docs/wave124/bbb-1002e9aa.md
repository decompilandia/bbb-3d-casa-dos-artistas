# Relatório de função decompilada

## Nome provável (inferência)
`RotateLeft` / rotação à esquerda de nó em árvore binária (possivelmente árvore rubro-negra).

## Assinatura observada
```c
void __thiscall FUN_1002e9aa(int param_1, int param_2)
```
- `param_1`: ponteiro `this` da estrutura/objeto associado à árvore (inferência).
- `param_2`: ponteiro para o nó a ser rotacionado (inferência).

## Passo a passo
1. Lê o filho direito de `param_2` em `piVar1` (`*(param_2 + 8)`).
2. Substitui o filho direito de `param_2` pelo filho esquerdo de `piVar1` (`*piVar1`).
3. Se esse filho esquerdo de `piVar1` não for o sentinela global `DAT_100fb0b0`, atualiza seu pai para `param_2` (`*piVar1 + 4 = param_2`).
4. Define o pai de `piVar1` como o pai antigo de `param_2` (`piVar1 + 4 = *(param_2 + 4)`).
5. Se `param_2` for o nó raiz indicado por `*(*(param_1 + 4) + 4)`, atualiza essa raiz para `piVar1`.
6. Caso contrário, obtém o pai de `param_2` em `piVar2` (`*(param_2 + 4)`):
   - Se `param_2` for o filho esquerdo desse pai (`*piVar2`), substitui por `piVar1`;
   - Senão, substitui o filho direito (`piVar2[2]`, offset `+8`) por `piVar1`.
7. Define o filho esquerdo de `piVar1` como `param_2` (`*piVar1 = param_2`).
8. Define o pai de `param_2` como `piVar1` (`*(param_2 + 4) = piVar1`).

## Globais / estruturas (offsets observados)
- `DAT_100fb0b0`: sentinela/NIL global usado para nós vazios (inferência).
- Nó binário (inferência):
  - offset `+0`: filho esquerdo (`left`)
  - offset `+4`: pai (`parent`)
  - offset `+8`: filho direito (`right`)
- Estrutura associada a `param_1`:
  - `param_1 + 4`: ponteiro para outra estrutura/contêiner (inferência)
  - `*(param_1 + 4) + 4`: ponteiro para o nó raiz usado na comparação/substituição (inferência)

## Chamadas importantes
- Nenhuma chamada de função observada; apenas leituras/escritas de ponteiros.

## Pseudocódigo limpo
```c
void RotateLeft(void* self, Node* x) {
    Node* y = x->right;          // x + 8

    x->right = y->left;          // x + 8 = y + 0
    if (y->left != NIL) {        // y + 0 != DAT_100fb0b0
        y->left->parent = x;     // (y + 0) + 4 = x
    }

    y->parent = x->parent;       // y + 4 = x + 4

    if (x == root(self)) {       // x == *(*((self + 4)) + 4)
        root(self) = y;          // *(*((self + 4)) + 4) = y
    } else {
        Node* p = x->parent;     // p = *(x + 4)
        if (x == p->left) {      // x == *p
            p->left = y;         // *p = y
        } else {
            p->right = y;        // p[2] = y  (offset +8)
        }
    }

    y->left = x;                 // *y = x
    x->parent = y;               // x + 4 = y
}
```