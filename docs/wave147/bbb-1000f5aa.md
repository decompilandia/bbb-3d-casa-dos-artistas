## Relatório de Análise: `FUN_1000f5aa` (Busca em Árvore Binária)

### 1. Nome Provável
**`Tree_FindInsertionPoint`** ou **`Tree_LowerBound`** (inferência)
*   Função que percorre uma árvore binária de busca (BST) a partir da raiz até encontrar o nó folha (ponto de inserção) ou o último nó válido comparado, baseando-se no resultado de uma função de comparação.

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (fastcall) | `int` / `TreeRootWrapper*` | `param_1` | Ponteiro para uma estrutura "wrapper" que contém o ponteiro para a raiz da árvore no offset `+4`. |

### 3. Globais e Estruturas (Offsets)

#### Global
*   **`DAT_100fa990`** (`undefined4 *`): **Sentinela NIL / Null Node** (inferência).
    *   Usada como marcador de fim de árvore (folhas apontam para ela). Comparação `puVar3 != DAT_100fa990` controla o loop.

#### Estrutura: Nó da Árvore (`TreeNode` - inferência)
Tamanho mínimo: **16 bytes (0x10)**.
| Offset | Tipo | Nome Sugerido | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x0` | `TreeNode*` | `left` / `child[0]` | `*puVar3` (acesso via `puVar3[0]`). Ponteiro para filho esquerdo/menor. |
| `+0x4` | `TreeNode*` | `right` / `child[1]` | `puVar3[2]` (acesso via `puVar3[2]`). Ponteiro para filho direito/maior. |
| `+0x8` | `void*` | `key` / `data` | `puVar3 + 3` (passado para `FUN_100031fb`). Início dos dados de comparação. |
| `+0xC` | ... | `payload` | Dados adicionais do nó (não acessado diretamente aqui). |

#### Estrutura: Wrapper da Raiz (`TreeRootWrapper` - inferência)
| Offset | Tipo | Nome Sugerido | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x0` | ? | `unknown` | Não acessado. |
| `+0x4` | `TreeNode**` | `pRoot` | `*(undefined4 **)(param_1 + 4)`. Ponteiro para o ponteiro da raiz (permite modificar a raiz se árvore vazia). |

### 4. Chamadas Importantes
*   **`FUN_100031fb(void* keyData)`** (inferência: `Compare_KeyWithTarget`):
    *   Recebe `puVar3 + 3` (offset `+0xC` do nó, campo `key`).
    *   Retorna `int`: **`< 0`** se alvo < nó atual (ir para esquerda), **`>= 0`** se alvo >= nó atual (ir para direita).
    *   Provavelmente compara uma chave global/contexto contra a chave do nó `puVar3`.

### 5. Passo a Passo (Lógica)
1.  **Inicialização**:
    *   Obtém `ppRoot` = `*(param_1 + 4)` (endereço do ponteiro da raiz).
    *   Define `pCurrent` = `*ppRoot` (nó raiz atual).
    *   Define `pParent` = `ppRoot` (inicialmente aponta para o slot da raiz no wrapper).
2.  **Loop de Percurso** (`while pCurrent != NIL`):
    *   Chama `FUN_100031fb(pCurrent->key)` para comparar.
    *   **Se retorno < 0** (Alvo menor que nó atual):
        *   Atualiza `pParent` = `pCurrent` (salva pai).
        *   Move `pCurrent` = `pCurrent->left` (filho esquerdo).
    *   **Senão** (Alvo maior ou igual):
        *   Move `pCurrent` = `pCurrent->right` (filho direito).
        *   **Não atualiza `pParent`** (comportamento notável: `pParent` fica no último nó onde se virou à esquerda, ou na raiz/wrapper se só virou à direita).
3.  **Retorno**:
    *   Retorna `pParent` (ponteiro para o campo `left` do último nó onde virou à esquerda, ou para o slot da raiz no wrapper).

### 6. Pseudocódigo Limpo (C)

