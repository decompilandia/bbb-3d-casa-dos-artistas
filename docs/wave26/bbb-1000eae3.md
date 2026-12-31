# Relatório de tradução — `FUN_1000eae3`

## Nome provável (inferência)
Remoção de nó em árvore binária de busca balanceada (rubro-negra), equivalente a `_Tree::_Erase` / `erase` interno de contêiner estilo MSVC STL.

## Assinatura inferida (inferência)
```c
void FUN_1000eae3(Tree* this, Iter* result, Node* node);
```
- `this` chega em `ECX` e é salvo em `EBP-0x10`.
- `node` é lido de `EBP+0x0c`.
- `result` é lido de `EBP+0x08` e recebe o ponteiro original do nó em `*result` ao final.

## Estruturas e offsets observados
### Nó da árvore
| Offset | Campo |
|---|---|
| `+0x00` | filho esquerdo (`left`) |
| `+0x04` | pai (`parent`) |
| `+0x08` | filho direito (`right`) |
| `+0x4c` | cor (`0` vermelho, `1` preto, inferência) |

### Objeto árvore (`this`)
| Offset | Campo |
|---|---|
| `+0x04` | ponteiro para nó-cabeçalho (`_Myhead`) |
| `+0x0c` | tamanho (`_Mysize`), decrementado ao final |

### Nó-cabeçalho (`_Myhead`)
Usa o mesmo layout de nó:
| Offset | Campo |
|---|---|
| `+0x00` | nó mais à esquerda (`leftmost`) |
| `+0x04` | raiz (`root`) |
| `+0x08` | nó mais à direita (`rightmost`) |

### Global
- `DAT_100fa990`: nó sentinela `nil` da árvore.

## Passo a passo
1. Inicializa contexto de exceção/lock e obtém `this` de `ECX`.
2. Obtém o nó a remover em `EBP+0x0c`.
3. Se o nó não tem filho esquerdo, o substituto é o filho direito.
4. Caso contrário, se houver filho direito, encontra o sucessor (menor nó da subárvore direita).
5. Desvincula o sucessor e prepara seu filho direito como substituto.
6. Atualiza ponteiros de pai/filhos e, se necessário, troca cores entre nó removido e sucessor.
7. Atualiza raiz, nó mais à esquerda e nó mais à direita no cabeçalho.
8. Se o nó removido/substituto for preto, executa rebalanceamento rubro-negro:
   - rotações `FUN_1000f306` e `FUN_1000f34a`;
   - ajuste de cores nos offsets `+0x4c`.
9. Libera o nó com `FUN_10001fd7(1)`.
10. Decrementa `this->_Mysize` em `this+0x0c`.
11. Escreve o ponteiro original do nó em `*result`.
12. Restaura contexto de exceção/lock e retorna.

## Chamadas importantes
- `FUN_1007622c`: prólogo/lock ou inicialização de contexto (inferência).
- `FUN_1000f61b`: início de operação/proteção (inferência).
- `FUN_100694b4`: início de bloco protegido (inferência).
- `FUN_1000f306`: rotação à esquerda (inferência).
- `FUN_1000f34a`: rotação à direita (inferência).
- `FUN_10001fd7(1)`: liberação do nó (inferência).
- `FUN_10069550`: fim de bloco protegido (inferência).
- `FUN_10069565`: liberação de lock/contexto (inferência).

## Pseudocódigo limpo (inferência)
```c
void TreeErase(Tree* self, Iter* result, Node* z) {
    Node* nil = (Node*)DAT_100fa990;
    Node* y;   // nó a remover fisicamente
    Node* x;   // substituto

    // escolha do substituto
    if (z->left == nil) {
        x = z->right;
        y = z;
    } else if (z->right != nil) {
        y = minimum(z->right);
        x = y->right;
        // desvincula y
        ...
    } else {
        x = z->left;
        y = z;
    }

    // transplante de y por x
    if (y == z) {
        // atualiza pai de z
        ...
        // atualiza root/leftmost/rightmost se necessário
        ...
    } else {
        // move y para posição de z
        z->left->parent = y;
        y->left = z->left;
        if (y != z->right) {
            x->parent = y->parent;
            y->parent->child = x;
            y->right = z->right;
            z->right->parent = y;
        } else {
            x->parent = y;
        }
        // atualiza pai de z para apontar para y
        ...
        y->parent = z->parent;
        swap(y->color, z->color);
        y = z; // nó físico a liberar passa a ser z
    }

    // rebalanceamento se nó removido era preto
    if (y->color == BLACK) {
        while (x != root && x->color == BLACK) {
            if (x == x->parent->left) {
                Node* w = x->parent->right;
                if (w->color == RED) {
                    w->color = BLACK;
                    x->parent->color = RED;
                    rotateLeft(x->parent);
                    w = x->parent->right;
                }
                if (w->left->color == BLACK && w->right->color == BLACK) {
                    w->color = RED;
                    x = x->parent;
                } else {
                    if (w->right->color == BLACK) {
                        w->left->color = BLACK;
                        w->color = RED;
                        rotateRight(w);
                        w = x->parent->right;
                    }
                    w->color = x->parent->color;
                    x->parent->color = BLACK;
                    w->right->color = BLACK;
                    rotateLeft(x->parent);
                    x = root;
                }
            } else {
                // caso simétrico
                ...
            }
        }
        x->color = BLACK;
    }

    freeNode(y);
    self->_Mysize--;
    *result = z;
}
```