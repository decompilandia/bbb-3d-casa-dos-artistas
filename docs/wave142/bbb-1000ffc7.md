## Relatório de Análise: `FUN_1000ffc7` (Blitz3D / BBB3D)

### 1. Nome Provável
**`Iterator_GetPrevious`** ou **`Tree_FindPredecessor`** (inferência)
*   A função recebe um ponteiro para um "iterador" ou "nó atual" (`param_1`) e o atualiza para apontar para o nó anterior em uma ordem de travessia (provavelmente in-order em uma árvore binária ou anterior em lista duplamente ligada com sentinela). O uso de `DAT_100fa9a0` como sentinela (`nil`) é característico de implementações de árvores Red-Black ou AVL (comum no runtime Blitz3D/BlitzMax).

### 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (fastcall) | `param_1` | `int **` | **Ponteiro para a variável do iterador/nó atual.** A função modifica o valor apontado (`*param_1`) para o nó anterior. Não retorna valor (`void`). |

### 3. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo Provável | Descrição |
| :--- | :--- | :--- |
| `DAT_100fa9a0` | `int *` | **Sentinela Global (`g_NilNode` ou `g_TreeSentinel`)**. Representa o nó nulo/fim da árvore/lista. Usado para marcar folhas e o final da travessia. |
| `*param_1` (Offset `+0`) | `int *` | **Nó Atual (`CurrentNode`)**. O nó a partir do qual buscar o predecessor. |
| `Node[0]` (Offset `+0`) | `int *` | **Ponteiro `Left` (Filho Esquerdo)**. Usado no bloco `else` para subir na árvore. |
| `Node[1]` (Offset `+4`) | `int *` | **Ponteiro `Parent` (Pai)**. Usado no bloco `if` para subir na árvore. |
| `Node[2]` (Offset `+8`) | `int *` | **Ponteiro `Right` (Filho Direito)**. Usado no bloco `if` para verificar se viemos da direita. |

> **Estrutura Inferida do Nó (`TreeNode` / `ListNode`):**
> ```c
> struct Node {
>     Node *Left;      // +0
>     Node *Parent;    // +4
>     Node *Right;     // +8
>     // ... dados do objeto ...
> };
> ```

### 4. Passo a Passo (Lógica do Algoritmo)

A função implementa a busca padrão do **Predecessor In-Order** em uma Árvore Binária de Busca (BST) com sentinela.

1.  **Carrega Nó Atual e Filho Direito:**
    *   `piVar1 = CurrentNode->Right` (Offset `+8`).
2.  **Verifica se existe Subárvore Direita (`piVar1 != Sentinela`):**
    *   **Caminho A (Tem filho direito):** O predecessor é o **máximo da subárvore direita** (o nó mais à esquerda dessa subárvore).
        *   Entra no loop `for` usando `Parent` (Offset `+4`).
        *   Condição: `*param_1 == piVar2[2]` -> `CurrentNode == Parent->Right`.
        *   Significa: "Enquanto o nó atual for filho direito do pai, suba para o pai".
        *   Atualiza `*param_1 = Parent`.
        *   Após o loop: Verifica se `CurrentNode->Right == piVar2` (o pai onde paramos). Se verdadeiro, retorna (caso especial/raiz?).
    *   **Caminho B (Sem filho direito / `Right == Sentinela`):** O predecessor é o **primeiro ancestral para o qual o nó atual está na subárvore direita**.
        *   Entra no `do-while` usando `Left` (Offset `+0`).
        *   `piVar2 = piVar1` (Salva pai atual), `piVar1 = piVar1->Left` (Sobe para o pai do pai? **Correção**: Como `piVar1` era `CurrentNode->Right` (Sentinela), `*piVar2` acessa `Sentinela->Left`. Em árvores com sentinela, `Sentinela->Left` geralmente aponta para a **Raiz da Árvore**).
        *   Loop continua enquanto `piVar1 != Sentinela` (enquanto não chegar ao topo passando pela raiz).
        *   Resultado final em `piVar2` (o último nó válido antes da sentinela/raiz).
3.  **Atualiza Iterador:** `*param_1 = piVar2`.

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`)**. Função puramente lógica de manipulação de ponteiros (leaf function).

### 6. Pseudocódigo Limpo

```c
// Estrutura inferida do Nó da Árvore (inferência)
typedef struct TreeNode {
    struct TreeNode *Left;      // Offset 0
    struct TreeNode *Parent;    // Offset 4
    struct TreeNode *Right;     // Offset 8
    // void *Data;              // Offset C+
} TreeNode;

// Sentinela Global (Nil Node)
extern TreeNode *g_NilNode; // DAT_100fa9a0

/**
 * Atualiza o iterador para apontar para o predecessor In-Order.
 * @param ppIterator Ponteiro para a variável que guarda o nó atual (Iterator*).
 */
void __fastcall Iterator_MovePrevious(TreeNode **ppIterator)
{
    TreeNode *pCurrent = *ppIterator;
    TreeNode *pRightChild = pCurrent->Right;

    // Caso 1: Existe subárvore à direita -> Predecessor é o máximo dessa subárvore (mais à esquerda)
    if (pRightChild != g_NilNode) 
    {
        TreeNode *pParent = pCurrent->Parent; // Offset +4
        
        // Sobe pela árvore enquanto o nó atual for o filho DIREITO do pai
        // (Procurando o ancestral onde viramos à esquerda)
        while (pCurrent == pParent->Right) 
        {
            pCurrent = pParent;
            pParent = pParent->Parent;
        }
        
        // Verificação de consistência/guarda (inferência: evita erro se estrutura corrompida)
        // Se o Right do nó onde paramos não for o pai que subimos, algo está errado.
        if (pCurrent->Right == pParent) 
        {
            return; // Mantém o nó atual? Ou erro silencioso.
        }
        
        *ppIterator = pParent;
    }
    // Caso 2: Não há subárvore à direita -> Predecessor é ancestral mais próximo onde viemos da direita
    else 
    {
        TreeNode *pPrev = pRightChild; // == g_NilNode
        TreeNode *pAncestor = pRightChild; // Começa na Sentinela
        
        // Em árvores com Sentinela: Sentinela->Left costuma apontar para a RAIZ.
        // O loop sobe: pAncestor = pAncestor->Left (Pai/Ancestral), pPrev = pAncestor anterior.
        // Para quando pAncestor volta a ser Sentinela (deu a volta na raiz).
        do 
        {
            pPrev = pAncestor;
            pAncestor = pAncestor->Left; // Offset +0 (Sentinela->Left = Root; Node->Left = Filho Esq)
        } while (pAncestor != g_NilNode);
        
        *ppIterator = pPrev; // pPrev será o último nó válido (Máximo da árvore) ou ancestral correto.
    }
}
```

---

### Observações Finais
*   **Complexidade:** O(log n) em árvore balanceada, O(n) pior caso.
*   **Padrão Blitz3D:** O uso de `DAT_100fa9a0` como sentinela única para `Left`, `Right` e `Parent` nulos é marca registrada do gerenciamento de memória/objetos do Blitz3D (BB3D Runtime).
*   **Inferência Crítica:** O acesso `piVar2[1]` (Parent) no bloco `if` e `*piVar2` (Left) no bloco `else` confirma a estrutura de offsets `{Left, Parent, Right}`. O loop `do-while` no `else` depende de `g_NilNode->Left` apontar para a **Raiz da Árvore** para funcionar corretamente como travessia até o máximo global.