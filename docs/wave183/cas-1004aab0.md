# Relatório de Análise: `FUN_1004aab0`

## 1. Informações Gerais
*   **Endereço:** `0x1004AAB0`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BB3D), recebe 1 argumento em registrador/pilha.
*   **Nome Provável:** `List_DeleteAllNodes` / `LinkedList_ClearRecursive` / `BBList_FreeAll` (inferência)
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Registrador/Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int *` | `pNode` / `pListHead` | Ponteiro para o nó atual (ou cabeça da lista) a ser processado. |

## 3. Globais e Estruturas (Offsets)

### Global
*   **`DAT_1012bb9c`** (`0x1012BB9C`): `int *`
    *   **Papel:** Sentinela / Nó Cabeça (`List Head Sentinel`) ou Marcador de Fim de Lista (`Null Node`).
    *   **Uso:** Comparação para término do loop (`param_1 != DAT_1012bb9c` e `piVar1 != DAT_1012bb9c`).

### Estrutura do Nó (Inferida - `struct ListNode` / `TListNode`)
Baseado nos acessos a `param_1` (tratado como `int *` / array de inteiros):

| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `int *` | `pNext` | Ponteiro para o próximo nó na lista. |
| `+0x04` | `int` / `void *` | `pData` / `value` | Dados do nó (não acessado diretamente aqui, mas implícito). |
| `+0x08` | `int *` | `pChild` / `pSubList` / `pDown` | Ponteiro para estrutura filha/sublista (acessado via `param_1[2]`). |

> **Nota:** A estrutura parece representar uma **Lista Encadeada com Sub-listas (Árvore/Lista Hierárquica)** ou uma **Lista de Listas**.

## 4. Chamadas Importantes

| Endereço | Nome Provável | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_1008cc5c` | `Mem_Free` / `BBFree` / `Node_Destroy` | `void (int *pNode)` | Libera a memória do nó passado como argumento. Provavelmente o alocador padrão do Blitz3D (`bbMemFree` ou similar). |
| `FUN_1004aab0` | *Recursiva* | `void (int *pNode)` | Chamada recursiva para processar sub-listas (`param_1[2]`). |

## 5. Passo a Passo (Lógica do Algoritmo)

1.  **Verificação de Entrada/Sentinela:** Verifica se `param_1` (nó atual) é diferente do nó sentinela global `DAT_1012bb9c`. Se for igual, a função retorna imediatamente (lista vazia ou fim da lista).
2.  **Loop Principal (`do-while`):** Itera sobre a lista principal encadeada pelo campo `pNext` (offset `+0x00`).
    *   **A. Processamento Recursivo (Filhos/Sublistas):** Verifica `param_1[2]` (offset `+0x08`). Se não nulo/sentinela, chama **recursivamente** `FUN_1004aab0` para limpar essa sub-lista/árvore filha **antes** de liberar o nó pai.
    *   **B. Salvamento do Próximo:** Salva `*param_1` (offset `+0x00`, `pNext`) em `piVar1` para não perder a referência após liberar a memória.
    *   **C. Liberação do Nó Atual:** Chama `FUN_1008cc5c(param_1)` para desalocar a memória do nó atual.
    *   **D. Avanço:** Atualiza `param_1` para `piVar1` (próximo nó).
3.  **Condição de Saída:** Repete enquanto `piVar1` (próximo nó) não for a sentinela `DAT_1012bb9c`.

## 6. Pseudocódigo Limpo

```c
// Estrutura inferida do nó da lista
struct ListNode {
    ListNode* pNext;      // Offset 0x00
    void*     pData;      // Offset 0x04 (não usado diretamente aqui)
    ListNode* pChildList; // Offset 0x08 (Sublista/Filhos)
};

// Sentinela global que marca o fim da lista (Head/Tail Sentinel)
extern ListNode* g_pListSentinel; // DAT_1012bb9c

// Liberador de memória do motor (Blitz3D bbMemFree ou similar)
void Mem_Free(ListNode* pNode); // FUN_1008cc5c

/**
 * Libera recursivamente todos os nós de uma lista encadeada,
 * incluindo sub-listas anexadas no campo pChildList (offset +0x08).
 * 
 * @param pHead Ponteiro para o primeiro nó da lista (ou nó cabeça).
 */
void List_FreeAllRecursive(ListNode* pHead)
{
    // Se a lista é vazia (aponta para sentinela), não faz nada
    if (pHead == g_pListSentinel) {
        return;
    }

    ListNode* pCurrent = pHead;

    // Itera sobre a lista principal (horizontal)
    do {
        // 1. Se existe sub-lista/filhos (offset +0x08), limpa ela primeiro (Profundidade)
        if (pCurrent->pChildList != g_pListSentinel) { // (inferência: checagem implícita na chamada)
             List_FreeAllRecursive(pCurrent->pChildList);
        }

        // 2. Guarda próximo nó antes de liberar o atual
        ListNode* pNext = pCurrent->pNext;

        // 3. Libera memória do nó atual
        Mem_Free(pCurrent);

        // 4. Avança
        pCurrent = pNext;

    } while (pCurrent != g_pListSentinel); // Até atingir a sentinela final
}
```

## 7. Observações Finais
*   **Padrão de Projeto:** Implementação clássica de **Destruição de Árvore/Lista Hierárquica em Pós-Ordem** (processa filhos antes de liberar o pai).
*   **Segurança:** Assume que `pChildList` (offset `+0x08`) aponta para uma estrutura de lista válida terminada na mesma sentinela `DAT_1012bb9c` ou `NULL` (tratado como sentinela).
*   **Blitz3D Context:** Compatível com o gerenciamento de listas internas do Blitz3D (`TList`, `TLink`) onde a sentinela é um nó alocado estaticamente/globalmente para evitar checks de `NULL` constantes.