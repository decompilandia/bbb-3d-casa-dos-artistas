# Relatório de função decompilada

## Nome provável (inferência)
`InserirNóÁrvoreRubroNegra` / equivalente a inserção em árvore rubro-negra (possivelmente `std::_Tree::_Insert` ou rotina interna de container ordenado).

## Assinatura observada
```c
void __thiscall FUN_1002eac0(
    int param_1,              // this: container/objeto que contém a árvore
    undefined4 *param_2,      // saída: ponteiro para o novo nó inserido
    int param_3,               // controle/comparação (uso exato não totalmente claro)
    int *param_4,             // nó pai/ponto de inserção
    uint *param_5             // ponteiro para valor/chave de origem
);
```

## Parâmetros
- `param_1`: objeto contêiner; possui cabeçalho da árvore em `+0x04` e contador em `+0x0C`.
- `param_2`: ponteiro de saída que recebe o endereço do nó recém-criado.
- `param_3`: inteiro usado na condição de inserção; provavelmente estado de comparação ou validade de dica (inferência).
- `param_4`: nó pai onde a inserção ocorre.
- `param_5`: ponteiro para o valor/chave copiado para o novo nó.

## Estruturas e offsets inferidos

### Nó da árvore (`0x14` bytes = 5 `int`)
| Offset | Campo | Observação |
|---:|---|---|
| `+0x00` | `left` | filho esquerdo; inicializado com `DAT_1012b77c` (sentinela NIL) |
| `+0x04` | `parent` | pai do nó |
| `+0x08` | `right` | filho direito; inicializado com `DAT_1012b77c` |
| `+0x0C` | `value/key` | valor copiado via `FUN_10066cc0(piVar3 + 3, param_5)` |
| `+0x10` | `color` | `0` = vermelho, `1` = preto (inferência) |

### Contêiner / cabeçalho
| Offset | Campo | Observação |
|---:|---|---|
| `param_1 + 0x04` | `header` | nó-cabeçalho da árvore; seus campos seguem o layout de nó |
| `param_1 + 0x0C` | `count` | contador de nós; incrementado na inserção |
| `header + 0x00` | `left` | menor nó (min) |
| `header + 0x04` | `parent` | raiz da árvore |
| `header + 0x08` | `right` | maior nó (max) |
| `header + 0x10` | `color` | normalmente preto |

### Global
- `DAT_1012b77c`: sentinela NIL compartilhada (inferência).

## Chamadas importantes
- `operator_new(0x14)`: aloca novo nó.
- `FUN_10066cc0(piVar3 + 3, param_5)`: copia/constrói o valor-chave no nó (inferência).
- Rotações e recoloração manuais inline para manter propriedades rubro-negras.

## Passo a passo
1. Aloca um nó de `0x14` bytes.
2. Define `parent = param_4`, `color = 0` (vermelho), `left = right = NIL`.
3. Copia o valor de `param_5` para o campo `+0x0C` do nó.
4. Incrementa o contador em `param_1 + 0x0C`.
5. Decide se a inserção ocorre como filho esquerdo ou direito de `param_4`:
   - Se `param_4 == header`, ou `param_3 != NIL`, ou `*param_5 < param_4[3]`, insere à esquerda.
   - Caso contrário, insere à direita.
6. Atualiza ponteiros especiais do cabeçalho:
   - Se pai for o cabeçalho, define raiz e extremos.
   - Se pai for o menor nó, atualiza `header->left`.
   - Se pai for o maior nó, atualiza `header->right`.
7. Executa o rebalanceamento rubro-negro:
   - Enquanto o pai do nó atual for vermelho:
     - Se o pai for filho esquerdo do avô, examina o tio (filho direito do avô).
       - Se o tio for vermelho: recolora pai e tio para preto, avô para vermelho, sobe para o avô.
       - Se o tio for preto: pode fazer rotação à esquerda no pai, depois recoloração e rotação à direita no avô.
     - Caso simétrico quando o pai for filho direito do avô.
8. Ao final, força a raiz para cor preta.
9. Escreve o novo nó em `*param_2`.

## Pseudocódigo limpo

```c
struct RBNode {
    RBNode *left;     // +0x00
    RBNode *parent;   // +0x04
    RBNode *right;    // +0x08
    uint    value;    // +0x0C
    int     color;    // +0x10: 0=vermelho, 1=preto
};

void Container::InsertRB(
    RBNode **outNode,
    int hintState,
    RBNode *parentHint,
    uint *valuePtr
) {
    RBNode *node = new RBNode;
    node->parent = parentHint;
    node->color = 0; // vermelho
    node->left = NIL;
    node->right = NIL;
    CopyValue(&node->value, valuePtr);

    this->count++;

    RBNode *header = this->header;

    if (parentHint == header ||
        hintState != NIL ||
        *valuePtr < parentHint->value) {
        parentHint->left = node;

        if (parentHint == header) {
            header->parent = node; // raiz
            header->right = node;  // único nó: também é max
        } else if (parentHint == header->left) {
            header->left = node;   // novo mínimo
        }
    } else {
        parentHint->right = node;

        if (parentHint == header->right) {
            header->right = node;  // novo máximo
        }
    }

    RBNode *x = node;
    while (x != header->parent && x->parent->color == 0) {
        RBNode *p = x->parent;
        RBNode *g = p->parent;

        if (p == g->left) {
            RBNode *u = g->right; // tio

            if (u->color == 0) { // tio vermelho
                p->color = 1;
                u->color = 1;
                g->color = 0;
                x = g;
            } else {
                if (x == p->right) {
                    x = p;
                    RotateLeft(x);
                }
                x->parent->color = 1;
                g->color = 0;
                RotateRight(g);
            }
        } else {
            RBNode *u = g->left; // tio

            if (u->color == 0) { // tio vermelho
                p->color = 1;
                u->color = 1;
                g->color = 0;
                x = g;
            } else {
                if (x == p->left) {
                    x = p;
                    RotateRight(x);
                }
                x->parent->color = 1;
                g->color = 0;
                RotateLeft(g);
            }
        }
    }

    header->parent->color = 1; // raiz preta
    *outNode = node;
}
```