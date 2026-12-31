# Relatório de tradução — `FUN_1003edd0`

## Nome provável
**Inserção em árvore binária de busca balanceada (red-black tree), equivalente a `std::_Tree::insert` / inserção em `std::map`/`std::set`** (inferência).

## Assinatura inferida
```c
Result* insert(Tree* this, Result* out, Value* value);
```
- `this` (`param_1`): estrutura da árvore.
- `out` (`param_2`): ponteiro para resultado do tipo par `(iterador, bool)` (inferência).
- `value` (`param_3`): ponteiro para o valor a inserir (inferência).
- Retorno: `out`.

## Passo a passo
1. Obtém a raiz a partir do nó-cabeçalho: `root = this->myhead->parent`.
2. Percorre a árvore comparando a chave do valor de entrada com a chave de cada nó.
   - A comparação usa a string da chave: `FUN_1000322d(0, value->keyPtr, node->keyPtr, node->keyLen)`.
   - Se o resultado for `< 0`, desce pela esquerda; caso contrário, pela direita.
   - `DAT_1012badc` é usado como sentinela/nil de fim de percurso (inferência).
3. Se `this->multi != 0` (permite duplicatas, inferência):
   - Aloca um novo nó com `FUN_100405d0(parent, 0)`.
   - Inicializa filhos esquerdo/direito com o sentinela.
   - Copia o valor de entrada para o nó com `FUN_10040a50(node + 3, value)`.
   - Incrementa `this->size`.
   - Liga o novo nó como filho esquerdo ou direito do pai, ajustando ponteiros do cabeçalho quando necessário.
   - Rebalanceia a árvore rubro-negra.
   - Marca a raiz como preta.
   - Preenche `out->first = novoNó` e `out->second = true`.
4. Se `this->multi == 0` (chaves únicas, inferência):
   - Trata caso de inserção à esquerda do menor nó.
   - Chama comparação auxiliar `FUN_1000320b(value)`.
   - Se resultado `>= 0`, considera duplicata/encontrado e chama `FUN_1005dfb0`.
   - Caso contrário, chama `FUN_1003fab0` para inserir e preenche `out`.

## Estruturas e offsets

### `Tree` (`param_1`, `int*`)
| Offset | Campo inferido | Uso |
|---|---|---|
| `+0` | alocador/outros | não usado diretamente aqui (inferência) |
| `+4` | `_Myhead` | nó-cabeçalho/sentinela |
| `+8` | `_Multi` (`char`) | `0` = único, `!=0` = múltiplo |
| `+12` | `_Mysize` | contador de nós |

### Nó (`int*`)
| Offset | Campo inferido | Uso |
|---|---|---|
| `+0` | `_Left` | filho esquerdo |
| `+4` | `_Parent` | pai |
| `+8` | `_Right` | filho direito |
| `+12` | valor[0] | copiado de `value` |
| `+16` | chave string (`char*`) | `node[4]` |
| `+20` | tamanho da chave (`int`) | `node[5]` |
| `+32` | cor (`int`) | `0` vermelho, `1` preto (inferência) |

### Cabeçalho (`this->myhead`)
| Offset | Campo inferido | Uso |
|---|---|---|
| `+0` | `_Left` / menor nó | `*(myhead)` |
| `+4` | `_Parent` / raiz | `myhead[1]` |
| `+8` | `_Right` / maior nó | `myhead[2]` |

### Globais
- `DAT_1012badc`: sentinela nil global (inferência).
- `DAT_10100444`: string vazia usada quando `node->keyPtr == NULL` (inferência).

## Chamadas importantes
- `FUN_1000322d`: comparação de strings/chaves; retorno `< 0` indica chave de entrada menor.
- `FUN_100405d0`: aloca/inicializa nó.
- `FUN_10040a50`: copia valor para o nó.
- `FUN_1000320b`: comparação auxiliar usada no caso de chave única.
- `FUN_100405f0`: auxiliar chamado no caso de inserção à esquerda do menor nó (semântica exata não determinada).
- `FUN_1005dfb0`: tratamento de duplicata/encontrado (semântica exata não determinada).
- `FUN_1003fab0`: inserção auxiliar no caso de chave única.
- `FUN_10040510`, `FUN_10040570`: rotações/rebalanceamento da árvore rubro-negra.

## Pseudocódigo limpo
```c
Result* insert(Tree* t, Result* out, Value* value) {
    Node* parent = t->myhead;
    Node* cur = parent->parent; // raiz
    bool goLeft = true;

    if (cur != NIL) {
        do {
            parent = cur;
            char* nodeKey = cur->keyPtr ? cur->keyPtr : emptyString;
            int cmp = compare(0, value->keyPtr, nodeKey, cur->keyLen);
            goLeft = (cmp < 0);
            cur = goLeft ? cur->left : cur->right;
        } while (cur != NIL);
    }

    if (t->multi) {
        Node* z = allocateNode(parent, 0);
        z->left = NIL;
        z->right = NIL;
        copyValue(z + 3, value);
        t->size++;

        if (parent == t->myhead || cur != NIL ||
            auxCompare(parent + 3) < 0) {
            parent->left = z;
            if (parent == t->myhead) {
                t->myhead->parent = z;
                t->myhead->right = z;
            } else if (parent == t->myhead->left) {
                t->myhead->left = z;
            }
        } else {
            parent->right = z;
            if (parent == t->myhead->right) {
                t->myhead->right = z;
            }
        }

        // rebalanceamento red-black
        Node* x = z;
        while (x != t->myhead->parent) {
            // casos padrão de rotação/recoloração
        }
        t->myhead->parent->color = BLACK;

        out->first = z;
        out->second = true;
        return out;
    }

    // chaves únicas
    Node* hintParent = parent;
    if (goLeft) {
        if (parent == t->myhead->left) {
            goto insert_new;
        }
        helperLeftCase();
    }

    if (auxCompare(value) >= 0) {
        // duplicata encontrada
        maskedValue = (Value*)((uintptr_t)value & ~0xFF);
        handleDuplicate(&hintParent, &maskedValue);
        return out;
    }

insert_new:
    Iterator* it = insertUnique(&value, cur, parent, value);
    out->first = *it;
    out->second = true;
    return out;
}
```