## Relatório de Análise: `FUN_1001ebc0`

### 1. Nome Provável
**`List_DeleteAllNodes`** ou **`LinkedList_ClearAndFree`** (inferência)
*   A função percorre uma lista encadeada a partir de um nó inicial, liberando cada nó recursivamente (sub-listas) e iterativamente (próximos nós), até atingir um sentinela global.

### 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pNode` | `int *` (ponteiro para `Node`) | Ponteiro para o nó inicial da lista a ser processada. |

### 3. Globais e Estruturas (Offsets)

#### Global
| Endereço | Nome Atribuído | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_1012b644` | `g_ListSentinel` / `g_NullNode` | `int *` | Sentinela global que marca o fim da lista (equivalente a `NULL` ou `ListHead` terminador). |

#### Estrutura `Node` (inferência baseada em acesso a offsets)
| Offset | Campo | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `pNext` | `int *` | Ponteiro para o próximo nó na lista principal. |
| `+0x8` (índice 2) | `pChildList` / `pSubList` | `int *` | Ponteiro para uma sub-lista (filhos) anexada a este nó. |

> **Nota:** O acesso `param_1[2]` indica o terceiro `int` (offset `0x8` em arquitetura 32-bit).

### 4. Chamadas Importantes
| Endereço | Nome Atribuído | Assinatura Provável | Função Presumida |
| :--- | :--- | :--- | :--- |
| `FUN_1001ebc0` | `List_DeleteAllNodes` (Recursiva) | `void (Node *pNode)` | **Chamada recursiva** para processar a sub-lista (`pChildList`) do nó atual. |
| `FUN_10064520` | `Mem_Free` / `BBFree` | `void (void *ptr)` | Libera a memória do nó atual (`param_1`). |
| `FUN_1008cc5c` | `List_UnlinkNode` / `Node_Cleanup` | `void (Node *pNode)` | Realiza limpeza específica do nó (remover referências, decrementar refcount, etc.) antes do `free`. |

### 5. Passo a Passo (Lógica Geral)
1.  **Verificação de Sentinela:** Se o nó passado (`param_1`) for a sentinela global (`DAT_1012b644`), a função retorna imediatamente (caso base da iteração principal).
2.  **Loop Principal (`do-while`):** Processa a lista linear de nós "irmãos" (via `pNext`).
    1.  **Processamento Recursivo (Filhos):** Chama a si mesma (`FUN_1001ebc0`) passando `param_1[2]` (ponteiro para sub-lista/filhos). Isso garante que a árvore inteira abaixo do nó seja deletada primeiro (pós-ordem).
    2.  **Salva Próximo:** Armazena `*param_1` (`pNext`) em `piVar1` antes de invalidar o nó atual.
    3.  **Limpeza Específica:** Chama `FUN_1008cc5c(param_1)` para desvincular/limpar recursos do nó.
    4.  **Liberação de Memória:** Chama `FUN_10064520()` (provavelmente passa `param_1` via registrador/stack não visível no snippet decompilado, ou usa estado global) para liberar o bloco de memória do nó.
    5.  **Avança:** Atualiza `param_1` para `piVar1` (próximo nó).
3.  **Condição de Saída:** Repete enquanto `piVar1` (próximo nó) não for a sentinela global.

### 6. Pseudocódigo Limpo

```c
// Estrutura inferida do nó da lista/árvore
typedef struct Node {
    struct Node *pNext;       // Offset 0x0
    // int field_4;            // Offset 0x4 (desconhecido/não usado aqui)
    struct Node *pChildList;  // Offset 0x8 (param_1[2])
    // ... outros campos ...
} Node;

// Sentinela global que marca fim de lista (inferência)
extern Node *g_ListSentinel; // DAT_1012b644

// Protótipos das funções auxiliares (inferência)
void Node_Cleanup(Node *pNode);        // FUN_1008cc5c
void Mem_Free(void *ptr);              // FUN_10064520
void List_DeleteAllNodes(Node *pNode); // FUN_1001ebc0 (Recursiva)

/**
 * Libera recursivamente uma árvore de nós (filhos) e iterativamente a lista de irmãos.
 * Para ao encontrar a sentinela global g_ListSentinel.
 * 
 * @param pNode Nó inicial da lista a ser destruída.
 */
void List_DeleteAllNodes(Node *pNode)
{
    Node *pNextNode;

    // Caso base: nó nulo ou sentinela de fim de lista
    if (pNode == g_ListSentinel) {
        return;
    }

    // Itera sobre a lista de irmãos (linked list via pNext)
    do {
        // 1. Processa sub-lista (filhos) recursivamente ANTES de liberar o pai
        //    Acesso param_1[2] -> Offset 0x8 -> pChildList
        List_DeleteAllNodes(pNode->pChildList);

        // 2. Salva próximo irmão antes de destruir o nó atual
        pNextNode = pNode->pNext;

        // 3. Limpeza lógica do nó (unlink, refcount, resources)
        Node_Cleanup(pNode); // FUN_1008cc5c

        // 4. Libera memória do nó atual
        //    Nota: FUN_10064520 não recebe args visíveis no snippet x86 (provavelmente ECX/stack)
        Mem_Free(pNode);     // FUN_10064520

        // 5. Avança para o próximo
        pNode = pNextNode;

    } while (pNode != g_ListSentinel);
}
```

---

**Observações Finais:**
*   A ordem **Filhos -> Limpeza -> Free -> Próximo Irmão** é padrão para destruição de árvores (post-order traversal).
*   `FUN_10064520` não mostra parâmetros na assinatura decompilada (`void FUN_10064520()`), o que é típico de calling conventions `__fastcall` ou `__thiscall` onde `param_1` (o `this`/ponteiro) está em `ECX` ou `EDX` no momento da chamada. O pseudocódigo assume `Mem_Free(pNode)`.
*   `DAT_1012b644` atua como um **Nó Sentinela** compartilhado, evitando checks de `NULL` e permitindo listas circulares ou cabeçalhos de lista unificados.