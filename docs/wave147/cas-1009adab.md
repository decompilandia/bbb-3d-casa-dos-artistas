## Relatório de Análise: `FUN_1009adab` (Blitz3D / BBB3D)

### 1. Nome Provável
**`bbLoopExecute`** ou **`ExecuteLoop`** (inferência)
*   **Justificativa:** A função implementa um loop controlado por contador (`param_3`) que executa um callback (`param_4`) a cada iteração. O padrão de configuração/limpeza de `ExceptionList` (SEH - Structured Exception Handling) é típico de wrappers de execução segura no runtime Blitz3D (BBB3D) para garantir que exceções dentro do loop não derrubem a VM/engine.

---

### 2. Parâmetros
| Registro/Stack | Tipo Original | Nome Sugerido | Significado |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` | `context` / `unused1` | **Não utilizado** no corpo da função. Provavelmente ponteiro para contexto da VM/Thread (inferência). |
| `param_2` | `undefined4` | `unused2` | **Não utilizado** no corpo da função. |
| `param_3` | `int` | `iterations` / `count` | **Contador de iterações**. O loop executa enquanto este valor for `>= 0` (decrementado pré-teste). |
| `param_4` | `code *` | `callback` / `funcPtr` | **Ponteiro para função** a ser executada a cada iteração. Convenção de chamada: `void func(void)` (sem argumentos aparentes). |

---

### 3. Passo a Passo (Lógica Interna)

1.  **Configuração de Frame SEH (Structured Exception Handling):**
    *   Salva o ponteiro atual da `ExceptionList` (FS:[0] no x86) em `local_14`.
    *   Instala um novo registro de exceção na pilha (`&local_14`).
    *   O manipulador (handler) aponta para `LAB_100a119c` (provavelmente `__except_handler3` ou similar do CRT/MSVC) e o escopo/data para `DAT_10101460` (tabela de escopos/try-except).
    *   Inicializa `local_8` (state variable do SEH) com `0`.

2.  **Loop Principal:**
    *   Decrementa `param_3` (`iterations`).
    *   Verifica se `param_3 < 0`. Se verdadeiro, **sai do loop** (`break`).
    *   Chama a função de callback: `(*param_4)()`.
    *   Repete.

3.  **Finalização / Unwind:**
    *   Define `local_8 = 0xFFFFFFFF` (estado "finalizando" / -1 para o unwinder saber que saiu do bloco `try`).
    *   Chama `FUN_1009ae13()` (provavelmente rotina de limpeza de escopo SEH / `__local_unwind` ou similar).
    *   Restaura a `ExceptionList` original (desfaz o frame SEH).
    *   Retorna.

---

### 4. Globais, Estruturas e Offsets Relevantes

| Endereço / Símbolo | Tipo / Uso | Descrição |
| :--- | :--- | :--- |
| `ExceptionList` | **Global (FS:[0])** | Cabeça da lista encadeada de handlers de exceção da thread (TEB/FS:0). Manipulado diretamente via `mov fs:[0], ...`. |
| `DAT_10101460` | `undefined *` (Provavelmente `SCOPETABLE_ENTRY *`) | **Tabela de Escopos SEH (Scope Table)**. Aponta para metadados que descrevem blocos `try`/`except`/`finally` para o unwinder (`LAB_100a119c`). Offset fixo no binário. |
| `LAB_100a119c` | `code *` (Handler) | **Exception Handler** padrão do runtime (geralmente `__except_handler3` do MSVC ou wrapper BBB3D). |
| `local_8` (EBP-0x8) | `int` (State Variable) | **Variável de Estado SEH**. Rastreia em qual bloco `try`/`catch` o código está (0 = dentro do loop/try, -1 = saindo/fora). |
| `FUN_1009ae13` | `void ()` | **Rotina de Unwind/Limpeza Local**. Chamada ao sair do escopo protegido (normal ou por exceção). Provavelmente chama `__local_unwind` ou executa destructors/`finally` blocks. |

---

### 5. Chamadas Importantes

1.  **`(*param_4)()`** (Inside Loop)
    *   Executa a lógica do usuário (script Blitz3D, função nativa, etc.) `iterations` vezes.
    *   **Risco:** Se esta função lançar uma exceção C++/SEH, o handler `LAB_1010119c` intercepta, consulta `DAT_10101460` e `local_8` para rodar cleanup (`FUN_1009ae13`) antes de propagar ou tratar.

2.  **`FUN_1009ae13()`** (Epilogue)
    *   Essencial para integridade do runtime. Garante que recursos alocados no escopo do loop (stack frames, handles, memória temporária BBB3D) sejam liberados corretamente mesmo se `param_4` crashe.

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Inferência: Assinatura real baseada em uso típico BBB3D
// param_1/param_2 são resquícios de calling convention (fastcall/stdcall) ou contexto VM não usado aqui.
void bbLoopExecute(void* vmContext, void* unused, int iterations, void (*callback)(void))
{
    // --- Estrutura de Frame SEH (x86) ---
    // struct _EXCEPTION_REGISTRATION_RECORD {
    //     struct _EXCEPTION_REGISTRATION_RECORD *Next;
    //     PEXCEPTION_ROUTINE Handler;
    //     // ... ScopeTable pointer usually in registration or via ESTABLISHER_FRAME
    // };
    
    EXCEPTION_REGISTRATION_RECORD sehFrame; // local_14 / puStack_c / puStack_10
    int sehState = 0;                       // local_8

    // 1. Instala Handler SEH (Prologue)
    // __builtin_try ou asm("mov fs:[0], &sehFrame")
    sehFrame.Next = (EXCEPTION_REGISTRATION_RECORD*)ExceptionList; // Salva anterior
    sehFrame.Handler = (PEXCEPTION_ROUTINE)LAB_100a119c;           // Handler CRT/BBB3D
    // Scope Table associada implicitamente via DAT_10101460 (compilador MSVC)
    ExceptionList = &sehFrame;                                     // Instala no TEB (FS:[0])

    // 2. Bloco Protegido (Try Block) - State 0
    sehState = 0; 
    
    while (true) {
        iterations--;
        if (iterations < 0) 
            break; // Sai do loop normalmente
        
        // Executa callback do usuário (Pode lançar exceção)
        callback(); 
    }

    // 3. Saída Normal (Leave Try Block)
    sehState = -1; // Estado "Fora do Try" / Unwinding completo

    // 4. Limpeza Determinística (Finally / Local Unwind)
    // Chama destrutores, libera temporários, etc.
    LocalUnwindCleanup(); // FUN_1009ae13()

    // 5. Remove Handler SEH (Epilogue)
    ExceptionList = sehFrame.Next; // Restaura FS:[0]
    
    return;
}

// --- Definições Auxiliares (Inferidas) ---
// Endereço: 0x10101460 -> Tabela de escopos para o handler em 0x100a119c
// Endereço: 0x1009ae13 -> __local_unwind / bbScopeCleanup
```

---

### 7. Observações Finais (Inferências)
*   **Convenção de Chamada:** A presença de `param_1` e `param_2` não utilizados sugere `__fastcall` (ECX, EDX) ou `__stdcall` com padding, comum em métodos de classe C++ do engine (ex: `VM::ExecuteLoop`).
*   **Segurança:** O uso de SEH nativo (FS:[0]) em vez de `__try/__except` C++ puro indica código compilado com MSVC otimizado ou assembly manual para performance/controle total do unwind no runtime do jogo.
*   **Blitz3D Context:** Funções assim geralmente wrappam o loop principal do jogo (`MainLoop`) ou loops de processamento de entidades/scripts onde uma falha num script não deve fechar o jogo, mas sim ser capturada pelo handler global de erros do BBB3D.