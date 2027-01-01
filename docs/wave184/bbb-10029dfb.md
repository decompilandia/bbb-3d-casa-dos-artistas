# Relatório de Análise: `FUN_10029dfb`

## 1. Informações Gerais
*   **Endereço:** `0x10029DFB`
*   **Nome Provável:** `List_DeleteAllNodes` / `LinkedList_ClearAndFree` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB)
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pNode` | `int *` | Ponteiro para o nó inicial da lista (ou nó cabeça/sentinela) a ser processado. |

## 3. Globais e Estruturas (Offsets)

### Global: `DAT_100faf1c`
*   **Tipo:** `int *`
*   **Nome Provável:** `g_ListSentinel` / `g_ListHead` / `g_NullNode` (inferência)
*   **Função:** Atua como sentinela (marcador de fim de lista) ou nó cabeça global. O loop termina quando o próximo nó aponta para este endereço.

### Estrutura do Nó (Inferida: `ListNode` / `TListNode`)
Baseado nos acessos a `param_1` (assumindo `int` = 4 bytes, ponteiros 32-bit):

| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `int *` | `pNext` | Ponteiro para o próximo nó na lista. |
| `+0x4` | `int` | `data` / `value` | Dados genéricos do nó (não acessado diretamente aqui). |
| `+0x8` | `int *` | `pChild` / `pSubList` / `pDataPtr` | Ponteiro para estrutura filha, sub-lista ou dados alocados associados ao nó. **Processado recursivamente primeiro.** |

## 4. Chamadas Importantes

| Endereço | Nome Provável | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_10029dfb` | `List_DeleteAllNodes` (Recursiva) | `void (int *pNode)` | Chamada recursiva para processar o ponteiro no offset `+0x8` (sub-lista/dados complexos). |
| `FUN_10069565` | `Mem_Free` / `Node_Destroy` / `BBFree` | `void (int *pNode)` | Libera a memória do nó atual (`param_1`). Provavelmente wrapper do `free()` do CRT ou gerenciador de memória Blitz. |

## 5. Passo a Passo (Lógica do Algoritmo)

1.  **Verificação de Sentinela:** Compara `param_1` (nó atual) com `DAT_100faf1c` (sentinela global).
    *   Se **iguais**: Retorna imediatamente (fim da lista / lista vazia).
2.  **Loop `do-while` (Percurso da Lista Principal):**
    *   **A. Processamento Recursivo (Filho/Sub-lista):** Chama `FUN_10029dfb(param_1[2])`.
        *   Processa o ponteiro no offset `+0x8` do nó atual. Isso sugere uma estrutura de árvore ou lista de listas, onde cada nó pode conter uma sub-lista que deve ser limpa *antes* do próprio nó.
    *   **B. Salvamento do Próximo:** Armazena `*param_1` (offset `+0x0`, ponteiro `pNext`) em `piVar1`.
    *   **C. Liberação do Nó Atual:** Chama `FUN_10069565(param_1)` para desalocar a memória do nó corrente.
    *   **D. Avanço:** Atualiza `param_1 = piVar1` (move para o próximo nó).
    *   **E. Condição de Saída:** Repete enquanto `piVar1 != DAT_100faf1c` (não atingiu a sentinela).

## 6. Pseudocódigo Limpo

```c
// Estrutura inferida do nó da lista
typedef struct ListNode {
    struct ListNode *pNext;      // Offset 0x0
    int              data;       // Offset 0x4 (não usado nesta função)
    void            *pChildList; // Offset 0x8 - Ponteiro para sub-lista ou dados complexos
} ListNode;

// Sentinela global marcando fim de lista (inferência)
extern ListNode *g_ListSentinel; // DAT_100faf1c

// Protótipos das chamadas internas
void List_DeleteAllNodes(ListNode *pNode);       // FUN_10029dfb (Recursiva)
void Mem_Free(void *ptr);                        // FUN_10069565

// ---------------------------------------------------------

void List_DeleteAllNodes(ListNode *pHead)
{
    ListNode *pCurrent = pHead;
    ListNode *pNext = NULL;

    // Se a lista já é a sentinela (vazia ou fim), não faz nada
    if (pCurrent == g_ListSentinel) {
        return;
    }

    // Percorre a lista principal usando do-while (garante processar pelo menos um nó se não for sentinela)
    do {
        // 1. Processa recursivamente a sub-lista/dados associados (offset +0x8)
        //    Isso garante limpeza em profundidade (Depth-First) antes de liberar o container.
        if (pCurrent->pChildList != NULL) { // Inferência: verificação de nulo implícita na chamada original
             List_DeleteAllNodes((ListNode *)pCurrent->pChildList);
        }

        // 2. Salva o próximo nó da lista principal
        pNext = pCurrent->pNext;

        // 3. Libera a memória do nó atual
        Mem_Free(pCurrent);

        // 4. Avança para o próximo
        pCurrent = pNext;

    } while (pCurrent != g_ListSentinel); // Para ao encontrar a sentinela global
}
```

## 7. Observações Finais
*   **Padrão de Projeto:** Implementa a destruição de uma **Lista Encadeada Circular com Sentinela** (ou lista linear terminada em sentinela global), onde cada nó possui um ponteiro para uma sub-estrutura (sub-lista/árvore) que também deve ser destruída recursivamente.
*   **Ordem de Liberação:** **Pós-ordem (Depth-First)**. Libera os filhos (`pChildList`) -> Libera o próximo (`pNext`) -> Libera o atual. Correto para evitar memory leaks em estruturas aninhadas.
*   **Risco de Stack Overflow:** A recursão em `pChildList` *e* a iteração (transformada em recursão de cauda pelo compilador ou loop) em `pNext` podem estourar a pilha em listas muito longas/profundas. O código original usa `do-while` para `pNext` (iterativo) e `call` para `pChildList` (recursivo).
*   **Assinatura `FUN_10069565`:** Assumida como `free()`. Se for um destrutor de objeto C++ (`operator delete` ou destructor), a lógica permanece a mesma.