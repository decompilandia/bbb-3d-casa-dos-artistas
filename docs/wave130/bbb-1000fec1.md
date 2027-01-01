## Relatório de Análise: `FUN_1000fec1` (Rotação de Árvore RB / Balanceamento)

### 1. Nome Provável
**`RBTree_RotateRight`** ou **`Tree_RotateRight`** (Rotação à Direita em Árvore Rubro-Negra ou AVL) **(inferência)**

> **Justificativa:** O código implementa o padrão clássico de rotação à direita em árvores binárias balanceadas (ex: Red-Black Tree). `param_1` é a raiz da árvore (ou sentinela), `param_2` é o nó `x` (pai do nó a subir). O nó `y` (`iVar1`) sobe no lugar de `x`.

---

### 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`this`) | `param_1` | `int` (ptr) | **Contexto da Árvore / Sentinela Raiz**. Aponta para estrutura que contém ponteiro para o nó raiz real em `offset +4`. |
| `EDX` / Stack | `param_2` | `int *` | **Nó `x` (Pivô)**. Nó que será rotacionado para baixo (direita). Deve ter filho esquerdo não-nulo. |

---

### 3. Globais e Estruturas (Offsets Inferidos)

#### Global
| Endereço | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_100fa998` | `g_NilNode` / `g_Sentinel` | `int` | **Nó Sentinela (NIL)**. Representa folhas nulas. Usado para checar `y->right != NIL`. |

#### Estrutura: `TreeContext` (apontada por `param_1`)
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0` | `int` | `?` | Desconhecido (não acessado). |
| `+4` | `int *` | `pRootNode` | Ponteiro para nó **Sentinela Raiz** (cujo `left` aponta para a raiz real da árvore). |

#### Estrutura: `TreeNode` (Nó da árvore, `param_2`, `iVar1`, `piVar2`)
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0` | `int *` | `pLeft` | Filho esquerdo. |
| `+4` | `int *` | `pParent` | Pai. |
| `+8` | `int *` | `pRight` | Filho direito. |
| `+C`... | ... | `data` | Dados do nó (chave, valor, cor, etc.) - **Não acessados nesta função**. |

> **Nota:** A árvore usa **Sentinela Raiz** (Header Node): `param_1+4` aponta para um nó especial cujo `pLeft` (offset 0) é a raiz real. A sentinela `g_NilNode` aponta para si mesma ou é apenas um marcador de fim.

---

### 4. Passo a Passo (Lógica da Rotação à Direita)

1.  **Identificar `y` (Filho Esquerdo de `x`):**
    `iVar1 = *param_2` → `y = x->pLeft`.
2.  **Mover subárvore direita de `y` (`beta`) para filho esquerdo de `x`:**
    `*param_2 = *(int *)(iVar1 + 8)` → `x->pLeft = y->pRight`.
3.  **Atualizar pai de `beta` (se `beta` não for NIL):**
    `if (y->pRight != g_NilNode) y->pRight->pParent = x;`
4.  **Linkar `y` ao pai de `x`:**
    `y->pParent = x->pParent` (`param_2[1]`).
5.  **Atualizar ponteiro do pai (ou raiz) para apontar para `y`:**
    *   Se `x` era filho esquerdo do pai (`x == parent->pLeft`): `parent->pLeft = y`.
    *   Senão se `x` era filho direito (`x == parent->pRight`): `parent->pRight = y`.
    *   **Caso Especial (Raiz):** Verifica se `x` era a raiz real comparando `param_2` com `TreeContext->pRootNode->pLeft` (acessado via `*(int *)(*(int *)(param_1 + 4) + 4)`). Se sim, atualiza `pRootNode->pLeft = y`.
6.  **Finalizar rotação:**
    `y->pRight = x` (`*(int **)(iVar1 + 8) = param_2`).
    `x->pParent = y` (`param_2[1] = iVar1`).

---

### 5. Chamadas Importantes
**Nenhuma chamada de função externa (`CALL`)**. Função puramente de manipulação de ponteiros (inline).

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Definições de estrutura (inferência baseada em offsets)
struct TreeNode {
    TreeNode* pLeft;   // +0
    TreeNode* pParent; // +4
    TreeNode* pRight;  // +8
    // ... dados ...
};

struct TreeContext {
    void*       unknown;      // +0
    TreeNode*   pRootSentinel; // +4  (Header node: pLeft = root, pParent = nil?, pRight = nil?)
};

// Global
extern TreeNode* g_NilNode; // DAT_100fa998

// Função Original: void __thiscall FUN_1000fec1(TreeContext* pTree, TreeNode* pX)
void RBTree_RotateRight(TreeContext* pTree, TreeNode* pX)
{
    // 1. y = left[x]
    TreeNode* pY = pX->pLeft;

    // 2. left[x] = right[y] (move beta para x)
    pX->pLeft = pY->pRight;

    // 3. Se beta não é NIL, parent[beta] = x
    if (pY->pRight != g_NilNode) {
        pY->pRight->pParent = pX;
    }

    // 4. parent[y] = parent[x]
    pY->pParent = pX->pParent;

    // 5. Atualizar pai (ou raiz) para apontar para y
    // Verifica se x era a raiz real: pTree->pRootSentinel->pLeft == pX
    // Nota: pTree->pRootSentinel está em pTree+4. O filho esquerdo da sentinela está em offset 0.
    TreeNode* pRootSentinel = pTree->pRootSentinel;
    
    if (pX == pRootSentinel->pLeft) { // *(int *)(*(int *)(param_1 + 4) + 4) -> pRootSentinel->pLeft
        // x era a raiz
        pRootSentinel->pLeft = pY;
    }
    else {
        TreeNode* pParent = pX->pParent;
        // Verifica se x era filho esquerdo ou direito
        if (pX == pParent->pLeft) { // piVar2[2] -> pParent->pLeft (offset 8? Não, offset 0 é Left)
            // CORREÇÃO OFFSET: piVar2 = pParent. 
            // param_2 == (int *)piVar2[2] -> pX == pParent[2] -> pParent->pRight? 
            // Wait: piVar2 = pParent. 
            // piVar2[2] = *(pParent + 8) = pParent->pRight.
            // *piVar2 = *(pParent + 0) = pParent->pLeft.
            
            // Código original:
            // if (param_2 == (int *)piVar2[2]) piVar2[2] = iVar1; else *piVar2 = iVar1;
            // Se pX == pParent->pRight -> pParent->pRight = pY
            // Senão -> pParent->pLeft = pY
        }
        
        // Reescrita lógica clara:
        if (pX == pParent->pRight) {
            pParent->pRight = pY;
        } else {
            pParent->pLeft = pY;
        }
    }

    // 6. right[y] = x
    pY->pRight = pX;

    // 7. parent[x] = y
    pX->pParent = pY;
}
```

---

### 7. Observações Finais
*   **Convenção de Chamada:** `__thiscall` (`ECX` = `pTree`, Stack/EDX = `pX`).
*   **Segurança:** Assume que `pX->pLeft != NIL` (pré-condição de rotação à direita).
*   **Sentinela Raiz:** O uso de `pTree->pRootSentinel->pLeft` para acessar a raiz real é padrão em implementações STL-like (ex: `std::_Tree` / `std::map`/`set`) e Blitz3D BBB3D.
*   **Offsets Pai/Filhos:** Confirmados: `0=Left`, `4=Parent`, `8=Right`.