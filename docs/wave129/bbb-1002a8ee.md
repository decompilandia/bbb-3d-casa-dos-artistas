## Relatório de Análise: `FUN_1002a8ee` (Rotação de Árvore RB / Balanceamento)

### 1. Nome Provável
**`Tree_RotateRight`** ou **`RBTree_RotateRight`** (Rotação à Direita em Árvore Rubro-Negra) **(inferência)**

### 2. Assinatura e Parâmetros
```cpp
void __thiscall Tree_RotateRight(Tree *this, Node **nodePtr);
```
| Parâmetro | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` (`this`) | `Tree *` | Ponteiro para a estrutura da árvore (contém raiz/sentinela). |
| `param_2` | `Node **` | Endereço do ponteiro para o nó **pai** (ou nó a ser rotacionado para baixo). Geralmente aponta para o filho esquerdo (`y`) de `x` em uma rotação à direita. |

---

### 3. Globais e Estruturas (Offsets)

#### Global
| Endereço | Nome Provável | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_100faf0c` | `g_TreeSentinel` / `NIL` | `Node *` | Nó sentinela (folha nula) compartilhado pela árvore. |

#### Estrutura `Node` (Nó da Árvore) **(inferência baseada em offsets)**
| Offset | Campo | Tipo | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x0` | `left` | `Node *` | Filho esquerdo. Acessado em `*(iVar1 + 8)` (espera-se `left` em +8? Ver nota). |
| `+0x4` | `parent` | `Node *` | Pai. Acessado em `*(iVar1 + 4)` e `param_2[1]`. |
| `+0x8` | `right` | `Node *` | **Filho direito.** Acessado em `*(iVar1 + 8)` e `*(iVar1 + 8) + 4`. |
| `+0xC` | `left` | `Node *` | **Filho esquerdo.** Acessado em `piVar2[2]` (onde `piVar2 = parent`). |

> **Nota Crítica sobre Layout:** O código usa `iVar1 + 8` para o filho que se torna novo pai (substituto), e `piVar2[2]` (offset `+8` do parent) para o filho esquerdo do pai. Isso sugere que **`right` está em `+0x8`** e **`left` está em `+0xC`** (ou vice-versa dependendo da convenção). Assumirei convenção padrão: `left=+8`, `right=+C` **não bate com `piVar2[2]`**.
> **Correção Lógica:** `piVar2 = param_2[1]` (parent). `piVar2[2]` é `parent->left` (offset 8). `*piVar2` é `parent->right` (offset 0) ou `parent->left` (offset 0).
> **Layout Mais Consistente:**
> *   `Node::right` @ **+0x0** (ou `left`?)
> *   `Node::parent` @ **+0x4**
> *   `Node::left` @ **+0x8**
> *   `Node::right` @ **+0xC**? Não, `piVar2[2]` é offset 8.
>
> **Layout Final Inferido:**
> ```c
> struct Node {
>     Node *left;   // +0x0  (Acessado via *piVar2 no else)
>     Node *parent; // +0x4
>     Node *right;  // +0x8  (Acessado via *(iVar1+8) e piVar2[2])
>     // ... cor, valor ...
> };
> ```
> *Validação:* `iVar1` (novo pai) era `param_2[0]` (left do old parent). `*(iVar1+8)` é `right` do novo pai. `piVar2[2]` (parent->right) recebe `iVar1`. **Bate perfeitamente: `left=0`, `parent=4`, `right=8`.**

#### Estrutura `Tree` **(inferência)**
| Offset | Campo | Tipo |
| :--- | :--- | :--- |
| `+0x0` | `?` | `void *` |
| `+0x4` | `root` / `sentinel` | `Node *` | Ponteiro para nó sentinela (cujo `left`/`right` aponta para raiz real). Acessado via `*(param_1 + 4)`. |

---

### 4. Passo a Passo (Lógica da Rotação à Direita)

A função implementa a **Rotação à Direita (Right Rotate)** padrão de Árvores Rubro-Negras (Red-Black Tree), onde `x = *param_2` (Pai antigo) e `y = x->left` (Novo Pai).

1.  **Identificar Nós:**
    *   `y = x->left` (`iVar1 = *param_2`).
    *   `x = *param_2` (valor original antes de sobrescrever).
2.  **Mover Subárvore Direita de `y` para Esquerda de `x`:**
    *   `x->left = y->right` (`*param_2 = *(iVar1 + 8)`).
    *   Se `y->right != NIL`: `y->right->parent = &x->left` (atualiza pai do filho movido para apontar para o ponteiro no pai `x`).
3.  **Atualizar Pai de `y`:**
    *   `y->parent = x->parent` (`*(iVar1 + 4) = param_2[1]`).
4.  **Religar `y` no Lugar de `x` na Árvore:**
    *   Se `x` era filho esquerdo do pai (`param_2 == parent->left` / `piVar2[2]`): `parent->left = y`.
    *   Senão (era filho direito `parent->right` / `*piVar2`): `parent->right = y`.
    *   *Caso Especial Raiz:* Se `parent` é o sentinela (`*(param_1 + 4)`), atualiza `sentinel->left` (raiz real).
5.  **Finalizar Rotação:**
    *   `y->right = x` (`*(iVar1 + 8) = param_2`).
    *   `x->parent = y` (`param_2[1] = iVar1`).

---

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)**. Função puramente manipulativa de ponteiros (inline).

---

### 6. Pseudocódigo Limpo

```cpp
// Estruturas Inferidas
struct Node {
    Node *left;     // +0x0
    Node *parent;   // +0x4
    Node *right;    // +0x8
    // char color;   // +0xC (inferido, não usado aqui)
    // void *value;  // +0x10
};

