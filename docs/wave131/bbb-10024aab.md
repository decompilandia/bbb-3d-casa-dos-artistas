## Relatório de Análise: `FUN_10024aab` (Rotação de Árvore RB - Esquerda)

### 1. Nome Provável
**`RBTree_RotateLeft`** (inferência)  
*Contexto: Implementação clássica de rotação à esquerda em Árvore Rubro-Negra (Red-Black Tree), utilizada para balanceamento após inserção/remoção.*

---

### 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
|-----------|------|------|-----------|
| `ECX` (`this`) | `param_1` | `RBTree *` | Ponteiro para a estrutura da árvore (contém raiz e sentinela `nil`). |
| `EDX` / Stack | `param_2` | `RBNode **` | **Ponteiro para o ponteiro** do nó `x` a ser rotacionado (permite atualizar o pai ou a raiz). |

---

### 3. Globais e Estruturas (Offsets)

#### Global
| Endereço | Nome | Tipo | Descrição |
|----------|------|------|-----------|
| `DAT_100faee0` | `g_nilNode` / `sentinel` | `RBNode *` | Nó sentinela (nil) compartilhado (folhas nulas da árvore). |

#### Estrutura `RBTree` (`param_1`)
| Offset | Campo | Tipo | Descrição |
|--------|-------|------|-----------|
| `+0x0` | *(desconhecido)* | `int` | Não acessado nesta função. |
| `+0x4` | `rootRef` | `RBNode **` | **Ponteiro para o ponteiro da raiz** (geralmente aponta para `&tree->root` ou `&nil->left`). Usado para atualizar a raiz se `x` era a raiz. |

#### Estrutura `RBNode` (`param_2` aponta para o ponteiro deste nó)
| Offset | Campo | Tipo | Descrição |
|--------|-------|------|-----------|
| `+0x0` | `left` | `RBNode *` | Filho esquerdo. |
| `+0x4` | `parent` | `RBNode *` | Pai. |
| `+0x8` | `right` | `RBNode *` | Filho direito. |
| `+0xC` | *(cor/dados)* | `int` | Não acessado aqui (geralmente cor em bit 0 ou byte separado). |

> **Nota:** `param_2` é `RBNode **` (ponteiro para o slot que contém o endereço do nó `x`). `iVar1` é o nó `x` (`*param_2`). `y` é o filho direito de `x` (`x->right`).

---

### 4. Passo a Passo (Lógica da Rotação à Esquerda)

1.  **Obter nó `x`**: `x = *param_2`.
2.  **Obter nó `y` (filho direito)**: `y = x->right`.
3.  **Mover subárvore esquerda de `y` para direita de `x`**:
    *   `x->right = y->left`.
    *   Se `y->left != nil`: `y->left->parent = x`.
4.  **Ajustar pai de `y`**: `y->parent = x->parent`.
5.  **Atualizar referência do pai (ou raiz) para apontar para `y`**:
    *   Se `param_2` aponta para o slot da raiz (`param_2 == *(tree->rootRef)`): `*rootRef = y`.
    *   Senão, se `x` era filho esquerdo (`x == parent->left`): `parent->left = y`.
    *   Senão (filho direito): `parent->right = y`.
6.  **Finalizar rotação**:
    *   `y->left = x`.
    *   `x->parent = y`.

---

### 5. Chamadas Importantes
*Nenhuma chamada de função externa (`CALL`) detectada. Operação puramente de manipulação de ponteiros (inline).*

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Definições de estrutura (inferência baseada em offsets)
typedef struct RBNode {
    struct RBNode *left;   // +0x0
    struct RBNode *parent; // +0x4
    struct RBNode *right;  // +0x8
    // int color_or_data;   // +0xC (não usado aqui)
} RBNode;

typedef struct RBTree {
    int unknown_0x0;       // +0x0
    RBNode **rootRef;      // +0x4 (ponteiro para o slot da raiz, ex: &root ou &nil->left)
} RBTree;

// Sentinela global (nil)
extern RBNode *g_nilNode; // DAT_100faee0

// __thiscall: ECX = this (tree), EDX/Stack = param_2 (slot do nó x)
void __thiscall RBTree_RotateLeft(RBTree *tree, RBNode **xSlot)
{
    RBNode *x = *xSlot;           // iVar1 = *param_2
    RBNode *y = x->right;         // *(int *)(iVar1 + 8)

    // 1. Move subárvore esquerda de y para direita de x
    x->right = y->left;           // *param_2 = *(int *)(iVar1 + 8) -> *param_2 = y->left
    if (y->left != g_nilNode) {   // if (*(int *)(iVar1 + 8) != DAT_100faee0)
        y->left->parent = x;      // *(int **)(*(int *)(iVar1 + 8) + 4) = param_2
    }

    // 2. Ajusta pai de y
    y->parent = x->parent;        // *(int *)(iVar1 + 4) = param_2[1]

    // 3. Atualiza ligação do pai (ou raiz) para apontar para y
    // Verifica se xSlot é o slot da raiz (tree->rootRef)
    if (xSlot == tree->rootRef) { // if (param_2 == *(int **)(*(int *)(param_1 + 4) + 4))
        *tree->rootRef = y;       // *(int *)(*(int *)(param_1 + 4) + 4) = iVar1
    }
    else {
        RBNode *parent = x->parent; // piVar2 = (int *)param_2[1]
        // Verifica se x era filho esquerdo (offset +0x8 = left? Não, offset +0x0=left, +0x8=right)
        // CUIDADO: O código original faz: if (param_2 == (int *)piVar2[2]) -> piVar2[2] = iVar1
        // piVar2[2] é parent->right (offset +0x8).
        // Logo: if (x == parent->right) -> parent->right = y; else parent->left = y.
        
        if (x == parent->right) { // if (param_2 == (int *)piVar2[2])
            parent->right = y;    // piVar2[2] = iVar1
        }
        else {
            parent->left = y;     // *piVar2 = iVar1
        }
    }

    // 4. Finaliza rotação
    y->left = x;                  // *(int **)(iVar1 + 8) = param_2
    x->parent = y;                // param_2[1] = iVar1
}
```

---

### 7. Observações Finais
*   A assinatura `__thiscall` com `int *param_2` (na stack/EDX) indica que a função recebe o **endereço do ponteiro do nó** (`RBNode **`), não o nó diretamente. Isso é essencial para permitir a modificação da raiz da árvore ou do ponteiro do pai (`left`/`right`) de forma unificada.
*   A estrutura da árvore (`param_1`) parece conter apenas um ponteiro para o "slot da raiz" (`rootRef` em `+0x4`), não a raiz diretamente. Isso sugere que a raiz pode ser armazenada como `nil->left` (padrão comum em implementações sentinela) ou que a árvore é apenas um wrapper para o sentinela.
*   Offsets dos nós (`left=0, parent=4, right=8`) confirmam layout padrão de 12 bytes (0xC) antes de dados de cor/valor.