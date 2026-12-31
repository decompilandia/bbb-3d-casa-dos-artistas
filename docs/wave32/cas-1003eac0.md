# Relatório de tradução — `FUN_1003eac0`

## Nome provável
**Inserção em árvore rubro-negra / mapa ordenado** (`map`/`multimap`-like insert), com retorno de par `(iterador, inserido)` — **inferência**.

## Assinatura observada
```c
undefined4 *FUN_1003eac0(int *this, undefined4 *out_pair, undefined4 *value_in)
```

- `this` (`param_1`): objeto contêiner/árvore.
- `out_pair` (`param_2`): saída do par `(iterador, bool inserido)`.
- `value_in` (`param_3`): ponteiro para o valor/entrada a inserir; internamente tratado como `uVar3`.

## Estruturas e offsets observados

### Contêiner (`this`)
| Offset | Tipo observado | Uso |
|---|---:|---|
| `this[1]` | `int *` | ponteiro para nó-cabeçalho/sentinel da árvore |
| `this[2]` | `char` | flag de modo (inferência: permite duplicatas / multi) |
| `this[3]` | `int` | tamanho/quantidade de nós |

### Nó da árvore
| Offset em campos `int` | Bytes | Uso |
|---:|---:|---|
| `[0]` | 0 | filho esquerdo |
| `[1]` | 4 | pai |
| `[2]` | 8 | filho direito |
| `[3...]` | 12+ | dados armazenados (valor/chave) |
| `[4]` | 16 | ponteiro para chave textual do nó, ou `NULL` |
| `[5]` | 20 | tamanho/comprimento da chave textual |
| `[8]` | 32 | cor do nó: `0 = vermelho`, `1 = preto` — inferência |

### Cabeçalho (`this[1]`)
| Offset em campos `int` | Uso |
|---:|---|
| `[0]` | nó mais à esquerda (`leftmost`) |
| `[1]` | raiz da árvore (`root`) |
| `[2]` | nó mais à direita (`rightmost`) |
| `+4` bytes | acesso ao campo `[1]` do cabeçalho, ou seja, raiz |

### Global
| Símbodo | Uso |
|---|---|
| `DAT_1012baec` | nó sentinel/nil global (folhas e fim de travessia) |
| `DAT_10100444` | ponteiro padrão para chave vazia, usado quando `node[4] == NULL` |

## Chamadas importantes
- `FUN_1000322d(0, *(uVar3 + 8), nodeKey, node[5])`: comparador entre chave de entrada e chave do nó; retorno `< 0` indica que a chave de entrada é menor.
- `FUN_1000320b(...)`: chamada auxiliar de comparação/verificação; uso exato é **inferência**.
- `FUN_100405d0(parent, 0)`: aloca/cria novo nó da árvore.
- `FUN_10040900(node + 3, uVar3)`: copia/constrói os dados de entrada no nó.
- `FUN_100403f0(node)`: rotação à esquerda — inferência.
- `FUN_10040450(node)`: rotação à direita — inferência.
- `FUN_100404b0()`: chamada auxiliar sem argumentos visíveis; possivelmente predecessor/ajuste — inferência.
- `FUN_1003f3c0(&param_3, sentinel, parent, uVar3)`: helper de finalização/inserção no caso de chave não existente — inferência.
- `FUN_1005dfb0(&local_4, &param_3)`: chamada auxiliar quando a chave já existe / atualização — inferência.

## Passo a passo

1. Converte `param_3` para `uVar3`.
2. Obtém o cabeçalho em `piVar8 = this[1]`.
3. Obtém a raiz em `piVar9 = header[1]`.
4. Se a árvore não estiver vazia (`piVar9 != sentinel`), percorre da raiz até uma folha:
   - em cada nó, obtém a chave textual (`node[4]`, ou `DAT_10100444` se nula);
   - compara a chave de entrada com a chave do nó usando `FUN_1000322d`;
   - se a entrada for menor, segue pelo filho esquerdo; caso contrário, pelo filho direito.
5. Ao final da travessia, `piVar8` é o último nó visitado e `bVar10` indica se a entrada é menor que esse nó.

### Ramo A — `this[2] != 0` (inferência: modo que sempre insere)
6. Aloca novo nó com `FUN_100405d0(piVar8, 0)`.
7. Define filhos esquerdo/direito do novo nó como sentinel.
8. Copia os dados de entrada para o nó com `FUN_10040900(node + 3, uVar3)`.
9. Incrementa `this[3]`.
10. Decide o lado de inserção:
    - se `piVar8` for o cabeçalho, ou a travessia não terminou em sentinel, ou a comparação auxiliar for negativa, insere como filho esquerdo;
    - caso contrário, insere como filho direito.
