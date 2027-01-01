# Relatório de Análise: `FUN_100a0c0b` (Remoção de Nó de Lista Encadeada)

## 1. Nome Provável
`List_RemoveNode` / `Node_UnlinkAndFree` (inferência)
*Função responsável por remover um nó específico de uma lista duplamente encadeada global, liberar seu buffer de dados associado e atualizar ponteiros de cabeça/iteração globais.*

---

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined **` | `pNode` | Ponteiro para a estrutura do nó a ser removido. Espera-se que tenha layout compatível com lista duplamente encadeada (offset 0: `next`, offset 4: `prev`, offset 16/4: `pData`). |

---

## 3. Globais e Estruturas (Offsets Conhecidos)

| Endereço / Símbolo | Tipo | Descrição | Offset Acessado |
| :--- | :--- | :--- | :--- |
| `PTR_LOOP_10116970` | `undefined **` | **Head/Iterador Global da Lista**: Aponta para o nó "atual" ou cabeça da lista ativa. | `[0]` (leitura/escrita) |
| `PTR_LOOP_10114950` | `undefined **` | **Sentinela / Cabeça Fixa (List Head)**: Nó sentinela que marca o início/fim da lista circular/linear. | Comparação de ponteiro |
| `DAT_10114960` | `int` / `undefined4` | **Contador de Nós / Flag de Lista Vazia**: Definido como `-1` (0xFFFFFFFF) quando a lista fica vazia (remoção da sentinela). | Escrita direta |
| `DAT_1016a484` | `void *` | **Contexto do Allocator / Heap**: Passado como primeiro argumento para a função de free. | Passado para `DAT_10100154` |
| `DAT_101001d0` | `void (*)(void *, int, uint)` | **Função de Liberação de Buffer (MemFree/BufferFree)**: Libera memória apontada por `node[4]`. | Call: `(ptr, 0, 0x8000)` |
| `DAT_10100154` | `void (*)(void *, int, void **)` | **Função de Liberação do Nó (NodeFree/ObjFree)**: Libera a própria estrutura `param_1`. | Call: `(ctx, 0, pNode)` |

**Estrutura do Nó (inferência baseada em offsets):**
```c
struct ListNode {
    struct ListNode *next;   // Offset 0x0  (*param_1)
    struct ListNode *prev;   // Offset 0x4  (param_1[1])
    // ... possíveis campos desconhecidos (offsets 0x8, 0xC) ...
    void *pDataBuffer;       // Offset 0x10 (param_1[4]) - Buffer de 0x8000 bytes
};
```

---

## 4. Chamadas Importantes

1.  **`DAT_101001d0(param_1[4], 0, 0x8000)`**
    *   Libera o buffer de dados associado ao nó (`pDataBuffer`). Tamanho fixo `0x8000` (32KB) sugere buffer de textura, áudio ou malha (inferência).
2.  **`DAT_10100154(DAT_1016a484, 0, param_1)`**
    *   Libera a própria estrutura do nó (`pNode`) usando o allocator global `DAT_1016a484`.

---

## 5. Passo a Passo (Lógica da Função)

1.  **Libera Buffer Interno**: Chama `DAT_101001d0` para libertar o buffer apontado por `param_1[4]` (offset 0x10), com tamanho `0x8000`.
2.  **Atualiza Iterador Global (`PTR_LOOP_10116970`)**:
    *   Se o nó sendo removido (`param_1`) é o nó "atual" apontado pelo iterador global (`PTR_LOOP_10116970`), avança o iterador para o próximo nó (`param_1[1]` / `next`).
3.  **Verifica se é Sentinela (`PTR_LOOP_10114950`)**:
    *   **CASO A: Nó Normal (Diferente da Sentinela)**:
        1.  **Desencadeia (Unlink)**: Ajusta ponteiros `prev` e `next` dos vizinhos.
            *   `prev->next = next`  (`*(undefined **)param_1[1] = *param_1`)
            *   `next->prev = prev`  (`*(undefined **)(*param_1 + 4) = param_1[1]`)
        2.  **Libera Estrutura do Nó**: Chama `DAT_10100154` para libertar `param_1`.
        3.  Retorna.
    *   **CASO B: É a Sentinela (Lista vazia / Shutdown)**:
        1.  Marca `DAT_10114960` (contador/flag) como `0xFFFFFFFF` (-1), indicando lista vazia ou estado inválido.
        2.  **Não** libera a estrutura da sentinela (geralmente estática/global).
        3.  Retorna.

---

## 6. Pseudocódigo Limpo (C)

```c
// Globals (Endereços originais mantidos para referência)
extern ListNode *g_pListIterator;      // PTR_LOOP_10116970
extern ListNode *g_pListSentinel;      // PTR_LOOP_10114950
extern int       g_iListNodeCount;     // DAT_10114960
extern void *    g_pAllocatorContext;  // DAT_1016a484

// Function Pointers
typedef void (*MemFreeFn)(void *ptr, int flags, uint size);       // DAT_101001d0
typedef void (*NodeFreeFn)(void *ctx, int flags, ListNode *node); // DAT_10100154

extern MemFreeFn  g_fnMemFree;
extern NodeFreeFn g_fnNodeFree;

void List_RemoveNode(ListNode *pNode)
{
    // 1. Libera buffer de dados anexado ao nó (Offset 0x10 / index 4)
    // Tamanho fixo 0x8000 (32KB)
    if (pNode->pDataBuffer != NULL) { // (inferência: verificação de segurança)
        g_fnMemFree(pNode->pDataBuffer, 0, 0x8000);
    }

    // 2. Atualiza iterador global se estiver apontando para este nó
    if (g_pListIterator == pNode) {
        g_pListIterator = pNode->next; // param_1[1]
    }

    // 3. Verifica se é o nó sentinela (cabeça da lista)
    if (pNode != g_pListSentinel) 
    {
        // --- CASO: Nó Comum ---
        
        // Desencadeia da lista duplamente encadeada
        // prev->next = next
        pNode->prev->next = pNode->next; 
        
        // next->prev = prev
        pNode->next->prev = pNode->prev;

        // Libera a estrutura do próprio nó via allocator
        g_fnNodeFree(g_pAllocatorContext, 0, pNode);
    }
    else 
    {
        // --- CASO: Remoção da Sentinela (Lista destruída/vazia) ---
        // Marca contador/flag como -1 (0xFFFFFFFF)
        g_iListNodeCount = -1; 
        // Nota: A sentinela não é liberada (memória estática/global)
    }
}
```