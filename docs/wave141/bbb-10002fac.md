## Relatório de Análise: `FUN_10002fac` (Busca em Árvore Binária / BST)

### 1. Informações Gerais
*   **Endereço:** `0x10002FAC`
*   **Convenção de Chamada:** `__thiscall` (Método de instância C++, `this` em `ECX`/`param_1`)
*   **Nome Provável:** `Tree_FindNode` / `Map_FindOrInsertPosition` / `BST_Locate`
*   **Tipo de Retorno:** `undefined4 *` (Ponteiro para nó da árvore/estrutura de link)

---

### 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `this` | `int` / `TreeRootWrapper*` | Ponteiro para objeto wrapper que contém o ponteiro para a raiz da árvore no offset `+4`. |
| Stack `[esp+4]` | `param_2` | `undefined4` | Chave de busca (provavelmente um `int`, `float` ou ponteiro para string/objeto) passada para a função de comparação. |

---

### 3. Globais e Estruturas (Offsets)

#### Global
*   **`DAT_100fa6e0`** (Endereço `0x100FA6E0`)
    *   **Papel:** Sentinela / Nó Nulo (`Nil Node` / `Sentinel`).
    *   **Uso:** Marca o fim da árvore (folhas apontam para ele). Comparado com `puVar3` para terminar o loop.

#### Estrutura do Nó da Árvore (`TreeNode` / `Link`) — **Inferência**
Baseado nos acessos `*puVar3`, `puVar3[1]`, `puVar3[2]`:
| Offset | Campo | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `pLeft` / `prev` | `TreeNode*` | Filho esquerdo (ou anterior). Acessado via `*puVar3` (deref direto). |
| `+0x4` | `pRight` / `next` | `TreeNode*` | Filho direito (ou próximo). Acessado via `puVar3[1]`. |
| `+0x8` | `pParent` / `data` | `TreeNode*` / `void*` | Pai ou dado associado. Acessado via `puVar3[2]` (ramo "menor"). |
| **Tamanho Mínimo** | | **0xC (12 bytes)** | |

#### Estrutura do Wrapper (`TreeRootWrapper` / `MapBase`) — **Inferência**
| Offset | Campo | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `unknown` | `undefined4` | Não acessado nesta função. |
| `+0x4` | `pRoot` | `TreeNode**` | **Ponteiro para o ponteiro da raiz** (permite modificar a raiz se árvore vazia). |
| **Tamanho Mínimo** | | **0x8** | |

> **Nota Crítica:** `param_1 + 4` aponta para um `TreeNode**` (ponteiro para ponteiro). O código faz `*(undefined4 **)(param_1 + 4)` para obter `pRoot` (o ponteiro da raiz), e depois `[1]` para acessar `pRoot->pRight`. Isso sugere que a **Raiz Lógica** é tratada como o filho direito de um nó cabeçalho (Header Node) ou que `pRoot` aponta para um nó sentinela cabeçalho.

---

### 4. Chamadas Importantes
*   **`FUN_100031fb(param_2)`** (Endereço `0x100031FB`)
    *   **Convenção:** Provavelmente `__cdecl` ou `__thiscall` (passa `param_2` na stack/registrador).
    *   **Retorno:** `int` (`iVar2`).
    *   **Semântica:** **Função de Comparação** (`CompareFunc`).
    *   **Lógica de Retorno (Inferência):**
        *   `< 0`: Chave `param_2` **menor** que nó atual -> Vai para **Esquerda** (`puVar3[2]`).
        *   `>= 0`: Chave `param_2` **maior ou igual** que nó atual -> Vai para **Direita** (`*puVar3`).
    *   **Contexto:** Recebe apenas a chave de busca (`param_2`). **Presume-se** que use variável global/estado para acessar a chave do nó atual (`puVar3`), ou que `param_2` encapsula ambos.

---

### 5. Passo a Passo (Lógica do Algoritmo)

1.  **Setup Inicial:**
    *   Carrega `ppRoot = *(TreeNode***)(param_1 + 4)` (Endereço do ponteiro da raiz).
    *   `puVar4` (Candidate/Parent) = `*ppRoot` (Nó Raiz / Header).
    *   `puVar1` (Current) = `puVar4[1]` (Filho Direito da Raiz/Header -> **Início real da árvore**).

2.  **Loop de Travessia (`while (puVar3 != Sentinel)`):**
    *   `puVar3` = `puVar1` (Nó atual).
    *   Se `puVar3` == `DAT_100fa6e0` (Sentinela): **Fim da busca**, sai do loop.
    *   Chama `FUN_100031fb(param_2)` para comparar chave de busca com nó `puVar3`.
    *   **Ramo Menor (`iVar2 < 0`):**
        *   `puVar1` = `puVar3[2]` (Move para **Esquerda** / `pParent`/LeftChild).
        *   `puVar4` **não atualizado** (mantém último nó onde foi "maior/igual").
    *   **Ramo Maior ou Igual (`iVar2 >= 0`):**
        *   `puVar1` = `*puVar3` (Move para **Direita** / `pLeft`/RightChild).
        *   `puVar4` = `puVar3` (Atualiza candidato/parent para nó atual).

