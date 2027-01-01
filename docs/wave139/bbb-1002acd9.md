## Relatório de Análise: `FUN_1002acd9` (Busca em Árvore Binária)

### 1. Nome Provável
**`Tree_FindNode`** ou **`BST_LowerBound`** (inferência)
*   Função genérica de busca em árvore binária de busca (BST) que retorna o nó com a maior chave menor que a chave alvo (predecessor) ou o local de inserção.

### 2. Assinatura e Parâmetros
```cpp
// Convenção: __thiscall (ECX = param_1)
Node* __thiscall Tree_FindNode(TreeRoot* this, uint* searchKey);
```

| Parâmetro | Tipo | Registrador/Stack | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `TreeRoot*` | `ECX` (this) | Ponteiro para a estrutura raiz/cabeçalho da árvore. |
| `param_2` | `uint*` | Stack (`[ESP+4]`) | Ponteiro para a chave de busca (valor `uint32`). |

**Retorno:** `Node*` (EAX) — Ponteiro para o nó encontrado (candidato a predecessor/inserção) ou o sentinela `DAT_100faf0c` se a árvore estiver vazia.

---

### 3. Globais e Estruturas (Offsets)

#### Global: `DAT_100faf0c`
*   **Tipo:** `Node*` (Sentinela / Nil Node)
*   **Uso:** Representa `NULL` lógico (folhas vazias e pai da raiz). Comparado explicitamente para terminar o loop.

#### Estrutura: `TreeRoot` (Tamanho mínimo: 8 bytes)
| Offset | Tipo | Nome (inferência) | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `uint32` | `field_0` | Desconhecido (não acessado nesta função). |
| `+0x4` | `Node*` | `rootNode` | Ponteiro para o nó sentinela (cujo `left`/`parent` aponta para a raiz real). |

#### Estrutura: `Node` (Tamanho mínimo: 16 bytes / 0x10)
| Offset | Tipo | Nome (inferência) | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `Node*` | `left` | Filho esquerdo (chaves menores). |
| `+0x4` | `Node*` | `parent` | **Pai do nó** (Usado aqui para navegação "para cima" a partir do sentinela). |
| `+0x8` | `Node*` | `right` | Filho direito (chaves maiores ou iguais). |
| `+0xC` | `uint32` | `key` | **Chave de ordenação** (Comparada com `*param_2`). |

> **Nota Crítica (inferência):** O acesso `puVar1[1]` em `param_1+4` retorna o campo `parent` do sentinela. Em implementações padrão de BST com sentinela (ex: STL RB-Tree), o `parent` do sentinela (`header`) aponta para a **raiz real** da árvore. O campo `left` do sentinela (`puVar1[0]`) costuma apontar para o nó **mínimo** (início), mas aqui o código usa `parent` para achar a raiz.

---

### 4. Passo a Passo (Lógica do Algoritmo)

1.  **Obter Raiz:**
    *   Lê `param_1 + 0x4` (`TreeRoot::rootNode` -> ponteiro para sentinela).
    *   Acessa `sentinel[1]` (`sentinel->parent`) para obter o ponteiro para a **raiz real** da árvore. Salva em `puVar1` (variável `currentBest` / `resultCandidate`).

2.  **Verificar Vazia:**
    *   Compara `currentBest` (`sentinel->parent`) com `DAT_100faf0c` (sentinela).
    *   Se iguais, a árvore está vazia. Pula o loop e retorna o sentinela.

3.  **Loop de Busca (Lower Bound / Predecessor):**
    *   Inicializa `puVar2` com `currentBest` (raiz).
    *   **Enquanto** `puVar2` não for sentinela:
        *   **Compara Chave:** `*param_2` (chave buscada) vs `puVar2[3]` (`node->key`).
        *   **Caso Chave Buscada < Chave do Nó (`if` true):**
            *   O nó atual (`puVar2`) é um **candidato válido** (maior chave menor que alvo? Não, estritamente: nó tem chave *maior* que alvo. Na verdade, o código salva `puVar1 = puVar2` quando `key < node->key`. Isso indica busca pelo **primeiro nó >= chave** (Lower Bound) ou simplesmente o último nó visitado onde foi para a esquerda).
            *   *Correção Lógica:* Se `searchKey < node->key`, o nó atual é **maior** que a busca. Em Lower Bound, este é um candidato a resultado. O código salva `puVar1 = puVar2` e vai para o **filho esquerdo** (`*puVar2` / `node->left`) procurar algo mais próximo.
        *   **Caso Chave Buscada >= Chave do Nó (`else`):**
            *   O nó atual é menor ou igual. Não serve como limite inferior estrito (ou já passou). Vai para o **filho direito** (`puVar2[2]` / `node->right`).
        *   Atualiza `puVar2` para o filho escolhido (`puVar3`).

