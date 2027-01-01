# Relatório de Análise: `FUN_1002e4cb`

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1002E4CB` |
| **Nome Provável** | `CountListElements` / `List_Count` / `GetListSize` (inferência) |
| **Convenção de Chamada** | `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D, registrador `ECX`/`EAX` para `this`) |
| **Retorno** | `int` (contagem de elementos) |
| **Parâmetro** | `param_1` (`undefined4` / `void*` / `int`) — Provavelmente ponteiro para a **cabeça da lista** (`TList*` ou `ListHead*`) (inferência) |

---

## 2. Parâmetros
| Nome Original | Tipo | Significado Provável |
| :--- | :--- | :--- |
| `param_1` | `undefined4` | Ponteiro para a estrutura da lista (cabeça/sentinela). |

---

## 3. Passo a Passo (Lógica de Alto Nível)
1.  **Obter Ponteiro Final**: Chama `FUN_1002ea9d(param_1)` para obter o ponteiro do **último nó** (ou sentinela de fim) da lista. Armazena em `iVar1`.
2.  **Obter Ponteiro Inicial**: Chama `FUN_1002ea70(param_1)` para obter o ponteiro do **primeiro nó** (início da iteração) da lista. Armazena em `iVar2`.
3.  **Inicializar Contador**: Zera `iVar3` (contador de elementos).
4.  **Loop de Contagem**:
    *   Enquanto `iVar2` (atual) **não for igual** a `iVar1` (fim):
        *   Incrementa `iVar3`.
        *   Chama `FUN_1002eaca()` para avançar `iVar2` para o próximo nó (inferência: side-effect em estado global/registrador).
5.  **Retorno**: Retorna `iVar3` (total de elementos percorridos).

---

## 4. Globais, Estruturas e Offsets (Inferidos do Contexto BBB3D)
> **Nota:** Nenhum acesso direto a globais (`DAT_...`) ou offsets de estrutura (`[eax+0xXX]`) é visível *dentro* desta função. A manipulação de estado (nó atual) parece delegada às funções chamadas.

| Função Chamada | Endereço | Protótipo Inferido | Papel Provável na Estrutura `TList` / `TLink` |
| :--- | :--- | :--- | :--- |
| `FUN_1002ea9d` | `0x1002EA9D` | `void* GetListTail(void* listHead)` | Retorna ponteiro para o último link (ou sentinela `Tail`). |
| `FUN_1002ea70` | `0x1002EA70` | `void* GetListHead(void* listHead)` | Retorna ponteiro para o primeiro link (início da iteração). |
| `FUN_1002eaca` | `0x1002EACA` | `void ListMoveNext(void)` | **Avança iterador interno** (provavelmente atualiza variável global/estática `currentLink = currentLink->next`). |

**Estrutura Típica Blitz3D (inferência):**
```c
struct TLink { void* next; void* prev; void* data; };
struct TList { TLink* head; TLink* tail; int size; }; // 'size' não parece ser lido diretamente aqui.
```

---

## 5. Chamadas Importantes e Side-Effects
1.  **`FUN_1002ea9d` / `FUN_1002ea70`**: Leitura pura (getters de limites da lista).
2.  **`FUN_1002eaca` (Crítico)**: **Side-effect pesado**. Modifica estado global/estático do iterador da lista. **Não é thread-safe**. Chamadas concorrentes ou aninhadas a funções que usam este iterador corromperão a contagem/iteração.

---

## 6. Pseudocódigo Limpo (C Anotado)

```c
/**
 * Conta o número de elementos em uma lista encadeada Blitz3D (TList).
 * 
 * @param listHead Ponteiro para a estrutura cabeça da lista (TList*).
 * @return Número de links (elementos) na lista.
 * 
 * @warning Depende de iterador global/estático modificado por ListMoveNext().
 *          Não reentrante.
 */
int CountListElements(void* listHead)
{
    // 1. Obtém sentinelas de fim e início
    void* pTail = List_GetTail(listHead);      // FUN_1002ea9d
    void* pCurrent = List_GetHead(listHead);   // FUN_1002ea70

    int count = 0;

    // 2. Itera enquanto 'current' não atingir 'tail'
    //    Nota: Comparação de ponteiros brutos (sentinela).
    while (pCurrent != pTail)
    {
        count++;
        
        // 3. Avança iterador interno (side-effect global)
        //     Provavelmente: g_pCurrentLink = g_pCurrentLink->next;
        List_MoveNext();                       // FUN_1002eaca
        
        // Inferência: 'pCurrent' deve ser atualizado via global/registrador 
        // pela chamada acima, senão loop infinito. 
        // No assembly original, 'iVar2' (pCurrent) provavelmente é recarregado 
        // de uma global ou registrador preservado após o call.
        pCurrent = GetInternalIteratorCurrent(); // (inferência: helper implícito)
    }

    return count;
}
```

---

## 7. Observações Finais
*   **Complexidade**: O(N) — percorre toda a lista.
*   **Padrão Blitz3D**: Uso de sentinela (`Tail`) como condição de parada (`!= Tail`) é padrão em `TList` do Blitz3D. A lista *não* armazena `size` em cache (ou esta função ignora o cache para validar integridade).
*   **Risco**: A dependência de `FUN_1002eaca` (iterador global) torna esta função **insegura para uso dentro de callbacks de iteração** ou multi-threading.