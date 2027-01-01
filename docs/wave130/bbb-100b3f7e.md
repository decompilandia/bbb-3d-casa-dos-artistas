## Relatório de Análise: `FUN_100b3f7e` (Rotação à Direita - Red-Black Tree)

### 1. Identificação
*   **Nome Provável:** `Tree_RotateRight` / `RBTree_RightRotate` / `Map_RotateRight`
*   **Convenção de Chamada:** `__thiscall` (Método de instância C++, `this` em `ECX`/`param_1`)
*   **Arquitetura:** x86 (32-bit)
*   **Engine:** Blitz3D (BBB3D / Casa dos Artistas)

### 2. Assinatura Reconstruída
```cpp
void __thiscall Tree::RotateRight(Tree* this, Node* x);
```
*   **`this` (`param_1`)**: Ponteiro para a estrutura da Árvore (contém raiz/sentinela no offset `+4`).
*   **`x` (`param_2`)**: Ponteiro para o nó (`Node*`) que será rotacionado para baixo (pai na rotação).

### 3. Estruturas de Dados Inferidas (Offsets)

#### Nó da Árvore (`Node` / `RBNode`) - Tamanho mínimo: 0xC (12 bytes)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `Node*` | `left` | Filho esquerdo. |
| `+0x4` | `Node*` | `parent` | Nó pai. |
| `+0x8` | `Node*` | `right` | Filho direito. |
| *Outros* | *?* | `color`, `key`, `value` | Provavelmente seguem após `+0xC` (não acessados aqui). |

#### Estrutura da Árvore (`Tree` / `RBTree`) - Offset relevante
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x4` | `Node*` | `root` (ou `header`) | Ponteiro para a raiz da árvore (ou nó sentinela *header* cujo `parent` aponta para a raiz). |

#### Variável Global
| Endereço | Símbolo | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_1011e8a0` | `g_NilNode` / `Sentinel` | `Node*` | Nó sentinela (NIL) representando folhas nulas (comum em implementações CLR de Red-Black Trees). |

---

### 4. Análise Passo a Passo (Lógica de Rotação à Direita)

A função implementa a **Rotação à Direita (Right Rotate)** padrão de Árvores Rubro-Negras (Red-Black Tree) / AVL, baseada no pseudocódigo do *CLRS (Introduction to Algorithms)*.

**Entrada:** Nó `x` (`param_2`).
**Objetivo:** Fazer `y = x->left` subir para a posição de `x`, e `x` descer para a direita de `y`.

1.  **Identificar `y` (Filho Esquerdo):**
    `iVar1 = *param_2;` → `y = x->left` (Offset `0x0`).
2.  **Transferir Subárvore Direita de `y` para `x`:**
    `*param_2 = *(int *)(iVar1 + 8);` → `x->left = y->right` (Offset `0x8`).
3.  **Atualizar Pai da Subárvore Transferida (se não for NIL):**
    `if (y->right != g_NilNode) y->right->parent = x;` (Offset `0x4` no filho).
4.  **Linkar `y` ao Pai de `x`:**
    `*(int *)(iVar1 + 4) = param_2[1];` → `y->parent = x->parent`.
5.  **Atualizar Referência do Pai (ou Raiz) para apontar para `y`:**
    *   **Caso Raiz:** `if (x == Tree->root) Tree->root = y;`
        *   *Implementação:* `param_2 == *(int **)(*(int *)(param_1 + 4) + 4)` → Verifica se `x` é a raiz (acessada via `Tree+4` -> Header/Root -> `parent`/pointer).
    *   **Caso Filho Esquerdo:** `else if (x == x->parent->left) x->parent->left = y;`
    *   **Caso Filho Direito:** `else x->parent->right = y;`
6.  **Finalizar Rotação:**
    `*(int **)(iVar1 + 8) = param_2;` → `y->right = x`.
    `param_2[1] = iVar1;` → `x->parent = y`.

