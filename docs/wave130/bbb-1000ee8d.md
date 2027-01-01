## Relatório de Análise: `FUN_1000ee8d` (Rotação de Árvore Binária / Splay)

### 1. Nome Provável
**`Tree_RotateRight`** ou **`Splay_RotateRight`** (inferência)
*   **Justificativa:** A lógica manipula ponteiros `left` (offset 0), `right` (offset 8) e `parent` (offset 4) de forma consistente com uma **rotação à direita (Right Rotation)** em uma árvore binária de busca (BST) ou árvore Splay. `param_1` atua como a raiz da árvore (ou sentinela) e `param_2` é o nó `X` em torno do qual se rotaciona (o nó pai sobe, `X` desce para a direita).

---

### 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`param_1`) | `tree_root` / `sentinel` | `int *` | Ponteiro para a estrutura raiz da árvore (ou nó sentinela). Contém ponteiro para o nó topo em `offset +4`. |
| `EDX` / Stack (`param_2`) | `node_x` | `int *` | Ponteiro para o nó `X` (pai na rotação) que será rotacionado para baixo/à direita. |

> **Convenção:** `__thiscall` implica `param_1` em `ECX`. `param_2` provavelmente em `EDX` ou stack.

---

### 3. Globais e Estruturas (Offsets Inferidos)

#### Global
| Endereço | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_100fa968` | `g_NullNode` / `g_Sentinel` | `int` | Valor sentinela representando nó nulo (folhas vazias). Comparado em `*(int *)(iVar1 + 8) != DAT_100fa968`. |

#### Estrutura do Nó (`TreeNode`) — Tamanho mínimo: 12 bytes (0xC)
| Offset | Campo | Tipo | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0` | `left` | `int *` | Filho esquerdo. Acessado via `*param_2` (leitura) e `*param_2 = ...` (escrita). |
| `+4` | `parent` | `int *` | Pai. Acessado via `param_2[1]` (leitura/escrita) e `*(int *)(iVar1 + 4)`. |
| `+8` | `right` | `int *` | Filho direito. Acessado via `*(int *)(iVar1 + 8)` (leitura/escrita). |

#### Estrutura da Raiz/Sentinela (`TreeRoot`) — Offset base `param_1`
| Offset | Campo | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `+4` | `root_node` | `int *` | Ponteiro para o nó raiz real da árvore. Acessado via `*(int *)(param_1 + 4)`. |

---

### 4. Passo a Passo (Lógica da Rotação à Direita)

Seja **`X = param_2`** (nó pai original) e **`Y = X->left`** (nó filho esquerdo, `iVar1`). A rotação faz `Y` subir no lugar de `X`, e `X` descer para ser filho direito de `Y`.

1.  **Obter `Y` (filho esquerdo de `X`):**
    `iVar1 = *param_2` → `Y = X->left`.
2.  **Mover subárvore direita de `Y` (`B`) para filho esquerdo de `X`:**
    `*param_2 = *(int *)(iVar1 + 8)` → `X->left = Y->right`.
3.  **Atualizar pai de `B` (se `B` não for sentinela):**
    `if (Y->right != g_NullNode) Y->right->parent = X;`
4.  **Definir pai de `Y` como pai original de `X`:**
    `*(int *)(iVar1 + 4) = param_2[1]` → `Y->parent = X->parent`.
5.  **Anexar `Y` no lugar de `X` na árvore (raiz ou filho do avô):**
    *   **Caso Raiz:** Se `X` era filho do sentinela/raiz (`param_2 == *(int **)(*(int *)(param_1 + 4) + 4)`), atualiza `tree_root->root_node = Y`.
    *   **Caso Filho Esquerdo:** Se `X == parent->left` (`param_2 == (int *)piVar2[2]`), `parent->left = Y`.
    *   **Caso Filho Direito:** Senão (`X == parent->right`), `parent->right = Y`.
    *   *Nota:* O acesso `piVar2[2]` implica que a estrutura do nó pai (ou sentinela) tem `left` em `+8` (offset 2 * 4 bytes). Isso sugere que o sentinela/raiz (`param_1`) pode ter layout diferente ou que `piVar2` aponta para um nó padrão onde `left` está em `+8`.
6.  **Finalizar ligações `Y <-> X`:**
    `*(int **)(iVar1 + 8) = param_2` → `Y->right = X`.
    `param_2[1] = iVar1` → `X->parent = Y`.

---

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada no corpo. Função puramente de manipulação de ponteiros (inline).

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Definições de estrutura baseadas em offsets observados (inferência)
typedef struct TreeNode_s {
    struct TreeNode_s *left;   // +0
    struct TreeNode_s *parent; // +4
    struct TreeNode_s *right;  // +8
} TreeNode;

typedef struct TreeRoot_s {
    int _pad[1];                // +0 (desconhecido)
    TreeNode *root_node;        // +4
} TreeRoot;

