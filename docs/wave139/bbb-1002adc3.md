## Relatório de Análise: `FUN_1002adc3` (Busca em Árvore Binária)

### 1. Nome Provável
**`Tree_FindNode`** ou **`BST_LocateInsertionPoint`** (inferência)
*   Função genérica de travessia em árvore binária de busca (BST) para encontrar o nó onde uma chave (`param_2`) seria inserida ou o nó pai folha mais próximo.

### 2. Assinatura e Parâmetros
```cpp
// Convenção: __thiscall (ECX = param_1)
Node* __thiscall Tree_FindNode(TreeRoot* this, const uint* keyPtr);
```

| Parâmetro | Tipo | Registrador/Stack | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `TreeRoot*` | `ECX` (this) | Ponteiro para a estrutura raiz/cabeçalho da árvore. |
| `param_2` | `uint*` | Stack (`[ESP+4]`) | Ponteiro para a chave de busca (valor `uint32` a ser comparado). |

**Retorno:** `Node*` (ponteiro para o nó encontrado — geralmente o pai do local de inserção ou o nó sentinela se a árvore estiver vazia).

---

### 3. Globais e Estruturas (Offsets)

#### Global
| Endereço | Símbolo | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100FAF1C` | `DAT_100faf1c` | `Node*` | **Sentinela (Nil Node)** — marca fim de folha (equivalente a `NULL` em BSTs com sentinela). |

#### Estrutura: `TreeRoot` (Offset base `param_1`)
| Offset | Tipo | Campo (inferência) | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x0` | `void*` | `vtable` / `flags` | Não acessado diretamente. |
| `+0x4` | `Node*` | `rootNodePtr` | `puVar1 = *(undefined4**)(param_1 + 4);` — Ponteiro para o nó que aponta para a raiz real (ou nó cabeça). |

#### Estrutura: `Node` (Tamanho mínimo: 0x10 bytes)
| Offset | Tipo | Campo (inferência) | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x0` | `Node*` | `left` | `puVar3 = (undefined4 *)*puVar2;` — Filho esquerdo. |
| `+0x4` | `Node*` | `right` | `puVar3 = (undefined4 *)puVar2[2];` — Filho direito. |
| `+0x8` | `Node*` | `parent` / `up` | `puVar2 = (undefined4 *)puVar1[1];` — Ponteiro para pai (ou próximo na lista de cabeçalho). |
| `+0xC` | `uint32` | `key` | `puVar2[3]` — Chave de comparação (`*param_2 < (uint)puVar2[3]`). |

> **Nota:** O acesso `puVar1[1]` no início sugere que `TreeRoot+4` aponta para um nó "cabeça" (header node) cujo `parent` (`+0x8`) aponta para a raiz real da árvore. Isso é padrão em implementações STL-like (ex: `std::_Tree_header`).

---

### 4. Passo a Passo (Lógica)

1.  **Obter Nó Inicial:**
    *   Lê `param_1 + 4` (`TreeRoot::rootNodePtr`) -> `puVar1` (Nó Cabeça).
    *   Lê `puVar1[1]` (`Node::parent` do nó cabeça) -> `puVar2` (Raiz real da árvore).

2.  **Verificar Árvore Vazia:**
    *   Compara `puVar2` (raiz) com `DAT_100faf1c` (Sentinela).
    *   Se iguais: árvore vazia. Retorna `puVar1` (Nó Cabeça).

3.  **Loop de Travessia (BST Padrão):**
    *   Enquanto `puVar2` não for Sentinela:
        *   **Comparação:** Dereferencia `param_2` (chave alvo) e compara com `puVar2[3]` (chave do nó atual).
        *   **Menor (`<`):**
            *   Vai para **Esquerda**: `puVar3 = *puVar2` (`Node::left`).
            *   Atualiza `puVar1 = puVar2` (salva o **pai** candidato).
        *   **Maior ou Igual (`>=`):**
            *   Vai para **Direita**: `puVar3 = puVar2[2]` (`Node::right`).
            *   `puVar1` **não** é atualizado (permanece no último nó onde foi para a esquerda).
        *   Atualiza `puVar2 = puVar3` (próximo nó).

4.  **Retorno:**
    *   Retorna `puVar1`.
    *   **Semântica:** Retorna o **nó pai** onde o novo nó seria anexado como **filho esquerdo**. Se a chave for maior que todas na árvore, retorna o nó cabeça (ou o último ancestral onde virou à direita).

---

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada no corpo. Função puramente algorítmica (walk de ponteiros).

---

### 6. Pseudocódigo Limpo (C++)

```cpp
// Estruturas inferidas (inferência)
struct Node {
    Node* left;      // +0x0
    Node* right;     // +0x4
    Node* parent;    // +0x8  (ou 'up' no nó cabeça)
    uint32_t key;    // +0xC
};

struct TreeRoot {
    void* vtable;    // +0x0
    Node* header;    // +0x4  (aponta para nó sentinela/cabeça)
};

// Global Sentinela (inferência)
extern Node* g_NilNode; // 0x100FAF1C

// Função Original: FUN_1002adc3
Node* __thiscall Tree_FindInsertionParent(TreeRoot* this, const uint32_t* keyPtr)
{
    // 1. Pega o nó cabeça (header)
    Node* header = this->header;           // *(Node**)(this + 4)
    
    // 2. Pega a raiz real (parent do header)
    Node* current = header->parent;        // header[1]

    // 3. Se árvore vazia (raiz == sentinela), retorna header
    if (current == g_NilNode) {
        return header;
    }

    // 4. Travessia BST
    uint32_t targetKey = *keyPtr;
    Node* lastLeftTurnParent = header;     // puVar1 inicia como header

    while (current != g_NilNode) {
        if (targetKey < current->key) {    // current[3]
            // Vai para esquerda: salva este nó como pai candidato
            lastLeftTurnParent = current;
            current = current->left;       // current[0]
        } else {
            // Vai para direita: não atualiza pai candidato
            current = current->right;      // current[2]
        }
    }

    // 5. Retorna o nó onde devemos pendurar o novo nó à ESQUERDA
    return lastLeftTurnParent;
}
```

---

### 7. Observações Finais
*   **Comportamento de Duplicatas:** Chaves iguais (`>=`) vão para a **direita**. A função retorna o pai para inserção à **esquerda**.
*   **Uso Comum:** Esta rotina é tipicamente chamada por `insert` ou `lower_bound`. O chamador verifica se `retorno->left == sentinela` e `chave < retorno->key` para confirmar ponto de inserção único, ou trata duplicatas na direita.
*   **Otimização:** O compilador otimizou a estrutura do loop (`do-while` invertido) e manteve variáveis em registradores (`puVar1`, `puVar2`, `puVar3`).