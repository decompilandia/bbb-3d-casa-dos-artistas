## Relatório de Análise: Função de Rotação de Árvore (Blitz3D/BBB3D)

### 1. Nome Provável
**`Tree_RightRotate`** (ou `RB_RightRotate` / `AVL_RightRotate`)
*Realiza uma rotação à direita (Right Rotation) em uma árvore binária balanceada (provavelmente Red-Black Tree), ajustando ponteiros de pai, filho esquerdo e direito, e atualizando a raiz da árvore se necessário.*

---

### 2. Assinatura e Parâmetros
```cpp
void __thiscall Tree_RightRotate(Tree *this, Node *y);
```
| Parâmetro | Tipo | Convenção | Descrição |
| :--- | :--- | :--- | :--- |
| `this` (param_1) | `Tree *` | `ECX` (`__thiscall`) | Ponteiro para a estrutura de controle da árvore (contém ponteiro para sentinela/nil). |
| `y` (param_2) | `Node *` | Stack/Reg | Ponteiro para o nó **pivô** (nó que descerá para a direita). |

---

### 3. Estruturas de Dados Inferidas (Offsets)

#### **Nó da Árvore (`Node`)** — Tamanho mínimo: 0xC (12 bytes)
| Offset | Tipo | Campo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `Node *` | `left` | Filho esquerdo. |
| `+0x4` | `Node *` | `parent` | Pai. |
| `+0x8` | `Node *` | `right` | Filho direito. |
| `+0xC` | ... | `data` | Dados do nó (chave, valor, cor, etc.) — *não acessado nesta função*. |

#### **Estrutura da Árvore (`Tree`)** — Offset relevante
| Offset | Tipo | Campo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x4` | `Node *` | `sentinel` | Ponteiro para o nó **Sentinela (NIL)**. A sentinela atua como nó folha nulo e **cabeçalho da árvore**: seu campo `parent` (offset 0x4) aponta para a **Raiz (Root)** real. |

#### **Global**
| Endereço | Símbolo | Descrição |
| :--- | :--- | :--- |
| `DAT_100faf1c` | `g_NilSentinel` | Endereço do nó sentinela global (marcador de nó nulo/folha). Comparado para checar `!= NIL`. |

---

### 4. Passo a Passo da Lógica

1.  **Identifica `x` (filho esquerdo de `y`)**  
    `x = y->left`. Se `x` for NIL, a rotação é inválida (código assume `x` válido).

2.  **Move subárvore direita de `x` para filho esquerdo de `y`**  
    `y->left = x->right`.  
    Se `x->right` não for NIL, atualiza o pai dele para `y`.

3.  **Ajusta pai de `x` para ser o antigo pai de `y`**  
    `x->parent = y->parent`.

4.  **Atualiza ponteiro do pai (ou raiz) para apontar para `x`**  
    - Se `y` era a **raiz** (`y == tree->sentinel->parent`):  
      `tree->sentinel->parent = x` (atualiza raiz da árvore).  
    - Senão, se `y` era **filho direito** do pai:  
      `y->parent->right = x`.  
    - Senão (`y` era filho esquerdo):  
      `y->parent->left = x`.

5.  **Finaliza rotação: `x` sobe, `y` desce à direita**  
    `x->right = y`  
    `y->parent = x`

---

### 5. Chamadas Importantes / Dependências
- **Nenhuma chamada de função externa** — rotina puramente de manipulação de ponteiros (inlineável).
- Acesso direto à global `DAT_100faf1c` (sentinela NIL) para checagem de nulo.

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Definições de estrutura baseadas na análise de offsets (inferência)
typedef struct Node_t {
    struct Node_t *left;   // +0x0
    struct Node_t *parent; // +0x4
    struct Node_t *right;  // +0x8
    // ... dados (cor, chave, valor) a partir de +0xC
} Node;

typedef struct Tree_t {
    int         unk_0;          // +0x0 (contador? flags?)
    Node       *sentinel;       // +0x4 Ponteiro para nó NIL global (sentinela)
    // ...
} Tree;

// Global: Nó sentinela compartilhado (NIL)
extern Node *g_NilSentinel; // DAT_100faf1c

// -----------------------------------------------------------
// Rotação à Direita (Right Rotate)
// this: árvore (ECX), y: nó pivô (param_2)
// -----------------------------------------------------------
void __thiscall Tree_RightRotate(Tree *this, Node *y)
{
    Node *x = y->left;                 // iVar1 = *param_2 (offset 0x0)

    // 1. Move subárvore direita de x para esquerda de y
    y->left = x->right;                // *param_2 = *(iVar1 + 8)
    if (x->right != g_NilSentinel) {   // *(iVar1 + 8) != DAT_100faf1c
        x->right->parent = y;          // *(*(iVar1 + 8) + 4) = param_2
    }

    // 2. Liga x ao pai de y
    x->parent = y->parent;             // *(iVar1 + 4) = param_2[1]

    // 3. Atualiza pai (ou raiz) para apontar para x
    // this->sentinel->parent == Root da árvore
    if (y == this->sentinel->parent) { // param_2 == *(*(param_1 + 4) + 4)
        this->sentinel->parent = x;    // *(*(param_1 + 4) + 4) = iVar1
    }
    else {
        Node *p = y->parent;           // piVar2 = param_2[1]
        if (y == p->right) {           // param_2 == piVar2[2] (offset 0x8)
            p->right = x;              // piVar2[2] = iVar1
        }
        else {
            p->left = x;               // *piVar2 = iVar1 (offset 0x0)
        }
    }

    // 4. Finaliza rotação: x sobe, y desce à direita
    x->right = y;                      // *(iVar1 + 8) = param_2
    y->parent = x;                     // param_2[1] = iVar1
}
```

---

### 7. Observações Finais
- **Padrão clássico de Red-Black Tree** (ex: implementação do kernel Linux, STL `std::map`, ou livro *Introduction to Algorithms* / CLRS).
- A sentinela (`g_NilSentinel`) serve duplo propósito: **NIL** (folhas nulas) e **Header** (acesso O(1) à raiz via `sentinel->parent`).
- A função assume que `y->left != NIL` (pré-condição do chamador).
- Nenhuma manipulação de **cor (Red/Black)** ocorre aqui; isso é feito no chamador (`InsertFixup` / `DeleteFixup`).