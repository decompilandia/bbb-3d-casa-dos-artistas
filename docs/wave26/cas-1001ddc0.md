## Relatório de Análise: Função de Remoção de Árvore Rubro-Negra (RB-Tree Delete)

### 1. Identificação da Função
*   **Nome Provável:** `RBTree_Remove` / `Tree_DeleteNode` / `Map_Erase`
*   **Convenção de Chamada:** `__thiscall` (Método de instância, `this` em `ECX`/`param_1`)
*   **Arquitetura:** x86 (32-bit), compilador MSVC (Blitz3D/BBB3D)

### 2. Parâmetros
| Reg/Stack | Nome Lógico | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (ECX) | `pTree` | `TreeContext*` | Contexto da árvore (contém ponteiro para Sentinel/Header e contador). |
| `param_2` | `ppRemovedNode` | `RBNode**` | **Saída:** Recebe o ponteiro para o nó removido (`param_3`) para liberação externa ou reaproveitamento. |
| `param_3` | `pNode` | `RBNode*` | Nó alvo a ser removido da árvore. |

### 3. Estruturas de Dados Inferidas (Offsets)

#### `SentinelNode` (Global `DAT_1012b63c` - "NIL" / Header)
*Usado como sentinela global e cabeçalho da árvore (armazena Root, Min, Max, Count).*
| Offset | Campo | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `pRoot` | `RBNode*` | Ponteiro para a raiz da árvore (filho esquerdo do sentinela). |
| `+0x04` | `pMax` | `RBNode*` | Ponteiro para o nó máximo (mais à direita / filho direito do sentinela). |
| `+0x08` | `pMin` | `RBNode*` | Ponteiro para o nó mínimo (mais à esquerda / pai do sentinela). |
| `+0x0C` | `nCount` | `int` | Contador de nós na árvore. |
| `+0x10` | `Color` | `int` | Cor do sentinela (sempre Preto/1). |

