## Relatório de Análise: `FUN_100ca4a6` (Blitz3D / BBB3D)

### 1. Nome Provável
**`FMOD_List_RemoveNode`** ou **`SoundList_UnlinkNode`** (inferência)
*   **Justificativa:** A função manipula ponteiros `prev`/`next` (offsets 0x0 e 0x4) de forma a remover `param_1` de uma lista duplamente encadeada circular e reinicializá-lo como uma lista de um único nó (apontando para si mesmo). A verificação de uma variável global (`PTR_DAT_1011b8c4 + 0x1c`) contra um ID/handle retornado por `FUN_100ce919` sugere gerenciamento de canais ou recursos ativos do FMOD.

### 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` (struct `ListNode *`) | Ponteiro para o nó a ser removido da lista global e isolado. Espera-se que tenha estrutura `[Next, Prev, ...]`. |

### 3. Passo a Passo
1.  **Obtém Contexto/ID Atual:** Chama `FUN_100ce919()` (provavelmente `FMOD_GetCurrentChannel` ou similar) e armazena em `iVar1`.
2.  **Verifica Nó Ativo Global:** Compara o valor no offset `0x1c` da estrutura global `PTR_DAT_1011b8c4` com `iVar1`.
    *   Se iguais: Zera a global `DAT_101337d8` (provavelmente flag de erro/estado do canal ativo).
3.  **Valida Parâmetro (`param_1 != NULL`):**
    *   **Caminho Sucesso (Nó válido):**
        1.  **Desencadeia (Unlink):** Atualiza o `Next` do nó anterior (`param_1[1]`) para apontar para o `Next` do nó atual (`*param_1`).
        2.  Atualiza o `Prev` do nó seguinte (`*param_1 + 4`) para apontar para o nó anterior (`param_1[1]`).
        3.  **Isola Nó:** Define `Next` (`param_1[0]`) e `Prev` (`param_1[1]`) do nó removido para apontarem para ele mesmo (`param_1`), transformando-o em uma lista circular de 1 elemento.
        4.  **Log/Debug:** Chama `FUN_100d2588` (wrapper de log/assert) passando o ponteiro do nó, string de arquivo (`fmod.c` linha 5520) e código `0`.
    *   **Caminho Falha (Nulo):**
        1.  Define `DAT_101337d8 = 0xE` (Código de erro: `FMOD_ERR_INVALID_PARAM` ou similar).
4.  **Retorno:** Retorna `true` (1) se `param_1` não era nulo, `false` (0) caso contrário.

### 4. Globais e Estruturas (Offsets)

#### Globais
| Endereço / Símbolo | Tipo Provável | Descrição |
| :--- | :--- | :--- |
| `PTR_DAT_1011b8c4` | `struct SystemState *` (inferência) | Ponteiro global para o estado principal do sistema FMOD/Som. |
| `PTR_DAT_1011b8c4 + 0x1c` | `int` (Handle/ID) | **Offset 0x1C:** Handle do canal/voz ativo atualmente ("current channel handle"). |
| `DAT_101337d8` | `int` (Error Code) | **Variável Global:** Código de erro do FMOD (`FMOD_RESULT`). Zera em sucesso (contexto batendo), seta `0xE` (14) se ponteiro nulo. |
| `s_F__dev_fmodsrc372win_src_fsound__1011ba24` | `char *` | String de debug: `"F:\\dev\\fmodsrc372\\win\\src\\fsound.c"` (Caminho fonte original FMOD 3.72). |

#### Estrutura: `ListNode` (apontado por `param_1`) (inferência)
Baseado nos acessos `*param_1` (offset 0) e `param_1[1]` (offset 4).
| Offset | Tipo | Campo | Descrição |
| :--- | :--- | :--- | :--- |
| `0x0` | `int *` / `ListNode *` | `next` | Próximo nó na lista. |
| `0x4` | `int *` / `ListNode *` | `prev` | Nó anterior na lista. |
| `0x8`... | ... | `data` | Dados do nó (canal, sample, etc.) - *Não acessado nesta função*. |

### 5. Chamadas Importantes
| Endereço | Nome Provável | Descrição |
| :--- | :--- | :--- |
| `FUN_100ce919` | `FMOD_GetCurrentChannelHandle` (inferência) | Retorna ID/Handle do canal sendo processado no momento. |
| `FUN_100d2588` | `FMOD_DebugLog` / `_FMOD_Assert` (inferência) | Função de logging/assert do FMOD. Parâmetros: `(int level, void *ptr, char *file, int line)`. Chamada com `level=0`, `ptr=param_1`, `file="fsound.c"`, `line=0x1590` (5520). |

### 6. Pseudocódigo Limpo

```c
// Definições de tipos inferidos
typedef struct ListNode {
    struct ListNode *next;  // Offset 0x0
    struct ListNode *prev;  // Offset 0x4
    // ... dados específicos (canal, sample, etc.)
} ListNode;

typedef struct SystemState {
    // ... outros campos
    int currentChannelHandle; // Offset 0x1C
} SystemState;

// Globais
extern SystemState *g_pSystemState;      // PTR_DAT_1011b8c4
extern int        g_LastError;           // DAT_101337d8 (FMOD_RESULT)
extern const char *g_FmodSourcePath;     // s_F__dev_fmodsrc372win_src_fsound__1011ba24

// Códigos de Erro FMOD (Inferência baseada em FMOD 3.75 docs)
#define FMOD_ERR_NONE           0
#define FMOD_ERR_INVALID_PARAM  14  // 0xE

// Protótipos das chamadas internas
int  FMOD_GetCurrentChannelHandle(void);           // FUN_100ce919
void FMOD_DebugLog(int level, void *ptr, const char *file, int line); // FUN_100d2588

/**
 * Remove um nó de uma lista duplamente encadeada circular global
 * e o reinicializa como lista vazia (apontando para si mesmo).
 * Usado no gerenciamento de canais/vozes do FMOD.
 *
 * @param node Nó a ser removido.
 * @return true se removido com sucesso, false se ponteiro nulo.
 */
bool FMOD_List_RemoveNode(ListNode *node)
{
    int currentHandle = FMOD_GetCurrentChannelHandle();

    // Se o handle do sistema bate com o handle atual, limpa flag de erro global
    if (g_pSystemState->currentChannelHandle == currentHandle) {
        g_LastError = FMOD_ERR_NONE;
    }

    if (node != NULL)
    {
        // --- Unlink da Lista Circular Dupla ---
        // node->prev->next = node->next
        node->prev->next = node->next;
        
        // node->next->prev = node->prev
        node->next->prev = node->prev;

        // --- Isola o Nó (Reinicializa como lista unitária) ---
        node->next = node;
        node->prev = node;

        // Log de debug/assert (Linha 5520 em fsound.c)
        FMOD_DebugLog(0, node, g_FmodSourcePath, 5520); 
        
        return true;
    }
    else
    {
        // Erro: Parâmetro inválido (NULL)
        g_LastError = FMOD_ERR_INVALID_PARAM; // 0xE
        return false;
    }
}
```