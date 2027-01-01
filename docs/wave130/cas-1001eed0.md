## Relatório de Análise: `FUN_1001eed0` (Busca em Árvore Binária)

### 1. Nome Provável
**`FindNodeByKey`** ou **`TreeFindLowerBound`** (inferência)
*   Função membro (`__thiscall`) que percorre uma estrutura de árvore binária de busca (BST) a partir de um nó raiz armazenado no objeto `this`, procurando o nó com a maior chave menor que um valor alvo (predecessor) ou o local de inserção.

### 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (this) | `param_1` | `TreeContainer *` | Ponteiro para o objeto container que possui o ponteiro para a raiz da árvore no offset `+4`. |
| `EDX` / Stack | `param_2` | `TreeNode **` | **Saída**: Ponteiro para variável que receberá o endereço do nó encontrado (ou sentinela/raiz). |
| `EAX` / Stack | `param_3` | `uint *` | **Entrada**: Ponteiro para a chave de busca (`uint` alvo). |

### 3. Globais e Estruturas (Offsets)

#### Global: `DAT_1012b63c`
*   **Nome Provável:** `g_TreeSentinel` ou `g_NilNode` (inferência)
*   **Papel:** Nó sentinela (NIL) que representa folhas vazias (`left`/`right` de folhas) e pai da raiz. Verificado em `puVar2 != DAT_1012b63c`.

#### Estrutura: `TreeNode` (Tamanho mínimo: 16 bytes / 0x10)
*   Baseada nos acessos a `puVar1` (ponteiro para nó atual).
| Offset | Tipo | Nome Provável | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x00` | `TreeNode *` | `left` | `*puVar1` — Filho esquerdo (chaves menores). |
| `+0x04` | `TreeNode *` | `right` | `puVar1[1]` — Filho direito (chaves maiores). **Nota:** `puVar3[1]` é o acesso inicial à raiz. |
| `+0x08` | `TreeNode *` | `parent` | `puVar1[2]` — Pai do nó. Usado para subir na árvore quando a chave alvo é menor/igual à do nó atual. |
| `+0x0C` | `uint` | `key` | `puVar1[3]` — Chave de ordenação (valor `uint`). Comparada com `*param_3`. |

#### Estrutura: `TreeContainer` (Offset conhecido: `+0x04`)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x04` | `TreeNode *` | `root` | Ponteiro para o nó raiz da árvore (ou sentinela se vazia). Acessado via `*(param_1 + 4)`. |

---

### 4. Passo a Passo (Lógica do Algoritmo)

1.  **Inicialização:**
    *   Carrega `root` do container (`param_1 + 4`) em `puVar3` (variável `last_valid` / candidato a resultado).
    *   Verifica se a árvore não está vazia: compara `root->right` (`puVar3[1]`) com o sentinela `DAT_1012b63c`.
        *   Se `root->right == sentinela`: Árvore vazia ou apenas sentinela. Salva `root` (sentinela) em `*param_2` e retorna.

2.  **Loop de Busca (`do-while`):**
    *   Define `puVar1` (atual) como `root->right` (o nó raiz real, já que `root` parece ser um nó cabeçalho/sentinela pai).
    *   **Enquanto `puVar1` não for sentinela:**
        *   **Compara Chave:** `puVar1->key` (`puVar1[3]`) com `*param_3` (chave alvo).
        *   **Caso 1: Chave do Nó < Chave Alvo (`puVar1[3] < *param_3`)**
            *   O nó atual é candidato a predecessor (maior chave menor que alvo).
            *   Atualiza `puVar3` (resultado) = `puVar1`.
            *   Desce para **filho direito** (`puVar1->right` / `puVar1[2]`).
        *   **Caso 2: Chave do Nó >= Chave Alvo**
            *   O nó atual é muito grande (ou igual). O predecessor (se houver) está à esquerda.
            *   **Não atualiza `puVar3`** (mantém o último válido menor que alvo).
            *   Desce para **filho esquerdo** (`puVar1->left` / `*puVar1`).
    *   Fim do loop quando atinge sentinela (folha NIL).

3.  **Finalização:**
    *   Escreve o último nó válido encontrado (`puVar3`) em `*param_2`.
    *   Retorna.

---

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada no corpo. É um algoritmo puro de travessia de ponteiros (walker).

---

### 6. Pseudocódigo Limpo (C-style)

```c
// Estruturas inferidas (inferência)
typedef struct TreeNode_s {
    struct TreeNode_s *left;      // +0x00
    struct TreeNode_s *right;     // +0x04
    struct TreeNode_s *parent;    // +0x08
    uint32_t           key;       // +0x0C
} TreeNode;

typedef struct TreeContainer_s {
    // ... outros campos ...
    TreeNode *root;               // +0x04 (Ponteiro para nó cabeçalho/sentinela pai)
} TreeContainer;

// Sentinela global (inferência)
extern TreeNode *g_TreeSentinel;  // DAT_1012b63c

// ---------------------------------------------------------

/**
 * Encontra o nó com a maior chave estritamente menor que 'targetKey' (Predecessor).
 * Se não houver (todas chaves >= targetKey), retorna o nó cabeçalho/sentinela (root).
 * 
 * @param this       Container da árvore (ECX)
 * @param outNode    Ponteiro para receber o nó resultado (EDX/Stack)
 * @param targetKey  Ponteiro para a chave alvo (EAX/Stack)
 */
void __thiscall Tree_FindPredecessor(TreeContainer *this, TreeNode **outNode, uint32_t *targetKey)
{
    TreeNode *header = this->root;           // param_1 + 4
    TreeNode *sentinel = g_TreeSentinel;     // DAT_1012b63c
    
    // O nó raiz real é o 'right' do header (convencao header->right = root)
    TreeNode *current = header->right;       // puVar3[1]
    
    // Se árvore vazia (header->right == sentinel)
    if (current == sentinel) {
        *outNode = header;
        return;
    }

    TreeNode *result = header;               // puVar3 inicia no header

    // Loop padrão de busca BST para encontrar predecessor
    do {
        if (current->key < *targetKey) {     // puVar1[3] < *param_3
            // current é candidato a predecessor (chave menor que alvo)
            result = current;                // puVar3 = puVar1
            current = current->right;        // puVar1 = puVar1[2] (filho direito)
        } else {
            // current->key >= targetKey: desce à esquerda, mantém 'result' anterior
            current = current->left;         // puVar1 = *puVar1 (filho esquerdo)
        }
    } while (current != sentinel);           // puVar2 != DAT_1012b63c

    *outNode = result;
}
```

### Observações Finais
*   **Convenção de Header/Sentinela:** O código assume uma estrutura onde `this->root` (offset 4) aponta para um **nó cabeçalho** (header), cujo filho `right` é a raiz real da árvore e `parent` aponta para a sentinela global. Isso é típico de implementações de `std::map`/`std::set` (RB-Tree) ou Árvores AVL otimizadas.
*   **Semântica de "Menor Estrito":** A comparação `if (key < target)` garante que chaves **iguais** à alvo **não** atualizam o resultado. A função retorna o predecessor estrito (maior chave `< target`).
*   **Retorno em Árvore Vazia:** Retorna o próprio `header` (nó cabeçalho), não a sentinela global diretamente (embora `header->right` seja a sentinela).