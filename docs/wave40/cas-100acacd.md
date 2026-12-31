# Relatório de tradução — `FUN_100acacd`

## Nome provável
**Inserção em árvore vermelho-preta (red-black tree)**, provavelmente parte de um contêiner ordenado (inferência: `std::map`/`std::set` ou equivalente do runtime C++).

## Assinatura observada
```c
void __thiscall FUN_100acacd(
    void* this,              // param_1: contêiner/árvore
    RBNode** outNode,        // param_2: saída com o nó inserido
    int hintOrFlag,          // param_3: usado só em condição; semântica exata não determinável
    RBNode* parentNode,      // param_4: nó pai onde a inserção ocorre
    Value* valuePtr          // param_5: valor a copiar para o novo nó
);
```

## Estruturas e offsets observados

### Contêiner (`param_1`)
| Offset | Campo provável |
|---|---|
| `+0x04` | ponteiro para nó-cabeçalho (`header`) |
| `+0x0C` | tamanho/quantidade de nós (incrementado na inserção) |

### Nó-cabeçalho (`header`)
| Offset | Campo provável |
|---|---|
| `+0x00` (`[0]`) | nó mais à esquerda / mínimo |
| `+0x04` (`[1]`) | raiz da árvore (`parent` do cabeçalho) |
| `+0x08` (`[2]`) | nó mais à direita / máximo |
| `+0x14` (`[5]`) | cor do nó-cabeçalho/raiz, ajustada para preto ao final |

### Nó da árvore (`RBNode`, 24 bytes / `0x18`)
| Offset | Campo provável |
|---|---|
| `+0x00` (`[0]`) | filho esquerdo |
| `+0x04` (`[1]`) | pai |
| `+0x08` (`[2]`) | filho direito |
| `+0x0C` (`[3]`) | início do valor armazenado; `[3]` usado como chave na comparação |
| `+0x14` (`[5]`) | cor: `0` = vermelho, `1` = preto |

### Global
| Símbolo | Uso provável |
|---|---|
| `DAT_101337a8` | nó sentinela `NIL` (inferência) |

## Passo a passo

1. Aloca um novo nó com `operator_new(0x18)`.
2. Inicializa o nó:
   - cor = vermelho (`0`);
   - pai = `parentNode`;
   - filho esquerdo = sentinela `NIL`;
   - filho direito = sentinela `NIL`;
   - copia o valor de `valuePtr` para `nó + 0x0C` via `FUN_100acd11`.
3. Incrementa o contador do contêiner em `this + 0x0C`.
4. Decide se insere à esquerda ou à direita:
   - insere à esquerda se:
     - `parentNode == header`, ou
     - `hintOrFlag != NIL`, ou
     - `*valuePtr < parentNode[3]` (chave do novo valor menor que a chave do pai);
   - caso contrário, insere à direita.
5. Atualiza ponteiros do cabeçalho:
   - se inseriu à esquerda e o pai era o mínimo, atualiza `header->left`;
   - se o pai era o cabeçalho, define a raiz como o novo nó;
   - se inseriu à direita e o pai era o máximo, atualiza `header->right`.
6. Se o novo nó não for a raiz, executa o rebalanceamento vermelho-preto:
   - sobe enquanto o pai for vermelho;
   - identifica avô e tio;
   - se o tio for vermelho: recoloração (pai e tio pretos, avô vermelho);
   - se o tio for preto: rotações e recoloração;
   - usa `FUN_100acc4b` e `FUN_100acc8f` como rotações (inferência: esquerda/direita).
7. Ao final, força a raiz para preto.
8. Retorna o novo nó em `*outNode`.

## Chamadas importantes
- `operator_new(0x18)` — alocação do nó.
- `FUN_100acd11(nó + 3, valuePtr)` — cópia/construção do valor no nó (inferência).
- `FUN_100acc4b(...)` — provável rotação à esquerda (inferência).
- `FUN_100acc8f(...)` — provável rotação à direita (inferência).

## Pseudocódigo limpo

```c
void RBTree_Insert(
    Container* tree,
    RBNode** outNode,
    int hintOrFlag,
    RBNode* parent,
    Value* value
) {
    RBNode* node = new RBNode();
    node->color = RED;
    node->parent = parent;
    node->left = NIL;
    node->right = NIL;
    CopyValue(&node->value, value);

    tree->size++;

    if (parent == tree->header ||
        hintOrFlag != NIL ||
        value->key < parent->value.key) {
        parent->left = node;
        if (parent != tree->header) {
            if (parent == tree->header->left)
                tree->header->left = node;
        } else {
            tree->header->parent = node; // raiz
        }
    } else {
        parent->right = node;
        if (parent == tree->header->right)
            tree->header->right = node;
    }

    RBNode* cur = node;
    if (cur != tree->header->parent) { // não é raiz
        while (true) {
            RBNode* p = cur->parent;
            if (p->color == BLACK)
                break;

            RBNode* g = p->parent;
            if (p == g->left) {
                RBNode* uncle = g->right;
                if (uncle->color == RED) {
                    p->color = BLACK;
                    uncle->color = BLACK;
                    g->color = RED;
                    cur = g;
                } else {
                    if (cur == p->right) {
                        RotateLeft(p);
                        cur = p;
                    }
                    cur->parent->color = BLACK;
                    g->color = RED;
                    RotateRight(g);
                }
            } else {
                RBNode* uncle = g->left;
                if (uncle->color == RED) {
                    p->color = BLACK;
                    uncle->color = BLACK;
                    g->color = RED;
                    cur = g;
                } else {
                    if (cur == p->left) {
                        RotateRight(p);
                        cur = p;
                    }
                    cur->parent->color = BLACK;
                    g->color = RED;
                    RotateLeft(g);
                }
            }

            if (cur == tree->header->parent)
                break;
        }
    }

    tree->header->parent->color = BLACK; // raiz preta
    *outNode = node;
}
```