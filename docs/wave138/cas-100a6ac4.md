# Relatório de Análise: `FUN_100a6ac4`

## 1. Informações Gerais
*   **Endereço:** `0x100A6AC4`
*   **Nome Provável:** `ProcessarComandoConsole` / `HandleConsoleCommand` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB)
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `char *` | Ponteiro para string de comando inserida pelo usuário (ex: via console). |

## 3. Globais e Estruturas (Offsets)
| Endereço | Símbolo (Ghidra) | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x10102274` | `DAT_10102274` | `const char *` | String literal: `""` (string vazia) ou `"clear"` / `"cls"` (inferência baseada na lógica de limpar buffer). |
| `0x10102270` | `DAT_10102270` | `const char *` | String literal: `"help"` ou comando específico de 11 chars (inferência: `uVar2 = 0xB` = 11 decimal). |
| `0x10133680` | `DAT_10133680` | `void *` / `int` | Handle/Contexto do sistema de console ou variável global do Blitz3D (`bbSystem`/`bbConsole`). |
| `0x10133684` | `DAT_10133684` | `int (*)(void*, int, char*, int)` | **Function Pointer:** Função interna do motor (Blitz3D) para processar comandos built-in ou obter ajuda. Assinatura: `func(context, cmd_id, buffer, buf_size)`. |

## 4. Chamadas Importantes
| Endereço | Função | Descrição |
| :--- | :--- | :--- |
| `0x1009A894` | `FUN_1009a894` | **Função Principal de Execução:** Provavelmente `ExecuteCommand` ou `PrintToConsole`. Recebe a string final a ser processada/exibida. |
| `0x10133684` (indireto) | `DAT_10133684` | Callback do motor para comandos internos (ex: `help`, `clear`). Retorna `0` se consumido (não repassar para `FUN_1009a894`), `!= 0` se deve processar normalmente. |
| `_strcmp` | `strcmp` | Comparação de strings padrão C. |

## 5. Lógica Passo a Passo
1.  **Validação de Entrada:** Verifica se `param_1` é `NULL` ou string vazia (`*param_1 == '\0'`).
2.  **Comando Especial 1 (Vazio/Clear?):** Compara `param_1` com `DAT_10102274` (provavelmente string vazia ou `"clear"`).
    *   Se **igual**: Define `uVar2 = 0x1004` (4100 decimal - ID de comando interno específico).
3.  **Comando Especial 2 (Help?):** Se não foi o anterior, compara com `DAT_10102270` (provavelmente `"help"`).
    *   Se **igual**: Define `uVar2 = 0xB` (11 decimal - ID de comando interno).
    *   Se **diferente**: Pula para `LAB_100a6b20` (execução padrão) mantendo `param_1` original.
4.  **Dispatch Interno (Motor):** Se entrou em um dos casos especiais (1 ou 2), chama `DAT_10133684(DAT_10133680, uVar2, local_c, 8)`.
    *   Passa buffer local `local_c` (8 bytes) para receber resposta do motor.
    *   Se a função retorna `0` (sucesso/consumido): **Retorna imediatamente** (não executa `FUN_1009a894`).
    *   Se a função retorna `!= 0` (falha/não consumido): Substitui `param_1` pelo buffer local `local_c` (resultado do motor) e continua.
5.  **Execução Padrão:** Chama `FUN_1009a894(param_1)` com a string original ou a modificada pelo motor.

## 6. Pseudocódigo Limpo

```c
// Tipos inferidos para clareza
typedef int (*EngineCmdHandler_t)(void* context, int cmd_id, char* out_buffer, int buf_size);

// Globals (Offsets originais mantidos)
extern void* g_EngineContext;          // 0x10133680
extern EngineCmdHandler_t g_EngineCmdHandler; // 0x10133684
extern const char* g_str_EmptyOrClear; // 0x10102274
extern const char* g_str_Help;         // 0x10102270

// Forward declaration
void ExecuteConsoleCommand(char* command_str); // 0x1009A894

void ProcessarComandoConsole(char* user_input)
{
    int engine_result;
    char local_buffer[8]; // Buffer pequeno, provavelmente para flags/IDs de retorno curtos

    // 1. Validação nula/vazia
    if (user_input == NULL || *user_input == '\0') {
        goto HANDLE_SPECIAL_CMD_CLEAR; // Trata vazio como comando especial 0x1004
    }

    // 2. Verifica Comando Especial 1: String Vazia / "clear" / "cls"
    if (strcmp(user_input, g_str_EmptyOrClear) == 0) {
        // ID 0x1004 (4100) - Comando interno de limpeza/reset (inferência)
        engine_result = g_EngineCmdHandler(g_EngineContext, 0x1004, local_buffer, 8);
        if (engine_result == 0) return; // Motor consumiu o comando
        user_input = local_buffer;      // Motor modificou o comando (ex: expandiu alias)
        goto EXECUTE_DEFAULT;
    }

    // 3. Verifica Comando Especial 2: "help" / "?"
    if (strcmp(user_input, g_str_Help) == 0) {
        // ID 0xB (11) - Comando interno de ajuda (inferência)
        engine_result = g_EngineCmdHandler(g_EngineContext, 0xB, local_buffer, 8);
        if (engine_result == 0) return; // Motor consumiu (printou ajuda e voltou)
        user_input = local_buffer;      // Motor retornou texto de ajuda no buffer
        goto EXECUTE_DEFAULT;
    }

    // 4. Comando não reconhecido como built-in especial -> Execução padrão
EXECUTE_DEFAULT:
    ExecuteConsoleCommand(user_input); // 0x1009A894
    return;

// Rótulo compartilhado para o caso de string vazia inicial (otimização do compilador)
HANDLE_SPECIAL_CMD_CLEAR:
    engine_result = g_EngineCmdHandler(g_EngineContext, 0x1004, local_buffer, 8);
    if (engine_result == 0) return;
    user_input = local_buffer;
    goto EXECUTE_DEFAULT;
}
```

## 7. Observações e Inferências
*   **(inferência)** `DAT_10102274` aponta para `""` (string vazia) **OU** `"clear"`/`"cls"`. A lógica `param_1 == NULL || *param_1 == '\0' || strcmp(...) == 0` sugere que o motor trata "entrada vazia" e "comando clear" da mesma forma (ID `0x1004`).
*   **(inferência)** `DAT_10102270` aponta para `"help"` (tamanho 4) ou `"?"`. O ID `0xB` (11) é passado ao motor.
*   **(inferência)** `local_c` (8 bytes) é pequeno demais para strings longas. Provavelmente usado para retornar um **código de resultado**, **sub-comando expandido** (ex: alias `h` -> `help`), ou flags de formatação, não o texto completo da ajuda (que seria impresso diretamente pelo motor via `printf` interno ou callback de log).
*   **(inferência)** `FUN_1009a894` é o dispatcher de comandos de script/console do jogo (BBB3D), enquanto `DAT_10133684` é o dispatcher de comandos **nativos do motor Blitz3D** (built-ins como `help`, `clear`, `quit`).
*   **(inferência)** O retorno `0` da função do motor (`DAT_10133684`) indica "Comando tratado totalmente aqui, não repasse ao jogo". Retorno não-zero indica "Trate como comando de jogo normal".