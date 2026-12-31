# Relatório de tradução — `FUN_1000e0ec`

## Nome provável (inferência)
**Remoção de nó em árvore rubro-negra** (`RBTree_Erase` / `Tree_RemoveNode`), com rebalanceamento e atualização de extremos (`leftmost`/`rightmost`).

## Assinatura provável (inferência)
```c
// thiscall: ECX = container/árvore
void __thiscall erase(void **out_next_or_result, Node *node_to_erase);
```
- `ECX` (`unaff_EBP-0x10`): ponteiro para o container/árvore.
- `EBP+0xc`: nó a remover (`piVar9`).
- `EBP+8`: ponteiro de saída (`puVar2`), recebe o nó original passado.

## Estruturas e offsets observados

### Container / árvore
| Offset | Campo (inferência) |
|---|---|
| `this + 0x04` | ponteiro para nó-cabeçalho (`header`) |
| `this + 0x0c` | tamanho/quantidade de nós (`size`) |

### Nó-cabeçalho (`header`)
| Offset no nó | Campo (inferência) |
|---|---|
| `header + 0x00` | `leftmost` (menor nó) |
| `header + 0x04` | `root` (raiz, armazenada como “pai” do cabeçalho) |
| `header + 0x08` | `rightmost` (maior nó) |

### Nó da árvore
| Índice/offset | Campo (inferência) |
|---|---|
| `[0]` / `+0x00` | filho esquerdo (`left`) |
| `[1]` / `+0x04` | pai (`parent`) |
| `[2]` / `+0x08` | filho direito (`right`) |
| `[4]` / `+0x10` | cor (`color`: `1` = preto, `0` = vermelho, inferência) |

### Global
- `DAT_100fa980`: nó sentinela (`nil`), usado como fim de árvore.

## Passo a passo

1. Obtém `this` de `ECX` e o nó a remover de `EBP+0xc`.
2. Localiza o sucessor `y`:
   - Se o filho esquerdo do nó for sentinela, usa o filho direito.
   - Caso contrário, procura o nó mais à esquerda da subárvore direita.
3. Desconecta `y` da árvore:
   - Se `y == nó original`, substitui o nó pelo seu filho `x`.
   - Se `y != nó original`, copia a posição do nó original para `y` e prepara o nó original para rebalanceamento.
4. Atualiza ponteiros do container:
   - raiz, se necessário;
   - pai do nó removido;
   - `leftmost` e `rightmost`, se o nó removido era extremo.
5. Se o nó removido/final tiver cor preta (`1`), executa rebalanceamento rubro-negro:
   - trata caso de irmão vermelho;
   - trata casos com filhos vermelhos do irmão;
   - caso contrário, recolore irmão e sobe para o pai.
6. Ao final, colore `x` de preto.
7. Decrementa `size`.
8. Libera/desaloca o nó via `FUN_10069565`.
9. Escreve o nó original em `*out`.
10. Restaura estado de exceção/segurança e retorna.

## Chamadas importantes
- `FUN_1007622c`: prólogo/segurança da função (inferência).
- `FUN_1000f4b0`: validação/preparação inicial (inferência).
- `FUN_100694b4`: entrada em seção crítica/bloqueio (inferência).
- `FUN_1000f023`: rotação à esquerda (inferência).
- `FUN_1000f067`: rotação à direita (inferência).
- `FUN_10069550`: saída de seção crítica/bloqueio (inferência).
- `FUN_10069565`: liberação/desalocação do nó removido (inferência).

## Pseudocódigo limpo

```c
void __thiscall RBTree_Erase(void **out, Node *z)
{
    Container *tree = (Container *)this;
    Node *sentinel = (Node *)DAT_100fa980;

    Node *y = z->left;
    Node **yRightSlot = &z->right;

    Node *x;
    if (y == sentinel) {
        x = z->right;
    } else {
        Node *p = z->right;
        if (p != sentinel) {
            do {
                y = p;
                p = y->left;
            } while (p != sentinel);
            x = y->right;
            /* y será removido fisicamente */
        }
    }

    Node *toFix;

    if (y == z) {
        x->parent = z->parent;

        Node *header = tree->header;
        if (header->parent == z) {          // z era raiz
            header->parent = x;
        } else {
            Node *parent = z->parent;
            if (parent->left == z)
                parent->left = x;
            else
                parent->right = x;
        }

        /* atualiza extremos */
        if (header->left == z) {
            if (z->right == sentinel)
                header->left = z->parent;
            else {
                Node *n = x;
                while (n->left != sentinel) n = n->left;
                header->left = n;
            }
        }
        if (header->right == z) {
            if (z->left == sentinel)
                header->right = z->parent;
            else {
                Node *n = x;
                while (n->right != sentinel) n = n->right;
                header->right = n;
            }
        }

        toFix = z;
    } else {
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

        Node *header = tree->header;
        if (header->parent == z)
            header->parent = y;
        else {
            Node *parent = z->parent;
            if (parent->left == z)
                parent->left = y;
            else
                parent->right = y;
        }

        y->parent = z->parent;
        /* troca cores: y recebe cor de z */
        int tmpColor = y->color;
        y->color = z->color;
        z->color = tmpColor;

        toFix = z;
    }

    if (toFix->color != 1) {   // se vermelho, apenas remove
        goto cleanup;
    }

    /* rebalanceamento */
    while (x != tree->header->parent && x->color == 1) {
        Node *parent = x->parent;

        if (x == parent->left) {
            Node *sibling = parent->right;

            if (sibling->color == 0) { // irmão vermelho
                sibling->color = 1;
                parent->color = 0;
                rotate_left(parent);
                sibling = parent->right;
            }

            if (sibling->left->color == 1 && sibling->right->color == 1) {
                sibling->color = 0;
                x = parent;
                continue;
            }

            if (sibling->right->color == 1) {
                sibling->left->color = 1;
                sibling->color = 0;
                rotate_right(sibling);
                sibling = parent->right;
            }

            sibling->color = parent->color;
            parent->color = 1;
            sibling->right->color = 1;
            rotate_left(parent);
            break;
        } else {
            /* caso simétrico */
            Node *sibling = parent->left;

            if (sibling->color == 0) {
                sibling->color = 1;
                parent->color = 0;
                rotate_right(parent);
                sibling = parent->left;
            }

            if (sibling->right->color == 1 && sibling->left->color == 1) {
                sibling->color = 0;
                x = parent;
                continue;
            }

            if (sibling->left->color == 1) {
                sibling->right->color = 1;
                sibling->color = 0;
                rotate_left(sibling);
                sibling = parent->left;
            }

            sibling->color = parent->color;
            parent->color = 1;
            sibling->left->color = 1;
            rotate_right(parent);
            break;
        }
    }

    x->color = 1;

cleanup:
    tree->size--;

    free_node(toFix);   // FUN_10069565
    *out = z;           // nó original passado
}
```

> Observação: a função também manipula campos de tratamento de exceções (`EBP-4`, `ExceptionList`), omitidos no pseudocódigo por não afetarem a lógica da árvore. As direções das rotações e o significado exato de `FUN_10069565` são inferências.