# Relatório de tradução — `FUN_1003eab0`

## Nome provável
Inserção de nó em árvore rubro-negra (RB-tree insert) — **inferência**.

## Assinatura
```c
void __thiscall FUN_1003eab0(
    int *this,              // árvore/container
    int **outNode,          // param_2: saída com nó inserido
    int hintOrFlag,         // param_3: provável dica/comparação (inferência)
    int *parentNode,        // param_4: nó pai de inserção
    int *valuePtr           // param_5: valor/chave a copiar
);
```

## Estruturas e offsets

### Nó da árvore (`0x24` bytes = 9 ints)
| Offset | Campo |
|---:|---|
| `+0x00` | filho esquerdo (`_Left`) |
| `+0x04` | pai (`_Parent`) |
| `+0x08` | filho direito (`_Right`) |
| `+0x0C`..`+0x1C` | valor/chave copiado de `param_5` (5 ints) — **inferência** |
| `+0x20` | cor: `0` = vermelho, `1` = preto — **inferência** |

### Objeto árvore (`this`)
| Offset | Campo |
|---:|---|
| `+0x04` | nó-cabeçalho/sentinela (`_Head`) |
| `+0x0C` | quantidade de nós (`_Size`) |

### Nó-cabeçalho (`_Head`)
| Offset | Campo |
|---:|---|
| `+0x00` | `_Left` = nó mais à esquerda |
| `+0x04` | `_Parent` = raiz |
| `+0x08` | `_Right` = nó mais à direita |

### Global
- `DAT_100fa970`: nó sentinela `NIL` — **inferência**.

## Passo a passo
1. Aloca um novo nó com `operator_new(0x24)`.
2. Inicializa:
   - pai = `param_4`;
   - cor = vermelha (`0`);
   - filhos esquerdo/direito = `NIL`;
   - copia o valor de `param_5` para o nó via `FUN_1003f910(nó + 3, param_5)`.
3. Incrementa `this->_Size`.
4. Decide o lado de inserção:
   - se `param_4 == header`, ou `param_3 != NIL`, ou `*param_5 < param_4[3]`, insere como filho esquerdo (`*param_4 = novo`);
   - caso contrário, insere como filho direito (`param_4[2] = novo`).
5. Atualiza ponteiros do cabeçalho:
   - inserção na raiz: `_Left`, `_Parent` e `_Right` passam a apontar para o novo nó;
   - inserção à esquerda do atual extremo esquerdo: atualiza `_Left`;
   - inserção à direita do atual extremo direito: atualiza `_Right`.
6. Executa rebalanceamento rubro-negro padrão:
   - enquanto o pai do novo nó for vermelho e o nó não for raiz;
   - identifica avô e tio;
   - se tio vermelho: recoloração;
   - se tio preto: rotações e recoloração;
   - trata casos simétricos para pai esquerdo/direito.
7. Força a raiz (`header->_Parent`) para preta.
8. Retorna o nó inserido em `*param_2`.

## Chamadas importantes
- `operator_new(0x24)`: alocação do nó.
- `FUN_1003f910(piVar3 + 3, param_5)`: cópia do valor/chave para o nó — **inferência**.
- `DAT_100fa970`: sentinela `NIL` usada como nulo e referência de cor — **inferência**.

## Pseudocódigo limpo
```c
void RBTree_Insert(Tree *t, Node **out, int hint, Node *parent, Value *value) {
    Node *z = new Node();
    z->parent = parent;
    z->color = RED;
    z->left = z->right = NIL;
    CopyValue(z->value, value);          // FUN_1003f910

    t->size++;

    if (parent == t->header ||
        hint != NIL ||
        value->key < parent->value.key) {
        parent->left = z;
        if (parent == t->header) {
            t->header->left = z;          // leftmost
            t->header->parent = z;        // root
            t->header->right = z;         // rightmost
        } else if (parent == t->header->left) {
            t->header->left = z;
        }
    } else {
        parent->right = z;
        if (parent == t->header->right) {
            t->header->right = z;
        }
    }

    Node *x = z;
    Node *root = t->header->parent;

    if (x != root) {
        do {
            Node *p = x->parent;
            if (p->color != RED) break;

            Node *g = p->parent;
            Node *uncle;

            if (p == g->left) {
                uncle = g->right;
                if (uncle->color == RED) {
                    p->color = BLACK;
                    uncle->color = BLACK;
                    g->color = RED;
                    x = g;
                } else {
                    if (x == p->right) {
                        RotateLeft(p);
                        x = p;
                    }
                    x->parent->color = BLACK;
                    g->color = RED;
                    RotateRight(g);
                }
            } else {
                uncle = g->left;
                if (uncle->color == RED) {
                    p->color = BLACK;
                    uncle->color = BLACK;
                    g->color = RED;
                    x = g;
                } else {
                    if (x == p->left) {
                        RotateRight(p);
                        x = p;
                    }
                    x->parent->color = BLACK;
                    g->color = RED;
                    RotateLeft(g);
                }
            }
        } while (x != root);
    }

    root->color = BLACK;
    *out = z;
}
```