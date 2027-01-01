## Relatório de Análise: `FUN_10002dcb` (Rotação à Esquerda em Árvore Binária)

### 1. Nome Provável
**`Tree_RotateLeft`** / **`AVL_RotateLeft`** / **`RB_RotateLeft`**  
*(Inferência: Implementação clássica de rotação à esquerda (*Left Rotation*) em árvore binária balanceada (AVM, Red-Black, Splay) ou lista encadeada com sentinela. Comum em engines Blitz3D para gerenciamento de entidades, octrees ou sistemas de renderização.)*

---

### 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`param_1`) | `pTree` | `TreeContext*` | Contexto da árvore (contém ponteiro para raiz e sentinela). |
| Stack `[+4]` (`param_2`) | `pNodeX` | `TreeNode*` | Nó **x** em torno do qual a rotação será realizada (pai original). |

---

### 3. Estruturas de Dados & Offsets (Inferidos)

#### **`TreeContext`** (Tamanho mínimo: 8 bytes)
| Offset | Tipo | Nome | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `void*` | `pVTable` / `reserved` | Ponteiro para vtable ou dado interno (não acessado aqui). |
| `+0x4` | `TreeNode**` | `ppRoot` | **Ponteiro para o ponteiro da raiz** da árvore. Permite atualizar a raiz global. |

#### **`TreeNode`** (Tamanho mínimo: 12 bytes / 0xC)
| Offset | Tipo | Nome | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `TreeNode*` | `pLeft` | Filho esquerdo (ou `prev` em lista). |
| `+0x4` | `TreeNode*` | `pParent` | Pai do nó. |
| `+0x8` | `TreeNode*` | `pRight` | Filho direito (ou `next` em lista). **Pivô da rotação.** |

#### **Variável Global**
| Endereço | Símbolo | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100FA6D8` | `g_pSentinel` | `TreeNode*` | **Nó Sentinela (NIL/Null Object)**. Representa folhas vazias. Evita checks de `NULL`. |

---

### 4. Passo a Passo da Lógica (Algoritmo de Rotação à Esquerda)

1.  **Identificar Pivô (y):** `pNodeY = pNodeX->pRight` (Offset `+8`).
2.  **Mover Subárvore Esquerda de y para Direita de x:**
    *   `pNodeX->pRight = pNodeY->pLeft`.
    *   Se `pNodeY->pLeft` não for Sentinela: `pNodeY->pLeft->pParent = pNodeX`.
3.  **Atualizar Pai de y:** `pNodeY->pParent = pNodeX->pParent`.
4.  **Reconectar y na Árvore (no lugar de x):**
    *   Se `pNodeX` era a **Raiz** (`*pTree->ppRoot == pNodeX`): `*pTree->ppRoot = pNodeY`.
    *   Senão, se `pNodeX` era **Filho Esquerdo** (`pNodeX == pParent->pLeft`): `pParent->pLeft = pNodeY`.
    *   Senão (era **Filho Direito**): `pParent->pRight = pNodeY`.
5.  **Finalizar Rotação:**
    *   `pNodeY->pLeft = pNodeX`.
    *   `pNodeX->pParent = pNodeY`.

---

### 5. Chamadas Importantes
*Nenhuma chamada de função externa (`CALL`) detectada.*  
Operação puramente de manipulação de ponteiros (inlining de rotação de árvore).

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Definições de tipos baseadas na análise (Inferência)
typedef struct TreeNode_s TreeNode;
typedef struct TreeContext_s TreeContext;

struct TreeNode_s {
    TreeNode* pLeft;   // +0x0
    TreeNode* pParent; // +0x4
    TreeNode* pRight;  // +0x8
};

struct TreeContext_s {
    void*       pVTable;   // +0x0 (Não usado nesta função)
    TreeNode**  ppRoot;    // +0x4 Ponteiro para o ponteiro da raiz
};

// Sentinela Global (Inferência: Endereço 0x100FA6D8)
extern TreeNode* g_pSentinel; 

// __thiscall: pTree em ECX, pNodeX na Stack
void __thiscall Tree_RotateLeft(TreeContext* pTree, TreeNode* pNodeX)
{
    // 1. y = x->right
    TreeNode* pNodeY = pNodeX->pRight;

    // 2. x->right = y->left (Move subárvore beta)
    pNodeX->pRight = pNodeY->pLeft;

    // 3. Se beta não é sentinela, beta->parent = x
    if (pNodeY->pLeft != g_pSentinel) {
        pNodeY->pLeft->pParent = pNodeX;
    }

    // 4. y->parent = x->parent
    pNodeY->pParent = pNodeX->pParent;

    // 5. Conecta y no pai de x (ou na raiz)
    // pTree->ppRoot aponta para a variável que guarda a raiz (ex: &g_Root)
    if (pNodeX == *pTree->ppRoot) {
        // x era a raiz
        *pTree->ppRoot = pNodeY;
    }
    else {
        TreeNode* pParent = pNodeX->pParent;
        // Verifica se x era filho esquerdo (offset 0) ou direito (offset 8/2)
        // Inferência: pParent->pLeft está em offset 0.
        if (pNodeX == pParent->pLeft) {
            pParent->pLeft = pNodeY;
        }
        else {
            // Filho direito (offset 0x8 ou índice 2)
            pParent->pRight = pNodeY;
        }
    }

    // 6. y->left = x
    pNodeY->pLeft = pNodeX;

    // 7. x->parent = y
    pNodeX->pParent = pNodeY;
}
```

---

### 7. Observações Finais
*   **Padrão Blitz3D:** O uso de **Sentinela (`g_pSentinel`)** em vez de `NULL` é característico do runtime Blitz3D (BBB3D) para simplificar lógica de árvores (AA Trees, Red-Black Trees usadas no culling/entidades).
*   **`ppRoot` (Duplo Ponteiro):** O contexto da árvore (`param_1 + 4`) guarda um `TreeNode**`, não um `TreeNode*`. Isso permite que a rotação atualize a raiz da árvore globalmente sem retornar valor.
*   **Offsets de Filho:** A lógica `if (pNodeX == pParent->pLeft) ... else pParent->pRight` confirma layout: `pLeft` em **+0**, `pRight` em **+8** (índice 2 no array de `int*`).
*   **Segurança:** A função assume que `pNodeX` e `pNodeX->pRight` **não são a sentinela** (pré-condição do caller).