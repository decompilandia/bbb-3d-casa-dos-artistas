# Relatório de Análise: `FUN_100ce9ae`

## 1. Informações Gerais
*   **Endereço:** `0x100ce9ae`
*   **Convenção de Chamada:** `cdecl` (padrão x86 32-bit)
*   **Nome Provável:** `System_Create` ou `FMOD_System_Create` (inferência baseada em strings de debug e chamadas internas)
*   **Retorno:** `int` (ponteiro para objeto sistema FMOD ou 0 em falha)
*   **Parâmetros:** Nenhum (void)

---

## 2. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo | Descrição / Uso |
| :--- | :--- | :--- |
| `PTR_DAT_1011b8c4` | `int *` | Ponteiro global para estrutura de estado do motor/audio. Offset `+4` verifica versão/build (valor `0xc` = 12). |
| `DAT_10100128` | `void (*)(int)` | Function pointer (callback) para inicialização pós-criação do objeto sistema. Chamado com o ponteiro do objeto criado. |
| `FUN_100d244c` | `int (*)(int, int, char*, int)` | Wrapper de alocação/criação de objeto FMOD (`FMOD_System_Create` interno). Parâmetros: `(unk1, size, debug_file, debug_line)`. |
| `FUN_100d2588` | `void (*)(int, int, char*, int)` | Logger de erro/assert (`FMOD_LogError` ou similar). Parâmetros: `(code, unk, debug_file, debug_line)`. |
| `s_F__dev_fmodsrc372win_src_system__1011d958` | `const char *` | String de debug: `"F:\\dev\\fmodsrc372win\\src\\system_..."` (caminho fonte FMOD 3.72). |

---

## 3. Passo a Passo (Lógica da Função)

1.  **Verificação de Versão/Estado Global:**
    *   Lê `*(int *)(PTR_DAT_1011b8c4 + 4)`.
    *   Se igual a `0xC` (12 decimal), retorna `0` imediatamente (falha/estado inválido).

2.  **Tentativa de Criação do Objeto Sistema:**
    *   Chama `FUN_100d244c(0, 0x18, "src_string", 0x1c6)`.
    *   `0x18` (24 bytes) sugere tamanho da estrutura `FMOD_SYSTEM` (inferência).
    *   Argumentos `0`, string de arquivo, `0x1c6` (linha 454) são metadados de debug.

3.  **Tratamento de Falha na Alocação:**
    *   Se `iVar1 == 0` (falha):
        *   Chama `FUN_100d2588(0, 0, "src_string", 0x209)` para logar erro (linha 521).
        *   Retorna `0`.

4.  **Pós-Criação (Sucesso):**
    *   Se `iVar1 != 0` (ponteiro válido):
        *   Chama callback global `(*DAT_10100128)(iVar1)` passando o ponteiro do novo sistema.
        *   Provavelmente registra o sistema no gerenciador global ou inicializa sub-módulos (inferência).

5.  **Retorno:**
    *   Retorna `iVar1` (ponteiro para `FMOD_SYSTEM`).

---

## 4. Chamadas Importantes

| Função | Endereço | Papel |
| :--- | :--- | :--- |
| `FUN_100d244c` | `0x100d244c` | **Alocador/Construtor** do objeto Sistema FMOD. |
| `FUN_100d2588` | `0x100d2588` | **Logger de Erro** (chamado apenas se alocação falhar). |
| `DAT_10100128` | `0x10100128` | **Callback de Inicialização** (function pointer global, chamado em sucesso). |

---

## 5. Pseudocódigo Limpo (C Anotado)

```c
// Inferência: Assinatura baseada no uso padrão FMOD 3.72 (System_Create)
FMOD_SYSTEM *System_Create(void)
{
    // Globals
    extern int *g_EngineStatePtr;        // PTR_DAT_1011b8c4
    extern void (*g_SystemInitCallback)(FMOD_SYSTEM *); // DAT_10100128
    extern FMOD_SYSTEM *(*FMOD_Internal_Create)(int, int, const char *, int); // FUN_100d244c
    extern void (*FMOD_Internal_LogError)(int, int, const char *, int); // FUN_100d2588

    FMOD_SYSTEM *pSystem = NULL;

    // 1. Verifica flag de versão/build no estado global (offset +4)
    // Valor 0xC (12) indica estado inválido ou versão incompatível?
    if (g_EngineStatePtr[1] == 0xC) { // *(int *)(ptr + 4)
        return NULL;
    }

    // 2. Tenta criar objeto sistema (tamanho 0x18 bytes)
    // Params: (0, size, __FILE__, __LINE__)
    pSystem = FMOD_Internal_Create(0, sizeof(FMOD_SYSTEM), 
                                   "F:\\dev\\fmodsrc372win\\src\\system_...", 454); // 0x1C6

    if (pSystem == NULL) {
        // 3. Falha na alocação: Loga erro (linha 521 = 0x209)
        FMOD_Internal_LogError(0, 0, 
                               "F:\\dev\\fmodsrc372win\\src\\system_...", 521);
        return NULL;
    }

    // 4. Sucesso: Executa callback de inicialização global
    // Provavelmente registra o sistema no gerenciador global do jogo
    if (g_SystemInitCallback != NULL) {
        g_SystemInitCallback(pSystem);
    }

    return pSystem;
}
```

---

## 6. Observações Finais
*   A função é um **wrapper fino** sobre a criação interna do FMOD (`FUN_100d244c`), adicionando verificação de estado global (`PTR_DAT_1011b8c4+4`) e notificação via callback (`DAT_10100128`).
*   O uso de strings de caminho absoluto (`F:\dev\fmodsrc372win...`) e números de linha (`0x1c6`, `0x209`) confirma build de debug do **FMOD 3.72** (versão Win32).
*   `PTR_DAT_1011b8c4` aponta para uma estrutura de contexto global do motor/jogo; offset `+4` sendo `0xC` bloqueia a criação (possivelmente "já inicializado" ou "versão errada").