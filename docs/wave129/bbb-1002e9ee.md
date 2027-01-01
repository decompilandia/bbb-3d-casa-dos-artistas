# Relatório de Análise: `FUN_1002e9ee` (Rotação de Árvore AVL/Red-Black - Inserção/Remoção)

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x1002E9EE`
*   **Convenção:** `__thiscall` (Método de classe C++, `this` em `ECX`/`param_1`)
*   **Assinatura Reconstruída:**
    ```cpp
    void __thiscall Tree::RotateRightLeft(Node *this, Node **ppNodeRef); // (inferência)
    ```
*   **Nome Provável:** `RotateRight` ou `RotateLeft` (provavelmente **Rotação Simples à Direita** ou parte de **Rotação Dupla**).
    *   *Análise:* O código move `param_2` (nó pai/referência) para baixo e `iVar1` (filho esquerdo de `param_2`) para cima. Ajusta ponteiros de pai (`+4`), filho esquerdo (`+0`/`+8`?) e filho direito. A lógica `if (param_2 == *(int **)(*(int *)(param_1 + 4) + 4))` verifica se o nó era filho esquerdo ou direito do pai. A estrutura de offsets sugere **Rotação à Direita (Right Rotation)** onde `iVar1` é o filho esquerdo (`Left Child`).

## 2. Parâmetros
| Reg/Stack | Nome Original | Tipo Reconstruído | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `this` | `Tree *` / `TreeRoot *` | Ponteiro para a estrutura raiz/controladora da árvore (contém ponteiro para nó sentinela/raiz em `+4`). |
| `Stack` / `param_2` | `ppNodeRef` | `Node **` | **Ponteiro para o ponteiro** que referencia o nó a ser rotacionado (ex: campo `left` do pai, ou `root` da árvore). Permite atualizar a referência do pai/sentinela. |

## 3. Globais e Estruturas (Offsets Inferidos)

### Global
*   **`DAT_100fb0b0`** (Offset `0x100FB0B0`): **Nó Sentinela (Nil/Null Node)**.
    *   Usado em `*(int *)(iVar1 + 8) != DAT_100fb0b0` para checar se filho direito existe (não é nulo).

### Estrutura `Node` (Tamanho mínimo: 0xC / 12 bytes)
| Offset | Tipo | Nome Provável | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0` | `Node *` | `pLeft` / `pChild[0]` | `iVar1 = *param_2` (Lê filho esquerdo do nó alvo). `*param_2 = *(int *)(iVar1 + 8)` (Atualiza filho esquerdo do alvo para ser o filho direito do novo pai). |
| `+4` | `Node *` | `pParent` | `*(int *)(iVar1 + 4) = param_2[1]` (Define pai do novo pai). `*(int **)(*(int *)(iVar1 + 8) + 4) = param_2` (Atualiza pai do filho direito do novo pai). `param_2[1] = iVar1` (Atualiza pai do nó alvo). |
| `+8` | `Node *` | `pRight` / `pChild[1]` | `*(int *)(iVar1 + 8)` (Acessa filho direito do novo pai). `*(int **)(iVar1 + 8) = param_2` (Define nó alvo como filho direito do novo pai). |

### Estrutura `Tree` / `TreeRoot` (em `param_1`)
| Offset | Tipo | Nome Provável | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+4` | `Node *` | `pSentinel` / `pRootWrapper` | `*(int *)(param_1 + 4)` acessa a sentinela. `*(int *)(*(int *)(param_1 + 4) + 4)` acessa o campo `pParent` da sentinela (que aponta para a **Raiz Real** da árvore). |

## 4. Passo a Passo (Lógica da Rotação à Direita)

1.  **Identificar Nós:**
    *   `pTarget` = `*param_2` (Nó que descerá - Nó "Pai" na rotação).
    *   `pNewParent` = `pTarget->pLeft` (Nó que subirá - Filho Esquerdo). Salvo em `iVar1`.
2.  **Transferir Subárvore Direita do Novo Pai (`pNewParent->pRight`):**
    *   `pTarget->pLeft = pNewParent->pRight`.
    *   Se `pNewParent->pRight` não for Sentinela (`DAT_100fb0b0`): Define pai desse filho como `pTarget`.
3.  **Ajustar Pai do Novo Pai (`pNewParent->pParent`):**
    *   `pNewParent->pParent = pTarget->pParent` (Copia pai do alvo).
4.  **Atualizar Referência do Pai/Avô (O "Gancho"):**
    *   **Caso Raiz:** Se `param_2` aponta para o campo `pParent` da Sentinela (ou seja, `pTarget` era a Raiz): Atualiza `Sentinel->pParent` (Raiz) para `pNewParent`.
    *   **Caso Filho Esquerdo:** Se `pTarget` era filho esquerdo do pai (`pTarget == pParent->pLeft`): Atualiza `pParent->pLeft = pNewParent`.
    *   **Caso Filho Direito:** Senão (`pTarget == pParent->pRight`): Atualiza `pParent->pRight = pNewParent`.
5.  **Finalizar Ligações da Rotação:**
    *   `pNewParent->pRight = pTarget` (Alvo vira filho direito do novo pai).
    *   `pTarget->pParent = pNewParent` (Atualiza pai do alvo).

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada. Função puramente manipuladora de ponteiros (inline assembly style).

## 6. Pseudocódigo Limpo (C++ Reconstruído)

```cpp
// Estruturas Inferidas (inferência)
struct Node {
    Node* pLeft;      // +0
    Node* pParent;    // +4
    Node* pRight;     // +8
    // ... dados do nó (chave, valor, cor, etc.)
};