---

### 5. Chamadas Importantes / Dependências
*   **Nenhuma chamada de função externa (`CALL`)** detectada no corpo. É uma rotina "leaf" de manipulação de ponteiros de alta performance.
*   **Acesso Global:** Leitura de `DAT_1011e8a0` (Sentinela NIL).

---

### 6. Pseudocódigo Limpo (C++ Moderno)

```cpp
// Estruturas inferidas (inferência)
struct Node {
    Node* left;      // +0x0
    Node* parent;    // +0x4
    Node* right;     // +0x8
    // char color;    // +0xC (provável)
    // void* key;     // +0x10 (provável)
    // void* value;   // +0x14 (provável)
};

struct Tree {
    // ... outros campos ...
    Node* root_or_header; // +0x4 (Ponteiro para Header Sentinela ou Raiz direta)
    // ...
};

// Variável Global (inferência)
extern Node* g_NilNode; // DAT_1011e8a0

// ---------------------------------------------------------
// FUN_100b3f7e -> Tree::RotateRight
// ---------------------------------------------------------
void __thiscall Tree::RotateRight(Node* x)
{
    // 1. y = filho esquerdo de x
    Node* y = x->left;

    // 2. Transforma subárvore direita de y em subárvore esquerda de x
    x->left = y->right;
    
    // 3. Se a subárvore movida não for NIL, atualiza seu pai para x
    if (y->right != g_NilNode) {
        y->right->parent = x;
    }

    // 4. Liga y ao pai original de x
    y->parent = x->parent;

    // 5. Atualiza o pai (ou a raiz da árvore) para apontar para y
    // Lógica: param_1+4 aponta para Header. Header->parent (offset 4) é a Root.
    // Condição: x == Root?
    Node* root = *reinterpret_cast<Node**>(reinterpret_cast<uintptr_t>(this) + 4); // Tree->root_or_header
    // Nota: O código original faz: *(int *)(param_1 + 4) -> Header, depois +4 -> Root.
    // Assumindo que 'root' aponta para o nó raiz real.
    
    if (x == root) { // (inferência: comparação com raiz real)
        // Atualiza raiz no Header/Tree
        *reinterpret_cast<Node**>(reinterpret_cast<uintptr_t>(root) + 4) = y; 
        // ^ Escrita em Header->parent (offset 4) = y
    }
    else if (x == x->parent->left) { // x era filho esquerdo?
        x->parent->left = y;
    }
    else { // x era filho direito
        x->parent->right = y;
    }

    // 6. Coloca x à direita de y
    y->right = x;
    x->parent = y;
}
```

---

### 7. Notas Finais & Inferências Críticas
1.  **Estrutura Header/Sentinela (Inferência Forte):** O acesso `*(int *)(param_1 + 4) + 4` sugere fortemente o padrão **Sentinela Header** (comum no STL/MSVC RB Tree):
    *   `Tree+4` = `Header*`
    *   `Header->parent` (offset 4) = `Root Node*`
    *   `Header->left` = `Min Node`, `Header->right` = `Max Node`.
    *   A comparação `param_2 == *(int **)(Header + 4)` confirma "x é a raiz?".
    *   A escrita `*(int *)(Header + 4) = iVar1` confirma "atualiza raiz para y".
2.  **Nó NIL Global:** `DAT_1011e8a0` é o sentinela compartilhado para todas as folhas nulas. Não é `nullptr` (0), mas um endereço válido de um nó estático com `left/right/parent` apontando para si mesmo ou para o header.
3.  **Ausência de Balanceamento de Cor:** Esta função **apenas** faz a rotação estrutural. A correção de cores (Red/Black) é feita na função chamadora (`InsertFixup` / `DeleteFixup`).
4.  **`__thiscall`:** Confirma que é método de classe C++ (`Tree::RotateRight`). O `this` (`param_1`) é usado apenas para acessar a raiz (`+4`).