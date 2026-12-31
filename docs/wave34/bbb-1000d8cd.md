# Relatório de tradução — `FUN_1000d8cd`

## Nome provável (inferência)

`RbTree::_M_insert` / inserção em árvore rubro-negra (wrapper que aloca nó, insere e rebalanceia).  
A estrutura e o rebalanceamento correspondem ao padrão de inserção de árvore rubro-negra (RB-tree), provavelmente equivalente a `_M_insert` + `_Rb_tree_insert_and_rebalance` do libstdc++.

## Assinatura observada

```c
void __thiscall FUN_1000d8cd(
    int param_1,            // this: container/árvore
    undefined4 *param_2,    // saída: ponteiro para o nó inserido
    int param_3,            // posição/hint de inserção (__x), pode ser NIL
    int *param_4,           // nó pai (__p), ou header
    uint *param_5           // ponteiro para chave/valor a copiar
);
```

## Parâmetros

| Parâmetro | Papel inferido |
|---|---|
| `param_1` | Objeto árvore/container. `+0x04` = header; `+0x0c` = quantidade de nós. |
| `param_2` | Ponteiro de saída recebendo o endereço do nó recém-alocado. |
| `param_3` | Nó de posição encontrado na busca (`__x`); se não for `NIL`, a inserção é à esquerda. |
| `param_4` | Nó pai (`__p`), ou o header quando a árvore está vazia/raiz. |
| `param_5` | Ponteiro para a chave/valor copiada para o nó via `FUN_1000f674`. |

## Estruturas e offsets

### Container (`param_1`)

| Offset | Tipo | Significado |
|---|---:|---|
| `+0x04` | `int*` | Header da árvore (`H`). |
| `+0x0c` | `int` | Contador/tamanho da árvore. |

### Nó (`0x14` bytes = 5 `int`)

| Offset | Campo | Significado |
|---:|---|---|
| `+0x00` | `left` | Filho esquerdo. |
| `+0x04` | `parent` | Nó pai. |
| `+0x08` | `right` | Filho direito. |
| `+0x0c` | `key` | Chave/valor copiado de `param_5`. |
| `+0x10` | `color` | Cor: `0` = vermelho, `1` = preto. |

O header usa o mesmo layout:

- `H->left` = menor nó;
- `H->parent` = raiz;
- `H->right` = maior nó.

### Global

| Símbolo | Significado inferido |
|---|---|
| `DAT_100fa968` | Nó sentinela `NIL`, usado como nulo/folha preta. |

## Chamadas importantes

| Função | Papel inferido |
|---|---|
| `operator_new(0x14)` | Aloca um novo nó RB. |
| `FUN_1000f674(piVar2 + 3, param_5)` | Copia/constrói a chave no campo `+0x0c` do nó. |
| `FUN_1000ee49(...)` | Rotação à esquerda. |
| `FUN_1000ee8d(...)` | Rotação à direita. |

## Passo a passo

1. Aloca um nó de 20 bytes.
2. Inicializa:
   - `left = NIL`;
   - `parent = param_4`;
   - `right = NIL`;
   - `key` copiada de `param_5`;
   - `color = 0` (vermelho).
3. Incrementa o contador da árvore em `param_1 + 0x0c`.
4. Decide se a inserção será à esquerda:
   - se `param_4` é o header;
   - ou `param_3 != NIL`;
   - ou `*param_5 < param_4->key`.
5. Se for à esquerda:
   - `param_4->left = novo`;
   - se `param_4` não for o header:
     - se `param_4` for `header->left`, atualiza `header->left = novo`;
   - se `param_4` for o header:
     - `header->parent = novo` (nova raiz).
6. Se for à direita:
   - `param_4->right = novo`;
   - se `param_4 == header->right`, atualiza `header->right = novo`.
7. Executa o rebalanceamento rubro-negro:
   - enquanto o nó inserido não for a raiz e seu pai for vermelho:
     - identifica avô e tio;
     - se o tio for vermelho: recoloração e sobe para o avô;
     - se o tio for preto: rotação simples ou dupla conforme o lado;
   - força a raiz para preto.
8. Retorna o nó inserido em `*param_2`.

## Pseudocódigo limpo

```c
void RbTree_Insert(
    RbTree *tree,
    Node **outNode,
    Node *position,   // pode ser NIL
    Node *parent,     // pode ser header
    uint *keyPtr
) {
    Node *z = new Node();
    z->left   = NIL;
    z->parent = parent;
    z->right  = NIL;
    copy_key(&z->key, keyPtr);
    z->color  = RED; // 0

    tree->size++;

    Node *header = tree->header;

    bool insertLeft =
        (parent == header) ||
        (position != NIL) ||
        (*keyPtr < parent->key);

    if (insertLeft) {
        parent->left = z;
        if (parent != header) {
            if (parent == header->left)
                header->left = z;
        } else {
            header->parent = z; // nova raiz
        }
    } else {
        parent->right = z;
        if (parent == header->right)
            header->right = z;
    }

    // Rebalanceamento RB
    Node *x = z;
    while (x != header->parent && x->parent->color == RED) {
        Node *p = x->parent;
        Node *g = p->parent;

        if (p == g->left) {
            Node *uncle = g->right;
            if (uncle->color == RED) {
                p->color = BLACK;
                uncle->color = BLACK;
                g->color = RED;
                x = g;
            } else {
                if (x == p->right) {
                    rotate_left(p);
                    x = p;
                }
                x->parent->color = BLACK;
                g->color = RED;
                rotate_right(g);
            }
        } else {
            Node *uncle = g->left;
            if (uncle->color == RED) {
                p->color = BLACK;
                uncle->color = BLACK;
                g->color = RED;
                x = g;
            } else {
                if (x == p->left) {
                    rotate_right(p);
                    x = p;
                }
                x->parent->color = BLACK;
                g->color = RED;
                rotate_left(g);
            }
        }
    }

    header->parent->color = BLACK; // raiz preta

    *outNode = z;
}
```

## Observações

- A semântica exata de `param_3` como hint de busca é uma inferência baseada no padrão de inserção RB-tree; o código confirma apenas a comparação com `NIL` e o uso na decisão de inserção à esquerda.
- Os nomes das rotações são inferidos pela posição das chamadas no rebalanceamento.