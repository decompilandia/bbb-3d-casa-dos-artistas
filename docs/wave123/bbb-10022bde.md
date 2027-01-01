# Relatório de tradução — `FUN_10022bde`

## Nome provável
Rotação à esquerda em árvore binária de busca/árvore balanceada (inferência: provável `_M_left_rotate`/`LeftRotate` de uma árvore rubro-negra ou BST).

## Assinatura observada
```c
void __thiscall FUN_10022bde(int param_1, int param_2)
```
- `param_1` é o ponteiro `this` (objeto árvore/container).
- `param_2` é o nó `x` a ser rotacionado.
- Retorno: `void`.

## Parâmetros
| Parâmetro | Papel inferido |
|---|---|
| `param_1` (`this`) | Objeto contêiner da árvore. |
| `param_2` (`x`) | Nó cujo filho direito será promovido. |

## Estruturas e offsets observados
### Nó da árvore
| Offset | Campo inferido |
|---:|---|
| `+0` | Filho esquerdo (`left`) |
| `+4` | Pai (`parent`) |
| `+8` | Filho direito (`right`) |

### Objeto contêiner (`param_1`)
| Offset | Campo inferido |
|---:|---|
| `+4` | Ponteiro para nó cabeçalho/sentinel (`header`) |

### Nó cabeçalho/sentinel (`header`)
| Offset | Campo inferido |
|---:|---|
| `+4` | Raiz da árvore (`root`), armazenada como campo `parent` do cabeçalho |

## Global observada
| Símbolo | Papel inferido |
|---|---|
| `DAT_100fae38` | Nó sentinela/fim (`nil`/`end`), usado para testar ausência de filho esquerdo em `y`. |

## Passo a passo
1. Obtém `y = x->right` (`piVar1`).
2. Faz `x->right = y->left`.
3. Se `y->left` não for o sentinela `DAT_100fae38`, atualiza o pai desse filho para `x`.
4. Faz `y->parent = x->parent`.
5. Se `x` for a raiz da árvore (`x == header->parent/root`), atualiza a raiz para `y` (`header->parent = y`).
6. Caso contrário, obtém o pai de `x` (`p = x->parent`):
   - Se `x` for filho esquerdo de `p` (`x == p->left`), atualiza `p->left = y`.
   - Senão, atualiza `p->right = y`.
7. Faz `y->left = x`.
8. Faz `x->parent = y`.

## Chamadas importantes
Nenhuma chamada de função observada; a rotina opera apenas por leituras/escritas de memória.

## Pseudocódigo limpo
```c
// this = tree/container
void LeftRotate(Node* x) {
    Node* y = x->right;          // piVar1

    x->right = y->left;          // *(x + 8) = *(y + 0)

    if (y->left != SENTINEL) {   // DAT_100fae38
        y->left->parent = x;     // *(y->left + 4) = x
    }

    y->parent = x->parent;       // *(y + 4) = *(x + 4)

    Node* header = this->header;  // *(this + 4)
    Node* root   = header->parent;// *(header + 4)

    if (x == root) {
        header->parent = y;      // raiz passa a ser y
    } else {
        Node* p = x->parent;     // *(x + 4)
        if (x == p->left) {      // x == *(p + 0)
            p->left = y;
        } else {
            p->right = y;        // *(p + 8) = y
        }
    }

    y->left = x;                 // *(y + 0) = x
    x->parent = y;               // *(x + 4) = y
}
```