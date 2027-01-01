# Relatório de Análise: `FUN_1004dab0` (Busca em Árvore Binária)

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1004DAB0` |
| **Convenção** | `__thiscall` (Método de instância C++) |
| **Retorno** | `undefined4 *` (Ponteiro para nó/entidade encontrado ou raiz/sentinela) |
| **Parâmetros** | `this` (`int param_1`: ponteiro para objeto gerenciador/raiz), `key` (`uint *param_2`: ponteiro para valor de busca de 32 bits) |
| **Nome Sugerido** | `FindNodeByKey` / `TreeLowerBound` (inferência) |

---

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `this` | `TreeManager *` | Ponteiro para estrutura que contém a raiz da árvore no offset `+4`. |
| `Stack[+4]` / `param_2` | `searchKey` | `uint *` | Ponteiro para a chave (valor `uint32`) a ser buscada/comparada. |

---

## 3. Globais e Estruturas (Offsets)

### Global: `DAT_1012bbac`
*   **Endereço:** `0x1012BBAC`
*   **Papel:** **Sentinela (NIL/Null Node)** da árvore binária.
*   **Uso:** Comparado com ponteiros de nó (`puVar1[1]`, `puVar3`) para verificar fim de percurso (folha ou árvore vazia).

### Estrutura: `TreeManager` (Ponteiro `param_1`)
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `void *` | `vftable` / `field_0` | Ponteiro para tabela virtual ou campo desconhecido. |
| `+0x4` | `TreeNode *` | `rootNodePtr` | Ponteiro para o nó **raiz** da árvore (ou nó cabeçalho). |

### Estrutura: `TreeNode` (Tamanho mínimo: 16 bytes / `0x10`)
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- |
| `+0x0` | `TreeNode *` | `left` | Filho esquerdo (chaves menores). |
| `+0x4` | `TreeNode *` | `right` | Filho direito (chaves maiores/iguais). |
| `+0x8` | `TreeNode *` | `parent` | **Pai** (inferência: `puVar1[1]` aponta para o pai do nó atual durante a travessia). |
| `+0xC` | `uint32` | `key` | **Chave de ordenação** (comparada com `*param_2` via `puVar2[3]`). |
| `+0x10`... | ... | `payload` | Dados anexados ao nó (não acessado nesta função). |

> **Nota sobre `puVar1[1]` (Offset `+4` do `TreeNode`):** O código trata `puVar1[1]` como o "nó atual" na travessia. Como `puVar1` inicia como `*(param_1+4)` (o nó raiz), `puVar1[1]` seria o campo `parent` do nó raiz. Em implementações padrão de árvores com sentinela (ex: RB-Tree STL), o nó raiz tem `parent = sentinela` e a sentinela tem `left = root`, `parent = root`. A lógica aqui sugere que a estrutura `TreeNode` usa o offset `+4` como ponteiro de **pai**, e a travessia começa no campo `parent` do nó raiz (que aponta para a sentinela ou para o próprio nó raiz dependendo da implementação exata). **Assumimos layout padrão: `[Left, Right, Parent, Key]`**.

---

## 4. Passo a Passo (Lógica do Algoritmo)

1.  **Inicialização:**
    *   Carrega `currentNodePtr = this->rootNodePtr` (offset `+4` de `this`).
    *   Define `currentNode = currentNodePtr->parent` (offset `+4` do nó). **Início da travessia real.**

2.  **Verificação de Árvore Vazia:**
    *   Se `currentNode == SENTINELA (DAT_1012bbac)`: Retorna `currentNodePtr` (o nó raiz/cabeçalho).

3.  **Loop de Busca (BST Lower Bound):**
    *   Enquanto `currentNode != SENTINELA`:
        *   Salva `candidate = currentNode` (último nó visitado válido).
        *   **Compara Chave:** `*searchKey < currentNode->key` (offset `+C`)?
            *   **Sim (Menor):** Vai para subárvore esquerda (`currentNode = currentNode->left`, offset `+0`). Atualiza `lastCandidate = currentNode` (o nó pai da direção tomada).
            *   **Não (Maior/Igual):** Vai para subárvore direita (`currentNode = currentNode->right`, offset `+8`). **Não atualiza `lastCandidate`**.
        *   Atualiza `currentNode` para o filho escolhido.

4.  **Retorno:**
    *   Retorna `lastCandidate` (ponteiro para `TreeNode`).
    *   **Semântica:** Retorna o **menor nó com chave `>= searchKey`** (Lower Bound), ou a **Sentinela/Raiz** se não encontrado (todas chaves menores que a busca).

---

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada. Função puramente algorítmica (walk de ponteiros).

---

## 6. Pseudocódigo Limpo (C++)

```cpp
// Estruturas inferidas (inferência)
struct TreeNode {
    TreeNode* left;      // +0x0
    TreeNode* right;     // +0x4
    TreeNode* parent;    // +0x8  <-- Usado como "current" na travessia
    uint32_t  key;       // +0xC  <-- Chave de comparação
    // ... payload ...
};

struct TreeManager {
    void*       vftable;     // +0x0
    TreeNode*   rootNode;    // +0x4  <-- Nó cabeçalho/raiz
};

// Sentinela global (inferência)
extern TreeNode* g_pSentinel; // 0x1012BBAC

// ---------------------------------------------------------

TreeNode* __thiscall TreeManager::FindLowerBound(TreeManager* this, const uint32_t* searchKey)
{
    // 1. Pega o nó raiz/cabeçalho armazenado no manager
    TreeNode* rootHeader = this->rootNode; 
    
    // 2. O nó "atual" inicial é o parent do header (geralmente a raiz real ou sentinela)
    TreeNode* current = rootHeader->parent; 

    // 3. Se árvore vazia (parent aponta para sentinela), retorna o header
    if (current == g_pSentinel) {
        return rootHeader;
    }

    TreeNode* lastCandidate = rootHeader; // Candidato padrão (header/sentinela)

    // 4. Loop padrão de busca BST (Lower Bound)
    while (current != g_pSentinel) 
    {
        // Salva o nó atual como candidato potencial (maior nó visitado até agora)
        lastCandidate = current;

        // Compara chave de busca com chave do nó atual
        if (*searchKey < current->key) 
        {
            // Busca é menor: vai para ESQUERDA
            current = current->left;
        }
        else 
        {
            // Busca é maior ou igual: vai para DIREITA
            current = current->right;
        }
    }

    // 5. Retorna o último nó válido visitado (Lower Bound) 
    // ou rootHeader se a busca for menor que tudo (loop não rodou/lastCandidate não atualizado)
    return lastCandidate;
}
```

---

## 7. Observações Finais
*   **Algoritmo:** Busca **Lower Bound** em Árvore Binária de Busca (BST) não balanceada explicitamente (pode ser RB-Tree, AVL, ou BST simples; a busca é idêntica).
*   **Sentinela:** Uso de nó sentinela global (`DAT_1012bbac`) para evitar checks de `NULL` dentro do loop.
*   **Retorno:** Retorna `TreeNode*`. O chamador deve verificar se o retorno é a sentinela (`g_pSentinel`) ou o header (`rootHeader`) para saber se a chave foi encontrada ou se é posição de inserção.
*   **Inferência Crítica:** O layout do `TreeNode` assume `parent` no offset `+4` (índice 1 do array `undefined4*`). Se o layout real for `[Left, Parent, Right, Key]`, a lógica de travessia (`left`/`right`) inverte. O acesso `puVar2[3]` (offset `+C`) para a `key` é o âncora mais forte para o layout `[Left, Right, Parent, Key]`.