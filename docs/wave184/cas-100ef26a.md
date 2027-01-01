# Relatório de Análise: `FUN_100ef26a`

## 1. Informações Gerais
*   **Endereço:** `0x100ef26a`
*   **Convenção de Chamada:** `__cdecl` (inferência baseada em limpeza de stack pelo chamador e uso de `&stack0x0000000c` para argumentos variádicos).
*   **Nome Provável:** `ProcessarComandoFormatado` ou `ExecutarScriptFormatado` (inferência).
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Registro/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (Stack `[esp+4]`) | `void*` / `int` | `contexto` / `objetoAlvo` | Ponteiro para estrutura de contexto, objeto de jogo ou estado do VM (inferência). |
| `param_2` (Stack `[esp+8]`) | `const char*` | `stringFormato` | String de formatação estilo `printf` (ex: `"Comando %d %s"`). |
| `...` (Stack `[esp+0xC]...`) | Variádico | `args` | Argumentos para a string de formatação. |

## 3. Análise Passo a Passo
1.  **Alocação de Buffer:** Reserva **1024 bytes** na stack (`local_404`) para armazenar a string formatada resultante.
2.  **Formatação da String:** Chama `FUN_100f927f` (wrapper provável de `vsnprintf`/`vsprintf`) para formatar `param_2` + argumentos variádicos (`&stack0x0000000c`) no buffer `local_404`. Limite de **1023 caracteres** (`0x3FF`) + terminador nulo.
3.  **Processamento/Parse:** Chama `FUN_100d1c30` passando o buffer formatado. Retorna `uVar1` (provavelmente um ID de comando, opcode, ponteiro para estrutura de comando parseado, ou contagem de tokens).
4.  **Execução/Dispatch:** Chama `FUN_100ef169` passando o `contexto` (`param_1`), a string formatada (`local_404`) e o resultado do parse (`uVar1`).
5.  **Retorno:** Finaliza a função.

## 4. Globais, Estruturas e Offsets
*   **Nenhum acesso direto a globais identificado** no corpo desta função.
*   **Stack Frame:**
    *   `local_404` (`undefined1[1024]`): Buffer temporário para string formatada. Offset relativo ao `EBP/ESP`: `-0x404` (inferência padrão de frame Ghidra).

## 5. Chamadas Importantes (Callees)
| Endereço | Nome/Assinatura | Função Provável | Observações |
| :--- | :--- | :--- | :--- |
| `0x100f927f` | `FUN_100f927f(char* buf, int size, const char* fmt, va_list args)` | `vsnprintf` / `FormatStringSafe` | Wrapper seguro de formatação. Limite `0x3FF` (1023). |
| `0x100d1c30` | `FUN_100d1c30(const char* str)` | `ParseCommand` / `TokenizeString` / `GetCommandID` | Processa a string formatada. Retorna `undefined4` (handle/ID/int). |
| `0x100ef169` | `FUN_100ef169(void* ctx, const char* str, undefined4 parseResult)` | `DispatchCommand` / `ExecuteParsedCommand` | Executa a lógica final usando o contexto, string original e resultado do parse. |

## 6. Pseudocódigo Limpo (C)

```c
// Inferência: Assinatura baseada em uso de stack para args variádicos
void ProcessarComandoFormatado(void* contexto, const char* stringFormato, ...)
{
    char bufferFormatado[1024]; // local_404
    unsigned int resultadoParse; // uVar1
    va_list args;

    // 1. Inicializa lista de argumentos variádicos (aponta para param_3 / stack + 0xC)
    va_start(args, stringFormato);

    // 2. Formata a string no buffer local (tamanho max 1023 chars)
    // FUN_100f927f(buffer, 1023, fmt, args) -> vsnprintf wrapper
    FUN_100f927f(bufferFormatado, 0x3FF, stringFormato, args);

    va_end(args);

    // 3. Processa/Parseia a string formatada
    // Retorna ID, opcode, ou ponteiro interno (inferência)
    resultadoParse = FUN_100d1c30(bufferFormatado);

    // 4. Despacha/Executa o comando parseado no contexto alvo
    FUN_100ef169(contexto, bufferFormatado, resultadoParse);

    return;
}
```