11. Atualiza `leftmost`/`rightmost` do cabeçalho quando necessário.
12. Executa rebalanceamento rubro-negro:
    - sobe a partir do novo nó;
    - se o pai for preto, para;
    - se o tio for vermelho, recolora pai/tio de preto e avô de vermelho;
    - caso contrário, realiza rotações e recolorações;
    - repete até atingir a raiz.
13. Marca a raiz como preta.
14. Preenche `out_pair`: iterador = novo nó, inserido = `true`.
15. Retorna `out_pair`.

### Ramo B — `this[2] == 0` (inferência: inserção única / verificação de existência)
16. Guarda `local_4 = piVar8`.
17. Se a entrada for menor (`bVar10`):
    - se `piVar8` for o `leftmost`, vai direto para inserção;
    - caso contrário, chama `FUN_100404b0()` (inferência: ajuste/predecessor).
18. Chama `FUN_1000320b(uVar3)` para verificar existência/ordem.
19. Se o resultado for `>= 0` (inferência: chave já existe ou equivalente):
    - zera o byte baixo de `param_3`;
    - chama `FUN_1005dfb0(&local_4, &param_3)`;
    - retorna `out_pair` sem marcar inserção.
20. Caso contrário, chama `FUN_1003f3c0(&param_3, sentinel, piVar8, uVar3)` para inserir/obter iterador.
21. Preenche `out_pair`: iterador = `*puVar7`, inserido = `true`.
22. Retorna `out_pair`.

## Pseudocódigo limpo

```c
pair_iter_bool *insert_rbtree(container *self, pair_iter_bool *out, value *in) {
    node *parent = self->header;
    node *cur = self->header->root;
    bool less = true;

    if (cur != NIL) {
        do {
            parent = cur;
            char *key = cur->key_ptr ? cur->key_ptr : empty_key;
            int cmp = compare(0, in->key_at_8, key, cur->key_len);
            less = (cmp < 0);
            cur = less ? cur->left : cur->right;
        } while (cur != NIL);
    }

    if (self->allow_duplicates) { // inferência
        node *n = alloc_node(parent, 0);
        n->left = n->right = NIL;
        copy_value(n->value, in);
        self->size++;

        if (parent == self->header ||
            cur != NIL ||
            aux_compare(parent->value) < 0) { // inferência
            parent->left = n;
            if (parent == self->header) {
                self->header->leftmost = n;
                self->header->rightmost = n;
            } else if (parent == self->header->leftmost) {
                self->header->leftmost = n;
            }
        } else {
            parent->right = n;
            if (parent == self->header->rightmost) {
                self->header->rightmost = n;
            }
        }

        // rebalanceamento rubro-negro
        node *x = n;
        while (x != self->header->root) {
            node *p = x->parent;
            if (p->color != RED) break;

            node *g = p->parent;
            node *uncle = (p == g->left) ? g->right : g->left;

            if (p == g->left) {
                if (uncle->color == RED) {
                    p->color = BLACK;
                    uncle->color = BLACK;
                    g->color = RED;
                    x = g;
                } else {
                    if (x == p->right) {
                        left_rotate(p);
                        x = p;
                    }
                    x->parent->color = BLACK;
                    g->color = RED;
                    right_rotate(g);
                }
            } else {
                if (uncle->color == RED) {
                    p->color = BLACK;
                    uncle->color = BLACK;
                    g->color = RED;
                    x = g;
                } else {
                    if (x == p->left) {
                        right_rotate(p);
                        x = p;
                    }
                    x->parent->color = BLACK;
                    g->color = RED;
                    left_rotate(g);
                }
            }
        }

        self->header->root->color = BLACK;
        out->first = n;
        out->second = true;
        return out;
    }

    // modo único (inferência)
    node *hint_parent = parent;
    if (less) {
        if (parent == self->header->leftmost) {
            goto insert_new;
        }
        aux_predecessor(); // inferência
    }

    if (aux_exists(in) >= 0) { // inferência
        unsigned char inserted = 0;
        aux_update_or_erase(&hint_parent, &inserted);
        return out;
    }

insert_new:
    node **it = helper_insert(&in, NIL, parent, in); // inferência
    out->first = *it;
    out->second = true;
    return out;
}
```