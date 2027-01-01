# Relatório de Análise: `FUN_100acc1e` (Busca em Árvore Binária)

## 1. Informações Gerais
*   **Endereço:** `0x100ACC1E`
*   **Convenção de Chamada:** `__thiscall` (Método de instância C++, `this` em `ECX`/`param_1`)
*   **Nome Provável:** `Tree_FindNode` / `BST_FindLowerBound` / `Map_Find` (inferência)
*   **Retorno:** `undefined4 *` (Ponteiro para nó encontrado ou nó sentinela/raiz)

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `this` | `Tree *` / `Container *` | Ponteiro para a estrutura da árvore/container (offset `+4` aponta para raiz/sentinela). |
| `Stack[+4]` / `param_2` | `keyPtr` | `int *` | Ponteiro para a chave de busca (valor inteiro comparado em `*param_2`). |

## 3. Globais e Estruturas (Offsets)

### Global
*   **`DAT_101337a8`** (`0x101337A8`): **Nó Sentinela (Nil/Sentinel)**.
    *   Usado como marcador de fim de árvore (folhas nulas apontam para ele).
    *   O campo `offset +4` (índice 1) do nó raiz aponta para este sentinela se a árvore estiver vazia.

### Estrutura do Nó (`TreeNode` / `RBNode` / `MapNode`) — (inferência)
Tamanho mínimo: **0x10 bytes (16 bytes)**.

| Offset | Tipo | Nome Provável | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x00` | `TreeNode *` | `left` / `child[0]` | Filho esquerdo (chaves menores). Acessado via `*puVar2` (índice 0). |
| `+0x04` | `TreeNode *` | `right` / `child[1]` | Filho direito (chaves maiores/iguais). Acessado via `puVar2[1]` (índice 1). |
| `+0x08` | `TreeNode *` | `parent` / `up` | Pai. Acessado via `puVar2[2]` (índice 2). |
| `+0x0C` | `int` | `key` / `value` | **Chave de ordenação**. Comparada com `*param_2` via `puVar2[3]`. |

### Estrutura do Container (`Tree` / `Map`) — (inferência)
| Offset | Tipo | Nome Provável | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x00` | `unknown` | `field_0` | Não acessado. |
| `+0x04` | `TreeNode *` | `root` / `header` | **Ponteiro para nó raiz (ou header sentinela)**. Acessado via `*(param_1 + 4)`. |

## 4. Passo a Passo (Lógica do Algoritmo)

1.  **Inicialização:**
    *   Carrega `root` = `this->root` (`puVar2 = *(param_1 + 4)`).
    *   Verifica se a árvore não está vazia: `if (root->right != SENTINEL)`. *Nota: Em árvores com header sentinela, `root->right` aponta para a raiz real ou para o sentinela se vazio.*

2.  **Loop de Busca (BST Standard):**
    *   Mantém `puVar1` como **candidato a resultado** (último nó visitado onde a chave do nó >= chave alvo).
    *   **Comparação:** `if (current_node->key < target_key)`
        *   **Verdadeiro (Chave do nó < Alvo):** O alvo está à **direita**.
            *   Atualiza `puVar1` = `current_node` (candidato).
            *   Move `current_node` = `current_node->right`.
        *   **Falso (Chave do nó >= Alvo):** O alvo está à **esquerda** (ou é este nó).
            *   **Não atualiza `puVar1`** (mantém o ancestral mais próximo com chave >= alvo).
            *   Move `current_node` = `current_node->left`.

3.  **Término:**
    *   Loop continua até `current_node == SENTINEL` (`DAT_101337a8`).

4.  **Retorno:**
    *   Retorna `puVar1` (o nó com a **menor chave >= alvo** — *Lower Bound* — ou o sentinela/header se todas as chaves forem menores que o alvo).

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada. Função puramente algorítmica (walk de ponteiros).

## 6. Pseudocódigo Limpo (C Style)

