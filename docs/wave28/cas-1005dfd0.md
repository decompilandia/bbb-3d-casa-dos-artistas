# Relatório de `FUN_1005dfd0`

## Nome provável (inferência)
Inserção de nó em árvore rubro-negra (RB-tree), possivelmente `insert`/`insert_with_hint` de um contêiner ordenado (map/set customizado).

## Assinatura observada
```c
void __thiscall FUN_1005dfd0(
    int this,                 // param_1: objeto árvore
    undefined4 *outNode,      // param_2: saída com ponteiro do nó inserido
    int param_3,              // usado na decisão de inserção; papel exato incerto
    int *parentHint,          // param_4: nó pai sugerido
    undefined4 value          // param_5: valor/payload inicial
);
```

## Estruturas e offsets observados

### Objeto árvore (`this = param_1`)
- `+0x04`: ponteiro para nó-cabeçalho/sentinela da árvore (`header`)
- `+0x0C`: contador de nós (`count`)

### Nó (`0x24` bytes = 9 `int`)
- `+0x00`: filho esquerdo (`left`)
- `+0x04`: pai (`parent`)
- `+0x08`: filho direito (`right`)
- `+0x0C` a `+0x1C`: payload/chave/valor (5 `int`), inicializado por `FUN_1005e8f0`
- `+0x20`: cor (`0` = vermelho, `1` = preto)

### Global
- `DAT_1012beec`: sentinela nula (`nil`) da árvore (inferência)

### Cabeçalho (`header`)
- `header + 0x00`: nó mais à esquerda (`leftmost`/mínimo)
- `header + 0x04`: raiz (`root`)
- `header + 0x08`: nó mais à direita (`rightmost`/máximo)
- `header + 0x20`: cor do cabeçalho (preto, inferência)

## Chamadas importantes
- `operator_new(0x24)`: aloca novo nó.
- `FUN_1005e8f0(piVar2 + 3, param_5)`: inicializa payload do nó a partir de `param_5` (inferência: construtor/cópia).
- `FUN_1000320b(param_4 + 3)`: função de comparação/ordem sobre a chave do nó pai sugerido; retorno `>= 0` influencia inserção à direita (inferência).

## Passo a passo

1. Aloca um novo nó de `0x24` bytes.
2. Inicializa:
   - `left = nil`
   - `parent = parentHint`
   - `right = nil`
   - `color = 0` (vermelho)
   - payload inicializado com `param_5`.
3. Incrementa `this->count`.
4. Decide a posição de inserção:
   - Se `parentHint != header`, `param_3 == nil` e `FUN_1000320b(parentHint + 3) >= 0`:
     - insere como filho direito de `parentHint`;
     - se `parentHint` era o máximo, atualiza `header->rightmost`.
   - Caso contrário:
     - insere como filho esquerdo de `parentHint`;
     - se `parentHint == header`: define nova raiz e novo máximo;
     - se `parentHint` era o mínimo: atualiza `header->leftmost`.
5. Executa rebalanceamento rubro-negro padrão a partir do nó inserido.
6. Define a raiz como preta.
7. Retorna o nó inserido em `*outNode`.

## Pseudocódigo limpo

```c
typedef struct RBNode {
    struct RBNode *left;     // +0x00
    struct RBNode *parent;   // +0x04
    struct RBNode *right;    // +0x08
    int payload[5];          // +0x0C .. +0x1C
    int color;               // +0x20, 0=vermelho, 1=preto
} RBNode;

typedef struct RBTree {
    RBNode *header;          // +0x04
    int count;               // +0x0C
} RBTree;

#define NIL ((RBNode *)DAT_1012beec)

void RBTree_Insert(RBTree *tree, RBNode **outNode,
                   int param_3, RBNode *parentHint, Value value)
{
    RBNode *x = (RBNode *)operator_new(sizeof(RBNode));

    x->left = NIL;
    x->parent = parentHint;
    x->right = NIL;
    x->color = 0; // vermelho
    InitPayload(x->payload, value); // FUN_1005e8f0

    tree->count++;

    RBNode *header = tree->header;

    // Inserção à direita
    if (parentHint != header &&
        param_3 == (int)NIL &&
        Compare(parentHint->payload) >= 0) // FUN_1000320b (inferência)
    {
        parentHint->right = x;
        if (parentHint == header->right)
            header->right = x;
    }
    else
    {
        // Inserção à esquerda
        parentHint->left = x;

        if (parentHint == header) {
            header->parent = x;   // nova raiz
            header->right = x;    // novo máximo
        } else if (parentHint == header->left) {
            header->left = x;     // novo mínimo
        }
    }

    // Rebalanceamento rubro-negro padrão
    RBNode *cur = x;
    while (cur != header->parent) { // até a raiz
        RBNode *p = cur->parent;
        if (p->color != 0) // pai preto
            break;

        RBNode *g = p->parent;
        RBNode *uncle = (p == g->left) ? g->right : g->left;

        if (uncle->color == 0) { // tio vermelho
            p->color = 1;
            uncle->color = 1;
            g->color = 0;
            cur = g;
        } else {
            if (p == g->left) {
                if (cur == p->right) {
                    cur = p;
                    RotateLeft(cur); // rotação padrão
                }
                p->color = 1;
                g->color = 0;
                RotateRight(g);
            } else {
                if (cur == p->left) {
                    cur = p;
                    RotateRight(cur); // rotação padrão
                }
                p->color = 1;
                g->color = 0;
                RotateLeft(g);
            }
        }
    }

    header->parent->color = 1; // raiz preta

    *outNode = x;
}
```