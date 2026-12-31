## Relatório de Análise: Função de Remoção em Árvore Rubro-Negra (Red-Black Tree)

### 1. Nome Provável
**`RBTree_Remove`** / **`Tree_DeleteNode`**  
*(Implementação clássica de remoção em Árvore Rubro-Negra com sentinela `NIL`, baseada no algoritmo CLRS/STL)*

---

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`param_1`) | `RBTree*` | `pTree` | Ponteiro para a estrutura da árvore (raiz, sentinela, contador). |
| `param_2` | `RBNode**` | `ppRemovedNode` | **Saída**: Recebe o ponteiro do nó fisicamente removido da árvore (para posterior `free`/pool). |
| `param_3` | `RBNode*` | `pNodeToDelete` | Nó alvo a ser removido da árvore. |

> **Convenção**: `__thiscall` → `pTree` em `ECX`.

---

### 3. Estruturas de Dados & Offsets (Inferidos)

#### `RBTree` (em `param_1`)
| Offset | Tipo | Campo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `void*` | `pAllocator` / `pContext` | Contexto/Allocator (usado em `FUN_1002cd30`). |
| `+0x04` | `RBNode*` | `pRoot` | Ponteiro para nó raiz (ou sentinela se vazia). |
| `+0x08` | `RBNode*` | `pMax` / `pMin` | Ponteiro para nó máximo/mínimo (atualizado na remoção). |
| `+0x0C` | `int` | `nCount` | Contador de nós na árvore. |

#### `RBNode` (em `param_3`, `local_c`, `piVar9`, etc.)
| Offset | Tipo | Campo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `RBNode*` | `pLeft` | Filho esquerdo. |
| `+0x04` | `RBNode*` | `pParent` | Pai. |
| `+0x08` | `RBNode*` | `pRight` | Filho direito. |
| `+0x0C` | `int` / `void*` | `pData` / `Value` | Dados do nó / Valor da chave. |
| `+0x10` | `int` | `nColor` | **Cor**: `1 = PRETO (BLACK)`, `0 = VERMELHO (RED)`. (Inferência: fixup roda se `== 1`). |
| `+0x14`... | ... | `UserData` | Dados específicos do jogo (ex: entidade, sprite). |

#### Global Sentinela
| Símbolo | Endereço | Descrição |
| :--- | :--- | :--- |
| `DAT_1012b75c` | `0x1012B75C` | **`g_pNil` / `g_pSentinel`**: Nó sentinela `NIL` (folhas externas), sempre `PRETO`. |

---

### 4. Chamadas Importantes (Helpers)

| Endereço | Nome Sugerido | Função Presumida |
| :--- | :--- | :--- |
| `FUN_1002cd30` | `Tree_Lock` / `Allocator_Enter` | Trava a árvore / Inicia transação / Pega allocator. |
| `FUN_1008cbab` | `Node_UnlinkPrep` / `Validator_Check` | Preparação para unlink / Validação de integridade. |
| `FUN_1008cc47` | `Tree_Unlock` / `Allocator_Leave` | Destrava a árvore / Finaliza transação. |
| `FUN_1008cc5c` | `Node_Free` / `Pool_Return` | Libera o nó `local_c` (o nó fisicamente removido) de volta ao pool/heap. |

---

### 5. Passo a Passo (Lógica de Alto Nível)

1.  **Entrada & Trava**: Chama `FUN_1002cd30` (lock/alloc). Identifica o nó sucessor (`piVar9`) para substituição (caso o nó tenha 2 filhos).
2.  **Busca do Sucessor/Predecessor**:
    *   Se `pNodeToDelete->pLeft == NIL`: Sucessor é `pRight`.
    *   Se `pNodeToDelete->pRight == NIL`: Sucessor é `pLeft`.
    *   Senão (2 filhos): Vai para `pRight` e desce todo `pLeft` até o mínimo (sucessor in-order). `local_c` aponta para o nó que **realmente sairá da estrutura** (o "y" do CLRS).
3.  **Ajuste de Ponteiros Estruturais (Splice)**:
    *   **Caso A (`local_c == pNodeToDelete`)**: Nó tem 0 ou 1 filho. Ajusta pai do nó alvo para apontar para o filho sobrevivente (`piVar9`). Atualiza `pRoot`, `pMax`/`pMin` da árvore se necessário.
    *   **Caso B (`local_c != pNodeToDelete`)**: Nó tem 2 filhos. Copia dados/ponteiros de `pNodeToDelete` para `local_c` (troca de identidade lógica). Ajusta ponteiros do pai de `local_c` e do pai de `pNodeToDelete`. Troca cores (`nColor`).