```c
// Definições de tipo inferidas
typedef struct TreeNode_s TreeNode;
typedef struct TreeRootWrapper_s TreeRootWrapper;

struct TreeNode_s {
    TreeNode* left;      // +0x0
    TreeNode* right;     // +0x4
    void*     key;       // +0x8 (passado como puVar3+3 para comparação)
    // char payload[];   // +0xC
};

struct TreeRootWrapper_s {
    void*     unknown_0; // +0x0
    TreeNode** pRoot;    // +0x4 (ponteiro para o ponteiro da raiz)
};

// Sentinela global (NIL)
extern TreeNode* g_pNilNode; // DAT_100fa990

// Protótipo da comparação (inferido)
/* 
 * Retorna < 0 se (target < node->key), >= 0 caso contrário.
 * Contexto do alvo (target) provavelmente em variável global/registrador preservado.
 */
int __fastcall Compare_TargetWithNodeKey(void* nodeKey); // FUN_100031fb

/**
 * Encontra o ponto de inserção (parent) para uma chave na BST.
 * Retorna o endereço do ponteiro (slot) onde o novo nó deve ser linkado.
 * 
 * @param pWrapper Estrutura contendo ponteiro para a raiz (offset +4).
 * @return TreeNode** Endereço do campo 'left' do nó pai (ou slot da raiz) onde inserir.
 */
TreeNode** __fastcall Tree_FindInsertionPoint(TreeRootWrapper* pWrapper)
{
    // pWrapper+4 aponta para a variável que guarda a raiz (TreeNode**)
    TreeNode** ppCurrent = pWrapper->pRoot; 
    TreeNode*  pCurrent  = *ppCurrent;     // Raiz atual
    TreeNode** ppParent  = ppCurrent;      // Inicialmente aponta para o slot da raiz

    // Percorre até sentinela NIL
    while (pCurrent != g_pNilNode) 
    {
        // Compara chave alvo com chave do nó atual (offset +0xC == puVar3+3)
        int cmpResult = Compare_TargetWithNodeKey(&pCurrent->key); // FUN_100031fb(puVar3 + 3)

        if (cmpResult < 0) 
        {
            // Alvo < Nó Atual -> Desce à ESQUERDA
            // Atualiza pai para o slot 'left' do nó atual
            ppParent = &pCurrent->left; 
            pCurrent = pCurrent->left;
        }
        else 
        {
            // Alvo >= Nó Atual -> Desce à DIREITA
            // NÃO atualiza ppParent (mantém último ancestral onde virou à esquerda)
            pCurrent = pCurrent->right;
        }
    }

    // Retorna o endereço do ponteiro (slot) onde o novo nó deve ser anexado.
    // Se árvore vazia ou alvo menor que tudo: retorna &wrapper->pRoot (ou &root->left do primeiro menor).
    // Se alvo maior que tudo: retorna &lastLeftTurn->left (pode ser slot da raiz se nunca virou esquerda).
    return ppParent;
}
```

---

### Observações Críticas (Inferências)
1.  **Lógica de `ppParent`**: A função **não** retorna o pai padrão do nó folha onde a busca terminou. Ela retorna o endereço do ponteiro `left` do **último nó onde a busca virou à esquerda**.
    *   Se a busca só vira à direita (alvo é o maior), retorna o slot da raiz (`pWrapper->pRoot`).
    *   Isso sugere uso específico para **inserção de "Lower Bound"** (primeiro elemento `>=` alvo) ou manutenção de lista encadeada ordenada via ponteiros `left`.
2.  **Estrutura do Nó**: O acesso `puVar3 + 3` (offset `0xC`) como argumento da comparação implica que a chave começa em `+0xC`. Isso empurra `left`/`right` para `+0x0`/`+0x4` e um campo extra (ex: `parent`, `color`, `hash`) em `+0x8`, ou a chave é um struct de 8 bytes começando em `+0x8`.
3.  **`__fastcall`**: `param_1` chega em `ECX`. O retorno em `EAX` (`puVar4`).