extern TreeNode *g_NullNode;    // DAT_100fa968

// Rotação à Direita (Right Rotate)
// 'this' (ECX) = tree_root (sentinela/raiz)
// param_2 (EDX) = node_x (nó a rotacionar para baixo)
void __thiscall Tree_RotateRight(TreeRoot *tree_root, TreeNode *node_x)
{
    TreeNode *node_y = node_x->left;          // iVar1 = *param_2 (Offset 0)

    // 1. Move subárvore direita de Y (B) para esquerda de X
    node_x->left = node_y->right;             // *param_2 = *(iVar1 + 8)

    // 2. Atualiza pai de B (se B não for sentinela)
    if (node_y->right != g_NullNode) {
        node_y->right->parent = node_x;       // *(node_y->right + 4) = param_2
    }

    // 3. Pai de Y herda pai de X
    node_y->parent = node_x->parent;          // *(iVar1 + 4) = param_2[1]

    // 4. Anexa Y no lugar de X (na raiz ou no avô)
    TreeNode *parent_x = node_x->parent;

    // Verifica se X era a raiz da árvore (filho do sentinela tree_root)
    // tree_root->root_node está em offset +4. 
    // O código compara param_2 com *(*(param_1 + 4) + 4).
    // Inferência: tree_root->root_node aponta para a raiz real. 
    // A raiz real tem parent = tree_root. 
    // tree_root parece ter 'left' (filho raiz) em offset +8 (índice 2) relativo ao ponteiro base? 
    // Ou tree_root é um nó sentinela onde left=root.
    // Lógica do código original:
    // if (param_2 == *(int **)(*(int *)(param_1 + 4) + 4)) 
    //     *(int *)(*(int *)(param_1 + 4) + 4) = iVar1;
    
    // Interpretação mais provável: 
    // *(param_1 + 4) é o ponteiro para o nó raiz real (root_node).
    // *(root_node + 4) é o parent da raiz (que deveria ser tree_root/sentinela).
    // A comparação verifica se node_x == root_node? Não, verifica se node_x == *(root_node + 4)? 
    // Isso parece estranho. 
    // Releitura: param_1 é 'this'. *(param_1 + 4) é um ponteiro (vamos chamar de 'sentinel_or_root_ptr').
    // *(sentinel_or_root_ptr + 4) é um ponteiro comparado a param_2.
    // Se iguais: *(sentinel_or_root_ptr + 4) = node_y.
    // Inferência: param_1 aponta para uma estrutura onde +4 aponta para a Sentinela. 
    // A Sentinela tem em +4 o ponteiro para a Raiz real (root_node). 
    // A comparação verifica: node_x == Sentinela->root_node? 
    // Se sim, atualiza Sentinela->root_node = node_y.

    if (node_x == tree_root->root_node) {     // Inferência baseada no padrão padrão de sentinela
        tree_root->root_node = node_y;
    } else {
        // 5. Atualiza ponteiro do avô (parent_x) para apontar para Y
        // O código usa piVar2 = node_x->parent.
        // Verifica: param_2 == (int *)piVar2[2]  -> node_x == parent_x->right? (offset +8 = índice 2)
        // Se sim: piVar2[2] = node_y (parent_x->right = node_y)
        // Senão: *piVar2 = node_y (parent_x->left = node_y) (offset +0 = índice 0)
        
        // Nota: Em struct TreeNode, left=0, parent=1, right=2.
        // piVar2[2] == parent_x->right. 
        // A condição 'param_2 == piVar2[2]' pergunta: "X é o filho direito do pai?".
        // Se X era filho direito -> parent->right = Y.
        // Se X era filho esquerdo  -> parent->left  = Y.
        
        if (node_x == parent_x->right) {
            parent_x->right = node_y;
        } else {
            parent_x->left = node_y;
        }
    }

    // 6. Finaliza rotação: Y->right = X; X->parent = Y
    node_y->right = node_x;                   // *(iVar1 + 8) = param_2
    node_x->parent = node_y;                  // param_2[1] = iVar1
}
```

---

### 7. Observações Finais
*   **Padrão Clássico:** Implementação padrão de *Right Rotation* (ex: Splay Tree, AVL, Red-Black Tree insertion fixup).
*   **Sentinela (`g_NullNode`):** Uso de nó sentinela global para evitar checks de `NULL` em folhas (comum em engines C/C++ antigos como Blitz3D).
*   **Layout da Raiz (`param_1`):** O acesso `*(int *)(*(int *)(param_1 + 4) + 4)` sugere duas indireções: `param_1+4` -> `sentinel_ptr` -> `sentinel_ptr+4` (root_node). A comparação `param_2 == sentinel_ptr->root_node` confirma se `node_x` é a raiz atual.
*   **Offsets do Pai (`piVar2`):** O uso de `piVar2[2]` (offset +8) para `right` e `*piVar2` (offset +0) para `left` confirma o layout `left=0, parent=4, right=8` para nós padrão.