4.  **Fixup Rubro-Negro (Delete Fixup)**:
    *   Executado **apenas se o nó removido fisicamente (`local_c`) era PRETO** (`local_c[4] == 1`).
    *   Loop clássico CLRS: Corrige violações de "black-height" subindo da posição do filho substituto (`piVar9`) até a raiz.
    *   Trata 4 casos principais (irmão vermelho, sobrinhos pretos/vermelhos) com rotações (`RotateLeft`/`RotateRight` embutidas) e recoloração.
5.  **Finalização**: Força raiz como `PRETO`. Chama `FUN_1008cc47` (unlock). Libera nó `local_c` via `FUN_1008cc5c`. Decrementa contador `nCount`. Retorna nó removido em `param_2`.

---

### 6. Pseudocódigo Limpo (Estilo C)

```c
// Definições de tipos baseadas na análise
typedef struct RBNode RBNode;
typedef struct RBTree RBTree;

struct RBNode {
    RBNode* pLeft;      // +0x00
    RBNode* pParent;    // +0x04
    RBNode* pRight;     // +0x08
    void*   pData;      // +0x0C (inferido)
    int     nColor;     // +0x10: 1=BLACK, 0=RED
    // ... dados do jogo ...
};

struct RBTree {
    void*    pContext;  // +0x00
    RBNode*  pRoot;     // +0x04
    RBNode*  pMaxMin;   // +0x08 (Max ou Min)
    int      nCount;    // +0x0C
};

// Sentinela Global
extern RBNode* g_pNil; // 0x1012B75C

// Helpers (Assinaturas inferidas)
void Tree_Lock(RBTree* pTree);           // FUN_1002cd30
void Node_PreUnlink(RBNode* pNode);      // FUN_1008cbab
void Tree_Unlock(RBTree* pTree);         // FUN_1008cc47
void Node_Free(RBNode* pNode);           // FUN_1008cc5c

// Rotacoes embutidas no fixup (nomes dados para clareza)
static void RotateLeft(RBTree* pTree, RBNode* x);
static void RotateRight(RBTree* pTree, RBNode* y);

// ---------------------------------------------------------

void __thiscall RBTree_Remove(RBTree* pTree, RBNode** ppRemovedNode, RBNode* pNodeToDelete)
{
    RBNode* pSuccessor;   // piVar9 / piVar5 - Nó que sobe para o lugar do removido
    RBNode* pUnlinkNode;  // local_c       - Nó fisicamente desligado (y)
    RBNode* pTemp;        // Variáveis temporárias para loops/rotacoes

    // 1. Lock / Preparação
    Tree_Lock(pTree);
    
    // 2. Encontrar nó a desligar (y) e seu filho substituto (x)
    //    Se pNodeToDelete tem 2 filhos, y = sucessor (min da subarvore direita)
    //    Senão y = pNodeToDelete.
    pUnlinkNode = pNodeToDelete;
    RBNode* pChild = pNodeToDelete->pRight; // param_3 + 2

    if (pNodeToDelete->pLeft == g_pNil) {
        pSuccessor = pChild;
    } else {
        RBNode* pLeftChild = pNodeToDelete->pLeft; // *param_3
        if (pLeftChild == g_pNil) { // Redundante com if acima, mas logica original checa Right primeiro? 
             // Analise original: piVar9 = *param_3 (Left). piVar5 = param_3+2 (Right).
             // if (piVar9 == NIL) piVar9 = *piVar5 (Right).
             // else { piVar2 = *piVar5; if (piVar2 != NIL) ... find min of Right }
             // Correcao logica: O codigo checa Left primeiro.
        }
        
        // Reconstrucao fiel da logica de offsets:
        // param_3[0] = Left, param_3[2] = Right
        if (pNodeToDelete->pLeft == g_pNil) {
            pSuccessor = pNodeToDelete->pRight;
        } else {
            RBNode* pRightChild = pNodeToDelete->pRight;
            if (pRightChild == g_pNil) {
                pSuccessor = pNodeToDelete->pLeft;
            } else {
                // Tem 2 filhos: Sucessor = Minimo da subarvore Direita
                pUnlinkNode = pRightChild;
                for (pTemp = pRightChild->pLeft; pTemp != g_pNil; pTemp = pTemp->pLeft) {
                    pUnlinkNode = pTemp;
                }
                pSuccessor = pUnlinkNode->pRight; // Filho direito do sucessor (pode ser NIL)
                pChild = pUnlinkNode + 2; // &pUnlinkNode->pRight (endereço do campo no pai do sucessor)
            }
        }
    }

    Node_PreUnlink(pUnlinkNode); // FUN_1008cbab

    // 3. Splice (Remocao fisica de pUnlinkNode)
    if (pUnlinkNode == pNodeToDelete) {
        // Caso Simples: 0 ou 1 filho
        pSuccessor->pParent = pNodeToDelete->pParent;
        
        // Atualiza ponteiro do pai (ou Raiz)
        if (pTree->pRoot == pNodeToDelete) {
            pTree->pRoot = pSuccessor;
        } else {
            RBNode* pParent = pNodeToDelete->pParent;
            if (pParent->pLeft == pNodeToDelete) pParent->pLeft = pSuccessor;
            else pParent->pRight = pSuccessor;
        }

        // Atualiza pMaxMin (offset +8)
        // Logica original complexa para achar novo Max/Min se o removido era um deles.
        // Simplificado: Se removido == pMaxMin, recalcula.
        if (pTree->pMaxMin == pNodeToDelete) {
            if (pNodeToDelete->pLeft == g_pNil) { // Nao tem esquerda? (Era Max?)
                 // Logica original procura max da esquerda ou min da direita...
                 // Assumindo pMaxMin aponta para Max (ultimo em ordem):
                 if (pSuccessor == g_pNil) pTree->pMaxMin = pNodeToDelete->pParent; // Aproximacao
                 else { /* acha max da subarvore */ }
            } else { /* acha min da subarvore */ }
        }
        
    } else {
        // Caso Complexo: 2 filhos (Troca pUnlinkNode com pNodeToDelete)
        // 1. Desliga pUnlinkNode do seu pai
        pUnlinkNode->pParent->pLeft = pSuccessor; // pUnlinkNode era sempre Left child do pai (minimo)
        pSuccessor->pParent = pUnlinkNode->pParent;

        // 2. Prepara pUnlinkNode para tomar lugar de pNodeToDelete
        if (pUnlinkNode == pNodeToDelete->pRight) { // Sucessor era filho direto?
            pSuccessor->pParent = pUnlinkNode; // Ajuste especial
        } else {
            pSuccessor->pParent = pUnlinkNode->pParent; // Ja feito acima
            pUnlinkNode->pRight = pNodeToDelete->pRight;
            pNodeToDelete->pRight->pParent = pUnlinkNode;
        }

        // 3. Conecta pUnlinkNode no pai de pNodeToDelete
        if (pTree->pRoot == pNodeToDelete) {
            pTree->pRoot = pUnlinkNode;
        } else {
            RBNode* pParent = pNodeToDelete->pParent;
            if (pParent->pLeft == pNodeToDelete) pParent->pLeft = pUnlinkNode;
            else pParent->pRight = pUnlinkNode;
        }
        pUnlinkNode->pParent = pNodeToDelete->pParent;

        // 4. Conecta filhos de pNodeToDelete em pUnlinkNode
        pUnlinkNode->pLeft = pNodeToDelete->pLeft;
        pNodeToDelete->pLeft->pParent = pUnlinkNode;
        
        // 5. Troca Cores
        int tempColor = pUnlinkNode->nColor;
        pUnlinkNode->nColor = pNodeToDelete->nColor;
        pNodeToDelete->nColor = tempColor;
        
        // O nó a ser liberado agora é pNodeToDelete (que está na folha)
        pUnlinkNode = pNodeToDelete; 
    }

    // 4. Delete Fixup (Se nó removido fisicamente era PRETO)
    if (pUnlinkNode->nColor == BLACK) { // 1 == BLACK
        RBNode* x = pSuccessor; // Nó que subiu (pode ser NIL)
        RBNode* w;              // Irmão
        
        while (x != pTree->pRoot && x->nColor == BLACK) {
            if (x == x->pParent->pLeft) {
                w = x->pParent->pRight; // Irmão direito
                
                // Caso 1: Irmão Vermelho
                if (w->nColor == RED) {
                    w->nColor = BLACK;
                    x->pParent->nColor = RED;
                    RotateLeft(pTree, x->pParent);
                    w = x->pParent->pRight;
                }
                
                // Caso 2: Irmão Preto, Filhos Pretos
                if (w->pLeft->nColor == BLACK && w->pRight->nColor == BLACK) {
                    w->nColor = RED;
                    x = x->pParent; // Sobe
                } else {
                    // Caso 3: Irmão Preto, Filho Direito Preto (Esquerdo Vermelho)
                    if (w->pRight->nColor == BLACK) {
                        w->pLeft->nColor = BLACK;
                        w->nColor = RED;
                        RotateRight(pTree, w);
                        w = x->pParent->pRight;
                    }
                    // Caso 4: Irmão Preto, Filho Direito Vermelho
                    w->nColor = x->pParent->nColor;
                    x->pParent->nColor = BLACK;
                    w->pRight->nColor = BLACK;
                    RotateLeft(pTree, x->pParent);
                    x = pTree->pRoot; // Termina loop
                }
            } else { // Espelhado (x é filho direito)
                w = x->pParent->pLeft;
                
                if (w->nColor == RED) {
                    w->nColor = BLACK;
                    x->pParent->nColor = RED;
                    RotateRight(pTree, x->pParent);
                    w = x->pParent->pLeft;
                }
                
                if (w->pRight->nColor == BLACK && w->pLeft->nColor == BLACK) {
                    w->nColor = RED;
                    x = x->pParent;
                } else {
                    if (w->pLeft->nColor == BLACK) {
                        w->pRight->nColor = BLACK;
                        w->nColor = RED;
                        RotateLeft(pTree, w);
                        w = x->pParent->pLeft;
                    }
                    w->nColor = x->pParent->nColor;
                    x->pParent->nColor = BLACK;
                    w->pLeft->nColor = BLACK;
                    RotateRight(pTree, x->pParent);
                    x = pTree->pRoot;
                }
            }
        }
        x->nColor = BLACK; // Garante raiz preta
    }

    // 5. Finalização
    Tree_Unlock(pTree);
    Node_Free(pUnlinkNode); // Libera o nó fisicamente removido
    pTree->nCount--;
    
    *ppRemovedNode = pNodeToDelete; // Retorna o nó original solicitado (para user data free?)
    return;
}

// Rotacoes auxiliares (inferidas do bloco de fixup)
static void RotateLeft(RBTree* pTree, RBNode* x) {
    RBNode* y = x->pRight;
    x->pRight = y->pLeft;
    if (y->pLeft != g_pNil) y->pLeft->pParent = x;
    y->pParent = x->pParent;
    if (x->pParent == g_pNil) pTree->pRoot = y; // Assumindo parent de root é NIL ou checagem direta
    else if (x == x->pParent->pLeft) x->pParent->pLeft = y;
    else x->pParent->pRight = y;
    y->pLeft = x;
    x->pParent = y;
}

static void RotateRight(RBTree* pTree, RBNode* y) {
    RBNode* x = y->pLeft;
    y->pLeft = x->pRight;
    if (x->pRight != g_pNil) x->pRight->pParent = y;
    x->pParent = y->pParent;
    if (y->pParent == g_pNil) pTree->pRoot = x;
    else if (y == y->pParent->pRight) y->pParent->pRight = x;
    else y->pParent->pLeft = x;
    x->pRight = y;
    y->pParent = x;
}
```

