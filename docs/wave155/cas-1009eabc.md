# Relatório de Análise: `FUN_1009eabc`

## 1. Nome Provável
**`CleanupAndCallShutdownHook`** (inferência)  
*Função responsável por registrar um manipulador de exceção (SEH), invocar um callback de finalização global (se existente) e executar rotina de limpeza final.*

---

## 2. Parâmetros
**Nenhum** (`void`).

---

## 3. Passo a Passo
1.  **Configuração de SEH (Structured Exception Handling):**
    *   Salva o ponteiro atual da `ExceptionList` (FS:[0]) em `pvStack_14`.
    *   Instala um novo registro de exceção na pilha:
        *   `puStack_c` = `&DAT_101016a8` (provavelmente *scopetable* ou dados do bloco `try`).
        *   `puStack_10` = `&LAB_100a119c` (endereço do manipulador de exceção/finally).
    *   Atualiza `ExceptionList` para apontar para o novo registro (`&pvStack_14`).
2.  **Verificação e Chamada do Hook de Finalização:**
    *   Verifica se o ponteiro global `PTR_FUN_1011487c` não é nulo.
    *   Se válido:
        *   Define `local_8 = 1` (estado "dentro da chamada do hook", inferência).
        *   Reafirma `ExceptionList` (redundante/garantia de sincronismo).
        *   Executa a função apontada por `PTR_FUN_1011487c` via `call`.
3.  **Finalização e Limpeza:**
    *   Define `local_8 = 0xffffffff` (estado "pós-hook/erro", inferência).
    *   Chama `FUN_1009ea5b` (rotina de limpeza principal do motor/jogo).
4.  **Retorno:** O epílogo padrão da função (não mostrado, mas implícito pelo `return`) restaura a `ExceptionList` original via `mov fs:[0], pvStack_14`.

---

## 4. Globais e Estruturas (Offsets)

| Endereço | Nome (Atribuído) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `0x1011487c` | **`g_pfnShutdownCallback`** (inferência) | `void (*)()` | Ponteiro global para função de callback de desligamento/finalização. Registrado em outro ponto do código (ex: `atexit` customizado ou `bbSystemShutdown`). |
| `0x101016a8` | **`SEH_Scopetable_1009eabc`** (inferência) | `struct _SCOPETABLE_ENTRY *` | Tabela de escopo para o manipulador SEH (bloco `try`/`finally` implícito). |
| `0x100a119c` | **`SEH_Handler_1009eabc`** (inferência) | `EXCEPTION_DISPOSITION (*)()` | Função manipuladora de exceção (provavelmente `__except_handler3` ou similar do CRT Blitz3D). |

---

## 5. Chamadas Importantes

| Endereço | Nome (Atribuído) | Convenção | Descrição |
| :--- | :--- | :--- | :--- |
| `PTR_FUN_1011487c` | `g_pfnShutdownCallback()` | `cdecl` | Callback opcional de desligamento (scripts, mods, ou subsistemas). |
| `FUN_1009ea5b` | `Engine_CoreCleanup()` (inferência) | `cdecl` | Função central de liberação de recursos do motor (texturas, meshes, sons, memória). |

---

## 6. Pseudocódigo Limpo

```c
// Globals
void (*g_pfnShutdownCallback)(void) = (void*)0x1011487c; // PTR_FUN_1011487c

void CleanupAndCallShutdownHook(void)
{
    // --- SEH Frame Setup (MSVC __try/__finally pattern) ---
    EXCEPTION_REGISTRATION_RECORD seh_frame;
    seh_frame.prev = ExceptionList;          // pvStack_14
    seh_frame.handler = SEH_Handler_1009eabc; // LAB_100a119c
    seh_frame.scopetable = SEH_Scopetable_1009eabc; // DAT_101016a8
    ExceptionList = &seh_frame;

    // State variable for SEH handler (local_8)
    // 0: Initial, 1: Inside Callback, -1: Cleanup/Exit
    int seh_state = 0; 

    // --- Execute Shutdown Callback if registered ---
    if (g_pfnShutdownCallback != NULL)
    {
        seh_state = 1; // Mark: Running user callback
        // ExceptionList re-assignment is compiler artifact for stack unwinding precision
        ExceptionList = &seh_frame; 
        
        g_pfnShutdownCallback(); // Call user/game shutdown code
    }

    // --- Final Engine Cleanup ---
    seh_state = -1; // Mark: Running core cleanup
    Engine_CoreCleanup(); // FUN_1009ea5b

    // --- Implicit SEH Teardown (Function Epilogue) ---
    // ExceptionList = seh_frame.prev; 
    return;
}
```