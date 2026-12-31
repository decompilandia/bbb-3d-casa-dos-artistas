# Relatório de decompilação — `FUN_1007efd0`

## Nome provável
Inserção em árvore rubro-negra ordenada (`std::_Tree`-like), provavelmente `insert` de um container de chave `float` (ex.: `std::set<float>` ou `std::map<float, ...>`). **(inferência)**

## Assinatura observada
```c
void __thiscall FUN_1007efd0(Container* this, Pair<Iter,bool>* out, float* keyPtr)
```

## Parâmetros
- `param_1` (`this`): ponteiro para o container da árvore.
- `param_2` (`out`): ponteiro para par de saída `{iterador, bool}`.
- `param_3` (`keyPtr`): ponteiro para a chave de inserção; no ramo de inserção múltipla é sobrescrito localmente pelo novo nó. **(inferência)**

## Estruturas e offsets observados

### Container
- `+0x04`: ponteiro para nó-cabeçalho da árvore.
- `+0x08`: flag `_Multi` (`0` = chaves únicas; `!=0` = permite duplicatas). **(inferência)**
- `+0x0C`: tamanho da árvore (`size`).

### Nó-cabeçalho
- `+0x00`: nó mais à esquerda.
- `+0x04`: raiz da árvore.
- `+0x08`: nó mais à direita.

### Nó da árvore
- `+0x00`: filho esquerdo.
- `+0x04`: pai.
- `+0x08`: filho direito.
- `+0x0C`: chave (`float`); possivelmente valor associado em `+0x10`. **(inferência)**
- `+0x14`: cor do nó (`0` = vermelho, `1` = preto). **(inferência)**

### Global
- `DAT_101328d4`: nó sentinela `NIL`. **(inferência)**

## Passo a passo

1. Obtém o cabeçalho e faz busca BST pela chave `*keyPtr`.
2. Durante a busca, `bVar5` indica se o último nó visitado tem chave maior que a chave procurada.
3. Se o container for de chaves únicas (`*(char*)(this+8) == 0`):
   - Se o último nó visitado é maior que a chave:
     - Se o pai é o nó mais à esquerda, insere via rotina auxiliar e retorna `{nó, true}`.
     - Caso contrário, chama rotina auxiliar sem argumentos visíveis, possivelmente ajustando predecessor/iterador. **(inferência)**
   - Se a chave do pai for menor que a chave procurada, insere via rotina auxiliar e retorna `{nó, true}`.
   - Caso contrário, considera chave já existente e retorna `{pai, false}`.
4. Se o container permite duplicatas:
   - Aloca novo nó com pai `piVar6`.
   - Inicializa filhos esquerdo/direito com `NIL`.
   - Constrói a chave no offset `+0x0C` a partir de `*keyPtr`.
   - Incrementa `size`.
   - Liga o novo nó como filho esquerdo ou direito do pai, atualizando cabeçalho (`leftmost`, `root`, `rightmost`) quando necessário.
   - Executa rebalanceamento rubro-negro padrão.
   - Define a raiz como preta.
   - Retorna `{novoNó, true}`.

## Chamadas importantes
- `FUN_100222b0(pai, 0)`: alocação/construção de novo nó. **(inferência)**
- `FUN_1007b230(nó+0x0C, keyPtr)`: construção/cópia da chave no nó. **(inferência)**
- `FUN_1007f810(&param_3, cur, parent, key)`: rotina auxiliar de inserção no caso de chaves únicas; retorna nó. **(inferência)**
- `FUN_1007fb80()`: chamada auxiliar sem argumentos visíveis, possivelmente ajuste de iterador/predecessor. **(inferência)**
- `FUN_1007fac0(nó)` e `FUN_1007fb20(nó)`: rotações da árvore rubro-negra. **(inferência)**

## Pseudocódigo limpo

```c
void insert(Container* self, Pair<Iter,bool>* out, float* keyPtr) {
    Header* h = self->header;
    Node* parent = h;
    Node* cur = h->root;
    bool lastWasGreater = true;

    while (cur != NIL) {
        if (cur->key <= *keyPtr) {
            cur = cur->right;
        } else {
            cur = cur->left;
        }
        lastWasGreater = (cur_parent_key > *keyPtr); // chave do nó visitado
        parent = visitedNode;
    }

    if (!self->multi) {
        if (lastWasGreater) {
            if (parent == h->leftmost) {
                Node* n = helper_insert(self, cur, parent, keyPtr);
                out->first = n;
                out->second = true;
                return;
            }
            helper_noargs(); // inferência
        }

        if (parent->key < *keyPtr) {
            Node* n = helper_insert(self, cur, parent, keyPtr);
            out->first = n;
            out->second = true;
            return;
        }

        out->first = parent;
        out->second = false;
        return;
    }

    // Inserção com duplicatas permitidas
    Node* x = alloc_node(parent);
    x->left = NIL;
    x->right = NIL;
    construct_key(&x->key, keyPtr);
    self->size++;

    if (parent == h || cur != NIL || *keyPtr < parent->key) {
        parent->left = x;
        if (parent == h) {
            h->leftmost = x;
            h->root = x;
            h->rightmost = x;
        } else if (parent == h->leftmost) {
            h->leftmost = x;
        }
    } else {
        parent->right = x;
        if (parent == h->rightmost) {
            h->rightmost = x;
        }
    }

    // Rebalanceamento rubro-negro
    while (x != h->root) {
        Node* p = x->parent;
        if (p->color != RED) break; // 0 = vermelho, 1 = preto (inferência)

        Node* g = p->parent;
        if (p == g->left) {
            Node* u = g->right;
            if (u->color == RED) {
                p->color = BLACK;
                u->color = BLACK;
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
            Node* u = g->left;
            if (u->color == RED) {
                p->color = BLACK;
                u->color = BLACK;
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

    h->root->color = BLACK;

    out->first = x_original_new_node; // nó recém-alocado
    out->second = true;
}
```