struct Tree {
    // ... outros campos ...
    Node* pSentinel;  // +4 (Aponta para nó sentinela global DAT_100fb0b0)
    // ...
};

// Global Sentinela (inferência)
extern Node* g_pSentinel; // DAT_100fb0b0

// Rotação Simples à Direita (Right Rotate)
// ppNodeRef: Endereço do ponteiro que aponta para o nó alvo (ex: &parent->pLeft, &parent->pRight, ou &Sentinel->pParent)
void __thiscall Tree::RotateRight(Tree* this, Node** ppNodeRef) {
    Node* pTarget = *ppNodeRef;       // Nó que vai descer (param_2[0] via deref)
    Node* pNewParent = pTarget->pLeft; // Nó que vai subir (iVar1 = *param_2)

    // 1. Move subárvore direita do pNewParent para esquerda do pTarget
    pTarget->pLeft = pNewParent->pRight;
    
    if (pNewParent->pRight != g_pSentinel) { // *(int *)(iVar1 + 8) != DAT_100fb0b0
        pNewParent->pRight->pParent = pTarget; // *(int **)(*(int *)(iVar1 + 8) + 4) = param_2
    }

    // 2. Ajusta pai do pNewParent para ser o pai do pTarget
    pNewParent->pParent = pTarget->pParent; // *(int *)(iVar1 + 4) = param_2[1]

    // 3. Atualiza o "gancho" do pai (ou raiz na sentinela)
    // param_2 == *(int **)(*(int *)(param_1 + 4) + 4) 
    // Verifica se ppNodeRef é o endereço do campo pParent da Sentinela (Root)
    if (ppNodeRef == &this->pSentinel->pParent) {
        this->pSentinel->pParent = pNewParent; // *(int *)(*(int *)(param_1 + 4) + 4) = iVar1
    } else {
        Node* pGrandParent = pTarget->pParent; // piVar2 = (int *)param_2[1]
        // Verifica se pTarget era filho esquerdo (offset +0/Left) ou direito (offset +8/Right?)
        // Código usa piVar2[2] (offset +8) para Left? Wait.
        // piVar2 = pGrandParent.
        // param_2 == (int *)piVar2[2] -> pTarget == pGrandParent->pRight? (Offset +8)
        // Se offset +8 é pRight, então piVar2[2] é pRight.
        // Se param_2 == pGrandParent->pRight, então era filho direito.
        // O código faz: piVar2[2] = iVar1 (atualiza pRight).
        // Else: *piVar2 = iVar1 (atualiza pLeft / offset +0).
        
        // Correção baseada em offsets padrão (Left=0, Right=8, Parent=4):
        // piVar2[0] = pLeft, piVar2[1] = pParent, piVar2[2] = pRight.
        // param_2 == (int *)piVar2[2]  => pTarget == pGrandParent->pRight
        
        if (pTarget == pGrandParent->pRight) { // param_2 == (int *)piVar2[2]
            pGrandParent->pRight = pNewParent; // piVar2[2] = iVar1
        } else {
            pGrandParent->pLeft = pNewParent;  // *piVar2 = iVar1
        }
    }

    // 4. Finaliza rotação
    pNewParent->pRight = pTarget; // *(int **)(iVar1 + 8) = param_2
    pTarget->pParent = pNewParent; // param_2[1] = iVar1
}
```

---
**Observações Finais:**
*   A lógica confirma **Rotação à Direita (Right Rotation)** padrão de árvores balanceadas (AVL, Red-Black, Splay).
*   O uso de `Node**` (ponteiro para ponteiro) é a técnica clássica "Link Replacement" para evitar código duplicado para raiz vs filho esquerdo/direito.
*   A sentinela `DAT_100fb0b0` simplifica checagens de nulo (nil node).