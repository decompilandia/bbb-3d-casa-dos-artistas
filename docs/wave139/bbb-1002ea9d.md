## Relatório de Análise: `FUN_1002ea9d` (Busca em Árvore Binária)

### 1. Nome Provável
**`Tree_FindNode`** ou **`BST_LocateInsertionPoint`** (inferência)
*   A função percorre uma estrutura de árvore binária ordenada (BST) a partir da raiz, comparando uma chave de busca (`param_2`) com chaves dos nós (`puVar2[3]`), retornando o nó onde a busca termina (o nó pai para inserção ou o nó encontrado).

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`param_1`) | `int` / `TreeRoot*` | `this` / `rootWrapper` | Ponteiro para uma estrutura "wrapper" da raiz da árvore (contém ponteiro para o nó raiz em `+4`). |
| `EDX`/`Stack` (`param_2`) | `uint*` | `pSearchKey` | Ponteiro para a chave de busca (valor `uint` a ser comparado). |

### 3. Globais e Estruturas (Offsets)

#### Global
*   **`DAT_100fb0b0`** (`undefined4 *`): **Sentinela NIL/Null da Árvore** (inferência).
    *   Usada como marcador de fim de folha (`puVar3 != DAT_100fb0b0`).
    *   Provavelmente aponta para um nó sentinela global ou apenas `NULL` (0), mas verificado explicitamente contra este endereço.

#### Estrutura: `TreeRootWrapper` (Tamanho mínimo: 8 bytes) — *Offset base: `param_1`*
| Offset | Tipo | Nome Campo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `undefined4` | `unknown_0` | Não utilizado nesta função. |
| `+0x4` | `TreeNode*` | `pRootNode` | Ponteiro para o nó raiz da árvore binária. |

#### Estrutura: `TreeNode` (Tamanho mínimo: 16 bytes / 0x10) — *Offset base: `puVar1`, `puVar2`*
| Offset | Tipo | Nome Campo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `TreeNode*` | `pLeft` | Filho esquerdo (chaves menores). |
| `+0x4` | `TreeNode*` | `pRight` | Filho direito (chaves maiores ou iguais). |
| `+0x8` | `undefined4` | `unknown_8` | Não utilizado nesta função (pode ser pai, cor RB, ou dados). |
| `+0xC` | `uint` | `key` | **Chave de ordenação** (comparada com `*param_2`). |

### 4. Passo a Passo (Lógica)
1.  **Obter Raiz**: Lê `param_1 + 4` para obter o ponteiro do nó raiz (`puVar1`).
2.  **Verificar Árvore Vazia**: Compara o filho direito da raiz (`puVar1[1]` == `pRootNode->pRight`) com a sentinela global `DAT_100fb0b0`.
    *   *Nota*: A verificação inicial usa `puVar1[1]` (offset +4 do nó raiz), sugerindo que `puVar1` aponta para o wrapper ou que a raiz é um nó sentinela cabeçalho. Assumindo que `puVar1` é o wrapper, `puVar1[1]` é a raiz real.
3.  **Loop de Percurso (BST Padrão)**:
    *   Define `puVar2` como nó atual (inicialmente raiz).
    *   **Comparação**: Compara chave de busca `*param_2` com chave do nó atual `puVar2[3]` (offset +0xC).
    *   **Menor (`<`)**: Vai para o filho esquerdo (`puVar2[0]`, offset +0x0). Atualiza `puVar1` (último nó visitado / pai candidato) para `puVar2`.
    *   **Maior ou Igual (`>=`)**: Vai para o filho direito (`puVar2[2]`, offset +0x8). **Não** atualiza `puVar1`.
    *   Atualiza `puVar2` para o filho escolhido (`puVar3`).
    *   Repete até `puVar3` ser a sentinela `DAT_100fb0b0`.
4.  **Retorno**: Retorna `puVar1`.
    *   Se a chave não existe, `puVar1` é o **pai** onde o novo nó deveria ser anexado (esquerda se saiu por `<`, direita se saiu por `>=` — mas note que `puVar1` só atualiza no ramo esquerdo).
    *   *Correção Lógica*: Como `puVar1` só atualiza no ramo **esquerdo**, o retorno é o **último ancestral onde se virou à esquerda** (inferência: predecessor imediato ou local de inserção específico para árvores com duplicatas à direita).

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa** (`CALL`) detectada. Função puramente lógica de ponteiros/registradores.