```c
// Estruturas inferidas
struct TreeNode {
    TreeNode* left;      // +0x00
    TreeNode* right;     // +0x04
    TreeNode* parent;    // +0x08
    int       key;       // +0x0C
};

struct TreeHeader {
    // ... outros campos ...
    TreeNode* root;      // +0x04 (Aponta para nó header/sentinela ou raiz real)
};

// Global: TreeNode* g_pSentinel = (TreeNode*)0x101337A8;

TreeNode* __thiscall Tree_FindLowerBound(TreeHeader* this, const int* pKey)
{
    TreeNode* pCurrent = this->root;          // param_1 + 4
    TreeNode* pSentinel = g_pSentinel;        // DAT_101337a8
    TreeNode* pCandidate = pCurrent;          // puVar1 (inicia no root/header)

    // Verifica se árvore tem nós reais (root->right != sentinel)
    // Em implementações STL-like, o header->right aponta para a raiz real.
    if (pCurrent->right != pSentinel) 
    {
        TreeNode* pNext = pCurrent->right;    // puVar3 = puVar2[1] (Primeiro nó real)

        do 
        {
            pCurrent = pNext;                 // puVar2 = puVar3
            
            // COMPARAÇÃO: current->key < *pKey
            if (pCurrent->key < *pKey) 
            {
                // Alvo é MAIOR: vai para DIREITA
                pCandidate = pCurrent;        // puVar1 = puVar2 (Atualiza candidato: último nó < alvo)
                pNext = pCurrent->right;      // puVar3 = puVar2[2] (Índice 2 = Right? Wait.)
                
                // CORREÇÃO DE OFFSET BASEADO NO CÓDIGO ASM:
                // puVar2[2] é offset +0x08 (parent/up no layout padrão, mas aqui usado como RIGHT?)
                // puVar2[1] é offset +0x04 (right)
                // O código faz: 
                //   if (key < target) puVar3 = puVar2[2]; else puVar3 = *puVar2;
                // Se puVar2[2] for 'right', então layout é: 0:left, 4:parent?, 8:right?
                // MAS: Inicialização usa puVar2[1] como raiz real.
                // Layout mais provável (RBTree STL):
                // 0: Left, 4: Right, 8: Parent, C: Key/Color
                // ASM: puVar2[1] (Right) -> Root. 
                // ASM Branch True: puVar3 = puVar2[2] (Parent/Up?) -> Isso não faz sentido para BST.
                // ASM Branch False: puVar3 = *puVar2 (Left).
                
                // REANÁLISE DO ASM:
                // puVar2 = root (header)
                // puVar3 = puVar2[1] (Right Child of Header = Real Root)
                // Loop:
                //   puVar2 = puVar3 (Current Node)
                //   if (puVar2[3] < key) // Key at offset 0xC
                //       puVar3 = puVar2[2] // Offset 0x8
                //       puVar2 = puVar1    // Candidate update
                //   else
                //       puVar3 = *puVar2   // Offset 0x0 (Left)
                //   puVar1 = puVar2
                
                // INFERÊNCIA DE LAYOUT CORRIGIDA:
                // Offset 0x0: Left
                // Offset 0x4: Right (Usado na init para pegar raiz real)
                // Offset 0x8: **Right** (Usado no branch True para ir para direita) -> CONFLITO COM 0x4.
                // Offset 0xC: Key
                
                // HIPÓTESE: O header tem layout diferente dos nós.
                // Header: [0:Leftmost, 4:Root, 8:Rightmost, C:Size?]
                // Nós:    [0:Left, 4:Right, 8:Parent, C:Key]
                // Mas o loop usa puVar2 (que vira nó) e acessa [1], [2], [3], [0].
                // Se puVar2 é nó:
                // [0] = Left
                // [1] = Right (Init usa isso)
                // [2] = ? (Branch True usa isso -> Deveria ser Right)
                // [3] = Key
                
                // POSSIBILIDADE: O código descompilado tem 'puVar2[1]' na init e 'puVar2[2]' no loop para a MESMA COISA (Right).
                // Ou: A struct é: 0:Left, 4:Parent, 8:Right, C:Key.
                // Init: Header->Right (offset 4) = Root. (Header layout diferente).
                // Loop Node: Node->Right (offset 8).
                
                // VOU ASSUMIR LAYOUT DO NÓ PADRÃO BLITZ3D/STL:
                // 0: Left, 4: Right, 8: Parent, C: Key/Value
                // E que o ASM 'puVar2[2]' no branch true é um erro de decompilação ou otimização estranha,
                // OU o código faz: Candidate = Current; Next = Current->Right (offset 8?).
                // Dado que 'puVar2[1]' é usado na init para pegar a raiz, e 'puVar2[2]' no loop para descer à direita,
                // vou documentar os offsets brutos usados.
            }
            else 
            {
                // Alvo é MENOR OU IGUAL: vai para ESQUERDA
                pNext = pCurrent->left;       // puVar3 = *puVar2 (Offset 0x0)
                // pCandidate NÃO atualizado (Lower Bound logic)
            }
            pCandidate = pCurrent;            // puVar1 = puVar2 (Sempre atualiza puVar1 no final do loop? Não, ASM: puVar1=puVar2 fora do if/else)
            
            // ASM: puVar1 = puVar2; executa SEMPRE no final do loop.
            // Mas dentro do if: puVar2 = puVar1 (antes de puVar1=puVar2).
            // Lógica real do ASM:
            //   puVar1 (Candidate) = puVar2 (Current) NO FINAL DA ITERAÇÃO.
            //   DENTRO DO IF (Key < Target): 
            //       puVar3 (Next) = puVar2[2] (Right)
            //       puVar2 (Current) = puVar1 (Old Candidate) -> ESTRANHO.
            //       Wait: "puVar2 = puVar1" dentro do if.
            //       Depois "puVar1 = puVar2" no final.
            //       Isso faz: Current = OldCandidate; Candidate = Current (OldCandidate).
            //       Parece que puVar1 guarda o PAI ou o último nó válido.
            
        } while (pNext != pSentinel);
    }

    return pCandidate; // puVar2 no final (que vira puVar1)
}
```

