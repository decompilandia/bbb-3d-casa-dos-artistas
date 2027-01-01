## Relatório de Análise: `FUN_1002aafc` (Blitz3D / BBB3D)

### 1. Identificação e Assinatura
| Item | Detalhe |
| :--- | :--- |
| **Nome Provável** | `Tree_RotateRight` / `SplayTree_RotateRight` / `RBTree_RotateRight` (Rotação à Direita em Árvore Binária) |
| **Convenção** | `__thiscall` (Método de instância, `this` em `ECX`/`param_1`) |
| **Endereço** | `0x1002AAF0` (inferido do nome `FUN_1002aafc`) |
| **Retorno** | `void` |

### 2. Parâmetros
| Reg/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (ECX) | `pTree` / `this` | `TreeRoot*` | Ponteiro para a estrutura raiz/controladora da árvore (contém ponteiro para nó sentinela `nil`). |
| `param_2` | `pNodeY` | `TreeNode*` | Nó **Y** (pai) em torno do qual a rotação à direita ocorre. O filho esquerdo de Y (`X`) sobe no lugar de Y. |

---

### 3. Estruturas de Dados Inferidas (Offsets)

#### `TreeRoot` (Estrutura apontada por `param_1`)
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `int` | `field_0` | Desconhecido (não acessado nesta função). |
| `+0x4` | `TreeNode*` | `pSentinel` | Ponteiro para o **Nó Sentinela (NIL)**. Usado para representar folhas nulas de forma unificada. |

#### `TreeNode` (Estrutura dos nós, `param_2`, `piVar1`, `piVar2`)
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `TreeNode*` | `pLeft` | Filho esquerdo. |
| `+0x4` | `TreeNode*` | `pParent` | Pai. |
| `+0x8` | `TreeNode*` | `pRight` | Filho direito. |
| `+0xC` | `int` | `field_C` | Dados do nó / Cor / Chave (não acessado aqui, apenas preservado via `piVar1[1]`). |

