# Relatório de tradução — `FUN_1003eee0`

## Nome provável
Inserção em árvore rubro-negra (RB tree) usada como mapa/conjunto do jogo (inferência). Nome original não recuperável; sugestão: `RBTree_Insert` / `Map_InsertNode`.

## Assinatura inferida
```c
void Container::Insert(
    undefined4 *outNode,   // param_2: recebe ponteiro do nó inserido
    int param_3,            // dica/flag de inserção (inferência)
    Node *parent,           // param_4: nó pai onde inserir (ou header se árvore vazia)
    Pair *source            // param_5: origem da chave/valor copiada
);
```
- `this` (`param_1`): contêiner da árvore.
- Retorno: `void`; escreve `*param_2 = nó_inserido`.

## Estruturas e offsets

### Contêiner (`this = param_1`)
| Offset | Campo |
|---|---|
| `+0x04` | ponteiro para nó header/sentinel |
| `+0x0C` | contador de elementos (`size`) |

### Header (`H = *(this+4)`)
| Offset de campo | Significado |
|---|---|
| `[0]` / `+0x00` | ponteiro para o nó mais à esquerda (`leftmost`) |
| `[1]` / `+0x04` | ponteiro para a raiz (`root`) |
| `[2]` / `+0x08` | ponteiro para o nó mais à direita (`rightmost`) |
| `[6]` / `+0x18` | cor (header preto) |

### Nó (`0x1C` bytes = 7 ints)
| Offset de campo | Significado |
|---|---|
| `[0]` / `+0x00` | filho esquerdo |
| `[1]` / `+0x04` | pai |
| `[2]` / `+0x08` | filho direito |
| `[3]` / `+0x0C` | chave (usada na comparação) |
| `[4]`, `[5]` | dados adicionais/valor (inferência) |
| `[6]` / `+0x18` | cor: `0` vermelho, `1` preto |

### Global
- `DAT_100fa998`: nó sentinela `NIL` (inferência).
- `FUN_1003faf0(node+3, param_5)`: copia/inicializa chave e valor no nó (inferência).

## Passo a passo
1. Aloca nó de `0x1C` bytes.
2. Inicializa:
   - filho esquerdo = `NIL`;
   - filho direito = `NIL`;
   - pai = `param_4`;
   - cor = vermelho (`0`);
   - chave/valor via `FUN_1003faf0`.
3. Incrementa `size` do contêiner.
4. Decide se o novo nó será filho esquerdo ou direito de `param_4`:
   - esquerdo se `param_4 == header`, ou `param_3 != NIL`, ou `*param_5 < param_4->chave`;
   - caso contrário, direito.
5. Atualiza ponteiros especiais do header:
   - se pai for o header: raiz, esquerdo e direito passam a apontar para o novo nó;
   - se pai for o nó mais à esquerda: atualiza `leftmost`;
   - se pai for o nó mais à direita e inserção for à direita: atualiza `rightmost`.
6. Executa rebalanceamento rubro-negro:
   - enquanto o nó atual não for a raiz e seu pai for vermelho;
   - identifica avô e tio;
   - se tio for vermelho: recoloração e sobe para o avô;
   - se tio for preto: rotações esquerda/direita conforme o caso, depois recoloração.
7. Força a raiz para preto.
8. Escreve `*param_2 = nó_inserido`.

## Chamadas importantes
- `operator_new(0x1C)`: alocação do nó.
- `FUN_1003faf0(piVar3 + 3, param_5)`: inicialização de chave/valor (inferência).

## Pseudocódigo limpo
```c
void RBTree_Insert(Container *tree, Node **outNode, int hint,
                   Node *parent, Pair *source)
{
    Node *z = new Node();
    z->left = NIL;
    z->right = NIL;
    z->parent = parent;
    z->color = RED;
    CopyKeyValue(&z->key, source);   // FUN_1003faf0

    tree->size++;

    Node *header = tree->header;

    bool insertLeft = (parent == header) ||
                      (hint != NIL) ||
                      (*source < parent->key);

    if (insertLeft) {
        parent->left = z;
        if (parent == header) {
            header->parent = z;   // root
            header->right = z;     // rightmost
            // header->left já é z
        } else if (parent == header->left) {
            header->left = z;     // novo leftmost
        }
    } else {
        parent->right = z;
        if (parent == header->right) {
            header->right = z;    // novo rightmost
        }
    }

    // Rebalanceamento rubro-negro
    while (z != header->parent && z->parent->color == RED) {
        Node *p = z->parent;
        Node *g = p->parent;

        if (p == g->left) {
            Node *u = g->right; // tio
            if (u->color == RED) {
                p->color = BLACK;
                u->color = BLACK;
                g->color = RED;
                z = g;
            } else {
                if (z == p->right) {
                    LeftRotate(p);
                    z = p;
                }
                p->color = BLACK;
                g->color = RED;
                RightRotate(g);
            }
        } else {
            Node *u = g->left; // tio
            if (u->color == RED) {
                p->color = BLACK;
                u->color = BLACK;
                g->color = RED;
                z = g;
            } else {
                if (z == p->left) {
                    RightRotate(p);
                    z = p;
                }
                p->color = BLACK;
                g->color = RED;
                LeftRotate(g);
            }
        }
    }

    header->parent->color = BLACK; // raiz preta
    *outNode = z_original;          // nó inserido
}
```