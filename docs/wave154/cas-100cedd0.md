# Relatório de Análise: `FUN_100cedd0`

## 1. Informações Gerais
*   **Endereço:** `0x100cedd0`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D).
*   **Nome Provável:** `ProcessEntityListCallback` / `IterateAndProcessList` (inferência)
*   **Retorno:** Retorna `param_2` (provavelmente um ponteiro de contexto ou estado passado adiante).

## 2. Parâmetros
| Reg/Stack | Nome (Decompilado) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `param_1` | `void*` / `int` | Contexto não utilizado no corpo da função (pode ser `this` ou estado global). |
| `param_2` | `param_2` | `void*` / `int` | **Contexto de Callback/Estado.** Passado para a função de callback interna e retornado. |
| `param_3` | `param_3` | `void*` / `int` | **Argumento Adicional.** Passado para a função de callback interna. |
| `param_4` | `pListHead` | `ListHead*` | Ponteiro para o cabeçalho de uma **lista encadeada circular** (offset `+0x20` aponta para o link `next`). |

## 3. Globais e Estruturas (Offsets)

### Global: `PTR_DAT_1011b8c4` (Provavelmente `g_pSystemContext` ou `g_pGameState`)
*   **Tipo:** `SystemContext*` (inferência)
*   **Offset `+0x30`:** `pListManager` / `pProcessor` (Ponteiro para estrutura que gerencia a iteração/processamento).
    *   **Estrutura Apontada (`Processor`):**
        *   **Offset `+0x10`:** `pfnCallback` (`void (__cdecl *)(void* context, ListNode* node, void* arg, int flags)`) — **Função de callback principal.**
        *   **Offset `+0x30`:** `pLockData` / `pCriticalSection` — Passado para `FUN_100cea24` e `FUN_100cea36` (Trava/Seção Crítica).

### Estrutura: `ListHead` (em `param_4`)
*   **Offset `+0x20`:** `pNext` (`ListNode*`) — Ponteiro para o primeiro nó (ou sentinela `next`).
    *   *Nota:* A verificação `(int *)*piVar1 != piVar1` indica lista **circular com sentinela** (cabeça aponta para si mesma se vazia).

### Estrutura: `ListNode` (apontado por `*piVar1`)
*   **Layout:** O nó é passado diretamente como `piVar1` (ponteiro para o link `next`).
*   *Assunção:* O nó contém o link `next` no offset `0x0` (padrão de lista intrusiva).

## 4. Chamadas Importantes

1.  **`FUN_100cea24(pLockData)`** (Offset `+0x30` do Processor)
    *   **Provável:** `EnterCriticalSection` / `LockMutex` / `AcquireSpinLock`. Início de região crítica.
2.  **`Callback (via offset +0x10)`** (`**(code **)(iVar2 + 0x10)`)
    *   **Assinatura Inferida:** `void Callback(void* param_2, ListNode* pCurrentNode, void* param_3, int flags)`
    *   **Chamada:** `Callback(param_2, pCurrentNode, param_3, 0)`
    *   **Função:** Processa o nó atual da lista.
3.  **`FUN_100cea36(pLockData)`** (Offset `+0x30` do Processor)
    *   **Provável:** `LeaveCriticalSection` / `UnlockMutex` / `ReleaseSpinLock`. Fim de região crítica.

## 5. Passo a Passo (Lógica da Função)

1.  **Obtém Gerenciador:** Carrega `pProcessor` do global `PTR_DAT_1011b8c4 + 0x30`.
2.  **Valida Lista:** Verifica se `param_4` (ponteiro para `ListHead`) não é nulo.
3.  **Obtém Primeiro Nó:** Lê `pNext` em `param_4 + 0x20` (`piVar1`).
4.  **Verifica Vazia:** Compara `*piVar1` (próximo do primeiro nó) com `piVar1` (endereço do link da cabeça).
    *   Se iguais -> Lista vazia (sentinela aponta para si) -> **Pula processamento**.
    *   Se diferentes -> Lista tem elementos.
5.  **Trava:** Chama `FUN_100cea24` (Lock) com `pProcessor->pLockData` (`+0x30`).
6.  **Executa Callback:** Chama `pProcessor->pfnCallback` (`+0x10`) passando:
    *   Contexto (`param_2`)
    *   Nó atual (`piVar1` / `pCurrentNode`)
    *   Argumento extra (`param_3`)
    *   Flag `0`.
7.  **Destrava:** Chama `FUN_100cea36` (Unlock) com `pProcessor->pLockData`.
8.  **Retorna:** Devolve `param_2` inalterado.

> **Observação Crítica (inferência):** O código **processa apenas o primeiro nó** da lista (`piVar1` inicial). Não há loop `while` visível para percorrer `pNext` dos nós subsequentes. Pode ser:
> 1.  Função de "Processar Primeiro/Próximo" chamada em loop externo.
> 2.  A callback remove o nó da lista e a função é chamada repetidamente.
> 3.  Bug/Incompletude na descompilação (otimização agressiva).

## 6. Pseudocódigo Limpo

```c
// Tipos inferidos para clareza
typedef struct ListNode ListNode;       // Offset 0x0: ListNode* pNext (intrusivo)
typedef struct ListHead {               // param_4
    char _pad[0x20];
    ListNode* pFirstLink;               // Offset +0x20
} ListHead;

typedef struct Processor {              // * (PTR_DAT_1011b8c4 + 0x30)
    char _pad0[0x10];
    void (__cdecl *pfnCallback)(void* context, ListNode* node, void* arg, int flags); // +0x10
    char _pad1[0x1C];
    void* pLockData;                    // +0x30
} Processor;

// Globals
extern Processor* g_pProcessor;         // PTR_DAT_1011b8c4 + 0x30

// Helpers (Imports/Internas)
void Lock(void* pLockData);             // FUN_100cea24
void Unlock(void* pLockData);           // FUN_100cea36

// Função Principal
void* ProcessFirstListNode(void* pUnusedContext, void* pCallbackContext, void* pCallbackArg, ListHead* pListHead)
{
    // 1. Acessa gerenciador global
    Processor* pProc = g_pProcessor;
    if (!pProc) return pCallbackContext; // Segurança implícita

    // 2. Valida lista e obtém link do primeiro nó
    if (pListHead == NULL) return pCallbackContext;

    ListNode** ppFirstLink = (ListNode**)((char*)pListHead + 0x20); // param_4 + 0x20
    ListNode* pCurrentNode = *ppFirstLink;

    // 3. Verifica se lista não está vazia (sentinela circular: head->next == &head->next)
    //    Aqui comparamos o 'next' do primeiro nó com o endereço do ponteiro da cabeça.
    if (pCurrentNode != NULL && pCurrentNode->pNext != pCurrentNode) 
    {
        // 4. Sincronização
        Lock(pProc->pLockData);

        // 5. Invoca Callback para o nó encontrado
        //    Assinatura: Callback(Context, Node, Arg, Flags)
        pProc->pfnCallback(pCallbackContext, pCurrentNode, pCallbackArg, 0);

        // 6. Libera sincronização
        Unlock(pProc->pLockData);
    }

    // 7. Retorna contexto original (permite encadeamento/fluent interface)
    return pCallbackContext;
}
```