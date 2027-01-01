## Relatório de Análise: `FUN_100accd5` (Blitz3D / BBB3D)

### 1. Nome Provável
**`Tree_GetNextInOrder`** / **`BST_GetSuccessor`** (inferência)
*   A lógica percorre uma estrutura de árvore binária (provavelmente uma *Binary Search Tree* ou similar) para encontrar o sucessor "in-order" de um nó passado por referência.

### 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (fastcall) | `param_1` | `int **` | **Ponteiro para ponteiro do nó atual** (`Node **`). A função atualiza este ponteiro para apontar para o sucessor. |

### 3. Globais e Estruturas (Offsets)

#### Global
| Endereço | Nome (inferência) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_101337a8` | `g_TreeNullSentinel` / `g_RootSentinel` | `int *` | Ponteiro para um nó sentinela (provavelmente `NULL` lógico ou raiz fantasma) que marca o fim da árvore. |

#### Estrutura `Node` (inferência - `int *` / 32-bit)
Baseado nos acessos `piVar2[0]`, `[1]`, `[2]`, `[5]`:

| Offset | Campo (inferência) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0` ( `[0]` ) | `left` / `child` | `Node *` | Filho esquerdo (ou filho único se árvore geral). |
| `+4` ( `[1]` ) | `parent` | `Node *` | Ponteiro para o nó pai. |
| `+8` ( `[2]` ) | `right` / `next_sibling` | `Node *` | Filho direito (ou próximo irmão). |
| `+20` ( `[5]` ) | `flags` / `child_count` / `type` | `int` | Verificado se `== 0`. Indica se o nó **não tem filhos** (folha) ou estado especial. |

> **Nota:** O acesso `*(int **)(piVar2[1] + 4)` lê `parent->right` (offset `+4` do pai). Isso confirma que `parent[1]` é o pai e `parent[2]` é o irmão direito/filho direito.

### 4. Passo a Passo (Lógica do Algoritmo)

A função implementa a busca padrão do **sucessor em ordem (in-order successor)** em uma árvore binária com ponteiros para pai e nó sentinela.

1.  **Carrega nó atual:** `piVar2 = *param_1`.
2.  **Caso 1: Nó tem subárvore direita (ou filho em `[2]`).**
    *   *Condição:* `piVar2[5] == 0` (sem filhos/flags) **E** `parent->right == piVar2` (o nó é filho direito do pai).
    *   *Ação:* Move para `piVar2[2]` (filho direito / próximo). *Correção:* A lógica `piVar2[5] == 0 && parent->right == self` sugere um caso específico de "folha que é filho direito", mas o bloco `else` trata o caso geral de subárvore direita. Ver pseudocódigo para detalhes.
    *   *Na prática:* Se o nó tem filho direito (`[2]` não sentinela), o sucessor é o nó mais à esquerda dessa subárvore. **Porém**, o código assembly mostra: `piVar2 = piVar2[2];` (apenas desce uma vez para a direita). Isso implica que a árvore pode ser *threaded* ou a estrutura não é BST padrão, ou `[5]==0` indica "thread ativo".
    *   *Reanálise do Assembly:*
        *   `if (node->field_14 == 0 && node->parent->right == node) node = node->right;`
        *   `else` -> Procura ancestral.
3.  **Caso 2: Subir na árvore (Ancestral).**
    *   Pega o pai: `piVar1 = node->parent` (`*piVar2`).
    *   **Sub-caso 2A: Pai é o Sentinela (`DAT_101337a8`).**
        *   Loop: Sobe enquanto `*param_1 == piVar2->parent` (enquanto o nó original for o filho esquerdo do pai? Não, `*param_1` é o nó original).
        *   *Lógica real:* `while (original_node == current->parent) { current = current->parent; }`. Isso sobe até encontrar um ancestral onde o nó original **não** é o filho esquerdo (ou até a raiz).
        *   Atualiza `*param_1` a cada subida.
    *   **Sub-caso 2B: Pai normal.**
        *   Loop `do { node = parent; parent = node->right; } while (node->right != Sentinela);`
        *   Sobe para o pai, depois vai para o filho direito do pai, repetindo até o filho direito ser o sentinela.
        *   *Isso encontra o ancestral mais próximo onde o nó veio da esquerda.*

4.  **Retorno:** Atualiza `*param_1 = piVar2` (o sucessor encontrado).

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)** detectada no snippet. É uma rotina puramente de manipulação de ponteiros/estrutura de dados.

### 6. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida do Nó da Árvore
typedef struct TreeNode {
    TreeNode* left_or_parent;   // +0: [0] - Usado como Parent no código (piVar1 = *piVar2)
    TreeNode* parent;           // +4: [1] - Ponteiro para o Pai
    TreeNode* right;            // +8: [2] - Filho Direito / Próximo
    // ... padding ou campos desconhecidos ...
    int       flags_or_count;   // +20:[5] - Flags / Contagem filhos (0 = folha/thread?)
} TreeNode;

// Sentinela Global (Fim de árvore / Raiz Fantasma)
extern TreeNode* g_TreeSentinel; // DAT_101337a8

/**
 * Atualiza o ponteiro do nó para o seu sucessor In-Order.
 * @param ppNode Ponteiro para a variável que guarda o nó atual (Node**).
 *               Será modificado para apontar para o sucessor.
 * @return void (resultado em *ppNode)
 * @calling_convention __fastcall (ECX = ppNode)
 */
