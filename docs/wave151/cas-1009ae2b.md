## Relatório de Análise: `FUN_1009ae2b`

### 1. Nome Provável
**`LoopCallFunction`** ou **`ExecuteCallbackNTimes`** (inferência)
*Função genérica de utilitário para executar um callback um número específico de vezes com proteção de exceção (SEH).*

---

### 2. Parâmetros
| Registro/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` (void*) | `context` / `arg1` | Contexto/argumento passado (não utilizado no corpo visível). |
| `param_2` | `undefined4` (void*) | `arg2` | Segundo argumento (não utilizado no corpo visível). |
| `param_3` | `int` | `count` | Contador de iterações (decrementado até < 0). |
| `param_4` | `code *` | `callback` | Ponteiro para função a ser chamada a cada iteração. |

> **Nota:** `param_1` e `param_2` são preservados na pilha mas **não são passados para `param_4`** no código observado. A assinatura do callback parece ser `void callback(void)` (inferência).

---

### 3. Passo a Passo (Lógica Interna)

1.  **Prologo SEH (Structured Exception Handling):**
    *   Salva o ponteiro atual da `ExceptionList` (FS:[0]) em `local_14`.
    *   Instala um novo manipulador de exceção (`LAB_100a119c`) com escopo `DAT_10101470`.
    *   Atualiza `ExceptionList` para apontar para o frame local (`&local_14`).
    *   Zera `local_8` (geralmente *state* do unwind/try-level).

2.  **Loop Principal:**
    *   Decrementa `param_3` (`count--`).
    *   Verifica se `param_3 < 0`. Se verdadeiro, sai do loop (`break`).
    *   Chama a função apontada por `param_4` (`(*param_4)()`).

3.  **Epílogo SEH:**
    *   Restaura a `ExceptionList` original (desfaz o frame de exceção).
    *   Retorna (`ret`).

---

### 4. Globais / Estruturas (Offsets)

| Endereço / Símbolo | Tipo | Descrição |
| :--- | :--- | :--- |
| `ExceptionList` | `void*` (FS:[0]) | Cabeça da lista encadeada de handlers SEH do thread (TEB). |
| `DAT_10101470` | `undefined*` | **Scope Table** / *Exception Registration Record* data (provavelmente aponta para estrutura de escopo do `try`/`finally` ou `__try`/`__except`). |
| `LAB_100a119c` | `code*` | **Exception Handler** (Filter/Handler function) para este frame. |

---

### 5. Chamadas Importantes

| Endereço | Convenção | Descrição |
| :--- | :--- | :--- |
| `param_4` (indireta) | `cdecl` (inferência) | **Callback do usuário**. Executada `count` vezes. Não recebe argumentos visíveis. |
| `LAB_100a119c` | SEH Handler | Chamada pelo OS/Runtime se exceção ocorrer dentro do loop. |

---

### 6. Pseudocódigo Limpo (C)

```c
// Inferência: Assinatura original provavelmente exposta para scripts Blitz3D ou lógica interna de VM.
// param_1 e param_2 são reservados/contexto mas ignorados nesta implementação específica.

void LoopCallFunction(void* context, void* arg2, int count, void (*callback)(void))
{
    // --- Início: Frame SEH (MSVC x86) ---
    EXCEPTION_REGISTRATION_RECORD frame;
    frame.prev = ExceptionList;          // Salva handler anterior (local_14)
    frame.handler = (PEXCEPTION_ROUTINE)LAB_100a119c; // Handler local
    frame.scope_table = (void*)DAT_10101470;          // Dados de escopo (try/finally)
    
    ExceptionList = &frame;              // Instala novo topo da pilha SEH
    int unwind_state = 0;                // local_8 = 0 (Try Level = 0)

    // --- Corpo: Loop Protegido ---
    while (count-- > 0)                  // param_3 decrementado pré-teste
    {
        // Risco: callback não recebe param_1/param_2.
        // Se callback espera args, isto causará lixo na stack/registros (calling convention mismatch).
        callback();                      
    }

    // --- Fim: Desmontagem SEH ---
    ExceptionList = frame.prev;          // Restaura lista original
    return;
}
```

---

### 7. Observações Finais & Inferências

1.  **Convenção de Chamada do Callback:** O callback é chamado como `void func(void)`. Se a intenção era passar `param_1`/`param_2`, o código decompilado **não faz isso** (inferência: *bug*, *callback de tick sem args*, ou *args passados via registradores globais/estáticos não visíveis*).
2.  **Uso de `param_1`/`param_2`:** Parâmetros "fantasmas". Comuns em *thunks* ou *wrappers* de VM (Blitz3D) onde a assinatura padrão exige 4 args, mas a implementação específica não os usa.
3.  **SEH Scope (`DAT_10101470`):** Indica uso de `__try` / `__finally` ou `__except` no fonte C++ original. O handler `LAB_100a119c` likely executa cleanup ou suprime exceções.
4.  **Blitz3D Context:** Função típica de *runtime* para loops de "frame" ou "timer" onde a execução de código de script (callback) deve ser protegida contra crashes (GPF/Access Violation) para não derrubar o engine principal.