### 6. Pseudocódigo Limpo

```c
// Definições de Tipo (inferência)
typedef struct TreeNode_s TreeNode;
typedef struct TreeRootWrapper_s TreeRootWrapper;

struct TreeNode_s {
    TreeNode* pLeft;      // +0x0
    TreeNode* pRight;     // +0x4
    void*     pDataOrParent; // +0x8 (inferência, não usado aqui)
    uint32_t  key;        // +0xC
};

struct TreeRootWrapper_s {
    void*     unknown_0;  // +0x0
    TreeNode* pRoot;      // +0x4
};

// Sentinela Global (inferência: endereço fixo DAT_100fb0b0)
extern TreeNode* const g_TreeNilSentinel; 

/**
 * Localiza o ponto de inserção ou o predecessor em uma BST.
 * 
 * @param this          Wrapper da raiz da árvore.
 * @param pSearchKey    Ponteiro para a chave (uint32) a ser buscada.
 * @return TreeNode*    Retorna o último nó onde a busca virou à esquerda (pai candidato para inserção à esquerda),
 *                      ou o wrapper da raiz se a árvore for vazia ou a chave for maior que todas as chaves do caminho esquerdo.
 *                      Comportamento atípico: não atualiza 'parent' ao virar à direita.
 */
TreeNode* __thiscall Tree_FindInsertionPointLeftBias(TreeRootWrapper* this, const uint32_t* pSearchKey)
{
    TreeNode* pCurrent = this->pRoot;          // puVar1 = *(param_1 + 4)
    TreeNode* pLastLeftTurn = pCurrent;        // puVar1 inicializado com raiz (ou wrapper)

    // Verifica se árvore não é vazia (comparando raiz com sentinela)
    // Nota: O código original checa puVar1[1] (pRoot->pRight) contra sentinela.
    // Isso sugere que 'pCurrent' pode ser um nó header/sentinela da raiz, 
    // onde pRight aponta para a raiz real. 
    // Assumindo que pCurrent JÁ É a raiz real para o pseudocódigo limpo:
    if (pCurrent == g_TreeNilSentinel) 
        return (TreeNode*)this; // Retorna wrapper se vazia (comportamento original retorna puVar1 inicial)

    // Loop de busca padrão BST
    while (pCurrent != g_TreeNilSentinel)
    {
        if (*pSearchKey < pCurrent->key)       // Compara com offset +0xC (puVar2[3])
        {
            pLastLeftTurn = pCurrent;          // Atualiza pai apenas ao ir para ESQUERDA
            pCurrent = pCurrent->pLeft;        // Offset +0x0 (puVar2[0])
        }
        else
        {
            pCurrent = pCurrent->pRight;       // Offset +0x8 (puVar2[2])
            // pLastLeftTurn NÃO é atualizado aqui (comportamento original)
        }
    }

    return pLastLeftTurn;
}
```

---

### Notas Finais de Inferência
1.  **Estrutura do Wrapper**: O código acessa `param_1 + 4` para pegar a raiz. `param_1` age como um wrapper.
2.  **Sentinela**: `DAT_100fb0b0` é tratada como `NULL` lógico da árvore.
3.  **Lógica de Retorno (`pLastLeftTurn`)**: O código original **só** atualiza `puVar1` (retorno) quando vai para a **esquerda** (`*param_2 < key`).
    *   Isso **não** é um `lower_bound` ou `upper_bound` padrão (que atualizariam o pai em ambos os lados).
    *   Isso retorna o **último nó onde a chave buscada era menor que a chave do nó**.
    *   Útil para: Inserção "left-biased", encontrar predecessor imediato, ou implementação específica de árvores (ex: Splay, Treap, ou apenas bug/estilo do compilador Blitz3D).
4.  **Offsets dos Filhos**: `puVar2[0]` (Esquerda), `puVar2[2]` (Direita). O salto de índice (0, 1, 2, 3) confirma `undefined4` (4 bytes) e estrutura de 16 bytes (0, 4, 8, 12).