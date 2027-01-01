## Relatório de Análise: `FUN_100eea8b`

### 1. Informações Gerais
*   **Endereço:** `0x100eea8b`
*   **Convenção de Chamada:** `__cdecl` (inferência, padrão Ghidra x86)
*   **Nome Provável:** `SetGameState` ou `TransitionGameMode` (inferência baseada na lógica de mapeamento de estados 0->1, 1->2 e chamada para rotina de sistema)
*   **Retorno:** `void`

### 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Identificador do estado/modo solicitado. Valores esperados: `0` ou `1`. |

### 3. Passo a Passo (Lógica da Função)
1.  **Validação/Mapeamento de Entrada:**
    *   Se `param_1` for **0** (ex: Estado Inicial/Menu), altera para **1** (ex: Estado de Jogo/Inicialização).
    *   Senão, se `param_1` for **1**, altera para **2** (ex: Estado de Gameplay/Loop Principal).
    *   *Nota:* Valores diferentes de 0 ou 1 passam inalterados (inferência: comportamento padrão `switch`/`if-else` sem `else` final).
2.  **Chamada de Sistema:** Invoca `FUN_100aa356` com argumentos fixos `(2, param_1_modificado, 0)`.
    *   Argumento `2`: Provavelmente ID do subsistema ou comando "Set State" (inferência).
    *   Argumento `param_1_modificado`: Novo estado alvo.
    *   Argumento `0`: Parâmetro extra/flags (geralmente não utilizado ou reset).

### 4. Globais, Estruturas e Offsets
*   **Nenhum acesso direto a variáveis globais ou estruturas identificado neste trecho.**
*   A função opera apenas no parâmetro de entrada e repassa para outra rotina.

### 5. Chamadas Importantes (Call Graph)
| Endereço | Nome (Original) | Provável Função | Argumentos Passados |
| :--- | :--- | :--- | :--- |
| `0x100aa356` | `FUN_100aa356` | `System_SetState` / `Engine_Command` (inferência) | `(int command_id=2, int new_state, int param3=0)` |

### 6. Pseudocódigo Limpo (Reconstruído)

```c
void SetGameState(int requestedState)
{
    // Mapeamento de transição de estados permitidos
    // 0 (ex: Boot/Menu) -> 1 (ex: Init/Loading)
    // 1 (ex: Init)      -> 2 (ex: Play/Running)
    if (requestedState == 0) {
        requestedState = 1;
    }
    else if (requestedState == 1) {
        requestedState = 2;
    }
    // Estados >= 2 passam direto (inferência)

    // Delega a mudança real para o gerenciador de estado do motor (inferência)
    // Comando 2 = "Change State" (inferência)
    System_SetState(2, requestedState, 0);
}
```

### 7. Observações Finais
*   A função atua como um **wrapper de validação/transição** antes de chamar o sistema central de gerenciamento de estado (`FUN_100aa356`).
*   Impede transições diretas para estado `0` ou `1`, forçando a progressão linear `0->1->2`.
*   A constante `2` passada como primeiro argumento para `FUN_100aa356` sugere um código de comando específico (ex: `CMD_SET_GAME_STATE`).