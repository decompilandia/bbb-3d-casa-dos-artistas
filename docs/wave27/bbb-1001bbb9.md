# Relatório de tradução — `FUN_1001bbb9`

## Nome provável
**Remoção de nó em árvore rubro-negra (RB-tree erase/delete)** — inferência forte, com base na estrutura do nó, sentinel global, rotações e rebalanceamento por cor.

## Assinatura inferida
```c
// thiscall: ECX = árvore/container
void RBTree_Erase(void* tree, Node** outDeletedNode, Node* nodeToDelete);
```
- `tree` (`ECX`, salvo em `EBP-0x10`): objeto da árvore/container.
- `outDeletedNode` (`EBP+0x08`): ponteiro de saída que recebe o nó removido.
- `nodeToDelete` (`EBP+0x0C`): nó a ser removido.

## Visão geral
A função remove um nó de uma árvore binária de busca balanceada (rubro-negra). Ela:
1. Localiza o nó efetivamente desligado (`y`), que pode ser o próprio nó ou seu sucessor.
2. Transplanta o filho de substituição (`x`) na posição de `y`.
3. Atualiza ponteiros de pai, raiz e, quando necessário, mínimo/máximo da árvore.
4. Troca cores quando `y != z`.
5. Se o nó removido for preto, executa rebalanceamento com rotações.
6. Decrementa o contador da árvore e devolve o nó removido por `outDeletedNode`.

## Passo a passo
1. Chama rotinas auxiliares iniciais (`FUN_1007622c`, `FUN_1001c5fa`).
2. Salva `ECX` como `tree` em `EBP-0x10`.
3. Obtém `z = nodeToDelete` em `piVar9`.
4. Define `sentinel = DAT_100facec`.
5. Calcula `x` (filho de substituição) e `y` (nó a desligar):
   - Se `z->left == sentinel`, então `y = z`, `x = z->right`.
   - Caso contrário, se `z->right != sentinel`, desce pela subárvore direita até o mínimo; esse mínimo vira `y`, e `x = y->right`.
6. Chama `FUN_100694b4()` (inferência: entrada em seção crítica/lock).
7. Marca frame de exceção (`EBP-0x04 = 0`).
8. Se `y == z`:
   - Faz `x->parent = z->parent`.
   - Atualiza raiz (`header->parent`) ou o filho correspondente do pai de `z`.
   - Se `z` era o mínimo (`header->left == z`), recalcula o novo mínimo.
   - Se `z` era o máximo (`header->right == z`), recalcula o novo máximo.
9. Se `y != z`:
   - Move `y` para a posição de `z`.
   - Atualiza filhos e pais de `y`, `z->left`, `z->right`.
   - Atualiza raiz se `z` era raiz.
   - Troca as cores de `y` e `z`.
   - Define `y = z` para o rebalanceamento subsequente.
10. Se a cor do nó desligado for vermelha (`!= 1`), pula o rebalanceamento.
11. Caso seja preto, rebalanceia a partir de `x`:
    - Identifica se `x` é filho esquerdo ou direito.
    - Trata irmão vermelho com rotação e recoloração.
    - Trata casos em que os filhos do irmão são pretos.
    - Aplica rotações finais (`FUN_1001c3ba` / `FUN_1001c3fe`) e recolorações.
12. Limpeza final:
    - Restaura frame de exceção.
    - Chama `FUN_10069550()` e `FUN_10069565(...)`.
    - Decrementa `tree->count` (`tree+0x0C`).
    - Escreve o nó removido em `*outDeletedNode`.
    - Retorna.

## Globais e estruturas (offsets)

### Objeto da árvore (`tree`, `ECX`)
| Offset | Campo inferido |
|---|---|
| `+0x04` | Ponteiro para o nó-cabeçalho (`header`) |
| `+0x0C` | Contador de nós (`count`) |

### Nó-cabeçalho (`header`, em `tree+0x04`)
Layout reutiliza a estrutura de nó:
| Offset | Campo inferido |
|---|---|
| `+0x00` | Ponteiro para o mínimo (`leftmost`) |
| `+0x04` | Ponteiro para a raiz (`root`) |
| `+0x08` | Ponteiro para o máximo (`rightmost`) |
| `+0x10` | Cor do cabeçalho (preto) |

### Nó da árvore
| Offset | Campo inferido |
|---|---|
| `+0x00` | Filho esquerdo (`left`) |
| `+0x04` | Pai (`parent`) |
| `+0x08` | Filho direito (`right`) |
| `+0x10` | Cor (`0 = vermelho`, `1 = preto`, inferência) |

### Global
| Símbolo | Significado inferido |
|---|---|
| `DAT_100facec` | Nó sentinela/`NIL` global da árvore |

## Chamadas importantes
| Função | Papel inferido |
|---|---|
| `FUN_1007622c` | Prólogo/auxiliar de frame (inferência) |
| `FUN_10