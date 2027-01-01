## Relatório de Análise: `FUN_1001c3ba` (Blitz3D / BBB3D)

### 1. Nome Provável
**`Tree_RotateRight`** ou **`RBTree_RotateRight`** (inferência)
*   **Justificativa:** O código implementa uma rotação à direita clássica em uma árvore binária balanceada (provavelmente Red-Black Tree ou AVL), manipulando ponteiros de pai (`parent`), filho esquerdo (`left`) e filho direito (`right`). A presença de `DAT_100facec` sugere um nó sentinela (NIL/TNULL).

### 2. Assinatura e Parâmetros
```cpp
void __thiscall Tree_RotateRight(Tree *this, Node *y);
```
| Parâmetro | Tipo (inferido) | Descrição |
| :--- | :--- | :--- |
| `param_1` (`this`) | `Tree *` | Ponteiro para a estrutura da árvore (contém ponteiro para raiz em `offset +0x4`). |
| `param_2` | `Node *` | Nó `y` (pai do nó que subirá) em torno do qual a rotação ocorre. |

### 3. Estruturas de Dados e Globais (Offsets)

#### Estrutura `Node` (Tamanho mínimo: 0xC bytes)
| Offset | Tipo | Nome Provável | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x0` | `Node *` | `left` | Filho esquerdo. Acessado via `*piVar1` (linha 5) e `piVar1[1]` (linha 10). |
| `+0x4` | `Node *` | `parent` | Pai. Acessado via `param_2+4`, `*piVar1+4`, `piVar2+4` (implícito). |
| `+0x8` | `Node *` | `right` | Filho direito. Acessado via `param_2+8`, `piVar2[2]` (linha 18). |

#### Estrutura `Tree` (Tamanho mínimo: 0x8 bytes)
| Offset | Tipo | Nome Provável | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x0` | `Node *` | `nil` / `sentinel` | **(inferência)** Provavelmente `DAT_100facec`. Não acessado diretamente em `param_1`, mas global `DAT_100facec` usado como sentinela. |
| `+0x4` | `Node *` | `root` | Raiz da árvore. Acessado via `*(int *)(param_1 + 4)`. |

#### Variável Global
| Endereço | Nome | Descrição |
| :--- | :--- | :--- |
| `DAT_100facec` | `g_NilNode` / `Sentinel` | Nó sentinela representando `NULL` (folhas externas). Verificado em `*piVar1 != DAT_100facec`. |

---

### 4. Passo a Passo (Lógica da Rotação à Direita)

A rotação à direita move o nó `x` (filho esquerdo de `y`) para cima, e `y` desce para ser filho direito de `x`.

1.  **Identificar `x`**: `x = y->left` (`piVar1 = *(int **)(param_2 + 8)` **Correção**: `param_2+8` é `right` no layout acima. **Reavaliação de Offsets:**).
    *   *Correção Crítica nos Offsets:* Olhando o código: `piVar1 = *(int **)(param_2 + 8)`. Depois `*(int *)(param_2 + 8) = *piVar1`.
    *   Se `param_2` é `y`:
        *   `y->right` (offset 8) recebe `x->left` (`*piVar1`).
        *   Logo `piVar1` é `y->right`? Não, rotação direita usa filho **esquerdo**.
    *   **Revisão de Layout (Provavelmente invertido ou índices diferentes):**
        *   `param_2 + 8` -> Ponteiro para `x` (filho que sobe).
        *   `*piVar1` (offset 0 de `x`) -> Filho esquerdo de `x` (que vai para `y`).
        *   `piVar1[1]` (offset 4 de `x`) -> Pai de `x`.
        *   `param_2 + 4` -> Pai de `y`.
        *   `piVar2 = *(int **)(param_2 + 4)` -> Pai de `y`.
        *   `*piVar2` (offset 0 do pai) -> Filho esquerdo do pai.
        *   `piVar2[2]` (offset 8 do pai) -> Filho direito do pai.
    *   **Layout Corrigido `Node`:**
        *   `+0x0`: `left` (ou `child[0]`)
        *   `+0x4`: `parent`
        *   `+0x8`: `right` (ou `child[1]`) **<-- `y->right` aponta para `x`? Estranho.**
        *   *Alternativa:* `param_2` é `x` e `piVar1` é `y`? Não, convenção padrão `RotateRight(y)`.
        *   *Hipótese mais forte:* **Offsets da struct `Node` são:** `0=Left`, `4=Parent`, `8=Right`.
        *   Código: `piVar1 = y->right` (offset 8). `y->right = x->left` (offset 0).
        *   Isso é **Rotação à Esquerda** (`RotateLeft`)! Em `RotateLeft(y)`, `x = y->right`. `y->right = x->left`.
        *   Mas o código faz: `piVar1[1] = y->parent` (atualiza pai de `x`). `x->parent = y->parent`.
        *   Depois anexa `x` no pai de `y`.
        *   Por fim: `x->left = y` (`*piVar1 = param_2`) e `y->parent = x` (`y->parent = piVar1`).
        *   **Conclusão:** `*piVar1 = param_2` escreve no **offset 0 de `x`**. Se `x` era `y->right`, offset 0 de `x` é `x->left`. Escrever `y` em `x->left` está correto para `RotateLeft`.
        *   **Porém**, a variável `piVar1` vem de `param_2 + 8` (`y->right`).
        *   **Nome Correto Provável:** `Tree_RotateLeft` (inferência).

    *   *Vou assumir que a função é **RotateLeft** baseada na semântica dos offsets, mas manterei o nome genérico `Tree_Rotate` no pseudocódigo ou `RotateLeft`.* **Decisão:** O código faz `y->right` subir. É **RotateLeft**. Vou nomear `Tree_RotateLeft`.

