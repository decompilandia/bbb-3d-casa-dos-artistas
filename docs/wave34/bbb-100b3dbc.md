# FUN_100b3dbc — inserção com rebalanceamento em árvore rubro-negra (inferência)

## Assinatura provável

```c
void __thiscall FUN_100b3dbc(
    void *this,            // param_1: container/árvore
    node_t **outNode,      // param_2: saída com ponteiro do nó inserido
    int hintOrFlag,        // param_3: valor comparado com sentinela; papel exato não confirmado
    node_t *parentNode,    // param_4: nó pai/sentinela onde ocorre a inserção
    value_t *value         // param_5: valor a inserir; primeiro int é a chave
);
```

## Estruturas e offsets inferidos

### Container (`param_1`)

| Offset | Campo inferido |
|---:|---|
| `+0x04` | ponteiro para nó cabeça/sentinela (`_Myhead`) |
| `+0x0C` | contador/tamanho da árvore |

### Nó (`0x18` bytes = 6 ints)

| Offset | Campo inferido |
|---:|---|
| `+0x00` | filho esquerdo |
| `+0x04` | pai |
| `+0x08` | filho direito |
| `+0x0C` | chave (primeiro int copiado de `param_5`) |
| `+0x10` | dados adicionais do valor (inferência) |
| `+0x14` | cor: `0` = vermelho, `1` = preto (inferência) |

### Sentinela global

- `DAT_1011e8a0`: nó nil/sentinela compartilhado; usado como filho vazio e como nó cabeça em árvore vazia.

## Passo a passo

1. Aloca um novo nó de `0x18` bytes com `operator_new`.
2. Inicializa:
   - cor como vermelha (`piVar2[5] = 0`);
   - pai como `param_4`;
   - filhos esquerdo/direito como sentinela `DAT_1011e8a0`;
   - copia dados de `param_5` para o nó a partir do offset `+0x0C` via `FUN_10006435`.
3. Incrementa o contador em `param_1 + 0x0C`.
4. Decide se a inserção será à esquerda ou à direita:
   - esquerda se `param_4` for a cabeça, ou `param_3 != sentinela`, ou `*param_5 < param_4[3]`;
   - caso contrário, direita.
5. Liga o novo nó ao pai:
   - inserção à esquerda: `*param_4 = novoNó`;
   - inserção à direita: `param_4[2] = novoNó`.
6. Atualiza ponteiros especiais da cabeça:
   - se o pai for a cabeça e a inserção for à esquerda, atualiza `cabeça->esquerdo`;
   - se o pai for a cabeça e a inserção for à direita, atualiza `cabeça->direito`;
   - se o pai for a cabeça em árvore vazia, também define `cabeça->pai = novoNó`.
7. Executa rebalanceamento rubro-negro:
   - sobe a partir do novo nó enquanto o pai for vermelho;
   - identifica avô e tio;
   - se o tio for vermelho, recolore pai, tio e avô;
   - se o tio for preto, faz rotação e recoloração conforme o caso;
   - usa `FUN_100b3f3a` e `FUN_100b3f7e` como rotações (inferência: esquerda e direita, respectivamente).
8. Ao final, força a raiz (`cabeça->pai`) para cor preta.
9. Retorna o novo nó em `*param_2`.

## Chamadas importantes

- `operator_new(0x18)`: alocação do nó.
- `FUN_10006435(piVar2 + 3, param_5)`: cópia dos dados do valor para o nó.
- `FUN_100b3f3a(...)`: rotação usada no rebalanceamento (inferência: rotação à esquerda).
- `FUN_100b3f7e(...)`: rotação usada no rebalanceamento (inferência: rotação à direita).
- `DAT_1011e8a0`: sentinela nil compartilhado.

## Pseudocódigo limpo

```c
void InsertNode(container_t *tree, node_t **outNode, int hintOrFlag,
                node_t *parent, value_t *value)
{
    node_t *node = (node_t *)operator_new(sizeof(node_t));

    node->color = RED;                 // 0
    node->parent = parent;
    node->left = NIL;                  // DAT_1011e8a0
    node->right = NIL;                 // DAT_1011e8a0
    CopyValue(node->value, value);      // a partir de +0x0C

    tree->size++;

    int insertLeft = (parent == tree->head) ||
                     (hintOrFlag != NIL) ||
                     (value->key < parent->key);

    if (insertLeft) {
        parent->left = node;

        if (parent != tree->head) {
            if (parent == tree->head->left) {
                tree->head->left = node;
            }
        } else {
            tree->head->parent = node; // raiz
        }
    } else {
        parent->right = node;

        if (parent == tree->head->right) {
            tree->head->right = node;
        }
    }

    node_t *current = node;

    while (current != tree->head->parent) { // enquanto não for raiz
        node_t *p = current->parent;

        if (p->color != RED) { // pai preto
            break;
        }

        node_t *grand = p->parent;
        node_t *uncle;

        if (p == grand->left) {
            uncle = grand->right;

            if (uncle->color == RED) {
                p->color = BLACK;
                uncle->color = BLACK;
                grand->color = RED;
                current = grand;
            } else {
                if (current == p->right) {
                    RotateLeft(p);      // FUN_100b3f3a (inferência)
                    current = p;
                }

                current->parent->color = BLACK;
                grand->color = RED;
                RotateRight(grand);     // FUN_100b3f7e (inferência)
            }
        } else {
            uncle = grand->left;

            if (uncle->color == RED) {
                p->color = BLACK;
                uncle->color = BLACK;
                grand->color = RED;
                current = grand;
            } else {
                if (current == p->left) {
                    RotateRight(p);     // FUN_100b3f7e (inferência)
                    current = p;
                }

                current->parent->color = BLACK;
                grand->color = RED;
                RotateLeft(grand);      // FUN_100b3f3a (inferência)
            }
        }
    }

    tree->head->parent->color = BLACK; // raiz preta
    *outNode = node;
}
```