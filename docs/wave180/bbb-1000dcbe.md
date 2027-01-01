## Relatório de Análise: `FUN_1000dcbe`

### 1. Nome Provável
**`List_DeleteAllNodes`** ou **`LinkedList_ClearAndFree`** (inferência)

### 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pNode` | `int *` | Ponteiro para o nó inicial da lista (cabeça ou nó sentinela). |

### 3. Globais e Estruturas (Offsets)

| Endereço | Nome Simbólico | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_100fa970` | `g_ListSentinel` / `g_ListHead` | `int *` | **Sentinela global da lista** (provavelmente aponta para si mesma ou para a cabeça da lista vazia). Usada como condição de parada do loop. |
| `param_1[0]` | `pNext` | `int *` | **Offset 0x0**: Ponteiro para o próximo nó (`next`). |
| `param_1[2]` | `pChild` / `pData` | `int *` | **Offset 0x8**: Ponteiro para sub-lista, objeto filho ou dados anexos (processado recursivamente **antes** do nó atual). |

**Estrutura Inferida do Nó (`ListNode`):**
```c
struct ListNode { // Tamanho mínimo: 0xC (12 bytes)
    struct ListNode *next;    // +0x0
    void *unknown_field_4;    // +0x4 (não acessado nesta função)
    void *child_or_data;      // +0x8 (processado recursivamente)
    // ... possíveis outros campos
};
```

### 4. Chamadas Importantes

| Endereço | Nome Simbólico | Assinatura Provável | Função |
| :--- | :--- | :--- | :--- |
| `FUN_1000dcbe` | `List_DeleteAllNodes` | `void (ListNode *node)` | **Chamada Recursiva**: Processa o campo `child_or_data` (offset 0x8) se for uma sub-lista. |
| `FUN_1000f6eb` | `Mem_Free` / `BBFree` | `void (void *ptr)` | Libera a memória do nó atual (`param_1`). Provavelmente wrapper do `free()` do CRT ou allocator customizado do Blitz3D. |
| `FUN_10069565` | `Object_Destroy` / `Entity_Free` | `void (ListNode *node)` | **Callback de destruição**: Notifica o sistema de engine (entidades, recursos, refcount) antes de liberar a memória bruta. |

### 5. Passo a Passo (Lógica do Algoritmo)

1.  **Verificação de Sentinela**: Compara `param_1` com `DAT_100fa970`. Se iguais, a lista está vazia ou chegou ao fim → **Retorna**.
2.  **Loop `do-while`** (Percorre a lista principal encadeada pelo offset `0x0`):
    1.  **Recursão em Filho/Dados**: Chama `FUN_1000dcbe(param_1[2])`. Processa recursivamente a estrutura pendurada no offset `0x8` (sub-listas, árvores, ou recursos complexos).
    2.  **Salva Próximo**: Armazena `param_1[0]` (`next`) em `piVar1` para não perder a referência após liberar o nó atual.
    3.  **Callback de Limpeza**: Chama `FUN_10069565(param_1)`. Executa lógica específica da engine (decremento de refcount, remoção de cena, fechamento de handles).
    4.  **Liberação de Memória**: Chama `FUN_1000f6eb()` (provavelmente passa `param_1` via registrador/stack não visível no snippet, ou usa global). Libera o bloco de memória do nó.
    5.  **Avança**: Atualiza `param_1 = piVar1` (próximo nó).
    6.  **Condição de Saída**: Repete enquanto `piVar1 != DAT_100fa970` (não atingiu a sentinela final).

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Sentinela global da lista (inferência: nó cabeça/cauda circular ou marcador de fim)
extern ListNode *g_ListSentinel; // DAT_100fa970

// Protótipos das chamadas internas (inferência)
void List_DeleteAllNodes(ListNode *node);          // FUN_1000dcbe (Recursivo)
void Engine_NodeCleanup(ListNode *node);           // FUN_10069565
void Mem_Free(void *ptr);                          // FUN_1000f6eb

/**
 * Libera recursivamente uma lista encadeada e seus filhos/dados anexos.
 * Percorre a lista principal pelo campo 'next' (offset 0x0).
 * Processa o campo 'child' (offset 0x8) ANTES de destruir o nó pai (pós-ordem nos filhos, pré-ordem na lista).
 * 
 * @param pNode Ponteiro para o primeiro nó da lista (ou nó cabeça).
 */
void List_DeleteAllNodes(ListNode *pNode)
{
    // Se a lista é vazia ou atingiu a sentinela, não faz nada
    if (pNode == g_ListSentinel) {
        return;
    }

    ListNode *pCurrent = pNode;
    ListNode *pNext = NULL;

    // Loop sobre a lista principal (encadeada por offset 0x0)
    do {
        // 1. Processa recursivamente o "filho" ou "dados complexos" no offset 0x8
        //    (ex: sub-lista de filhos de uma entidade, árvore de recursos, etc.)
        if (pCurrent->child != NULL && pCurrent->child != g_ListSentinel) { // Inferência de segurança
             List_DeleteAllNodes(pCurrent->child);
        }

        // 2. Salva próximo nó ANTES de destruir o atual
        pNext = pCurrent->next;

        // 3. Callback da Engine: Destrói lógica de alto nível (entidade, textura, som, etc.)
        //    Deve acontecer ANTES do free da memória bruta.
        Engine_NodeCleanup(pCurrent);

        // 4. Libera memória bruta do nó (struct ListNode)
        Mem_Free(pCurrent);

        // 5. Avança para o próximo
        pCurrent = pNext;

    } while (pCurrent != g_ListSentinel); // Para ao encontrar a sentinela final
}
```

---

### Observações Finais (Inferências)
*   **Ordem de Destruição**: A função faz **Depth-First** no campo `child` (offset 0x8) e **Breadth-First/Linear** na lista `next` (offset 0x0). Garante que filhos sejam liberados antes dos pais.
*   **Sentinela**: O uso de `DAT_100fa970` como comparador de fim de lista sugere implementação de **Lista Circular com Cabeça Sentinela** ou **Lista Duplamente Encadeada** onde `head->prev == tail` e `tail->next == head` (apenas `next` usado aqui).
*   **`FUN_1000f6eb`**: No snippet Ghidra aparece sem argumentos (`FUN_1000f6eb();`), mas convenção `cdecl`/`stdcall` x86 e lógica ditam que `pCurrent` (em `ECX` ou stack) é o argumento real. (Inferência forte).
*   **Blitz3D Context**: Compatível com gerenciamento de `TList`/`TLink` interno do Blitz3D ou listas de entidades (`Entity`, `Mesh`, `Texture`) onde cada nó tem um ponteiro para "dados do usuário" ou "filhos" no offset `0x8`.