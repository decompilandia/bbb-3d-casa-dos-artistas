## Relatório de Análise: `FUN_10005fed` (Busca em Árvore Binária)

### 1. Nome Provável
*   **`Tree_FindNode`** ou **`BST_FindInsertionPoint`** (inferência)
*   **Convenção de Chamada:** `__thiscall` (o ponteiro `this` está em `ECX`/`param_1`).

### 2. Parâmetros
| Reg/Stack | Nome (Decompilado) | Tipo Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `this` | `TreeRootWrapper *` | Ponteiro para uma estrutura wrapper que contém o ponteiro para a raiz da árvore no offset `+4`. |
| Stack / `param_2` | `keyPtr` | `int *` | Ponteiro para a chave de busca (inteiro de 32 bits). A comparação é feita com `*param_2`. |

### 3. Globais e Estruturas (Offsets)

#### Global
*   **`DAT_100fa884`** (Endereço: `0x100FA884`)
    *   **Papel:** Sentinela (NIL/Null Node) da árvore.
    *   **Uso:** Comparado com ponteiros de nó (`puVar2[1]`, `puVar3`) para verificar fim de árvore ou filho nulo.

#### Estrutura: `TreeNode` (Tamanho mínimo: 16 bytes / 0x10)
*Inferida pelo acesso a índices de `puVar2` (ponteiro para nó).*

| Offset | Tipo | Nome Sugerido | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x00` | `TreeNode *` | `left` | `*puVar2` — Filho esquerdo. Acessado quando `key >= node->key`. |
| `+0x04` | `TreeNode *` | `right` | `puVar2[1]` — Filho direito. Acessado quando `key < node->key`. |
| `+0x08` | `TreeNode *` | `parent` | `puVar2[2]` — Pai. Usado para retroceder (backtrack) quando se desce à direita. |
| `+0x0C` | `int` | `key` | `puVar2[3]` — Chave do nó. Comparada com `*param_2`. |

#### Estrutura: `TreeRootWrapper` (Tamanho mínimo: 8 bytes)
*Inferida pelo acesso a `param_1`.*

| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `unknown` | `field_0` | Não acessado nesta função. |
| `+0x04` | `TreeNode *` | `root` | Ponteiro para o nó raiz da árvore (ou sentinela se vazia). |

### 4. Passo a Passo (Lógica do Algoritmo)

1.  **Inicialização:** Obtém o ponteiro para o nó raiz (`root = this->root`).
2.  **Verificação Inicial:** Se o filho direito da raiz (`root->right`) **não** for a sentinela (`DAT_100fa884`), entra no loop de busca. *Nota: Se a árvore estiver vazia ou só tiver nós à esquerda da raiz, pula o loop e retorna a raiz.*
3.  **Loop de Busca (Enquanto `current != Sentinela`):**
    *   Mantém `lastValid` (inicialmente `root`) e `current` (inicialmente `root->right`).
    *   **Compara Chave:** `current->key` vs `*keyPtr`.
    *   **Caso `key < current->key` (Vai para Esquerda):**
        *   `next = current->left`.
        *   `lastValid` **não** é atualizado (permanece no ancestral onde virou à direita pela última vez, ou na raiz).
    *   **Caso `key >= current->key` (Vai para Direita):**
        *   `next = current->right`.
        *   `lastValid = current` (Atualiza o candidato a "pai de inserção" / predecessor).
    *   Atualiza `current = next`.
4.  **Retorno:** Retorna `lastValid` (o último nó visitado onde a busca virou à direita, ou a raiz inicial).

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** identificada no corpo. É uma rotina puramente algorítmica de travessia de ponteiros.

### 6. Pseudocódigo Limpo (C Style)

```c
// Estruturas Inferidas (inferência)
typedef struct TreeNode_s {
    struct TreeNode_s *left;    // +0x00
    struct TreeNode_s *right;   // +0x04
    struct TreeNode_s *parent;  // +0x08
    int                key;     // +0x0C
} TreeNode;

typedef struct TreeRootWrapper_s {
    void *field_0;              // +0x00 (não usado aqui)
    TreeNode *root;             // +0x04
} TreeRootWrapper;

// Sentinela Global (inferência)
extern TreeNode *g_TreeSentinel; // DAT_100fa884

// ---------------------------------------------------------

/**
 * Busca na árvore binária (BST) pelo ponto de inserção ou nó predecessor.
 * 
 * Lógica Específica: Inicia a busca a partir do filho DIREITO da raiz (root->right).
 * Retorna o último nó onde a busca virou para a DIREITA (maior chave <= key),
 * ou a raiz wrapper se a subárvore direita for vazia.
 * 
 * @param this   Wrapper da árvore (contém root em +4).
 * @param keyPtr Ponteiro para a chave inteira de busca.
 * @return TreeNode* Ponteiro para o nó encontrado (pode ser a sentinela ou root wrapper).
 */
TreeNode* __thiscall Tree_FindNodeOrInsertionPoint(TreeRootWrapper *this, int *keyPtr)
{
    TreeNode *root = this->root;
    TreeNode *current = root->right; // Começa no filho direito da raiz
    TreeNode *lastValid = root;      // Candidato a retorno (inicialmente a raiz)

    // Se a subárvore direita não for vazia (não sentinela), entra no loop
    if (current != g_TreeSentinel) 
    {
        do 
        {
            // Se chave de busca MENOR que chave do nó atual -> Vai para ESQUERDA
            if (*keyPtr < current->key) 
            {
                current = current->left;
                // lastValid NÃO muda ao ir para esquerda
            }
            // Se chave de busca MAIOR OU IGUAL -> Vai para DIREITA
            else 
            {
                current = current->right;
                lastValid = current; // Atualiza último válido ao descer à direita
            }
            
        } while (current != g_TreeSentinel);
    }

    return lastValid;
}
```

---

### Observações Finais (Inferências)
1.  **Raiz Artificial (Header Node):** O código trata `param_1` não como a raiz da árvore de dados, mas como um *wrapper* (cabeçalho). A busca real começa em `wrapper->right`. Isso é padrão em implementações de árvores sentinelas (ex: `std::map`/`_Rb_tree` do STL) onde o header aponta para a raiz real via `right` (ou `parent`).
2.  **Sentinela Compartilhada:** `DAT_100fa884` atua como `nil` para todos os ponteiros nulos (filhos e pai da raiz).
3.  **Semântica de Retorno:** A função retorna o **predecessor imediato** (maior nó `<= key`) ou o *header* se a chave for menor que todos os elementos da subárvore direita. **Não** retorna o nó exato se encontrado (não há verificação de igualdade para retorno imediato), sugerindo uso para **inserção** (`lower_bound`) ou iteração ordenada.
4.  **Estrutura do Nó:** O layout `[left, right, parent, key]` é atípico (geralmente `parent` fica no final ou início), mas consistente com os offsets `0, 4, 8, C` observados.