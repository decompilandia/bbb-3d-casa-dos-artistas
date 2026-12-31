# Relatório de tradução — `FUN_1002feb0`

## Nome provável
`insert` / inserção em árvore rubro-negra (provavelmente `std::_Tree::insert` ou equivalente do runtime Blitz3D/BBB3D).  
Inferência: a função devolve par `(iterador, bool)` e possui caminho “único” e caminho “múltiplo”, típico de `map/set` vs `multimap/multiset`.

## Assinatura inferida
```c
void insert(Container* this,
            Pair<Iterator, bool>* out,   // param_2
            const Value* keyPtr);        // param_3
```

- `param_1`: ponteiro para o container (`this`).
- `param_2`: saída com `*param_2 = nó/iterador` e `*(param_2+1) = bool inserido`.
- `param_3`: ponteiro para o valor/chave a inserir.

## Estruturas e offsets observados

### Container (`param_1`)
| Offset | Campo inferido |
|---|---|
| `+4` | ponteiro para nó-cabeçalho da árvore |
| `+8` | flag `_Multi` (`0` = chaves únicas; `!=0` = permite duplicatas) |
| `+12` | tamanho da árvore (`_Size`) |

### Nó-cabeçalho (`header = *(param_1+4)`)
| Offset | Campo inferido |
|---|---|
| `+0` | `_Left` = nó mais à esquerda |
| `+4` | `_Parent` = raiz |
| `+8` | `_Right` = nó mais à direita |

### Nó da árvore
| Offset | Campo inferido |
|---|---|
| `+0` | filho esquerdo |
| `+4` | pai |
| `+8` | filho direito |
| `+12` | valor/chave (`piVar6[3]`) |
| `+16` | cor (`0` = vermelho, `1` = preto, inferência) |

### Global
- `DAT_1012b798`: nó sentinela/`nil` da árvore.

## Passo a passo

1. Obtém o cabeçalho e a raiz.
2. Desce na árvore comparando `*param_3` com a chave do nó (`+12`):
   - se menor, vai para a esquerda;
   - caso contrário, vai para a direita.
3. Guarda o último nó visitado como `parent` e se a última descida foi para a esquerda (`wentLeft`).
4. Se `*(param_1+8) == 0` (modo único):
   - se desceu à esquerda:
     - se o pai é o nó mais à esquerda, insere diretamente;
     - senão chama `FUN_10030960()` (inferência: ajuste para predecessor/verificação de duplicata).
   - se a chave do pai for menor que a chave de entrada, insere novo nó;
   - caso contrário, considera duplicata e retorna o nó existente com `false`.
5. Se `*(param_1+8) != 0` (modo múltiplo):
   - aloca nó com `FUN_10030940(parent, 0)`;
   - define filhos esquerdo/direito como sentinela;
   - copia o valor de entrada com `FUN_10066cc0(node+3, input)`;
   - incrementa o tamanho;
   - liga o novo nó como filho esquerdo ou direito do pai;
   - atualiza cabeçalho (`raiz`, mais à esquerda, mais à direita) quando necessário;
   - rebalanceia a árvore rubro-negra usando rotações `FUN_10030880` e `FUN_100308e0`;
   - força a raiz para cor preta;
   - retorna o novo nó com `true`.

## Chamadas importantes

- `FUN_10030940`: alocação de nó da árvore (inferência).
- `FUN_10066cc0`: cópia/construção do valor no nó (inferência).
- `FUN_10030530`: caminho de inserção no modo único; provavelmente aloca/insere e rebalanceia (inferência).
- `FUN_10030960`: auxiliar no modo único; provavelmente predecessor ou verificação de duplicata (inferência).
- `FUN_10030880` / `FUN_100308e0`: rotações da árvore rubro-negra (inferência).

## Pseudocódigo limpo

```c
void insert(Container* self, Pair<Iter, bool>* out, const Value* in) {
    Header* h = self->header;          // +4
    Node* nil = SENTINEL;              // DAT_1012b798
    Node* parent = h;
    Node* cur = h->root;               // +4 do header
    bool wentLeft = true;

    while (cur != nil) {
        wentLeft = *in < cur->value;   // +12
        parent = cur;
        cur = wentLeft ? cur->left : cur->right;
    }

    if (self->multi == 0) {            // +8
        if (wentLeft) {
            if (parent == h->leftmost) { // +0 do header
                Iter it = FUN_10030530(&in, nil, parent, in);
                *out = make_pair(it, true);
                return;
            }
            FUN_10030960();            // provável ajuste/predecessor
        }

        if (parent->value < *in) {     // +12
            Iter it = FUN_10030530(&in, nil, parent, in);
            *out = make_pair(it, true);
            return;
        }

        *out = make_pair(parent, false);
        return;
    }

    // modo múltiplo: sempre insere
    Node* node = FUN_10030940(parent, 0);
    node->left = nil;
    node->right = nil;
    FUN_10066cc0(node->value, in);     // +12
    self->size++;                      // +12

    if (parent == h || cur != nil || *in < parent->value) {
        parent->left = node;
        if (parent == h) {
            h->root = node;            // +4
            h->rightmost = node;       // +8
        } else if (parent == h->leftmost) {
            h->leftmost = node;        // +0
        }
    } else {
        parent->right = node;
        if (parent == h->rightmost) {
            h->rightmost = node;       // +8
        }
    }

    Node* x = node;
    if (x != h->root) {
        do {
            Node* p = x->parent;       // +4
            if (p->color != 0) break;  // +16

            Node* g = p->parent;       // +4
            Node* s = (p == g->left) ? g->right : g->left;

            if (p == g->left) {
                if (s->color == 0) {   // +16
                    p->color = 1;
                    s->color = 1;
                    g->color = 0;
                    x = g;
                } else {
                    if (x == p->right) {
                        FUN_10030880(p); // rotação esquerda (inferência)
                        x = p;
                    }
                    x->parent->color = 1;
                    g->color = 0;
                    FUN_100308e0(g);   // rotação direita (inferência)
                }
            } else {
                if (s->color == 0) {   // +16
                    p->color = 1;
                    s->color = 1;
                    g->color = 0;
                    x = g;
                } else {
                    if (x == p->left) {
                        FUN_100308e0(p); // rotação direita (inferência)
                        x = p;
                    }
                    x->parent->color = 1;
                    g->color = 0;
                    FUN_10030880(g);   // rotação esquerda (inferência)
                }
            }
        } while (x != h->root);
    }

    h->root->color = 1;                // +16
    *out = make_pair(node, true);
}
```