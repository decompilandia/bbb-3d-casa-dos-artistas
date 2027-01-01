# Relatório de Análise: `FUN_1008ffc8`

## 1. Informações Gerais
*   **Endereço:** `0x1008FFC8`
*   **Nome Provável:** `ThrowBadAllocException` / `LancarExcecaoBadAlloc` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão x86, sem parâmetros visíveis)
*   **Retorno:** `void` (Não retorna - `noreturn`)

## 2. Parâmetros
*   **Nenhum.** A função não recebe argumentos na pilha ou registradores.

## 3. Variáveis Locais
*   `local_10` (`undefined1 [12]`): Buffer de 12 bytes na pilha.
    *   **Uso:** Passado como primeiro argumento para `__CxxThrowException_8`. Provavelmente representa a estrutura de objeto de exceção C++ (ex: `std::bad_alloc` ou wrapper interno) (inferência).

## 4. Globais e Estruturas (Offsets)
| Endereço | Nome Original | Tipo/Descrição Provável | Contexto |
| :--- | :--- | :--- | :--- |
| `0x101331D8` | `DAT_101331d8` | `int` / `flags` (inferência) | Flag de inicialização/estado *one-time* para registro de terminador. |
| `0x101331E0` | `DAT_101331e0` | `void*` / `state*` (inferência) | Estado/Contexto passado para `FUN_10090070` (possível cleanup de thread/TLS). |
| `0x10100FB0` | `s_bad_allocation_10100fb0` | `const char*` | String literal: `"bad_allocation"` (ou similar). |
| `0x10109928` | `DAT_10109928` | `_ThrowInfo*` / `type_info*` (inferência) | Metadados de tipo RTTI para a exceção (segundo arg de `__CxxThrowException_8`). |
| `0x10090088` | `LAB_10090088` | `void (*)()` | Função de término/terminate handler registrada via `FUN_10099434`. |

## 5. Chamadas Importantes
1.  **`FUN_10090013(const char*)`**: Loga ou processa a string `"bad_allocation"`. Provavelmente registra erro ou prepara mensagem de exceção.
2.  **`FUN_10099434(void(*)())`**: Registra `LAB_10090088` como *terminate handler* (ou similar) via `set_terminate` ou mecanismo interno do CRT/MSVC.
3.  **`FUN_10090070(void*)`**: Executa limpeza/preparação no estado global `DAT_101331E0` antes de lançar a exceção (ex: unlock TLS, cleanup stack).
4.  **`__CxxThrowException_8(void*, _ThrowInfo*)`**: **Intrínseco do MSVC** para lançar exceções C++ (SEH). **Não retorna.**

## 6. Passo a Passo (Lógica da Função)
1.  **Verificação de Inicialização (*Guard*):** Testa o bit 0 de `DAT_101331D8`.
    *   Se **0 (primeira execução)**:
        *   Seta bit 0 (`OR 1`).
        *   Chama `FUN_10090013("bad_allocation")` para processar a string de erro.
        *   Chama `FUN_10099434(&LAB_10090088)` instalando um *terminate handler* customizado (garante comportamento definido se exceção não for capturada).
2.  **Pré-Lançamento:** Chama `FUN_10090070(&DAT_101331E0)` para finalizar estado global/thread.
3.  **Lançamento:** Prepara buffer local `local_10` (provavelmente constrói objeto exceção *in-place* ou aponta para estrutura estática) e chama `__CxxThrowException_8(local_10, &DAT_10109928)`.
4.  **Fim:** O controle **nunca retorna** para o chamador (Unwind de pilha SEH iniciado).

## 7. Pseudocódigo Limpo (C++ Estilo)

```cpp
// Globals (Endereços originais mantidos para referência)
extern int      g_initFlag_101331D8;       // 0x101331D8
extern void*    g_state_101331E0;          // 0x101331E0
extern const char* g_strBadAlloc_10100FB0; // 0x10100FB0 -> "bad_allocation"
extern void*    g_throwInfo_10109928;      // 0x10109928 (RTTI/ThrowInfo)
extern void     (*g_terminateHandler_10090088)(); // 0x10090088

// Forward declarations (Imports/Internas)
void LogOrPrepareBadAlloc(const char* msg);          // FUN_10090013
void SetTerminateHandler(void (*handler)());         // FUN_10099434
void CleanupGlobalState(void* state);                // FUN_10090070
void __CxxThrowException_8(void* pException, void* pThrowInfo); // Intrínseco MSVC

// ---------------------------------------------------------
// FUN_1008FFC8
// ---------------------------------------------------------
__declspec(noreturn) void ThrowBadAllocException()
{
    // 1. Inicialização Preguiçosa (Thread-safe? Não aparenta, single-thread init)
    if ((g_initFlag_101331D8 & 1) == 0)
    {
        g_initFlag_101331D8 |= 1;                    // Marca como inicializado
        
        LogOrPrepareBadAlloc(g_strBadAlloc_10100FB0); // Processa "bad_allocation"
        
        SetTerminateHandler(g_terminateHandler_10090088); // Instala handler de pânico
    }

    // 2. Limpeza/Preparação do estado global antes do throw
    CleanupGlobalState(&g_state_101331E0);

    // 3. Construção do objeto de exceção na pilha (inferência: std::bad_alloc ou equivalente)
    // Tamanho 12 bytes (local_10) compatível com objeto vazio + vptr ou struct simples.
    char exceptionObject[12] = { 0 }; 

    // 4. Lança a exceção C++ (SEH) - NÃO RETORNA
    __CxxThrowException_8(exceptionObject, g_throwInfo_10109928);
    
    // Unreachable
    __builtin_unreachable(); 
}
```

## 8. Observações Finais
*   **Padrão "Lazy Init":** A função implementa um padrão *singleton* para configurar o ambiente de exceção (handler de terminate) apenas na primeira vez que `bad_alloc` precisa ser lançado.
*   **Compatibilidade MSVC:** Uso direto de `__CxxThrowException_8` indica compilação com **MSVC 6.0 ~ 2005** (Blitz3D era MSVC6), onde o helper de throw tinha sufixo de versão (8 = VC++ 7.0/7.1? ou convenção interna). O tamanho do buffer (12 bytes) sugere alinhamento de 4 bytes para objeto com vtable pointer (8 bytes) + padding ou membro extra.
*   **Segurança:** Se `FUN_10090070` falhar ou o handler `LAB_10090088` for chamado, o processo termina abruptamente.