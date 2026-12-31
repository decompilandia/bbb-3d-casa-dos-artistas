# Relatório de Análise: `FUN_1004bcb0` (Remoção em Árvore Rubro-Negra)

## 1. Identificação e Assinatura
*   **Nome Provável:** `RBTree_RemoveNode` / `Map_Remove` / `Dictionary_Remove` (inferência: implementação clássica de remoção em Red-Black Tree).
*   **Convenção de Chamada:** `__thiscall` (método de instância, `this` em `ECX`/`param_1`).
*   **Endereço:** `0x1004BCB0`
*   **Assinatura Reconstruída:**
    ```cpp
    void __thiscall RBTree_RemoveNode(RBTree* this, void** outRemovedNodePtr, RBTreeNode* nodeToRemove);
    ```

## 2. Parâmetros
| Reg/Stack | Nome Original | Tipo Reconstruído | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `this` | `RBTree*` | Ponteiro para a estrutura da árvore (raiz, sentinela, contagem). |
| `param_2` | `param_2` | `void**` / `RBTreeNode**` | Ponteiro de saída (*out parameter*) que recebe o nó efetivamente removido da memória (geralmente o nó *spliced out*). |
| `param_3` | `param_3` | `RBTreeNode*` | Nó alvo a ser removido da árvore. |

## 3. Globais e Estruturas (Offsets)

### Global: `DAT_1012bbb4`
*   **Nome Provável:** `g_RBTreeSentinel` / `g_NilNode`
*   **Tipo:** `RBTreeNode*`
*   **Papel:** Nó sentinela (NIL) compartilhado, representa folhas nulas e pai da raiz. Cor sempre Preta (implícito).

### Estrutura: `RBTree` (`param_1` / `this`)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `int` / `RBTreeNode*` | `field_0` | Desconhecido (possível flags ou ponteiro extra). |
| `+0x4` | `RBTreeNode**` | `pRootRef` | **Ponteiro para o ponteiro da raiz** (`&root`). Usado para atualizar a raiz facilmente. `*(int*)(param_1+4)` acessa a raiz. |
| `+0x8` | `RBTreeNode*` | `maxNode` / `rightmost` | Ponteiro para o nó máximo (mais à direita). |
| `+0xC` | `int` | `count` / `size` | Contador de nós na árvore. Decrementado no final (`param_1 + 0xc`). |

### Estrutura: `RBTreeNode` (`param_3`, `local_c`, `piVar9`, etc.)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `RBTreeNode*` | `left` | Filho esquerdo. |
| `+0x4` | `RBTreeNode*` | `parent` | Pai. |
| `+0x8` | `RBTreeNode*` | `right` | Filho direito. |
| `+0xC` | `int` / `void*` | `key` / `value` | Dados do nó (chave/valor). Não acessado diretamente na lógica de balanceamento. |
| `+0x10` | `int` / `char` | `color` | **Cor do nó**: `1` = Vermelho (Red), `0` = Preto (Black). Acessado via `node[4]` ou `*(node + 0x10)`. |
| `+0x14` | `int` | `field_14` | Desconhecido (copiado durante *swap* de nós). |

> **Nota sobre Acesso `node[4]` vs `node+0x10`:** O código usa `node[4]` (equivalente a `*(int*)((char*)node + 16)`) e `*(int*)(node + 0x10)` alternadamente. Ambos referem-se ao campo **Color** no offset `0x10`.

## 4. Chamadas Importantes (Helpers)
| Endereço | Nome Provável | Contexto |
| :--- | :--- | :--- |
| `FUN_1004dae0` | `RBTree_Lock` / `EnterCriticalSection` | Início da operação (thread-safety inferida). |
| `FUN_1008cbab` | `RBTree_Validate` / `DebugCheck` | Verificação de integridade pré-remoção. |
| `FUN_1008cc47` | `RBTree_Unlock` / `LeaveCriticalSection` | Fim da operação principal. |
| `FUN_1008cc5c` | `RBTreeNode_Destructor` / `FreeNode` | Liberação/destruição do nó `local_c` (o nó *spliced out*). |

