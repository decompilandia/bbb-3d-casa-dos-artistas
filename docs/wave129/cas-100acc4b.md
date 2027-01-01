## Relatório de Análise: `FUN_100acc4b` (Rotação à Direita em Árvore Binária)

### 1. Nome Provável
**`Tree_RightRotate`** / **`RBTree_RotateRight`** / **`Node_RotateRight`**  
*(Inferência: Implementação padrão de rotação à direita em Árvore Rubro-Negra ou AVL, usada internamente pelo Blitz3D para gerenciamento de entidades/listas ordenadas).*

---

### 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`param_1`) | `pTree` / `this` | `TreeHeader*` | Ponteiro para o objeto gerenciador da árvore (contém ponteiro para o sentinela/cabeçalho). |
| `EDX` / Stack (`param_2`) | `pNodeX` | `TreeNode*` | Nó `x` em torno do qual a rotação à direita será realizada. |

> **Convenção de Chamada:** `__thiscall` (this em `ECX`, primeiro argumento em `EDX` ou pilha).

---

### 3. Análise Passo a Passo

1.  **Obter Filho Esquerdo (`y`)**  
    `piVar1 = *(int**)(param_2 + 8)` → `y = x->Left` (Offset `+8` é Filho Esquerdo).

2.  **Mover Subárvore Direita de `y` para Esquerda de `x`**  
    `*(int*)(param_2 + 8) = *piVar1` → `x->Left = y->Right` (Offset `+0` de `y` é Filho Direito).  
    Se `y->Right` não for o Sentinela (`DAT_101337a8`), atualiza o pai desse filho para `x`.

3.  **Ajustar Pai de `y`**  
    `piVar1[1] = *(int*)(param_2 + 4)` → `y->Parent = x->Parent` (Offset `+4` é Pai).

4.  **Conectar `y` no Lugar de `x` na Árvore**  
    *   **Caso Raiz:** Se `x` era a raiz (`x == pSentinel->Parent` no offset `+4` do cabeçalho), atualiza o ponteiro de raiz no cabeçalho para `y`.
    *   **Caso Filho Esquerdo:** Se `x` era filho esquerdo do pai (`x == pParent->Left` no offset `+0`), define `pParent->Left = y`.
    *   **Caso Filho Direito:** Caso contrário (`x == pParent->Right` no offset `+8`), define `pParent->Right = y`.

5.  **Finalizar Rotação**  
    `*piVar1 = param_2` → `y->Right = x`.  
    `*(int**)(param_2 + 4) = piVar1` → `x->Parent = y`.

---

### 4. Globais e Estruturas (Offsets)

#### Global: `DAT_101337a8`
*   **Nome Provável:** `g_pTreeSentinel` / `g_NilNode`
*   **Tipo:** `TreeNode*`
*   **Descrição:** Nó sentinela global (NIL) usado para representar folhas nulas e fim de lista. Comparado para checar nulidade (`*piVar1 != DAT_101337a8`).

#### Estrutura: `TreeNode` (Tamanho mínimo: 0xC / 12 bytes)
| Offset | Campo | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `pRight` | `TreeNode*` | **Filho Direito** (Inferência: escrito em `*piVar1 = param_2`). |
| `+0x4` | `pParent` | `TreeNode*` | **Pai** (Lido/escrito em `param_2+4`, `piVar1[1]`, `*piVar1+4`). |
| `+0x8` | `pLeft` | `TreeNode*` | **Filho Esquerdo** (Lido em `param_2+8`, escrito em `param_2+8`). |
| `+0xC` | ... | ... | Provavelmente cor (Red/Black), dados do usuário, etc. (Não acessado nesta função). |

#### Estrutura: `TreeHeader` (Pointado por `param_1 + 4`)
| Offset | Campo | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `pRight` | `TreeNode*` | (Não usado aqui). |
| `+0x4` | `pRoot` | `TreeNode*` | **Ponteiro para a Raiz da árvore** (Inferência: acessado via `*(int*)(param_1+4) + 4`). |
| `+0x8` | `pLeft` | `TreeNode*` | (Não usado aqui). |
> **Nota:** O cabeçalho (`param_1+4`) parece seguir o mesmo layout de `TreeNode` (Header Node), onde `pParent` (offset 4) armazena a raiz real da árvore.

---

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada no corpo da função.
*   Lógica puramente manipulativa de ponteiros (inline).

---

### 6. Pseudocódigo Limpo (C-style)

```c
// Definições de tipos (Inferidas)
typedef struct TreeNode_s TreeNode;
typedef struct TreeHeader_s TreeHeader;

struct TreeNode_s {
    TreeNode* pRight;   // +0x0
    TreeNode* pParent;  // +0x4
    TreeNode* pLeft;    // +0x8
    // char color;       // +0xC (provável)
    // void* pData;      // +0x10 (provável)
};

struct TreeHeader_s {
    TreeNode* pRight;   // +0x0 (Sentinela Header)
    TreeNode* pRoot;    // +0x4 (Raiz real armazenada no 'Parent' do header)
    TreeNode* pLeft;    // +0x8
};

extern TreeNode* g_pSentinel; // DAT_101337a8

// Rotação à Direita (Right Rotate)
// this (ECX) = pTreeHeaderWrapper (contém ponteiro para Header em +4)
// param_2 (EDX/Stack) = pX (Nó a rotacionar)
void __thiscall Tree_RightRotate(TreeHeader* pTreeWrapper, TreeNode* pX)
{
    TreeNode* pY = pX->pLeft;              // piVar1 = *(param_2 + 8)
    
    // 1. Move subárvore direita de Y para esquerda de X
    pX->pLeft = pY->pRight;                // *(param_2 + 8) = *piVar1
    if (pY->pRight != g_pSentinel) {       // *piVar1 != DAT_101337a8
        pY->pRight->pParent = pX;          // *(*piVar1 + 4) = param_2
    }

    // 2. Ajusta pai de Y
    pY->pParent = pX->pParent;             // piVar1[1] = *(param_2 + 4)

    // 3. Conecta Y no pai de X (ou na raiz)
    TreeNode* pHeader = *(TreeNode**)(pTreeWrapper + 4); // *(param_1 + 4)
    
    if (pX == pHeader->pRoot) {            // param_2 == *(*(param_1 + 4) + 4)
        pHeader->pRoot = pY;               // *(*(param_1 + 4) + 4) = piVar1
    }
    else {
        TreeNode* pParent = pX->pParent;   // piVar2 = *(param_2 + 4)
        if (pX == pParent->pLeft) {        // param_2 == *piVar2 (offset 0)
            pParent->pLeft = pY;           // *piVar2 = piVar1
        }
        else {
            pParent->pRight = pY;          // piVar2[2] = piVar1 (offset 8)
        }
    }

    // 4. Finaliza rotação: X vira filho direito de Y
    pY->pRight = pX;                       // *piVar1 = param_2
    pX->pParent = pY;                      // *(param_2 + 4) = piVar1
}
```