#### Variável Global
| Endereço | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_100faf24` | `g_pGlobalSentinel` | `TreeNode*` | Instância global do nó sentinela (NIL). Provavelmente idêntico a `pTree->pSentinel`. |

---

### 4. Análise Passo a Passo (Lógica da Rotação à Direita)

A função implementa a **Rotação à Direita (Right Rotate)** padrão de Árvores Binárias Balanceadas (AVL, Red-Black, Splay).

**Contexto:** `param_2` é o nó **Y**. `piVar1` (`Y->pLeft`) é o nó **X**.
Objetivo: **X** torna-se pai de **Y**. A subárvore direita de **X** (`beta`) torna-se filho esquerdo de **Y**.

1.  **Identificar X (Filho Esquerdo de Y)**
    *   `piVar1 = *(int **)(param_2 + 8);` → `X = Y->pLeft` (Offset `+0x8` é `pLeft` nesta convenção? **Correção**: Ver offsets abaixo).
    *   *Correção de Offsets baseada no código*:
        *   `param_2 + 8` → `piVar1` (X). Logo **Offset `+0x8` = `pLeft`**.
        *   `param_2 + 4` → `piVar2` (Parent de Y). Logo **Offset `+0x4` = `pParent`**.
        *   `*piVar1` (Offset `+0x0` de X) → `pRight` de X (subárvore `beta`).
        *   `piVar1 + 1` (Offset `+0x4` de X) → `pParent` de X.
        *   `piVar1[2]` (Offset `+0x8` de X) → `pLeft` de X? Não usado diretamente.
        *   `piVar2` (Parent de Y) acessa `*piVar2` (Offset `+0x0` = `pLeft` do Pai) e `piVar2[2]` (Offset `+0x8` = `pRight` do Pai).

    **Mapa de Offsets Confirmado para `TreeNode`:**
    *   `+0x0`: `pLeft`
    *   `+0x4`: `pParent`
    *   `+0x8`: `pRight`
    *   `+0xC`: `Data/Color`

2.  **Mover Subárvore Beta (Filho Direito de X) para Filho Esquerdo de Y**
    *   `*(int *)(param_2 + 8) = *piVar1;` → `Y->pLeft = X->pRight` (Beta).
    *   `if (*piVar1 != Sentinel) (*piVar1 + 4) = param_2;` → Se Beta não for NIL, `Beta->pParent = Y`.

3.  **Ajustar Pai de X para ser o antigo Pai de Y**
    *   `piVar1[1] = *(int *)(param_2 + 4);` → `X->pParent = Y->pParent`.

4.  **Conectar X no lugar de Y na árvore (atualizar Pai de Y ou Raiz)**
    *   `if (param_2 == *(int *)(*(int *)(param_1 + 4) + 4))` → **Verifica se Y é a Raiz real**.
        *   `*(int *)(param_1 + 4)` = `pTree->pSentinel`.
        *   `*(int *)(pSentinel + 4)` = `pSentinel->pParent` = **Ponteiro para a Raiz da árvore** (Padrão Sentinela: `nil->parent = root`).
        *   Se verdadeiro: `*(int **)(pSentinel + 4) = piVar1;` → `Root = X`.
    *   `else` (Y não é raiz): Atualiza o filho do Pai de Y (`piVar2`) que apontava para Y.
        *   `piVar2 = *(int **)(param_2 + 4);` → `Parent = Y->pParent`.
        *   `if (param_2 == *piVar2)` → `if (Y == Parent->pLeft)` → `Parent->pLeft = X;`
        *   `else` → `Parent->pRight = X;` (Offset `+0x8` = `pRight`).

5.  **Finalizar Ligações Y <-> X**
    *   `*piVar1 = param_2;` → `X->pLeft = Y` (Wait. `*piVar1` é Offset `+0x0` = `pLeft`. Mas na rotação à direita, X sobe, Y desce para a **direita** de X).
    *   **Conflito Detectado:** `*piVar1 = param_2` escreve em `X->pLeft`. Mas a rotação à direita exige `X->pRight = Y`.
    *   **Reavaliação dos Offsets:**
        *   Se `*piVar1` (Offset 0) é `pRight` de X?
        *   Passo 1: `*(param_2 + 8) = *piVar1`. Y offset 8 recebe X offset 0. Y offset 8 = `pLeft`. Logo X offset 0 = `pRight`. **Correto.**
        *   Passo 5: `*piVar1 = param_2`. X offset 0 = Y. Logo `X->pRight = Y`. **Correto.**
        *   Passo 6: `*(param_2 + 4) = piVar1`. Y offset 4 (`pParent`) = X. **Correto.**

    **Estrutura `TreeNode` Final Confirmada:**
    *   `+0x0`: `pRight`
    *   `+0x4`: `pParent`
    *   `+0x8`: `pLeft`
    *   `+0xC`: `Data`

---

### 5. Chamadas Importantes / Dependências
*   **Nenhuma chamada de função externa** (`CALL`). Função "leaf" (folha), puramente manipulativa de ponteiros.
*   Acesso à global `DAT_100faf24` (Sentinela Global) para checagem de NIL.
*   Acesso à sentinela da instância via `pTree + 4` para obter a Raiz (`pSentinel->pParent`).

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Estruturas Inferidas
struct TreeNode {
    TreeNode* pRight;   // +0x0
    TreeNode* pParent;  // +0x4
    TreeNode* pLeft;    // +0x8
    int       data;     // +0xC (Cor, Chave, etc.)
};

struct TreeRoot {
    int       field_0;      // +0x0
    TreeNode* pSentinel;    // +0x4 (Nó NIL sentinela)
};

// Global
extern TreeNode* g_pGlobalSentinel; // DAT_100faf24

// Função: Rotação à Direita (Right Rotate)
// thiscall: ECX = pTree, Stack[0] = pNodeY
void __thiscall Tree_RotateRight(TreeRoot* pTree, TreeNode* pNodeY)
{
    // 1. X = Filho Esquerdo de Y
    TreeNode* pNodeX = pNodeY->pLeft;          // Offset +0x8

    // 2. Beta = Filho Direito de X (vai virar Filho Esquerdo de Y)
    TreeNode* pSubTreeBeta = pNodeX->pRight;   // Offset +0x0

    // 3. Y->pLeft = Beta
    pNodeY->pLeft = pSubTreeBeta;              // Offset +0x8

    // 4. Se Beta não é NIL, Beta->pParent = Y
    if (pSubTreeBeta != g_pGlobalSentinel) {   // Checa sentinela global
        pSubTreeBeta->pParent = pNodeY;        // Offset +0x4
    }

    // 5. X->pParent = Y->pParent
    pNodeX->pParent = pNodeY->pParent;         // Offset +0x4

    // 6. Conectar X no pai de Y (ou na Raiz)
    TreeNode* pParentY = pNodeY->pParent;
    
    // A Raiz da árvore é guardada em pSentinel->pParent
    TreeNode* pSentinel = pTree->pSentinel;    // Offset +0x4
    TreeNode* pRoot = pSentinel->pParent;      // Offset +0x4 da sentinela

    if (pNodeY == pRoot) {
        // Y era a raiz: X torna-se nova raiz
        pSentinel->pParent = pNodeX;
    } else {
        // Y não era raiz: atualizar ponteiro do pai (pLeft ou pRight)
        if (pNodeY == pParentY->pLeft) {       // Offset +0x8 (pLeft do pai)
            pParentY->pLeft = pNodeX;
        } else {
            pParentY->pRight = pNodeX;         // Offset +0x0 (pRight do pai)
        }
    }

    // 7. Finalizar rotação: X->pRight = Y; Y->pParent = X
    pNodeX->pRight = pNodeY;                   // Offset +0x0
    pNodeY->pParent = pNodeX;                  // Offset +0x4
}
```

---

### 7. Observações Finais
*   **Padrão Sentinela:** O uso de `pSentinel->pParent` para armazenar a `Root` é uma otimização clássica de Red-Black Trees (ex: implementação do livro *Introduction to Algorithms* - CLRS) para evitar checks de `NULL` constantes.
*   **Dupla Checagem Sentinela:** O código checa `pSubTreeBeta != g_pGlobalSentinel` (global) em vez de `pTree->pSentinel`. Em engines single-threaded/single-tree, geralmente apontam para o mesmo endereço.
*   **Offsets Invertidos:** Note que `pRight` está em `+0x0` e `pLeft` em `+0x8`. Isso é incomum (geralmente `Left` vem primeiro), mas consistente com o assembly apresentado.