## 5. Passo a Passo (Lógica Geral)

1.  **Lock & Validação:** Adquire trava (`FUN_1004dae0`), valida árvore (`FUN_1008cbab`).
2.  **Identificar Nó Sucessor/Predecessor (`y`):**
    *   Se `nodeToRemove` tem filho esquerdo NIL (`*param_3 == Sentinel`), `y = nodeToRemove->right`.
    *   Senão, se filho direito NIL, `y = nodeToRemove->left` (lógica invertida no código: busca o máximo da subárvore esquerda via `local_c`).
    *   Senão (dois filhos), `y` = sucessor in-order (mínimo da subárvore direita) OU predecessor (máximo da subárvore esquerda). **O código implementa busca do predecessor (máximo da esquerda)**: percorre `left` -> `right` até NIL.
3.  **Remoção Física (*Splicing*) do nó `y` (`local_c`):**
    *   **Caso A: `y == nodeToRemove` (0 ou 1 filho):** Ajusta ponteiros do pai de `y` para pular `y` e apontar para o filho não-NIL (`piVar9`). Atualiza `root`, `maxNode` se necessário.
    *   **Caso B: `y != nodeToRemove` (2 filhos - predecessor encontrado):** Troca dados/posição de `nodeToRemove` e `y` na árvore (copia filhos, pai, cor, `field_14`). `local_c` torna-se `nodeToRemove` (o nó original agora na posição de folha/1-filho).
4.  **Fixup (Reequilíbrio) - `RB_Delete_Fixup`:**
    *   Executado **apenas se o nó removido fisicamente (`local_c`) era Preto** (`local_c[4] == 1` -> Preto).
    *   Loop sobe da posição do filho substituto (`x` = `piVar9`) até a raiz (`root`).
    *   Casos padrão CLRS (Caso 1: Irmão Vermelho; Caso 2: Irmão Preto com filhos Pretos; Caso 3/4: Irmão Preto com filho Vermelho). Implementa rotações (`LeftRotate` / `RightRotate` inline) e troca de cores.
5.  **Finalização:** Raiz forçada Preta (`piVar9[4] = 1`). Unlock (`FUN_1008cc47`). Destrói nó removido (`FUN_1008cc5c(local_c)`). Decrementa contador (`this->count--`). Retorna nó removido em `param_2`.

## 6. Pseudocódigo Limpo (Estilo C++)