4.  **Retorno:**
    *   Retorna `puVar1` (último nó onde virou à esquerda / candidato a Lower Bound, ou raiz se nunca virou à esquerda, ou sentinela se árvore vazia).

---

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada. Função puramente algorítmica (walk de ponteiros).

---

### 6. Pseudocódigo Limpo (C++)

```cpp
// Estruturas inferidas (inferência)
struct Node {
    Node* left;      // +0x0
    Node* parent;    // +0x4  (Usado como 'right' no sentinela? Não, aqui parent da raiz aponta para sentinela)
                     // Na verdade: Sentinela usa parent=Root, left=Min, right=Max.
                     // Nó normal: left, parent, right, key.
    Node* right;     // +0x8
    uint32_t key;    // +0xC
};

struct TreeRoot {
    uint32_t field_0; // +0x0
    Node* sentinel;   // +0x4 (Aponta para DAT_100faf0c)
};

// Sentinela Global (inferência)
extern Node* g_pSentinel; // DAT_100faf0c

// ---------------------------------------------------------

Node* __thiscall Tree_FindLowerBound(TreeRoot* pTree, const uint32_t* pSearchKey)
{
    // 1. Acessa sentinela via TreeRoot+4
    Node* pSentinel = pTree->sentinel; // *(Node**)(param_1 + 4)

    // 2. Obtém raiz real via sentinela->parent (offset +4 da sentinela)
    //    puVar1 = pSentinel[1]  -> pSentinel->parent
    Node* pCurrentBest = pSentinel->parent; 

    // 3. Se árvore vazia (raiz == sentinela), retorna sentinela
    if (pCurrentBest == g_pSentinel) {
        return g_pSentinel;
    }

    // 4. Busca Binária Iterativa (Lower Bound: primeiro nó com key >= searchKey)
    Node* pCurrent = pCurrentBest;
    
    while (pCurrent != g_pSentinel) 
    {
        // Compara: *param_2 (searchKey) < pCurrent->key (offset +0xC / index 3)
        if (*pSearchKey < pCurrent->key) 
        {
            // Candidato encontrado (nó atual tem chave MAIOR que busca).
            // Salva como melhor candidato até agora.
            pCurrentBest = pCurrent;
            
            // Vai para subárvore esquerda (chaves menores) tentar achar um limite mais apertado.
            // pCurrent->left está em offset +0x0 (index 0)
            pCurrent = pCurrent->left; 
        }
        else 
        {
            // Chave do nó atual <= Chave buscada.
            // Não serve como lower bound (precisamos de >=). 
            // Vai para subárvore direita (chaves maiores).
            // pCurrent->right está em offset +0x8 (index 2)
            pCurrent = pCurrent->right;
        }
    }

    // 5. Retorna o último nó onde viramos à esquerda (menor chave >= searchKey)
    //    Se nenhum nó teve key >= searchKey, retorna a raiz original (ou último ancestral onde virou direita?).
    //    Comportamento exato: Retorna o predecessor imediato se searchKey não existe? 
    //    Não, retorna o Lower Bound (first >=). Se searchKey > all keys, retorna sentinela? 
    //    O código inicializa pCurrentBest com Root. Se sempre for 'else' (direita), pCurrentBest nunca atualiza.
    //    Se searchKey > todas chaves, loop termina em sentinela (filho direito do max), retorna Root (incorreto para Lower Bound padrão).
    //    Provavelmente usado para encontrar nó de inserção ou iterador 'end'.
    
    return pCurrentBest;
}
```

### Observações Finais
*   **Padrão STL `_Rb_tree`:** A estrutura `Node` (left, parent, right, key/color) e o uso do `sentinel->parent` como `root` são idênticos à implementação clássica de Red-Black Tree do SGI STL / GCC libstdc++.
*   **Semântica de Retorno:** A função implementa `lower_bound`. Se a chave não for encontrada e for maior que todas as chaves da árvore, o código retorna a **raiz** (comportamento atípico para `lower_bound` padrão que retornaria `end()`/sentinela), sugerindo uso específico para lógica de jogo (ex: encontrar nó pai para inserção, ou busca de "melhor correspondência").