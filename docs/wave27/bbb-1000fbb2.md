# Relatório de tradução — `FUN_1000fbb2`

## Nome provável
**Remoção de nó em árvore rubro-negra (RB-tree erase / delete node)** — inferência forte, pelo padrão de transplante, sucessor, cores e rebalanceamento.

## Assinatura provável
```c
// thiscall/inferência: container em ECX (extraout_ECX), parâmetros na pilha
void RBTree_Erase(
    Container* this,        // EBP-0x10 / extraout_ECX
    Node**     outNode,     // EBP+0x08
    Node*      nodeToDelete // EBP+0x0C
);
```

## Parâmetros e variáveis locais
- `this` (`EBP-0x10`): objeto contêiner da árvore.
- `outNode` (`EBP+0x08`): ponteiro para ponteiro de nó; ao final recebe o nó originalmente apagado.
- `nodeToDelete` (`EBP+0x0C`): nó a remover.
- `piVar9`: nó alvo original (`z`).
- `piVar3`: nó fisicamente removido (`y`).
- `piVar8`: filho de substituição (`x`).
- `piVar4`: ponteiro auxiliar para slot de filho/direita.
- `DAT_100fa9a0`: nó sentinela global (`NIL`).

## Estruturas e offsets inferidos

### Nó (`RBNode`, array de `int`)
| Offset | Campo |
|---:|---|
| `+0x00` | filho esquerdo (`left`) |
| `+0x04` | pai (`parent`) |
| `+0x08` | filho direito (`right`) |
| `+0x0C` | não usado nesta função (possível chave/dado) |
| `+0x10` | cor: `0 = vermelho`, `1 = preto` |

### Contêiner (`Container`)
| Offset | Campo |
|---:|---|
| `+0x04` | nó cabeçalho/sentinela (`header`) |
| `+0x0C` | quantidade de elementos (`count`) |

### Cabeçalho/sentinela
- `header->parent` (`+0x04`): raiz da árvore.
- `header->left` (`+0x00`): menor nó.
- `header->right` (`+0x08`): maior nó.

## Chamadas importantes
- `FUN_1007622c`: prólogo/infraestrutura da função (inferência).
- `FUN_1000ffc7`: validação/auxiliar inicial (inferência).
- `FUN_100694b4`, `FUN_10069550`, `FUN_10069565`: infraestrutura de exceção/escopo (inferência).
- `FUN_1000ff07`: rotação à esquerda (inferência).
- `FUN_1000ff4b`: rotação à direita (inferência).

## Passo a passo
1. Obtém `this`, o nó a apagar e o sentinela.
2. Determina o nó fisicamente removido (`y`):
   - se não há filho esquerdo, `y = z`;
   - senão, se não há filho direito, `y = z`;
   - senão, `y = mínimo da subárvore direita`.
3. Determina `x`, filho de substituição de `y`.
4. Se `y == z`, transplanta `x` no lugar de `z` e atualiza cabeçalho (mínimo/máximo) se necessário.
5. Se `y != z`, enxerta `y` na posição de `z`, move `z` para a antiga posição de `y`, troca cores e passa a apagar `z`.
6. Se o nó removido for preto, rebalanceia a partir de `x`.
7. Decrementa `count`.
8. Escreve o nó originalmente apagado em `*outNode`.

## Pseudocódigo limpo

```c
typedef struct RBNode {
    struct RBNode* left;    // +0x00
    struct RBNode* parent;  // +0x04
    struct RBNode* right;   // +0x08
    int            unused;  // +0x0C
    int            color;   // +0x10: 0=red, 1=black
} RBNode;

typedef struct Container {
    RBNode* header; // +0x04
    int     count;  // +0x0C
} Container;

static RBNode* NIL = (RBNode*)0x100fa9a0; // inferência: sentinela global

static RBNode* minimum(RBNode* n) {
    while (n->left != NIL) n = n->left;
    return n;
}

static RBNode* maximum(RBNode* n) {
    while (n->right != NIL) n = n->right;
    return n;
}

void RBTree_Erase(Container* self, RBNode** outNode, RBNode* z) {
    RBNode* x;
    RBNode* y;
    RBNode** yRightSlot;
    RBNode* header = self->header;

    // Escolhe y (nó fisicamente removido) e x (filho substituto)
    if (z->left == NIL) {
        y = z;
        x = z->right;
    } else if (z->right == NIL) {
        y = z;
        x = z->left;
    } else {
        y = minimum(z->right);
        x = y->right;
    }

    if (y == z) {
        // Transplanta x no lugar de z
        x->parent = z->parent;

        if (header->parent == z) {          // z era raiz
            header->parent = x;
        } else {
            RBNode* p = z->parent;
            if (p->left == z) p->left = x;
            else p->right = x;
        }

        // Atualiza mínimo/máximo do cabeçalho
        if (header->left == z) {
            if (z->right == NIL)
                header->left = z->parent;
            else
                header->left = minimum(x);
        }
        if (header->right == z) {
            if (z->left == NIL)
                header->right = z->parent;
            else
                header->right = maximum(x);
        }
    } else {
        // Enxerta y na posição de z
        z->left->parent = y;
        y->left = z->left;

        if (y == z->right) {
            x->parent = y;
        } else {
            x->parent = y->parent;
            if (y->parent->left == y)
                y->parent->left = x;
            else
                y->parent->right = x;

            y->right = z->right;
            z->right->parent = y;
        }

        // Faz o pai de z apontar para y
        if (header->parent == z) {
            header->parent = y;
        } else {
            RBNode* p = z->parent;
            if (p->left == z) p->left = y;
            else p->right = y;
        }

        y->parent = z->parent;

        // Troca cores: y recebe cor de z; z recebe cor antiga de y
        int tmpColor = y->color;
        y->color = z->color;
        z->color = tmpColor;
    }

    // Se o nó removido (agora em z) era preto, rebalanceia
    if (z->color == 1) { // 1 = black
        RBNode* p = x->parent;

        while (x != header->parent && x->color == 1) {
            if (x == p->left) {
                RBNode* sib = p->right;

                if (sib->color == 0) { // vermelho
                    sib->color = 1;
                    p->color = 0;
                    rotate_left(p);      // FUN_1000ff07
                    sib = p->right;
                }

                if (sib->left->color == 1 && sib->right->color == 1) {
                    sib->color = 0;
                    x = p;
                    p = x->parent;
                } else {
                    if (sib->right->color == 1) {
                        sib->left->color = 1;
                        sib->color = 0;
                        rotate_right(sib); // FUN_1000ff4b
                        sib = p->right;
                    }
                    sib->color = p->color;
                    p->color = 1;
                    sib->right->color = 1;
                    rotate_left(p);       // FUN_1000ff07
                    x = header->parent;
                }
            } else {
                RBNode* sib = p->left;

                if (sib->color == 0) {
                    sib->color = 1;
                    p->color = 0;
                    rotate_right(p);     // FUN_1000ff4b
                    sib = p->left;
                }

                if (sib->right->color == 1 && sib->left->color == 1) {
                    sib->color = 0;
                    x = p;
                    p = x->parent;
                } else {
                    if (sib->left->color == 1) {
                        sib->right->color = 1;
                        sib->color = 0;
                        rotate_left(sib);  // FUN_1000ff07
                        sib = p->left;
                    }
                    sib->color = p->color;
                    p->color = 1;
                    sib->left->color = 1;
                    rotate_right(p);      // FUN_1000ff4b
                    x = header->parent;
                }
            }
        }

        x->color = 1;
    }

    self->count--;
    *outNode = z; // nó originalmente solicitado para remoção
}
```