```cpp
// Definições de tipos (inferência)
struct RBTreeNode {
    RBTreeNode* left;      // +0x0
    RBTreeNode* parent;    // +0x4
    RBTreeNode* right;     // +0x8
    void*       keyValue;  // +0xC
    int         color;     // +0x10 (1=Black, 0=Red) -- Nota: código usa 1 para Preto
    int         field_14;  // +0x14
};

struct RBTree {
    void*         field_0;        // +0x0
    RBTreeNode**  pRootRef;       // +0x4 (ponteiro para variável raiz)
    RBTreeNode*   maxNode;        // +0x8 (rightmost)
    int           count;          // +0xC
};

extern RBTreeNode* g_Sentinel; // DAT_1012bbb4

// Helpers (inferidos)
void RBTree_Lock(RBTree* t);
void RBTree_Unlock(RBTree* t);
void RBTree_Validate(RBTree* t);
void RBTreeNode_Free(RBTreeNode* n);

// Rotações Inline (extraídas do Fixup)
void RotateLeft(RBTree* t, RBTreeNode* x) {
    RBTreeNode* y = x->right;
    x->right = y->left;
    if (y->left != g_Sentinel) y->left->parent = x;
    y->parent = x->parent;
    if (x == *t->pRootRef) *t->pRootRef = y;
    else if (x == x->parent->left) x->parent->left = y;
    else x->parent->right = y;
    y->left = x;
    x->parent = y;
}

void RotateRight(RBTree* t, RBTreeNode* y) { // 'y' é o pai no código original (confuso), aqui padronizado
    RBTreeNode* x = y->left;
    y->left = x->right;
    if (x->right != g_Sentinel) x->right->parent = y;
    x->parent = y->parent;
    if (y == *t->pRootRef) *t->pRootRef = x;
    else if (y == y->parent->left) y->parent->left = x;
    else y->parent->right = x;
    x->right = y;
    y->parent = x;
}

// Função Principal
void __thiscall RBTree_RemoveNode(RBTree* this, RBTreeNode** outRemovedNode, RBTreeNode* z) {
    RBTree_Lock(this);
    RBTree_Validate(this);

    RBTreeNode* y = z;          // Nó a ser fisicamente removido (spliced out)
    RBTreeNode* x;              // Filho de y que sobe
    RBTreeNode* original_z = z; // Guarda para swap se necessário

    // 1. Encontrar nó 'y' para remoção física (Predecessor se 2 filhos)
    if (z->left == g_Sentinel) {
        y = z;
        x = z->right;
    } else if (z->right == g_Sentinel) {
        y = z;
        x = z->left;
    } else {
        // Tem 2 filhos: busca Predecessor (Max da subárvore esquerda)
        y = z->left;
        while (y->right != g_Sentinel) y = y->right;
        x = y->left; // Predecessor tem no máximo filho esquerdo
    }

    // 2. Splicing (Remoção Física de 'y')
    bool yWasBlack = (y->color == 1); // 1 == Black

    // Ajusta pai de y para apontar para x
    if (y->parent == g_Sentinel) { // y era raiz? (improvável com sentinela, mas checa root ref)
         *this->pRootRef = x;
    } else if (y == y->parent->left) {
        y->parent->left = x;
    } else {
        y->parent->right = x;
    }
    x->parent = y->parent;

    // Atualiza maxNode (rightmost) se y era o máximo
    if (this->maxNode == y) {
        if (y->left == g_Sentinel) this->maxNode = y->parent; // Se não tem esquerda, pai é o novo max (ou ancestral)
        else {
            RBTreeNode* tmp = y->left;
            while (tmp->right != g_Sentinel) tmp = tmp->right;
            this->maxNode = tmp;
        }
    }

    // 3. Se y != z (caso 2 filhos), copia dados de y para z e remove y no lugar de z
    RBTreeNode* nodeToFree = y;
    if (y != z) {
        // Copia campos não-estruturais (key, value, color, field_14)
        // O código original faz swap completo de ponteiros estruturais (left, right, parent, color, field_14)
        // para manter a árvore válida sem copiar payload grande.
        // Simulação do swap de ponteiros do original:
        std::swap(z->left,   y->left);
        std::swap(z->right,  y->right);
        std::swap(z->parent, y->parent);
        std::swap(z->color,  y->color);
        std::swap(z->field_14, y->field_14);

        // Fixar ponteiros dos filhos para apontar para z (nova posição)
        if (z->left != g_Sentinel)  z->left->parent = z;
        if (z->right != g_Sentinel) z->right->parent = z;
        // Fixar ponteiro do pai
        if (z->parent == g_Sentinel) *this->pRootRef = z;
        else if (z == z->parent->left) z->parent->left = z;
        else z->parent->right = z;

        // Atualiza maxNode se z era o max e moveu
        if (this->maxNode == z) this->maxNode = y; // y agora está na posição folha
        nodeToFree = z; // O nó original 'z' está agora na posição de 'y' (folha) e será liberado
        yWasBlack = (nodeToFree->color == 1); // Cor do nó que vai ser liberado (agora na pos de y)
        x = (nodeToFree->left != g_Sentinel) ? nodeToFree->left : nodeToFree->right; // x já calculado acima para y, mas se swapou, x é filho do nodeToFree
        // Nota: O código original recalcula x implicitamente via local_c[4] check depois.
    }

    // 4. RB_Delete_Fixup (se nó removido fisicamente era Preto)
    if (yWasBlack) {
        RBTreeNode* w; // Irmão
        while (x != *this->pRootRef && x->color == 1) { // Enquanto x não é raiz e x é Preto (Double Black)
            if (x == x->parent->left) {
                w = x->parent->right; // Irmão direito
                // Caso 1: Irmão Vermelho
                if (w->color == 0) { // Red
                    w->color = 1;        // Black
                    x->parent->color = 0; // Red
                    RotateLeft(this, x->parent);
                    w = x->parent->right;
                }
                // Caso 2: Irmão Preto, filhos Pretos
                if (w->left->color == 1 && w->right->color == 1) {
                    w->color = 0; // Red
                    x = x->parent;
                } else {
                    // Caso 3: Irmão Preto, filho direito Preto, esquerdo Vermelho
                    if (w->right->color == 1) {
                        w->left->color = 1; // Black
                        w->color = 0;       // Red
                        RotateRight(this, w);
                        w = x->parent->right;
                    }
                    // Caso 4: Irmão Preto, filho direito Vermelho
                    w->color = x->parent->color;
                    x->parent->color = 1; // Black
                    w->right->color = 1;  // Black
                    RotateLeft(this, x->parent);
                    x = *this->pRootRef; // Termina loop
                }
            } else { // Espelhado: x é filho direito
                w = x->parent->left; // Irmão esquerdo
                if (w->color == 0) { // Red
                    w->color = 1;
                    x->parent->color = 0;
                    RotateRight(this, x->parent);
                    w = x->parent->left;
                }
                if (w->right->color == 1 && w->left->color == 1) {
                    w->color = 0;
                    x = x->parent;
                } else {
                    if (w->left->color == 1) {
                        w->right->color = 1;
                        w->color = 0;
                        RotateLeft(this, w);
                        w = x->parent->left;
                    }
                    w->color = x->parent->color;
                    x->parent->color = 1;
                    w->left->color = 1;
                    RotateRight(this, x->parent);
                    x = *this->pRootRef;
                }
            }
        }
        x->color = 1; // Raiz sempre Preta
    }

    // 5. Finalização
    RBTree_Unlock(this);
    RBTreeNode_Free(nodeToFree); // Libera o nó spliced out (y ou z trocado)
    this->count--;
    *outRemovedNode = nodeToFree; // Retorna ponteiro do nó liberado (para pool/cache?)
}
```

