# Relatório de tradução — `FUN_1002c5bc`

## Nome provável
`RotacaoEsquerda` / `LeftRotate` em uma árvore binária balanceada (possivelmente rubro-negra) — **(inferência)**.

## Parâmetros
- `param_1` (`this`): objeto/container da árvore — **(inferência)**.
- `param_2`: nó sobre o qual a rotação à esquerda será aplicada — **(inferência)**.

## Estruturas e offsets observados
### Nó da árvore (`param_2`, `piVar1`)
| Offset | Uso observado | Interpretação provável |
|---|---|---|
| `+0` | `*piVar1`, `*piVar2` | filho esquerdo (`left`) |
| `+4` | `piVar1[1]`, `*(param_2 + 4)` | pai (`parent`) |
| `+8` | `*(param_2 + 8)`, `*piVar1` | filho direito (`right`) |

### Container / cabeçalho da árvore (`param_1`)
| Offset | Uso observado | Interpretação provável |
|---|---|---|
| `param_1 + 4` | `*(int *)(param_1 + 4)` | ponteiro para cabeçalho/estrutura interna da árvore — **(inferência)** |
| `cabeçalho + 4` | `*(int *)(*(int *)(param_1 + 4) + 4)` | ponteiro para a raiz da árvore (`root`) — **(inferência)** |

### Global
| Símbolo | Uso observado | Interpretação provável |
|---|---|---|
| `DAT_100faf78` | comparado com `*piVar1` | nó sentinela/`NIL` global — **(inferência)** |

## Passo a passo
1. Obtém o filho direito do nó `param_2` em `piVar1`.
2. Move o filho esquerdo de `piVar1` para ser o novo filho direito de `param_2`.
3. Se esse filho movido não for o sentinela global, atualiza seu pai para `param_2`.
4. Define o pai de `piVar1` como o antigo pai de `param_2`.
5. Se `param_2` era a raiz da árvore, atualiza a raiz para `piVar1`.
6. Caso contrário, atualiza o ponteiro do pai de `param_2`:
   - se `param_2` era filho esquerdo, substitui por `piVar1`;
   - senão, substitui o filho direito por `piVar1`.
7. Define `param_2` como filho esquerdo de `piVar1`.
8. Define `piVar1` como pai de `param_2`.

## Chamadas importantes
- Nenhuma chamada de função explícita no trecho analisado.

## Pseudocódigo limpo
```c
void LeftRotate(void *treeContainer, Node *x)
{
    Node *y = x->right;          // piVar1

    x->right = y->left;          // *(param_2 + 8) = *piVar1

    if (y->left != NIL_SENTINEL) // DAT_100faf78 (inferência)
    {
        y->left->parent = x;     // (*piVar1 + 4) = param_2
    }

    y->parent = x->parent;       // piVar1[1] = *(param_2 + 4)

    TreeHeader *header = treeContainer->header; // *(param_1 + 4) (inferência)
    Node **rootPtr = &header->root;            // header + 4 (inferência)

    if (x == *rootPtr)
    {
        *rootPtr = y;
    }
    else
    {
        Node *parent = x->parent;

        if (x == parent->left)
        {
            parent->left = y;
        }
        else
        {
            parent->right = y;
        }
    }

    y->left = x;                 // *piVar1 = param_2
    x->parent = y;               // *(param_2 + 4) = piVar1
}
```