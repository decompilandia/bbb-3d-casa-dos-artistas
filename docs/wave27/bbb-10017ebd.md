# Relatório de decompilação — `FUN_10017ebd`

## Nome provável
Remoção de nó em árvore balanceada do tipo rubro-negra (Red-Black Tree) — `RBTree::erase` / `removeNode` (inferência).

## Assinatura provável
```c
void erase(Node*& outNode, Node* node); // this em ECX (inferência)
```
- `this` (`ECX`): objeto árvore.
- `outNode` (`EBP+8`): ponteiro por referência que recebe o nó removido.
- `node` (`EBP+12`): nó a ser removido.

## Estruturas e offsets

### Nó (`Node`)
| Offset | Campo | Observação |
|---:|---|---|
| `+0` | `left` | filho esquerdo |
| `+4` | `parent` | pai |
| `+8` | `right` | filho direito |
| `+12` | não referenciado | provável chave/dados (inferência) |
| `+16` | `color` | `0` = vermelho, `1` = preto (inferência) |

### Objeto árvore (`this`)
| Offset | Campo | Observação |
|---:|---|---|
| `+4` | `header` | nó-cabeçalho/sentinela; `header->parent` = raiz, `header->left` = mínimo, `header->right` = máximo (inferência) |
| `+12` | `size` | quantidade de nós; decrementada ao final |
| `+0`, `+8` | não referenciados diretamente | (inferência) |

### Global
- `DAT_100faad0`: sentinela `NIL` (inferência).

## Passo a passo
1. Obtém `this` a partir de `FUN_1007622c()` (inferência).
2. Define `node = parâmetro 2`.
3. Localiza o nó físico a remover (`y`) e o filho substituto (`x`):
   - se `node->left == NIL`: `x = node->right`, `y = node`;
   - senão se `node->right == NIL`: `x = node->left`, `y = node`;
   - senão: `y = sucessor(node)` (mínimo da subárvore direita), `x = y->right`.
4. Remove `y` da árvore, atualizando pai, raiz (`header->parent`), mínimo (`header->left`) e máximo (`header->right`).
5. Se `y != node`, reencadeia o sucessor no lugar de `node`, troca cores e prepara `node` para remoção/fixup (inferência).
6. Decrementa `this->size`.
7. Escreve `*outNode = node`.
8. Se a cor do nó removido for preta (`1`), executa rebalanceamento (fixup) a partir de `x`.
9. Ao final, ajusta cor de `x` para preto e retorna.

## Chamadas importantes
- `FUN_1007622c`: obtenção de `this` (inferência).
- `FUN_10018482`: validação/auxiliar desconhecida.
- `FUN_100694b4`, `FUN_10069550`, `FUN_10069565`: controle de escopo/lock/exceção (inferência).
- `FUN_10018362`: rotação (provavelmente esquerda) (inferência).
- `FUN_100183a6`: rotação (provavelmente direita) (inferência).

## Pseudocódigo limpo

```c
void Tree::erase(Node*& outNode, Node* z) {
    Node* y = z;
    Node* x;
    Node* header = this->header; // this + 4

    // Escolhe o nó físico a remover e o filho substituto
    if (z->left == NIL) {
        x = z->right;
    } else if (z->right == NIL) {
        x = z->left;
    } else {
        Node* p = z->right;
        while (p->left != NIL) p = p->left;
        y = p;                 // sucessor
        x = y->right;
    }

    // Remove y
    if (y == z) {
        x->parent = y->parent;

        if (header->parent == z) header->parent = x;
        else if (z->parent->left == z) z->parent->left = x;
        else z->parent->right = x;

        // Atualiza mínimo/máximo, se necessário
        if (header->left == z) {
            if (z->right == NIL) header->left = z->parent;
            else {
                Node* q = x;
                while (q->left != NIL) q = q->left;
                header->left = q;
            }
        }
        if (header->right == z) {
            if (z->left == NIL) header->right = z->parent;
            else {
                Node* q = x;
                while (q->right != NIL) q = q->right;
                header->right = q;
            }
        }
    } else {
        // Reencadeia sucessor no lugar de z
        z->left->parent = y;
        y->left = z->left;

        if (y == z->right) {
            x->parent = y;
        } else {
            x->parent = y->parent;
            y->parent->left = x;
            y->right = z->right;
            z->right->parent = y;
        }

        if (header->parent == z) header->parent = y;
        else if (z->parent->left == z) z->parent->left = y;
        else z->parent->right = y;

        y->parent = z->parent;

        // Troca cores: y assume cor de z; z fica com cor antiga de y
        int tmpColor = y->color;
        y->color = z->color;
        z->color = tmpColor;
    }

    this->size--;          // this + 12
    *outNode = z;

    // Fixup se o nó removido era preto
    if (removedColor == 1) { // preto (inferência)
        while (x != header->parent && x->color == 1) {
            if (x == x->parent->left) {
                Node* w = x->parent->right;

                if (w->color == 0) { // vermelho
                    w->color = 1;
                    x->parent->color = 0;
                    rotateLeft(x->parent); // FUN_10018362 (inferência)
                    w = x->parent->right;
                }

                if (w->left->color == 1 && w->right->color == 1) {
                    w->color = 0;
                    x = x->parent;
                } else {
                    if (w->right->color == 1) {
                        w->left->color = 1;
                        w->color = 0;
                        rotateRight(w); // FUN_100183a6 (inferência)
                        w = x->parent->right;
                    }
                    w->color = x->parent->color;
                    x->parent->color = 1;
                    w->right->color = 1;
                    rotateLeft(x->parent); // FUN_10018362 (inferência)
                    x = header->parent;
                }
            } else {
                // Caso simétrico
                Node* w = x->parent->left;

                if (w->color == 0) {
                    w->color = 1;
                    x->parent->color = 0;
                    rotateRight(x->parent); // FUN_100183a6 (inferência)
                    w = x->parent->left;
                }

                if (w->right->color == 1 && w->left->color == 1) {
                    w->color = 0;
                    x = x->parent;
                } else {
                    if (w->left->color == 1) {
                        w->right->color = 1;
                        w->color = 0;
                        rotateLeft(w); // FUN_10018362 (inferência)
                        w = x->parent->left;
                    }
                    w->color = x->parent->color;
                    x->parent->color = 1;
                    w->left->color = 1;
                    rotateRight(x->parent); // FUN_100183a6 (inferência)
                    x = header->parent;
                }
            }
        }
        x->color = 1; // preto
    }
}
```