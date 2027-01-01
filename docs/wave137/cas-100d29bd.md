## Relatório de Análise: `FUN_100d29bd`

### 1. Nome Provável
`Entity_IsInGlobalList` / `List_ContainsNode` (inferência)

### 2. Parâmetros
| Reg/Stack | Tipo | Nome | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4 *` | `pNode` | Ponteiro para o nó/entidade a ser verificado na lista. |

### 3. Retorno
| Tipo | Descrição |
| :--- | :--- |
| `undefined4` (int/bool) | **1 (True)**: Se `pNode` for `NULL` **OU** se `pNode` for encontrado na lista. <br> **0 (False)**: Se a lista global estiver vazia (cabeça nula) **OU** se `pNode` não for encontrado na lista. |

### 4. Globais e Estruturas (Offsets)
| Endereço / Símbolo | Offset | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `PTR_DAT_1011b8c4` | Base | `void **` | Ponteiro global para estrutura de contexto do motor/jogo (inferência: `g_pRuntime` ou similar). |
| `PTR_DAT_1011b8c4` | `+0x158c` | `undefined4 *` | **Cabeça da Lista Encadeada Circular** (Sentinel Head). Aponta para o primeiro nó ou para si mesma se vazia. |
| `DAT_101337d8` | - | `int` | Variável global de erro/estado. Definida como `0xE` (14) se a cabeça da lista for nula. |

**Estrutura do Nó (Inferência):**
```c
struct ListNode {
    struct ListNode *pNext; // Offset 0x0
    // ... outros dados da entidade ...
};
```

### 5. Passo a Passo (Lógica)
1.  **Verificação de Ponteiro Nulo (Entrada):** Se `param_1` (`pNode`) for `NULL`, retorna **1 (True)** imediatamente.
2.  **Obtenção da Cabeça da Lista:** Lê o ponteiro da cabeça da lista em `PTR_DAT_1011b8c4 + 0x158c`.
3.  **Verificação de Lista Não Inicializada:** Se a cabeça da lista for `NULL`:
    *   Define `DAT_101337d8 = 0xE` (Código de erro: "Lista inválida/não inicializada").
    *   Retorna **0 (False)**.
4.  **Percurso da Lista Circular:** Itera pela lista começando do primeiro nó real (`pHead->pNext` implícito no loop `for` inicial) até voltar à cabeça (`pHead`).
    *   A condição do loop `puVar2 != pHead` garante que a cabeça (sentinela) não é tratada como nó de dados válido.
5.  **Comparação:** Em cada iteração, compara o ponteiro do nó atual (`puVar2`) com `param_1`.
6.  **Encontrado:** Se iguais, salta para `LAB_100d29f7` e retorna **1 (True)**.
7.  **Não Encontrado:** Se o loop termina (voltou à cabeça), retorna **0 (False)**.

### 6. Chamadas Importantes
*   **Nenhuma chamada de função externa direta.** Acesso direto a memória global e manipulação de ponteiros.

### 7. Pseudocódigo Limpo

```c
// Verifica se um nó pertence à lista global circular (com cabeça sentinela)
// Retorna 1 (True) se node == NULL OU se node está na lista.
// Retorna 0 (False) se lista não inicializada OU node não encontrado.
int Entity_IsInGlobalList(ListNode *pNode)
{
    // 1. Ponteiro nulo de entrada é considerado "válido/presente" (True)
    if (pNode == NULL) {
        return 1; // True
    }

    // 2. Acessa a cabeça da lista global (Sentinel Head)
    // g_pRuntime + 0x158c -> pListHead
    ListNode *pListHead = *(ListNode **)(g_pRuntime + 0x158C);

    // 3. Lista não inicializada (cabeça é NULL)
    if (pListHead == NULL) {
        g_LastError = 0xE; // ERR_LIST_NOT_INITIALIZED (inferência)
        return 0; // False
    }

    // 4. Percorre lista circular: inicia no primeiro nó real (pListHead->pNext)
    // O loop para quando volta para a cabeça (pListHead)
    for (ListNode *pCurrent = pListHead->pNext; 
         pCurrent != pListHead; 
         pCurrent = pCurrent->pNext) 
    {
        // 5. Comparação de identidade (ponteiro)
        if (pCurrent == pNode) {
            return 1; // True: Nó encontrado na lista
        }
    }

    // 6. Percorreu toda a lista e não achou
    return 0; // False
}
```

---
**Notas Finais:**
*   O comportamento de retornar `True` para `param_1 == NULL` é atípico para uma busca "contém", sugerindo que a função pode ser usada como guarda: "Prossegue se for nulo OU se for válido na lista".
*   O offset `0x158C` aponta para a raiz da lista de entidades/objetos gerenciados pelo motor (inferência).
*   `DAT_101337d8` atua como `errno` local do motor.