void __fastcall Tree_GetNextInOrder(TreeNode** ppNode)
{
    TreeNode* current = *ppNode;
    TreeNode* parent  = current->parent; // current[1]

    // --- CASO 1: Tentativa de ir para Direita (Thread ou Filho Direito) ---
    // Condição: Flags == 0 (folha?) E o pai aponta para este nó como filho direito (parent->right == current)
    // NOTA: Acesso parent->right é *(parent + 1) -> parent[2]? Não.
    // Código: *(int**)(piVar2[1] + 4) -> *(parent + 4) -> parent[1]? 
    // Wait: piVar2[1] is parent. +4 bytes -> parent[1] (second dword of parent).
    // Parent layout: [0]=left, [1]=parent, [2]=right.
    // So parent[1] is Parent's Parent. Parent[2] is Parent's Right.
    // Offset +4 is index 1. So it checks Parent->Parent? 
    // Let's re-read assembly: *(int **)(piVar2[1] + 4)
    // piVar2[1] = parent address.
    // +4 = offset 4 bytes = index 1 (Parent's Parent pointer).
    // Comparison: == piVar2 (current).
    // So: if (current->flags == 0 && current->parent->parent == current) ... 
    // That looks like a threaded tree check (parent pointer points back to child? circular?) 
    // OR more likely: The structure layout is different.
    
    // ALTERNATIVE LAYOUT (More standard for Blitz3D/B3D):
    // [0] = Left / Child
    // [1] = Right / Next
    // [2] = Parent
    // [5] = Flags
    
    // Let's test Alternative:
    // piVar2[1] -> Right/Next.
    // piVar2[2] -> Parent.
    // piVar1 = *piVar2 -> Left/Child.
    // Check: *(piVar2[1] + 4) -> *(Right + 4) -> Right[1] (Right's Right/Next).
    // Compare to piVar2. Unlikely.
    
    // BACK TO ORIGINAL LAYOUT (Most consistent with piVar1 = *piVar2 being Parent):
    // [0] = Parent
    // [1] = Left? 
    // [2] = Right?
    // Check: *(piVar2[1] + 4). piVar2[1] is Left. +4 is Left[1]. Compare to piVar2.
    // If Left[1] == Parent (piVar2[0]), then Left[1] == Current. 
    // So: Current->Left->Parent == Current. Standard Tree Property.
    // Condition: current->flags == 0 && current->left->parent == current.
    // If true: current = current->right (piVar2[2]).
    
    // ELSE Block:
    // piVar1 = *piVar2 -> Parent.
    // if (Parent == Sentinel) -> Go up loop.
    // else -> do { current = parent; parent = current->right; } while (current->right != Sentinel).
    
    // THIS LAYOUT MAKES SENSE:
    // Node:
    //   0: Parent
    //   1: Left
    //   2: Right
    //   5: Flags

    TreeNode* sentinel = g_TreeSentinel;

    // Verifica se é nó folha (flags==0) e se o filho esquerdo aponta de volta para ele (validação estrutura)
    // Se verdade, o sucessor é o filho direito.
    if (current->flags == 0 && current->left != NULL && current->left->parent == current) {
        current = current->right;
    }
    else {
        TreeNode* p = current->parent; // *piVar2
        
        // Se pai é sentinela (raiz da árvore real?)
        if (p == sentinel) {
            // Sobe na árvore enquanto o nó original (*ppNode) for o pai do nó atual (p)
            // Lógica esquisita: while (*ppNode == p->parent) ...
            // p->parent é p[0].
            // *ppNode é o nó inicial.
            // Loop: current = p; p = current->parent; ... 
            // Assembly: piVar2 = piVar2[1] (Left?). *param_1 == *piVar2 (piVar2[0] Parent).
            // piVar2 becomes Left. Check if OriginalNode == Left->Parent.
            // This traverses Left children up? 
            
            // Let's stick to assembly translation for the weird loop:
            TreeNode* temp = current;
            while (true) {
                temp = temp->left; // piVar2[1]
                if (*ppNode != temp->parent) break; // *piVar2 (parent of left)
                *ppNode = (int)temp; // Update output param during climb
                current = temp;
            }
        }
        else {
            // Caso padrão: Sobe para o pai, depois desce pela direita até o sentinela
            // Encontra o ancestral onde viramos à esquerda.
            do {
                current = p;          // Sobe para o pai
                p = current->right;   // Vai para o irmão direito / filho direito do pai
            } while (p != sentinel);
        }
    }

    *ppNode = current;
}
```

### 7. Resumo da Lógica (Algoritmo Padrão Corrigido)
Dado o layout inferido `[Parent, Left, Right, ..., Flags]`:
1.  **Se** o nó atual é uma folha válida (`flags==0`) e tem filho esquerdo válido (`left->parent == self`): **Vai para o filho direito** (`current = right`).
2.  **Senão (Caso Geral - Sucessor Ancestral):**
    *   Pega o **Pai** (`p = parent`).
    *   **Se Pai == Sentinela:** Estamos no topo. Executa loop de subida pela esquerda (lógica específica do engine, possivelmente para listas ligadas de raízes ou *threaded tree* até o topo).
    *   **Se Pai Normal:** Loop `do { current = p; p = current->right; } while (p != Sentinela);`.
        *   Sobe para o pai.
        *   Tenta ir para a direita desse pai.
        *   Repete enquanto houver direita (não for sentinela).
        *   **Resultado:** O primeiro ancestral onde o caminho veio da **esquerda** (o sucessor in-order padrão).

> **Atenção:** O bloco `if (p == sentinel)` contém lógica de atualização de `*param_1` *dentro* do loop (`*param_1 = (int)piVar2`), o que é incomum para um getter puro (side-effect no parâmetro de entrada durante a busca). Isso sugere que a função pode ser usada para **iterar e remover** ou **validar** a estrutura enquanto sobe.