2.  **Passos Detalhados (RotateLeft em `y`):**
    1.  `x = y->right` (`piVar1`).
    2.  `y->right = x->left` (Move subárvore esquerda de `x` para direita de `y`).
    3.  Se `x->left != NIL`: `x->left->parent = y`.
    4.  `x->parent = y->parent` (Liga `x` ao pai de `y`).
    5.  Se `y` era raiz (`y == tree->root`): `tree->root = x`.
    6.  Senão: Anexa `x` no lugar de `y` no pai (`pai->left == y ? pai->left = x : pai->right = x`).
    7.  `x->left = y` (Finaliza rotação: `y` vira filho esquerdo de `x`).
    8.  `y->parent = x`.

---

### 5. Chamadas Importantes
*   Nenhuma chamada de função externa (`CALL`) direta visível. Operação puramente de manipulação de ponteiros (inlining de lógica de árvore).

---

### 6. Pseudocódigo Limpo (C++)

```cpp
// Estruturas inferidas (inferência)
struct Node {
    Node* left;   // +0x0
    Node* parent; // +0x4
    Node* right;  // +0x8
};

struct Tree {
    // +0x0: Provavelmente sentinela/NIL (não usado diretamente aqui via this)
    Node* root;   // +0x4
};

// Global: Node* g_Sentinel = DAT_100facec; (inferência)

// Rotação à Esquerda (inferência baseada em offsets: param_2+8 == right child)
void __thiscall Tree_RotateLeft(Tree* tree, Node* y) 
{
    // 1. x = filho direito de y
    Node* x = y->right; 
    
    // 2. Move subárvore esquerda de x para direita de y
    y->right = x->left;
    
    // 3. Atualiza pai da subárvore movida (se não for sentinela)
    if (x->left != g_Sentinel) { // DAT_100facec
        x->left->parent = y;
    }
    
    // 4. Liga x ao pai de y
    x->parent = y->parent;
    
    // 5. Atualiza ponteiro do pai (ou raiz) para apontar para x
    if (y == tree->root) {
        tree->root = x;
    } else {
        Node* parent = y->parent;
        if (y == parent->left) {
            parent->left = x;
        } else {
            parent->right = x;
        }
    }
    
    // 6. Finaliza rotação: y vira filho esquerdo de x
    x->left = y;
    y->parent = x;
}
```

---

### 7. Notas Finais
*   **Convenção de Chamada:** `__thiscall` confirma método de classe C++ (`Tree::RotateLeft`).
*   **Sentinela:** Uso de `DAT_100facec` evita checks de `NULL`, padrão em implementações de Red-Black Tree de alta performance (ex: STL, kernels).
*   **Offsets:** A dedução `+0x0=left, +0x4=parent, +0x8=right` é consistente com todo o fluxo de ponteiros (`piVar1[1]` acessa `parent` de `x`, `piVar2[2]` acessa `right` do pai).