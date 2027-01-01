## Relatório de Análise: `FUN_1002acac` (Busca em Árvore Binária)

### 1. Assinatura e Convenção
*   **Nome Provável:** `Tree_FindNode` / `Map_FindLowerBound` (inferência)
*   **Convenção:** `__thiscall` (o ponteiro `this` está em `ECX`/`param_1`)
*   **Retorno:** `undefined4 *` (ponteiro para nó encontrado ou sentinela)
*   **Parâmetros:**
    *   `param_1` (`this`): `int` - Ponteiro para o objeto container (raiz da árvore).
    *   `param_2`: `uint *` - Ponteiro para a chave de busca (valor `uint`).

---

### 2. Estruturas de Dados e Globais (Offsets)

#### Estrutura: `TreeNode` (Tamanho mínimo: 16 bytes / 0x10)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `TreeNode *` | `left` | Filho esquerdo (chaves menores). |
| `+0x4` | `TreeNode *` | `parent` | Pai do nó (usado para travessia/retorno). |
| `+0x8` | `TreeNode *` | `right` | Filho direito (chaves maiores/iguais). |
| `+0xC` | `uint` | `key` | Chave de ordenação (valor comparado). |

#### Estrutura: `TreeContainer` (Offset base `param_1`)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x4` | `TreeNode *` | `root` | Ponteiro para o nó raiz da árvore. |

#### Variável Global
| Endereço | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_100faf0c` | `TreeNode *` | `g_TreeSentinel` | Nó sentinela (nil/folha nula) marcando fim da árvore. |

---

### 3. Passo a Passo da Lógica

1.  **Inicialização:** Obtém o ponteiro para a raiz da árvore a partir do container (`param_1 + 4`).
2.  **Verificação Inicial:** Se o pai da raiz (`root->parent`) for a sentinela global, a árvore está vazia (ou mal inicializada); retorna a raiz (que provavelmente é a própria sentinela).
3.  **Loop de Busca (BST - Binary Search Tree):**
    *   Mantém `puVar1` como "candidato a resultado" (último nó onde foi para a direita) e `puVar2` como nó atual.
    *   **Comparação:** Compara a chave do nó atual (`current->key` em `+0xC`) com a chave alvo (`*param_2`).
    *   **Ramo Esquerdo (Chave Atual > Alvo):** Move para o filho esquerdo (`current->left` em `+0x0`). Atualiza `puVar1` para o nó atual (candidato a sucessor/limite inferior).
    *   **Ramo Direito (Chave Atual <= Alvo):** Move para o filho direito (`current->right` em `+0x8`). `puVar1` permanece inalterado.
    *   **Término:** Loop continua até o próximo nó (`puVar3`) ser a sentinela global (`DAT_100faf0c`).
4.  **Retorno:** Retorna `puVar1` (o último nó válido visitado onde a chave era `>=` alvo, ou a raiz se todos forem menores). **Comportamento:** Encontra o **Lower Bound** (menor chave `>=` alvo) ou o nó pai da posição de inserção.

---

### 4. Chamadas Importantes
*   **Nenhuma chamada de função externa identificada.** Lógica puramente iterativa de ponteiros.

---

### 5. Pseudocódigo Limpo (C Style)

```c
// Estruturas inferidas (inferência)
struct TreeNode {
    TreeNode* left;      // +0x0
    TreeNode* parent;    // +0x4
    TreeNode* right;     // +0x8
    uint32_t key;        // +0xC
};

struct TreeContainer {
    // +0x0: desconhecido (provavelmente count ou flags)
    TreeNode* root;      // +0x4
};

// Global
extern TreeNode* g_TreeSentinel; // DAT_100faf0c

// Função: Encontra Lower Bound (menor nó com key >= targetKey)
// Retorna o nó encontrado ou a sentinela/raiz se não houver candidato válido.
TreeNode* __thiscall Tree_FindLowerBound(TreeContainer* this, const uint32_t* targetKey)
{
    TreeNode* current = this->root;
    
    // Verifica se a árvore tem estrutura válida (root->parent != sentinela)
    // Nota: Em árvores com sentinela, root->parent costuma ser a própria sentinela.
    // Se root->parent == sentinela, a árvore está "vazia" ou só tem a raiz sentinela.
    if (current->parent != g_TreeSentinel) 
    {
        TreeNode* candidate = current; // Melhor candidato até agora (sucessor)
        TreeNode* next = current->parent; // Inicia olhando o 'parent' da raiz? 
                                          // ESTANHO: Geralmente começa em current. 
                                          // O código usa puVar2[1] (parent) como primeiro 'next'.
                                          // Isso sugere que 'root' aponta para um nó header/sentinela local
                                          // cujo 'parent' é a verdadeira raiz, OU a lógica é específica.

        // Re-análise do assembly:
        // puVar2 = root
        // puVar3 = root->parent (primeiro next)
        // Loop usa puVar3 como próximo nó a processar.
        // Se puVar2[3] (key) < target -> vai para left (puVar2[2]), candidate = puVar2
        // Else -> vai para right (puVar2[0])
        
        // Correção: O código trata 'root' (param_1+4) como um nó header.
        // O primeiro nó real examinado é root->parent.
        
        TreeNode* nextNode = current->parent; 
        
        while (nextNode != g_TreeSentinel)
        {
            current = nextNode;
            
            if (current->key < *targetKey)
            {
                // Chave atual menor que alvo: buscar maiores (direita)
                nextNode = current->right;   // +0x8 -> Wait, assembly: puVar2[2] is +0x8? 
                // Assembly: puVar2[3] is key (+0xC). 
                // puVar2[2] is +0x8 (Right). 
                // puVar2[0] is +0x0 (Left).
                // Lógica: if (key < target) go Right (maiores). Candidate = current.
                nextNode = current->right; 
                candidate = current;
            }
            else
            {
                // Chave atual >= alvo: buscar menores (esquerda) para achar o menor >= alvo
                nextNode = current->left;    // +0x0
                // candidate não atualiza (current é um candidato melhor que o anterior)
            }
        }
        return candidate;
    }
    
    // Árvore vazia ou inválida
    return current; // Retorna root (provavelmente sentinela)
}
```

> **Nota Crítica sobre Offsets (Inferência):** A estrutura do nó deduzida do acesso `puVar2[0]`, `[1]`, `[2]`, `[3]` implica:
> *   `[0]` (`+0x0`): Left Child
> *   `[1]` (`+0x4`): Parent
> *   `[2]` (`+0x8`): Right Child
> *   `[3]` (`+0xC`): Key
> Esta ordem (Left, Parent, Right, Key) é atípica (padrão costuma ser Left, Right, Parent, Key ou Key, Left, Right), mas **estritamente baseada nos índices de array do decompilador**.