#### `TreeContext` (`param_1`)
| Offset | Campo | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x04` | `pSentinel` | `SentinelNode*` | Ponteiro para o sentinela global (`DAT_1012b63c`). |
| `+0x0C` | `nCount` | `int` | Cópia/espelho do contador (decrementado no final). |

#### `RBNode` (Nó da Árvore)
| Offset | Índice | Campo | Tipo | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `+0x00` | `[0]` | `pLeft` | `RBNode*` | Filho esquerdo. |
| `+0x04` | `[1]` | `pRight` | `RBNode*` | Filho direito. |
| `+0x08` | `[2]` | `pParent` | `RBNode*` | Pai. |
| `+0x0C` | `[3]` | `pValue` | `void*` | **(Inferido)** Dados/Valor do nó (não manipulado diretamente aqui, exceto cópia em `local_c[4]`). |
| `+0x10` | `[4]` | `Color` | `int` | **0 = Vermelho, 1 = Preto**. |

### 4. Globais e Chamadas Importantes
| Endereço / Símbolo | Nome Lógico | Função Presumida |
| :--- | :--- | :--- |
| `DAT_1012b63c` | `g_pSentinel` | Instância global do nó sentinela (NIL). |
| `FUN_1001f6a0` | `Tree_Lock` / `EnterCriticalSection` | Trava a árvore para thread-safety (início). |
| `FUN_1008cbab` | `Tree_UnlockPartial` / `ValidateIterator` | Chamada após encontrar sucessor/predecessor (meio). |
| `FUN_1008cc47` | `Tree_Unlock` / `LeaveCriticalSection` | Destrava a árvore (fim). |
| `FUN_1008cc5c` | `Node_Free` / `Destructor` | Libera memória do nó efetivamente removido (`local_c`). |

---

### 5. Passo a Passo do Algoritmo (Lógica de Remoção RB-Tree)

1.  **Trava & Setup:** Adquire trava (`FUN_1001f6a0`). Obtém sentinela via `pTree->pSentinel` (`DAT_1012b63c`).
2.  **Identificar Nó a Remover Fisicamente (`y` / `local_c`):**
    *   Se `pNode` tem **< 2 filhos** (esq ou dir é NIL): `y = pNode`.
    *   Se `pNode` tem **2 filhos**: `y = Sucessor(pNode)` (mínimo da subárvore direita). Código busca `*piVar5` (Right) e desce à esquerda (`*piVar8`) até NIL.
3.  **Identificar Filho Substituto (`x` / `piVar9`):** Filho não-NIL de `y` (esquerdo se houver, senão direito). Pode ser NIL.
4.  **Remoção Física (Splice `y`):**
    *   Liga `x->Parent = y->Parent`.
    *   Atualiza ponteiro do pai de `y` (ou Root no Sentinel) para apontar para `x`.
    *   **Atualiza Min/Max no Sentinel:** Se `y` era `pMin` (Sentinel->Parent) ou `pMax` (Sentinel->Right), recalcula novo Min/Max (sucessor/predecessor de `y`).
5.  **Cópia Lógica (Se `y != pNode`):**
    *   Copia dados/cor de `y` para `pNode` (`local_c = pNode` no final).
    *   Ajusta ponteiros dos filhos e pai de `pNode` para apontarem para `pNode` (que agora ocupa lugar de `y`).
    *   Atualiza Root/Min/Max no Sentinel se apontavam para `y`.
6.  **Fixup (Reequilíbrio) - Apenas se `y` era PRETO (`y->Color == 1`):**
    *   Inicia em `x` (filho que subiu).
    *   Loop enquanto `x != Root` E `x->Color == PRETO (1)`:
        *   Identifica irmão `w` de `x`.
        *   **Caso 1: Irmão Vermelho** -> Rotaciona pai, recolore, novo irmão.
        *   **Caso 2: Irmão Preto, Filhos Pretos** -> Recolore irmão p/ Vermelho, sobe `x` p/ Pai.
        *   **Caso 3: Irmão Preto, Filho Externo Vermelho** -> Rotaciona pai, recolore, **FIM**.
        *   **Caso 4: Irmão Preto, Filho Interno Vermelho** -> Rotaciona irmão, recolore, vira Caso 3.
    *   Final: `x->Color = PRETO (1)`.
7.  **Finalização:** Destrava (`FUN_1008cc47`). Libera nó físico `y` (`FUN_1008cc5c`). Decrementa contadores. Retorna nó lógico removido em `param_2`.

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Definições de Tipos (Inferidas)
typedef struct _SentinelNode {
    RBNode* pRoot;      // +0x00
    RBNode* pMax;       // +0x04
    RBNode* pMin;       // +0x08
    int     nCount;     // +0x0C
    int     Color;      // +0x10 (Sempre 1/Preto)
} SentinelNode;

typedef struct _TreeContext {
    void*       pUnk0;          // +0x00
    SentinelNode* pSentinel;    // +0x04 (== &g_Sentinel)
    void*       pUnk2;          // +0x08
    int         nCount;         // +0x0C
} TreeContext;

typedef struct _RBNode {
    RBNode* pLeft;      // +0x00 [0]
    RBNode* pRight;     // +0x04 [1]
    RBNode* pParent;    // +0x08 [2]
    void*   pValue;     // +0x0C [3] (Inferido)
    int     Color;      // +0x10 [4] (0=Red, 1=Black)
} RBNode;

// Global
extern SentinelNode g_Sentinel; // DAT_10012b63c

// Helpers de Rotação (Inlinados no original)
void __fastcall RotateRight(TreeContext* pTree, RBNode* pParent);
void __fastcall RotateLeft(TreeContext* pTree, RBNode* pParent);

// ---------------------------------------------------------

void __thiscall RBTree_Remove(TreeContext* pTree, RBNode** ppRemovedNode, RBNode* pNode)
{
    SentinelNode* pNil = pTree->pSentinel; // DAT_10012b63c
    RBNode* y = pNode;          // Nó a ser fisicamente removido (spliced out)
    RBNode* x;                  // Filho de y que sobe
    RBNode* yParent;

    Tree_Lock(pTree); // FUN_1001f6a0

    // --- 1. Encontrar 'y' (nó com <= 1 filho) ---
    if (pNode->pLeft == pNil || pNode->pRight == pNil) {
        y = pNode;
    } else {
        // Sucessor: Mínimo da subárvore direita
        y = pNode->pRight;
        while (y->pLeft != pNil) y = y->pLeft;
    }

    Tree_UnlockPartial(pTree); // FUN_1001cbab (Libera trava temporária? Ou validação)

    // --- 2. 'x' é o filho não-NIL de y (ou NIL) ---
    x = (y->pLeft != pNil) ? y->pLeft : y->pRight;
    x->pParent = y->pParent; // Seguro mesmo se x == pNil (sentinel tem parent)

    // --- 3. Remover 'y' da cadeia (Splice) ---
    if (y->pParent == pNil) { // y era Root
        pNil->pRoot = x;
    } else if (y == y->pParent->pLeft) {
        y->pParent->pLeft = x;
    } else {
        y->pParent->pRight = x;
    }

    // --- 4. Atualizar Min/Max no Sentinel se necessário ---
    // Max está em pNil->pRight (offset 4), Min em pNil->pParent (offset 8)
    if (pNil->pMax == y) {
        // Novo Max: Predecessor de y (máx da esq) ou Pai se não tem esq
        pNil->pMax = (y->pLeft != pNil) ? Tree_GetMax(y->pLeft) : y->pParent;
    }
    if (pNil->pMin == y) {
        // Novo Min: Sucessor de y (mín da dir) ou Pai se não tem dir
        pNil->pMin = (y->pRight != pNil) ? Tree_GetMin(y->pRight) : y->pParent;
    }

    // --- 5. Se y != pNode, copiar dados de y para pNode (Swap Lógico) ---
    RBNode* pPhysicallyRemoved = y;
    if (y != pNode) {
        // Copia cor e valor (offset 0x10 e 0x0C)
        pNode->Color = y->Color;
        pNode->pValue = y->pValue; // Inferido

        // Religa filhos de pNode para apontar para pNode (já apontam, mas pai dos filhos muda)
        if (pNode->pLeft != pNil) pNode->pLeft->pParent = pNode;
        if (pNode->pRight != pNil) pNode->pRight->pParent = pNode;

        // Religa pai de pNode
        if (pNode->pParent == pNil) pNil->pRoot = pNode;
        else if (pNode == pNode->pParent->pLeft) pNode->pParent->pLeft = pNode;
        else pNode->pParent->pRight = pNode;

        // Atualiza Min/Max se apontavam para y
        if (pNil->pMax == y) pNil->pMax = pNode;
        if (pNil->pMin == y) pNil->pMin = pNode;
        
        pPhysicallyRemoved = pNode; // O nó liberado no final será 'y' (local_c), mas a lógica original faz 'local_c = param_3' no final.
        // Correção: Original faz 'local_c = param_3' no bloco else (y != z). O nó liberado é 'y' (guardado em local_c inicialmente).
    }

    // --- 6. RB-Delete-Fixup (Se y era Preto) ---
    if (y->Color == BLACK) { // 1 == Black
        RBNode* w; // Irmão
        while (x != pNil->pRoot && x->Color == BLACK) {
            if (x == x->pParent->pLeft) {
                w = x->pParent->pRight;
                // Caso 1: Irmão Vermelho
                if (w->Color == RED) {
                    w->Color = BLACK;
                    x->pParent->Color = RED;
                    RotateLeft(pTree, x->pParent);
                    w = x->pParent->pRight;
                }
                // Caso 2: Filhos do irmão Pretos
                if (w->pLeft->Color == BLACK && w->pRight->Color == BLACK) {
                    w->Color = RED;
                    x = x->pParent;
                } else {
                    // Caso 3: Filho externo (dir) Vermelho
                    if (w->pRight->Color == BLACK) {
                        w->pLeft->Color = BLACK;
                        w->Color = RED;
                        RotateRight(pTree, w);
                        w = x->pParent->pRight;
                    }
                    // Caso 4 (ou 3 direto)
                    w->Color = x->pParent->Color;
                    x->pParent->Color = BLACK;
                    w->pRight->Color = BLACK;
                    RotateLeft(pTree, x->pParent);
                    x = pNil->pRoot; // Força saída do loop
                }
            } else { // Espelhado (x é filho direito)
                w = x->pParent->pLeft;
                if (w->Color == RED) {
                    w->Color = BLACK;
                    x->pParent->Color = RED;
                    RotateRight(pTree, x->pParent);
                    w = x->pParent->pLeft;
                }
                if (w->pRight->Color == BLACK && w->pLeft->Color == BLACK) {
                    w->Color = RED;
                    x = x->pParent;
                } else {
                    if (w->pLeft->Color == BLACK) {
                        w->pRight->Color = BLACK;
                        w->Color = RED;
                        RotateLeft(pTree, w);
                        w = x->pParent->pLeft;
                    }
                    w->Color = x->pParent->Color;
                    x->pParent->Color = BLACK;
                    w->pLeft->Color = BLACK;
                    RotateRight(pTree, x->pParent);
                    x = pNil->pRoot;
                }
            }
        }
        x->Color = BLACK;
    }

    // --- 7. Finalização ---
    Tree_Unlock(pTree); // FUN_1008cc47
    Node_Free(pPhysicallyRemoved); // FUN_1008cc5c (Libera 'y' original, guardado em local_c)
    
    pTree->nCount--;
    pNil->nCount--;

    *ppRemovedNode = pNode; // Retorna o nó lógico removido (para o caller dar free no valor/key se necessário)
    return;
}
```

### 7. Notas Finais e Inferências
*   **(Inferência)** A estrutura `TreeContext` parece ser um wrapper fino sobre o `SentinelNode` global, possivelmente para suportar múltiplas instâncias de árvore compartilhando o mesmo sentinela estático ou para thread-local storage.
*   **(Inferência)** O campo `pValue` (offset `0x0C` / índice `[3]`) em `RBNode` não é manipulado logicamente (comparação/chave), apenas copiado durante o swap `y != pNode`. A destruição do valor contido é responsabilidade do caller via `ppRemovedNode`.
*   **(Inferência)** `FUN_1008cbab` (chamado após achar sucessor) sugere uma arquitetura de "Iteradores" ou validação de estado, comum em engines scriptáveis (Blitz3D) onde a árvore pode ser modificada por scripts.
*   **(Inferência)** As rotações (`RotateLeft`/`RotateRight`) são inlinadas no assembly original (`puVar6`/`puVar7` manipulando offsets `0, 4, 8, 10, 14` correspondendo a Left, Right, Parent, Color, Parent->ChildLink). O pseudocódigo acima abstrai essas chamadas.