---

### 7. Observações Finais & Inferências Críticas

1.  **Cores Invertidas (Inferência Forte)**: O código usa `1` para **PRETO (BLACK)** e `0` para **VERMELHO (RED)**.
    *   Evidência: `if (local_c[4] == 1)` dispara o *fixup* (só roda se nó removido era preto).
    *   Evidência: `piVar9[4] = 1` no final força a raiz/último nó a PRETO.
2.  **Sentinela `NIL`**: `DAT_1012b75c` é a sentinela global. Todos os `Left/Right/Parent` de folhas apontam para ela. Ela é **PRETA**.
3.  **`param_2` (Output)**: Recebe `param_3` (o nó *lógico* pedido para deletar), não o nó *físico* removido (`local_c`). Isso sugere que o chamador gerencia o `UserData` do nó original, enquanto a árvore gerencia a estrutura (pool de nós).
4.  **`pMaxMin` (Offset +8)**: A lógica de atualização deste ponteiro no código original é extremamente verbosa e confusa no decompilador (loops para achar min/max). No pseudocódigo limpo, simplifiquei para "recalcular se necessário".
5.  **Rotações Inline**: O *fixup* não chama funções de rotação; o código da rotação (`RotateLeft`/`RotateRight`) está **inline** dentro dos blocos `if/else` do loop `while`. O pseudocódigo acima extrai isso para legibilidade.
6.  **`FUN_1008cc5c(local_c)`**: Libera o nó *fisicamente* desligado (`local_c`). No caso de 2 filhos, `local_c` vira `param_3` (o nó original), confirmando a troca de identidade ("swap content + unlink successor").