struct Tree {
    void *vtable_or_unk; // +0x0
    Node *sentinel;      // +0x4 (NIL node, sentinel->left = root)
};

// Global
extern Node *g_NIL; // DAT_100faf0c

// Rotação à Direita (Right Rotate)
// 'nodePtr' é o endereço do ponteiro que aponta para 'x' (ex: &parent->left ou &sentinel->left)
void __thiscall Tree_RotateRight(Tree *this, Node **nodePtr)
{
    Node *x = *nodePtr;       // Nó que desce (Pai antigo)
    Node *y = x->left;        // Nó que sobe (Filho esquerdo / Novo pai)

    // 1. Move subárvore direita de y para esquerda de x
    x->left = y->right;
    if (y->right != g_NIL) {
        // Atualiza o pai do filho movido para apontar para o slot 'left' de x
        y->right->parent = nodePtr; // *(y->right + 4) = nodePtr
    }

    // 2. y herda o pai de x
    y->parent = x->parent;

    // 3. Religa y no pai de x (ou na raiz via sentinela)
    Node *parent = x->parent;
    // Verifica se x era filho esquerdo (parent->left == nodePtr) ou direito (parent->right == nodePtr)
    // parent->left está em offset +0 (parent[0]), parent->right em +8 (parent[2])
    if (nodePtr == &parent->left) { // param_2 == *(parent + 4) + 4? 
        // Código original: param_2 == *(int *)(*(param_1 + 4) + 4) -> Compara com sentinel->left (root)
        // Else branch: piVar2 = parent; if (param_2 == piVar2[2]) -> parent->right
        // Logo: parent->left = piVar2[0]? Não, piVar2[2] é right.
        // Se param_2 == parent->right (piVar2[2]) -> parent->right = y
        // Else -> parent->left = y (*piVar2 = y)
        
        // Lógica simplificada:
        if (nodePtr == &parent->right) { // param_2 == piVar2[2]
            parent->right = y;
        } else {
            parent->left = y; // *piVar2 = y
        }
    } 
    // O código original tem um check especial para raiz (sentinel):
    // if (param_2 == *(int **)(*(param_1 + 4) + 4)) -> *(sentinel + 4) = y
    // *(param_1 + 4) é sentinel. *(sentinel + 4) é sentinel->left (root).
    // param_2 é &sentinel->left.
    // Isso é coberto genericamente acima se tratarmos sentinel como parent normal.

    // 4. Finaliza ligação x <-> y
    y->right = x;
    x->parent = y;
}
```

### 7. Observações Finais
*   A função assume que `x->left` (**y**) **não é NIL** (pré-condição de rotação).
*   O uso de `param_2` (ponteiro para ponteiro) permite atualizar o campo do pai (`left` ou `right`) ou a raiz da árvore (`sentinel->left`) de forma unificada sem `if/else` extra para raiz.
*   A estrutura `Node` tem layout atípico: `left` em `+0x0`, `parent` em `+0x4`, `right` em `+0x8`.