# Relatório de Análise: `FUN_100cb26e`

## 1. Informações Gerais
*   **Endereço:** `0x100cb26e`
*   **Convenção de Chamada:** `cdecl` (padrão Blitz3D x86)
*   **Nome Provável:** `ProcessEntityList` / `IterateAndProcessList` / `UpdateAllEntities` (inferência)
*   **Retorno:** `void`

## 2. Parâmetros
*   **Nenhum parâmetro explícito** detectado na assinatura.
*   Acessa estado global via `PTR_DAT_1011b8c4`.

## 3. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Offset | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `PTR_DAT_1011b8c4` | `+0x0` | `void*` (Base) | Ponteiro global para estrutura raiz do motor/jogo (Engine/Context). |
| `PTR_DAT_1011b8c4` | `+0x157c` | `Node*` (Head) | **Cabeça da lista encadeada circular** (Sentinel/Head Node). Aponta para o primeiro nó ou para si mesma se vazia. |
| `Node` (Estrutura Inferida) | `+0x0` | `Node*` (Next) | Ponteiro para o **próximo nó** na lista. |

> **Nota:** O offset `0x157c` (5500 decimal) sugere uma estrutura de contexto grande, típica do `TBlitz3D` ou `BBRuntime` contendo múltiplas listas de entidades, meshes, textures, etc.

## 4. Chamadas Importantes

| Endereço | Nome Provável | Descrição |
| :--- | :--- | :--- |
| `FUN_100cb181` | `ProcessEntityNode` / `UpdateEntity` | Função de callback/processamento aplicada a **cada nó** da lista. Recebe o ponteiro do nó atual (`puVar2`). |

## 5. Análise Passo a Passo

1.  **Obtenção da Cabeça da Lista:**
    *   Calcula o endereço do ponteiro da cabeça da lista: `HeadPtr = PTR_DAT_1011b8c4 + 0x157c`.
    *   Carrega o ponteiro do primeiro nó real: `Current = *HeadPtr`.

2.  **Loop de Iteração (Lista Circular):**
    *   **Condição:** Continua enquanto `Current != HeadPtr` (ou seja, enquanto não voltar ao sentinela).
    *   **Corpo do Loop:**
        1.  Chama `FUN_100cb181(Current)` para processar a entidade/nó atual.
        2.  **Recarrega `HeadPtr`** (`puVar1 = PTR_DAT_1011b8c4 + 0x157c`).
            *   *Observação Crítica:* O recarregamento da cabeça **dentro do loop** sugere que `FUN_100cb181` pode **modificar a estrutura da lista** (ex: remover o nó atual, adicionar nós na cabeça, ou realocar a estrutura global), invalidando o ponteiro `puVar1` cacheado.
        3.  Avança para o próximo nó: `Current = *Current` (lê o campo `Next` no offset `+0x0` do nó atual).

3.  **Término:** Retorna quando a lista é totalmente percorrida (volta ao sentinela).

## 6. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida do nó da lista encadeada circular
typedef struct ListNode {
    struct ListNode* pNext;   // Offset 0x0
    // ... dados da entidade (inferência: mesh, position, type, etc.)
} ListNode;

// Estrutura global do contexto (parcial)
typedef struct GlobalContext {
    // ... 0x157c bytes de outros campos ...
    ListNode* pEntityListHead; // Offset 0x157c (Sentinel Head)
} GlobalContext;

// Global: Ponteiro para o contexto principal (Blitz3D Runtime/Engine)
extern GlobalContext* g_pGlobalContext; // PTR_DAT_1011b8c4

// Forward declaration da função de processamento
void ProcessEntityNode(ListNode* pNode); // FUN_100cb181

void ProcessEntityList(void) // FUN_100cb26e
{
    ListNode** ppHeadPtr; // puVar1
    ListNode* pCurrent;   // puVar2

    // 1. Obtém endereço do ponteiro da cabeça (Sentinel)
    ppHeadPtr = &g_pGlobalContext->pEntityListHead;
    
    // 2. Inicia no primeiro nó real
    pCurrent = *ppHeadPtr;

    // 3. Itera enquanto não voltar ao sentinela (lista circular)
    while (pCurrent != *ppHeadPtr) 
    {
        // Processa o nó atual
        // AVISO: ProcessEntityNode PODE modificar a lista (remover pCurrent, etc.)
        ProcessEntityNode(pCurrent);

        // RECARREGA a cabeça (Defensivo: FUN_100cb181 pode ter movido/reallocado g_pGlobalContext ou alterado pEntityListHead)
        ppHeadPtr = &g_pGlobalContext->pEntityListHead;

        // Avança para o próximo nó (Offset 0x0 = pNext)
        pCurrent = pCurrent->pNext;
    }
}
```

## 7. Observações de Segurança e Comportamento (Inferências)

*   **Lista Circular com Sentinela:** O uso de `HeadPtr` como sentinela (apontando para si mesmo se vazia) é padrão em engines C antigas (Blitz3D, Quake, etc.) para simplificar remoção/inserção.
*   **Padrão "Unsafe Iterator" / "Safe Removal":** O recarregamento de `ppHeadPtr` (`puVar1`) **a cada iteração** é a evidência mais forte de que `FUN_100cb181` tem permissão para **deletar o nó atual (`pCurrent`)** ou **alterar a cabeça da lista**.
    *   Se `pCurrent` for deletado, `pCurrent->pNext` (lido no final do loop) seria um *use-after-free* **SE** o allocator não mantivesse a memória intacta ou se o nó não fosse movido para uma free-list preservando o ponteiro `Next`.
    *   Em Blitz3D, entidades removidas durante `Update` geralmente são marcadas e deletadas no final do frame, ou movidas para uma lista de "zumbis", o que torna a leitura de `pNext` relativamente segura, mas o recarregamento da cabeça garante robustez caso a lista seja esvaziada ou a cabeça movida.
*   **Ausência de Trava (Lock):** Não há verificação de `CriticalSection` ou `Mutex`, assumindo execução single-threaded (main loop do jogo).