# Relatório de Análise: `FUN_10003eea` (Pool Allocator / Object Pool Get)

## 1. Assinatura e Nome Provável
```c
void* AllocFromPool_10003eea(void);
```
*   **Nome Sugerido:** `Pool_Alloc` ou `EntityPool_GetFreeSlot`
*   **Convenção de Chamada:** `__cdecl` (padrão BBB3D/Blitz3D)
*   **Retorno:** Ponteiro (`void*`) para uma estrutura/entidade alocada do pool (offset `0x100fa848`).

---

## 2. Parâmetros
**Nenhum parâmetro explícito.** A função opera exclusivamente sobre estado global (o pool).

---

## 3. Variáveis Globais e Estruturas (Offsets)

| Endereço | Nome Simbólico (Sugerido) | Tipo Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100fa848` | `g_Pool_FreeListHead` | `void**` / `Node*` | **Cabeça da lista livre (Free List).** Aponta para o próximo slot disponível. |
| `0x100fa838` | `g_Pool_Sentinel` / `g_Pool_ListHead` | `void*` / `Node*` | **Sentinela / Cabeça da lista principal.** Usada como "próximo" (`next`) do último nó inicializado e como valor de "lista vazia" para `g_Pool_FreeListHead`. |
| `0x100fa850` | `g_Pool_ActiveListHead` | `void**` / `Node**` | **Cabeça da lista ativa/usada.** O nó alocado é movido para esta lista via `FUN_10003f82`. |
| **Estrutura do Nó (Inferida)** | `PoolNode` | `struct { void* next; char data[0x14]; }` | **Tamanho: 0x18 bytes.** O primeiro campo (offset 0) é o ponteiro `next`. `FUN_10003f82` escreve o `next` no offset 0 do nó. |

---

## 4. Chamadas Importantes (Funções Auxiliares)

| Endereço | Nome Sugerido | Assinatura Inferida | Função |
| :--- | :--- | :--- | :--- |
| `FUN_10003f3e` | `Mem_Alloc` / `BB3D_Malloc` | `void* __cdecl(size_t size)` | Aloca bloco de memória bruta (provavelmente wrapper do `malloc` ou arena do motor). |
| `FUN_10003f6b` | `List_UnlinkHead` / `Pool_PopFree` | `void __cdecl(void** listHead)` | Remove o primeiro nó da lista apontada por `listHead` e atualiza a cabeça para `head->next`. |
| `FUN_10003f82` | `List_LinkNode` / `Node_InitLink` | `void __cdecl(void* node, void** targetListHead)` | Inicializa/Insere `node` no início da `targetListHead`. Escreve `targetListHead[0]` em `node->next` e atualiza `targetListHead[0] = node`. |

---

## 5. Passo a Passo (Lógica do Algoritmo)

1.  **Verificação de Inicialização (Lazy Init):**
    *   Verifica se `g_Pool_FreeListHead` (`DAT_100fa848`) é igual a `g_Pool_Sentinel` (`&DAT_100fa838`).
    *   **Se verdadeiro (Pool vazio/não inicializado):**
        1.  Chama `Mem_Alloc(0x3000)` → Aloca **12.288 bytes** (bloco bruto).
        2.  Loop **512 vezes** (`0x200` iterações):
            *   Chama `List_LinkNode(currentNode, &g_Pool_Sentinel)`.
            *   Isso encadeia os 512 slots de **0x18 bytes** (24 bytes) uns nos outros, terminando na sentinela `g_Pool_Sentinel`.
            *   Avança ponteiro `currentNode += 0x18`.
        3.  Resultado: `g_Pool_FreeListHead` (que era a sentinela) agora aponta para o último nó inserido (topo da pilha livre), e a lista ligada contém 512 nós livres.

2.  **Alocação (Pop da Free List):**
    *   Salva `g_Pool_FreeListHead` em `puVar1` (nó a ser retornado).
    *   Chama `List_UnlinkHead(&g_Pool_FreeListHead)` → Remove `puVar1` da lista livre, atualizando a cabeça global para o próximo nó livre.

3.  **Registro na Lista Ativa:**
    *   Chama `List_LinkNode(puVar1, &g_Pool_ActiveListHead)` → Insere o nó alocado no topo da lista de objetos "em uso" (`g_Pool_ActiveListHead`).

4.  **Retorno:**
    *   Retorna `puVar1` (ponteiro para o slot de 0x18 bytes pronto para uso).

---

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Estrutura inferida do nó do pool (Tamanho: 0x18 bytes)
typedef struct PoolNode {
    struct PoolNode* next;  // Offset 0x0 - Usado pelas listas livre/ativa
    char           data[0x14]; // Offset 0x4 - Dados da entidade/objeto (inferência)
} PoolNode;

// Globais (Endereços reais do binário)
PoolNode* g_Pool_FreeListHead     = (PoolNode*)0x100fa848; // DAT_100fa848
PoolNode* g_Pool_Sentinel         = (PoolNode*)0x100fa838; // DAT_100fa838 (Sentinela/Fim de lista)
PoolNode** g_Pool_ActiveListHead  = (PoolNode**)0x100fa850; // DAT_100fa850

// Protótipos dos helpers (inferidos da assinatura de uso)
void*  Mem_Alloc(size_t size);                          // FUN_10003f3e
void   List_UnlinkHead(PoolNode** head);                // FUN_10003f6b
void   List_LinkNode(PoolNode* node, PoolNode** head);  // FUN_10003f82

// ---------------------------------------------------------
// FUN_10003eea -> Pool_Alloc
// ---------------------------------------------------------
PoolNode* Pool_Alloc(void)
{
    // 1. Lazy Initialization do Pool
    // Se a cabeça da lista livre aponta para a sentinela, o pool está vazio/não criado.
    if (g_Pool_FreeListHead == g_Pool_Sentinel) 
    {
        // Aloca bloco grande: 512 * 0x18 = 0x3000 bytes
        PoolNode* blockStart = (PoolNode*)Mem_Alloc(0x3000); 
        PoolNode* currentNode = blockStart;

        // Inicializa 512 nós (0x200) encadeando-os na lista livre.
        // A lista termina na 'g_Pool_Sentinel'.
        for (int i = 0; i < 0x200; i++) 
        {
            // Insere 'currentNode' no topo da lista livre (que inicialmente é a sentinela)
            // List_LinkNode faz: node->next = *head; *head = node;
            List_LinkNode(currentNode, &g_Pool_FreeListHead); 
            
            currentNode = (PoolNode*)((char*)currentNode + 0x18); // Próximo slot (24 bytes)
        }
        // Após o loop: g_Pool_FreeListHead aponta para o último nó inserido (blockStart + 511).
        // A lista ligada vai: Topo -> ... -> blockStart -> Sentinela.
    }

    // 2. Retira nó da lista livre (Pop)
    PoolNode* allocatedNode = g_Pool_FreeListHead;
    List_UnlinkHead(&g_Pool_FreeListHead); // Atualiza g_Pool_FreeListHead = allocatedNode->next

    // 3. Adiciona nó na lista de ativos (Push em g_Pool_ActiveListHead)
    List_LinkNode(allocatedNode, g_Pool_ActiveListHead);

    // 4. Retorna slot pronto para uso
    return allocatedNode;
}
```