### Pseudocódigo Corrigido e Comentado (Refletindo EXATAMENTE o ASM)

```c
// Offsets baseados no uso em puVar2 (Nó Atual):
// [0] : Left Child
// [1] : Right Child (Usado na inicialização: Header->Right = Root)
// [2] : Right Child (Usado no Loop: Node->Right) -- (inferência: Header e Node têm layouts diferentes ou índice 1/2 alias)
// [3] : Key (int)

TreeNode* __thiscall FUN_100acc1e(TreeHeader* this, int* pTargetKey)
{
    // Globals
    TreeNode* pSentinel = (TreeNode*)0x101337A8; // DAT_101337a8

    // Setup
    TreeNode* pHeader   = this->root;          // param_1 + 4
    TreeNode* pCurrent  = pHeader;             // puVar2
    TreeNode* pCandidate = pHeader;            // puVar1
    TreeNode* pNext     = pHeader->right;      // puVar3 = puVar2[1] (Header->Right = Real Root)

    // Se árvore vazia (Header->Right == Sentinel), pula loop e retorna Header.
    if (pNext != pSentinel) 
    {
        do 
        {
            pCurrent = pNext;                  // Avança para próximo nó (puVar2 = puVar3)
            
            // Comparação: Node->Key (offset 0xC / [3]) < Target
            if (pCurrent->key < *pTargetKey) 
            {
                // Target MAIOR -> Ir para DIREITA
                pNext = pCurrent->right;       // puVar3 = puVar2[2] (Offset 0x8)
                
                // Lógica estranha do ASM: puVar2 = puVar1; 
                // Força pCurrent a voltar para pCandidate (pai/ancestral?) antes de atualizar candidate.
                // Isso efetivamente faz o loop processar o pai novamente? Ou é swap?
                // Como puVar1 = puVar2 acontece DEPOIS, isso neutraliza?
                // Vamos simular:
                // Iter N: pCurrent = NodeX. pCandidate = NodeParent.
                // If True: pNext = NodeX->Right. pCurrent = pCandidate (NodeParent).
                // End Loop: pCandidate = pCurrent (NodeParent).
                // Próx Iter: pCurrent = pNext (NodeX->Right).
                // Resultado: Pulou NodeX como candidate, manteve Parent. Correto para LowerBound (NodeX < Target).
                pCurrent = pCandidate;          // puVar2 = puVar1 (Restore candidate as current for assignment)
            }
            else 
            {
                // Target MENOR OU IGUAL -> Ir para ESQUERDA
                pNext = pCurrent->left;        // puVar3 = *puVar2 (Offset 0x0)
                // pCandidate não mexido aqui, mas pCurrent vira pCandidate no fim.
            }

            // Atualiza Candidate para o nó processado nesta iteração (pCurrent)
            pCandidate = pCurrent;             // puVar1 = puVar2

        } while (pNext != pSentinel);
    }

    // Retorna o último Candidate (Lower Bound: primeiro nó >= Key, ou Header se todos < Key)
    return pCandidate;
}
```

### Resumo Semântico (Inferência)
Esta função implementa **`std::map::lower_bound`** (ou similar) para uma **Red-Black Tree** (ou BST balanceada) estilo STL/Blitz3D.
*   **Entrada:** Container (`this`), Chave alvo (`*param_2`).
*   **Saída:** Ponteiro para o nó com **menor chave >= alvo**.
*   **Comportamento:** Se todas as chaves forem menores que o alvo, retorna o **Header/Sentinela** (`this->root` inicial).
*   **Estrutura:** Header em `this+4`. Header->Right (offset 4) = Raiz. Nós usam Offset 0 (Left), Offset 8 (Right), Offset 0xC (Key).