## 7. Observações Críticas / Inferências
1.  **Semântica de Cor Invertida:** O código usa `1` para **Preto (Black)** e `0` para **Vermelho (Red)**. O pseudocódigo acima normaliza para `BLACK=1`, `RED=0` nos comentários, mas mantém a lógica numérica original nas comparações (`== 1` é Preto).
2.  **Swap de Nó Completo:** Diferente de implementações padrão (CLRS) que copiam apenas `key/value`, esta implementação troca **todos os ponteiros estruturais** (`left`, `right`, `parent`, `color`, `field_14`) entre `z` e `y`. Isso move o nó `z` para a posição de folha `y` e vice-versa. O nó liberado (`nodeToFree`) é **sempre o nó original `z`** (que foi movido para a posição de `y`), exceto se `z` tinha 0 ou 1 filho (onde `y==z`).
3.  **`param_2` (Out Parameter):** Recebe o endereço do nó que foi efetivamente desalocado (`nodeToFree`). Útil para *object pooling* ou auditoria.
4.  **Sentinela Global:** `DAT_1012bbb4` é um nó sentinela global compartilhado por todas as árvores.
5.  **Thread Safety:** Uso de `FUN_1004dae0`/`FUN_1008cc47` sugere `Enter/LeaveCriticalSection` ou similar.
6.  **`field_14`:** Copiado durante o swap. Provavelmente metadados do nó (hash da chave, flags, índice de pool).