---

## 7. Observações e Inferências Críticas

1.  **Padrão "Free List com Sentinela":** O uso de `&DAT_100fa838` (endereço da variável global vizinha) como valor de `next` nulo/sentinela é um padrão clássico de **Blitz3D (BBB3D)** para evitar checks de `NULL` e simplificar a remoção em listas duplamente ligadas ou circulares, embora aqui pareça singly-linked.
2.  **Tamanho do Objeto (0x18):** Confirmado pela aritmética de ponteiro `iVar2 + 0x18` no loop de init.
3.  **Capacidade Fixa:** 512 entradas (`0x200`). Estouro de pool (exaurir `g_Pool_FreeListHead` até chegar na sentinela novamente) **não é verificado** nesta função. Se `List_UnlinkHead` for chamado com a cabeça igual à sentinela, o comportamento é indefinido (provavelmente crash ou corrupção).
4.  **`FUN_10003f82` (List_LinkNode):** A ordem dos argumentos `(node, &listHead)` e o fato de `g_Pool_Sentinel` ser passado como `&listHead` na inicialização confirmam que a função faz: `node->next = *listHead; *listHead = node;`.
5.  **`FUN_10003f6b` (List_UnlinkHead):** Faz o inverso: `*listHead = (*listHead)->next;`.
6.  **Thread Safety:** Não há travas (mutex/critical section). **Não é thread-safe**. Típico de engine single-threaded da época (Blitz3D).