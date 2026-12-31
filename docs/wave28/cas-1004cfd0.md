# Relatório de tradução — `FUN_1004cfd0`

## Nome provável
**Inserção em árvore rubro-negra (RB-tree insert)** — inferência, com base na alocação de nó, cor vermelha inicial, sentinel `NIL`, fixup com casos de tio vermelho/preto e rotações.

## Parâmetros
- `param_1` (`this`): contêiner/árvore.
- `param_2`: ponteiro de saída que recebe o nó recém-inserido.
- `param_3`: indicador de lado/condição de inserção; comparado com `DAT_1012bb94` (NIL). Inferência.
- `param_4`: nó pai/local de inserção.
- `param_5`: valor copiado para o novo nó.

## Estruturas e offsets observados

### Contêiner (`param_1`)
- `+0x04`: ponteiro para nó-cabeçalho (`header`).
- `+0x0C`: contador de nós.

### Nó (`0x20` bytes = 8 `int`)
- `+0x00`: filho esquerdo.
- `+0x04`: pai.
- `+0x08`: filho direito.
- `+0x0C` a `+0x18`: dados/valor (4 `int`).
- `+0x1C`: cor (`0` = vermelho, `1` = preto, inferência).

### Cabeçalho (`header`)
Mesmo layout do nó:
- `[0]`: extremo esquerdo (`leftmost`).
- `[1]`: raiz.
- `[2]`: extremo direito (`rightmost`).
- `[7]`: cor, mantida preta.

### Global
- `DAT_1012bb94`: nó `NIL` sentinela.

## Chamadas importantes
- `operator_new(0x20)`: aloca nó.
- `FUN_1004dca0(nó + 3, param_5)`: copia/inicializa o valor no nó.
- `FUN_1000320b(param_4 + 3)`: validação/comparação do nó pai; retorno `>= 0` permite inserção à direita. Inferência.
- Rotações e recoloração estão inline.

## Passo a passo
1. Aloca um nó de `0x20` bytes.
2. Inicializa:
   - esquerdo = `NIL`;
   - direito = `NIL`;
   - pai = `param_4`;
   - cor = vermelho (`0`);
   - dados via `FUN_1004dca0`.
3. Incrementa o contador em `param_1 + 0x0C`.
4. Decide o ponto de inserção:
   - Se `param_4 != header` e `param_3 == NIL` e `FUN_1000320b(param_4 + 3) >= 0`:
     - insere como filho direito de `param_4`;
     - se `param_4` era o extremo direito, atualiza `header[2]`.
   - Caso contrário:
     - insere como filho esquerdo de `param_4`;
     - se `param_4 == header`, define raiz e extremo direito;
     - se `param_4` era o extremo esquerdo, atualiza `header[0]`.
5. Executa o fixup rubro-negro:
   - sobe enquanto o pai for vermelho;
   - se o tio for vermelho: recoloração;
   - se o tio for preto: rotação simples ou dupla conforme o caso esquerdo/direito.
6. Força a raiz para preto.
7. Escreve o novo nó em `*param_2`.

## Pseudocódigo limpo

```c
void RBTree_Insert(Container* tree, Node** outNode,
                   int sideHint, Node* parent, Value value)
{
    Node* z = new Node();
    z->left = NIL;
    z->right = NIL;
    z->parent = parent;
    z->color = RED;
    CopyValue(z->data, value);

    tree->count++;

    if (parent != tree->header && sideHint == NIL &&
        ValidateOrCompare(parent->data) >= 0) {
        parent->right = z;
        if (parent == tree->header->rightmost)
            tree->header->rightmost = z;
    } else {
        parent->left = z;
        if (parent == tree->header) {
            tree->header->root = z;
            tree->header->rightmost = z;
        } else if (parent == tree->header->leftmost) {
            tree->header->leftmost = z;
        }
    }

    Node* x = z;
    while (x != tree->header->root && x->parent->color == RED) {
        Node* p = x->parent;
        Node* g = p->parent;

        if (p == g->left) {
            Node* uncle = g->right;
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
            Node* uncle = g->left;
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
    }

    tree->header->root->color = BLACK;
    *outNode = z;
}
```