3.  **Retorno:**
    *   Retorna `puVar4`.
    *   **Semântica:** Retorna o **último nó visitado onde a chave era >= ao nó** (Sucessor/Inserção à direita) ou a **Raiz/Header** se a chave for menor que tudo.

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Definições de Tipo (Inferidas)
typedef struct TreeNode_s {
    struct TreeNode_s* pLeft;     // Offset 0x0: Filho Esquerdo / Anterior
    struct TreeNode_s* pRight;    // Offset 0x4: Filho Direito / Próximo
    struct TreeNode_s* pParent;   // Offset 0x8: Pai / Dado / Filho Esquerdo (contexto BST)
    // ... possíveis dados do nó ...
} TreeNode;

typedef struct {
    void* unknown;          // Offset 0x0
    TreeNode** ppRoot;      // Offset 0x4: Ponteiro para ponteiro da Raiz (ou Header)
} TreeWrapper;

// Sentinela Global (Nil Node)
extern TreeNode* g_pSentinel; // DAT_100fa6e0

// Função de Comparação Externa
// Retorno: <0 se key < node_key, >=0 se key >= node_key
extern int CompareFunc(void* searchKey); // FUN_100031fb

// ---------------------------------------------------------
// FUN_10002fac
// ---------------------------------------------------------
TreeNode* __thiscall Tree_FindInsertPosition(TreeWrapper* this, void* searchKey)
{
    // 1. Acessa o Header/Raiz via ponteiro duplo
    TreeNode** ppRoot = this->ppRoot;        // *(TreeNode***)(param_1 + 4)
    TreeNode* pHeader = *ppRoot;             // puVar4 inicial (Root/Header)
    
    // 2. Inicia no filho direito do Header (Raiz Lógica da BST)
    TreeNode* pCurrent = pHeader->pRight;    // puVar1 inicial = puVar4[1]
    TreeNode* pCandidate = pHeader;          // puVar4 (último nó >= key)

    // 3. Loop padrão de busca BST com Sentinela
    while (pCurrent != g_pSentinel) 
    {
        // Compara searchKey com chave do nó pCurrent (implícito em CompareFunc)
        int cmpResult = CompareFunc(searchKey); // FUN_100031fb(param_2)

        if (cmpResult < 0) 
        {
            // Key < Current: Vai para Esquerda (Offset 0x8 / pParent/Left)
            // Não atualiza pCandidate (ainda não achou nó >= key neste ramo)
            pCurrent = pCurrent->pParent; 
        }
        else 
        {
            // Key >= Current: Vai para Direita (Offset 0x0 / pLeft/Right)
            // Atualiza pCandidate: este nó é <= key, é candidato a predecessor/parent
            pCandidate = pCurrent;
            pCurrent = pCurrent->pLeft;
        }
    }

    // 4. Retorna o nó pai para inserção à direita, ou o nó encontrado (se busca exata)
    // Se árvore vazia, retorna pHeader.
    return pCandidate;
}
```

---

### 7. Observações Finais & Inferências Críticas

1.  **Layout Invertido/Incomum:** O uso de `pRight` (offset 0x4) como "Maior" e `pLeft` (offset 0x0) como "Menor" é padrão, mas o uso de `pParent` (offset 0x8) como **"Menor/Esquerda"** é atípico para BST padrão.
    *   *Hipótese:* A struct `TreeNode` é genérica (usada para Lista Dupla + Árvore). Em contexto de Árvore: `pLeft`=Esquerda, `pRight`=Direita, `pParent`=Pai. **Porém**, o código usa `puVar3[2]` (offset 0x8) para o ramo "Menor".
    *   *Conclusão:* Ou a struct é `{ Left, Right, Parent }` e a lógica da comparação está invertida (menor vai para pai?), ou a struct é `{ Right, Parent, Left }` ou similar. **Assumi no pseudocódigo que `pParent` atua como `pLeftChild` neste contexto específico de travessia.** Verificar `FUN_100031fb` e rotinas de inserção/remoção para confirmar layout real.

2.  **Header Node:** O wrapper aponta para um `TreeNode**`. O código acessa `[1]` (pRight) do nó apontado. Isso confirma o padrão **Header Node (Sentinela de Cabeçalho)** onde a raiz real é `Header->pRight`. O retorno `puVar4` inicializado com `*ppRoot` (Header) garante que se a árvore estiver vazia, retorne o Header.

3.  **Propósito:** Esta função **não faz busca exata padrão** (que retornaria o nó encontrado ou NULL). Ela retorna a **posição de inserção** (o nó que será pai do novo nó, ou o predecessor imediato). Comum em `std::map::lower_bound` ou inserção em árvores não balanceadas.