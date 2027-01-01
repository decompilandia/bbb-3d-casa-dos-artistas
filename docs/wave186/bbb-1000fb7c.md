# Relatório de Análise: `FUN_1000fb7c`

## 1. Informações Gerais
*   **Endereço:** `0x1000FB7C`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), recebe 1 argumento em registrador/pilha.
*   **Nome Provável:** `List_DeleteAllNodes` / `LinkedList_ClearAndFree` / `BBList_FreeAll` (inferência)
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pNode` / `pListHead` | `int *` (ponteiro para struct Node) | Ponteiro para o nó inicial (ou cabeça da lista) a ser processado. |

## 3. Globais e Estruturas (Offsets)

### Global: `DAT_100fa998`
*   **Tipo:** `int *` (ponteiro para struct Node)
*   **Papel Provável:** Ponteiro para o **Nó Sentinela (Sentinel Node)** ou **Cabeça da Lista Global (List Head)** que marca o fim da estrutura de dados circular/duplamente ligada.
*   **Uso:** Condição de parada do loop (`param_1 != DAT_100fa998` e `piVar1 != DAT_100fa998`).

### Estrutura Inferida: `Node` / `ListNode` (Tamanho mínimo: 12 bytes / 0xC)
Baseado nos acessos a `param_1` (tratado como `int *`):

| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `int *` | `pNext` | Ponteiro para o próximo nó na lista. |
| `+0x4` | `int *` / `void *` | `pData` / `pObject` | Ponteiro para dados do usuário / objeto Blitz3D associado (inferência). |
| `+0x8` | `int *` | `pPrev` / `pChild` | **Acesso em `param_1[2]`**: Ponteiro para nó anterior, filho, ou próxima ramificação a ser processada recursivamente. |

> **Nota:** O acesso `param_1[2]` (offset `+0x8`) antes de liberar o nó atual sugere uma travessia em **pós-ordem** (processa filhos/ramificações antes do nó atual) ou limpeza de uma lista duplamente ligada onde `pPrev` aponta para uma sub-lista a ser limpa primeiro. Dado o contexto de "Casa dos Artistas" (Blitz3D), é extremamente provável que seja a limpeza recursiva de uma **árvore de entidades/cenário (Scene Graph)** onde `+0x8` é o `firstChild` e `+0x0` é o `nextSibling`.

## 4. Chamadas Importantes

| Endereço | Nome Provável | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_1000fb7c` | *(Recursiva)* | `void (int *pNode)` | Chamada recursiva para processar o ponteiro em `+0x8` (filhos/sub-lista). |
| `FUN_10069565` | `Mem_Free` / `BBFree` / `Node_Destructor` | `void (int *pNode)` | Libera a memória do nó atual (`param_1`). Provavelmente chama `free()` ou o alocador customizado do Blitz3D. |

## 5. Passo a Passo (Lógica do Algoritmo)

1.  **Verificação de Guarda (Sentinel Check):** Compara `param_1` com `DAT_100fa998` (Sentinela/Fim da lista). Se iguais, retorna imediatamente (lista vazia ou fim da ramificação).
2.  **Loop `do-while`:** Inicia travessia linear pela lista ligada via `pNext` (offset `+0x0`).
3.  **Recursão em `+0x8` (Filhos/Sub-lista):** Chama `FUN_1000fb7c(param_1[2])`.
    *   Processa **completamente** a sub-estrutura pendurada no offset `+0x8` antes de prosseguir.
    *   Confirma padrão **Depth-First / Pós-Ordem**.
4.  **Salva Próximo:** Armazena `*param_1` (ponteiro `pNext` em `+0x0`) em `piVar1` para não perder a referência após liberar o nó atual.
5.  **Liberação do Nó Atual:** Chama `FUN_10069565(param_1)` para destruir/liberar a memória do nó corrente.
6.  **Avança:** Atualiza `param_1 = piVar1` (move para o próximo irmão).
7.  **Condição de Saída:** Repete enquanto `piVar1` não for a Sentinela (`DAT_100fa998`).

## 6. Pseudocódigo Limpo

```c
// Estrutura inferida do Nó (Tamanho 0xC)
typedef struct Node {
    struct Node *pNext;      // +0x0
    void        *pData;      // +0x4 (inferência: dado/objeto associado)
    struct Node *pChild;     // +0x8 (inferência: primeiro filho / sub-lista)
} Node;

// Sentinela global marcando fim de lista/árvore
extern Node *g_pListSentinel; // DAT_100fa998

// Liberador de nó individual (provavelmente wrapper de free/alocador BB)
void Node_Free(Node *pNode); // FUN_10069565

/**
 * Libera recursivamente uma árvore/lista de nós (Pós-Ordem: Filhos -> Irmao -> Self).
 * 
 * @param pNode Ponteiro para o nó raiz da sub-árvore ou cabeça da lista a ser liberada.
 */
void List_FreeTreeRecursive(Node *pNode)
{
    // Se nó é a sentinela (fim de lista/vazio), não faz nada
    if (pNode == g_pListSentinel) {
        return;
    }

    Node *pCurrent = pNode;

    // Itera sobre a lista de irmãos (linked list via pNext)
    do {
        // 1. Processa recursivamente os FILHOS (sub-árvore em pChild / offset +0x8)
        // Garante que toda a hierarquia abaixo seja limpa antes do nó pai.
        if (pCurrent->pChild != g_pListSentinel) { // (inferência: checagem implícita na chamada)
             List_FreeTreeRecursive(pCurrent->pChild);
        }

        // 2. Salva próximo irmão ANTES de liberar o nó atual
        Node *pNextSibling = pCurrent->pNext;

        // 3. Libera o nó atual (memória + possivelmente destrutor de pData)
        Node_Free(pCurrent);

        // 4. Avança para o próximo irmão
        pCurrent = pNextSibling;

    } while (pCurrent != g_pListSentinel); // Para ao atingir a sentinela
}
```

## 7. Observações Finais
*   **Padrão Clássico Blitz3D:** Esta função é a implementação padrão de `FreeEntity` / `FreeMesh` / limpeza de `TList` quando há hierarquia (Parent/Child/Sibling).
*   **Offset `+0x8` como `pChild`:** A ordem (Chama recursivo em `[2]` -> Libera `[0]` -> Avança `[0]`) é a assinatura de liberação de **Scene Graph** (Pai libera Filhos, depois libera Si Mesmo, depois Irmão Próximo).
*   **Sentinela Compartilhada:** O uso de `DAT_100fa998` tanto para checar `param_1` inicial quanto `pNext` final indica uma lista **circular com nó cabeça (sentinela)** ou uma lista linear terminada por um ponteiro global de sentinela único.
*   **Segurança:** Não há checagem de `NULL` explícita antes de desreferenciar `param_1[2]` ou `*param_1`; assume-se que a estrutura da lista/árvore é íntegra e terminada corretamente pela sentinela.