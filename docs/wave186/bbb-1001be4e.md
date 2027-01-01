# Relatório de Análise: `FUN_1001be4e`

## 1. Informações Gerais
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1001BE4E` |
| **Nome Provável** | `List_DeleteAllNodes` / `LinkedList_ClearAndFree` (inferência) |
| **Convenção de Chamada** | `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D) |
| **Tipo de Retorno** | `void` |

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pNode` / `pListHead` | `int *` | Ponteiro para o nó inicial da lista (ou cabeça da lista) a ser percorrido e liberado. |

## 3. Globais e Estruturas (Offsets)

### Global: `DAT_100facec`
*   **Endereço:** `0x100FACEC`
*   **Papel:** Ponteiro para o **Nó Sentinela (Sentinel Node)** ou **Cabeça da Lista Global (List Head)**.
*   **Uso:** Condição de parada do loop (`piVar1 != DAT_100facec`). Indica uma lista circular com nó sentinela ou uma lista onde o último nó aponta para um terminador global compartilhado.

### Estrutura Inferida: `ListNode` (Tamanho mínimo: 12 bytes / 0xC)
Baseado nos acessos a `param_1` (tratado como `int *`):

| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `int *` | `pNext` | Ponteiro para o próximo nó na lista. |
| `+0x4` | `int` / `void *` | `pData` / `pValue` | Dados do nó (não acessado diretamente aqui, mas padrão). |
| `+0x8` | `int *` | `pChild` / `pSubList` / `pNextLevel` | Ponteiro para uma sub-estrutura (lista filha, árvore, ou próximo nó em outra dimensão). **Chamado recursivamente primeiro.** |

## 4. Chamadas Importantes

| Endereço | Nome Provável | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_1001be4e` | **Recursão (Própria)** | `void (int *pNode)` | Chamada recursiva para processar o ponteiro no offset `+0x8` (`param_1[2]`). Processa "filhos" antes do "próximo". |
| `FUN_10069565` | `Mem_Free` / `BBFree` / `ListNode_Destroy` | `void (int *pNode)` | Libera a memória do nó atual (`param_1`). Provavelmente chama `free()` ou o alocador customizado do Blitz3D. |

## 5. Passo a Passo (Lógica do Algoritmo)

1.  **Verificação de Guarda (Sentinel Check):**
    *   Compara `param_1` (nó atual) com `DAT_100facec` (Sentinela/Head).
    *   Se **iguais**: Retorna imediatamente (fim da lista / lista vazia).

2.  **Loop de Percurso (`do-while`):**
    *   Executa o corpo **pelo menos uma vez** para o nó inicial (se não for a sentinela).

3.  **Processamento Recursivo (Profundidade/Filhos):**
    *   Acessa `param_1[2]` (Offset `+0x8`).
    *   Chama `FUN_1001be4e` recursivamente com esse ponteiro.
    *   *Significado:* Libera toda a sub-estrutura anexada a este nó **antes** de liberar o próprio nó ou ir para o próximo irmão.

4.  **Salvamento do Próximo Irmão:**
    *   Lê `*param_1` (Offset `+0x0`, `pNext`) e salva em `piVar1`.
    *   Feito **antes** de liberar o nó atual, pois a memória se torna inválida após o free.

5.  **Liberação do Nó Atual:**
    *   Chama `FUN_10069565(param_1)` para desalocar a estrutura do nó.

6.  **Avanço do Cursor:**
    *   Atualiza `param_1 = piVar1` (move para o próximo nó salvo no passo 4).

7.  **Condição de Continuação:**
    *   Repete o loop enquanto `piVar1` (próximo nó) **não for** a Sentinela `DAT_100facec`.

## 6. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida do nó da lista (inferência)
typedef struct ListNode {
    struct ListNode *pNext;      // Offset 0x0
    void            *pData;      // Offset 0x4 (não usado diretamente aqui)
    struct ListNode *pChild;     // Offset 0x8 - Sub-lista / Filho / Próximo nível
} ListNode;

// Sentinela global da lista (inferência)
extern ListNode *g_pListSentinel; // DAT_100facec

// Protótipo do liberador de memória do engine (inferência)
void Mem_Free(void *ptr); // FUN_10069565

/**
 * Libera recursivamente uma lista encadeada e todas as suas sub-listas (filhos).
 * Assume estrutura de lista circular com nó sentinela (g_pListSentinel).
 * 
 * @param pNode Ponteiro para o nó inicial (ou cabeça da sub-lista).
 */
void List_DeleteAllNodes(ListNode *pNode)
{
    // Se o nó passado for a sentinela, não há nada a fazer
    if (pNode == g_pListSentinel) {
        return;
    }

    ListNode *pCurrent = pNode;

    // Loop do-while: processa o nó atual, depois avança para pNext
    // A condição de parada é encontrar a sentinela global.
    do {
        // 1. Processa recursivamente o "filho" ou sub-lista (Offset +0x8)
        //    Garante liberação em profundidade (Depth-First).
        if (pCurrent->pChild != NULL) { // Inferência: checagem de nulo implícita na recursão
            List_DeleteAllNodes(pCurrent->pChild);
        }

        // 2. Salva o próximo nó ANTES de liberar o atual
        ListNode *pNext = pCurrent->pNext;

        // 3. Libera a memória do nó atual
        Mem_Free(pCurrent);

        // 4. Avança para o próximo
        pCurrent = pNext;

    } while (pCurrent != g_pListSentinel); // Para ao voltar na sentinela
}
```

## 7. Observações Finais
*   **Padrão de Estrutura de Dados:** Lista Encadeada Circular com Nó Sentinela (Sentinel Node), onde cada nó pode ter uma sub-lista (`pChild`), formando uma estrutura de árvore/floresta ou lista de listas.
*   **Ordem de Liberação:** **Pós-ordem em profundidade (Post-order Depth-First)**. Filhos (`pChild`) são liberados completamente antes do irmão seguinte (`pNext`).
*   **Segurança:** O código assume que `pNext` é válido até a sentinela. Não há checagem de `NULL` explícita para `pNext` ou `pChild` antes da recursão/chamada de free, confiando na integridade da lista e na sentinela global.
*   **`FUN_10069565`:** Provavelmente o `bbMemFree` ou wrapper do `free()` do runtime Blitz3D.