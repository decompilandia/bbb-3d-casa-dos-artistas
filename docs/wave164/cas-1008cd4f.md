# Relatório de Análise: `FUN_1008cd4f`

## 1. Identificação
*   **Endereço:** `0x1008CD4F`
*   **Nome Provável:** `CleanupAndThrowException` / `HandleCriticalError` (inferência)
*   **Convenção de Chamada:** `__cdecl` / `__stdcall` (provavelmente `void` return, sem parâmetros explícitos visíveis, usa `EBP` frame).
*   **Contexto:** Blitz3D (BBB3D/Casa dos Artistas). Rotina de tratamento de exceção C++ (estrutura `exception` MSVC) com limpeza de recursos e re-lançamento (re-throw) ou término.

---

## 2. Parâmetros
*   **Nenhum parâmetro explícito** detectado na assinatura.
*   **Estado Implícito:** Acessa `ExceptionList` (FS:[0] / TLS) e ponteiro `this` da exceção atual na pilha (`unaff_EBP - 0x10`).

---

## 3. Globais, Estruturas e Offsets

| Endereço / Offset | Nome / Tipo | Descrição |
| :--- | :--- | :--- |
| `FS:[0]` / `ExceptionList` | `PEXCEPTION_REGISTRATION` | Cabeça da lista de registros de exceção (SEH) da thread (Global/TEB). |
| `unaff_EBP - 0x10` | `exception *this` | Ponteiro para o objeto `std::exception` (ou derivado) sendo tratado (local da função chamadora). |
| `unaff_EBP - 0x0C` | `void *prev_exc` | Ponteiro para o registro de exceção anterior (salvo pelo prologue SEH). |
| `unaff_EBP - 0x04` | `DWORD state` | Variável de estado do unwind (flags de escopo `__ehstate_t`). |
| `0x10100E18` | `PTR_FUN_10100e18` | **vTable** da classe `exception` (RTTI/TypeInfo). |
| `0x10099A6C` | `FUN_10099a6c` | Rotina de inicialização/obtenção do objeto `exception` (inferência: `__CxxGetExceptionObject` ou similar). |
| `0x10001FD0` | `FUN_10001fd0` | Rotina de limpeza/desligamento do motor/jogo (inferência: `ShutdownEngine` / `CleanupResources`). Recebe `int flag` (aqui `1`). |

**Estrutura `exception` (MSVC x86 padrão):**
```c
struct exception { // Size: 0x10 (inferência)
    void **vftable;        // +0x0  -> 0x10100E18
    char *what_string;     // +0x4  (geralmente)
    // ... possivelmente padding ou campos extras
};
```

---

## 4. Chamadas Importantes

1.  **`FUN_10099A6C()`**
    *   Provavelmente obtém/prepara o ponteiro `this` do objeto exceção ativo.
    *   Armazena resultado em `[EBP-0x10]`.

2.  **`FUN_10001FD0(1)`**
    *   **Crítico:** Executa lógica de *shutdown* do jogo/motor com flag `1` (forçado/emergência?).
    *   Executado **dentro** do bloco `__finally` / unwind (estado `0`).

3.  **`exception::~exception(this)`**
    *   Destrutor padrão da classe base `std::exception`.
    *   Chamado após a limpeza (estado `-1`).

4.  **Manipulação `ExceptionList`**
    *   `ExceptionList = *(void **)(unaff_EBP - 0xC);`
    *   Desregistra o frame SEH atual (epílogo padrão `__except_handler3` / `__CxxFrameHandler3`).

---

## 5. Passo a Passo (Lógica de Unwind/SEH)

1.  **Prologue / Get Exception Object:** Chama `FUN_10099A6C()`. Salva ponteiro `this` em `[EBP-0x10]`.
2.  **Setup vTable:** Escreve vTable `0x10100E18` no objeto `this` (garante tipo correto para destruição).
3.  **Enter Unwind State 0:** Seta `[EBP-4] = 0`. Indica entrada no bloco de terminção (`__finally` / destructors).
4.  **Critical Cleanup:** Chama `FUN_10001FD0(1)`. **Ponto principal:** Desliga subsistemas (gráficos, áudio, rede, scripts) forçadamente.
5.  **Exit Unwind State:** Seta `[EBP-4] = -1` (0xFFFFFFFF). Indica fim do unwind / início da destruição de objetos locais.
6.  **Destroy Exception Object:** Chama destrutor `exception::~exception(this)`. Libera string `what()` se alocada.
7.  **SEH Unregistration:** Restaura `ExceptionList` (FS:[0]) com o valor salvo em `[EBP-0xC]` (registro anterior).
8.  **Return:** Retorna para o dispatcher de exceção do OS/CRT (provavelmente para continuar o unwind na pilha ou terminar processo).

---

## 6. Pseudocódigo Limpo (C-style)

```c
// Inferência: Assinatura real provavelmente __stdcall ou naked com frame SEH manual
void __cdecl CleanupAndThrowException(void)
{
    // Variáveis de frame SEH / EH
    struct exception *exc_obj;      // [EBP-0x10]
    void *prev_seh_record;          // [EBP-0xC]  (Salvo pelo prologue)
    DWORD unwind_state;             // [EBP-0x4]

    // 1. Obter/Construir objeto exceção ativo
    // FUN_10099A6C provavelmente retorna o 'this' da exceção C++ atual
    FUN_10099A6C();                 
    exc_obj = (struct exception *)*(&exc_obj); // Ghidra: *(exception **)(unaff_EBP + -0x10) = this;

    // 2. Fixar vTable (Garantir RTTI correto para destruição polimórfica)
    exc_obj->vftable = (void **)&PTR_FUN_10100E18; // vTable para 'exception'

    // 3. Iniciar Bloco de Unwind (Estado 0 = __finally / dtors)
    unwind_state = 0;

    // 4. LIMPEZA CRÍTICA DO MOTOR (Shutdown Forçado)
    // Flag 1 = Emergency/Forced Shutdown (inferência)
    FUN_10001FD0(1); 

    // 5. Finalizar Unwind (Estado -1 = Pós-unwind / Destrução locals)
    unwind_state = -1; // 0xFFFFFFFF

    // 6. Destruir objeto exceção (libera what() string)
    exception::~exception(exc_obj);

    // 7. Desregistrar Handler SEH (Restaurar lista encadeada FS:[0])
    // ExceptionList é global (TEB->NtTib.ExceptionList)
    ExceptionList = prev_seh_record; 

    // 8. Retornar controle para __CxxFrameHandler / OS Dispatcher
    // Não retorna para o chamador lógico; continua unwind da pilha.
    return; 
}
```

---

## 7. Observações Finais (Inferências)

*   **Propósito:** Esta função é um **handler de unwind** (`__unwind_funclet` ou similar) gerado pelo compilador MSVC (provavelmente VC6/VC7 dado Blitz3D), não uma função de gameplay direta.
*   **`FUN_10001FD0(1)`:** É o ponto de integração do motor. Garante que `Direct3D`, `DirectSound`, arquivos de log, sockets sejam fechados antes do crash final.
*   **`ExceptionList`:** Manipulação direta confirma uso de **SEH (Structured Exception Handling)** x86 nativo.
*   **Ausência de `throw`:** A função *não* relança a exceção explicitamente (`_CxxThrowException`); ela apenas limpa e devolve controle ao dispatcher para que este continue desenrolando a pilha até um `catch` ou `terminate`.