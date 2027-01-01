# Relatório de Análise: `FUN_1004bdc0`

## 1. Informações Gerais
*   **Endereço:** `0x1004BDC0`
*   **Convenção de Chamada:** `__cdecl` (inferência baseada em limpeza de stack pelo chamador e uso de `param_1`, `param_2` via stack/registradores típicos do MSVC x86).
*   **Nome Provável:** `ExecuteWithExceptionHandler` / `RunProtectedCallback` (inferência).
*   **Retorno:** `void`.

## 2. Parâmetros
| Nome (Ghidra) | Tipo | Descrição Provável |
| :--- | :--- | :--- |
| `param_1` | `int` | **Flag de ativação/Contexto.** Se não-zero (true), instala o manipulador de exceção e executa a lógica protegida. Se zero, a função retorna imediatamente sem fazer nada. |
| `param_2` | `undefined4` (provavelmente `void*` ou `int`) | **Argumento de Callback.** Passado diretamente para `FUN_10053db0`. Provavelmente um ponteiro para uma estrutura de contexto, função de callback ou ID de recurso. |

## 3. Variáveis Locais & Frame Stack
| Offset (EBP) | Nome (Ghidra) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `-0x10` | `local_c` | `void *` | **`prev_exception_list`**. Armazena o ponteiro anterior da `FS:[0]` (cabeça da lista de exceções SEH). |
| `-0xC` | `puStack_8` | `undefined1 *` | **`handler_address`**. Endereço do manipulador de exceção local (`LAB_100ced21`). |
| `-0x4` | `local_4` | `undefined4` | **`scope_table_entry` / `try_level`**. Valor `0` indica o nível do bloco `try` / escopo atual para o unwinder do MSVC. |

## 4. Globais e Estruturas (Offsets)
| Endereço / Registro | Nome / Descrição | Uso na Função |
| :--- | :--- | :--- |
| `FS:[0]` / `ExceptionList` | **Cabeça da lista SEH (Structured Exception Handling)** do thread atual. | **Leitura/Escrita:** Salva o topo atual em `local_c`, instala novo registro (`&local_c`), restaura ao final. |
| `LAB_100ced21` | **`__except_handler3` / Manipulador SEH Local** | Atribuído a `puStack_8`. Aponta para a rotina de tratamento de exceção do compilador (geralmente `__except_handler3` do MSVC CRT) ou um wrapper específico do jogo. |

## 5. Chamadas Importantes
| Endereço | Função | Contexto |
| :--- | :--- | :--- |
| `0x10053DB0` | `FUN_10053db0` | **Lógica Principal Protegida.** Executada apenas se `param_1 != 0`. Recebe `param_2` como argumento. Qualquer exceção (Access Violation, Div by 0, etc.) disparada dentro desta chamada será interceptada pelo handler `LAB_100ced21`. |

## 6. Passo a Passo (Análise de Fluxo)
1.  **Prologo & Setup SEH:**
    *   Salva `ExceptionList` (ponteiro para o registro SEH anterior) em `local_c`.
    *   Prepara o novo registro de exceção na stack: `puStack_8` aponta para o handler (`LAB_100ced21`), `local_4` = 0 (escopo inicial).
    *   Atualiza `ExceptionList` (FS:[0]) para apontar para `local_c` (o novo registro na stack), efetivamente instalando o manipulador.
2.  **Verificação de Guarda (`param_1`):**
    *   Testa se `param_1` é zero.
    *   **Se Zero:** Pula a execução protegida. Vai direto para a remoção do handler (Passo 4).
    *   **Se Não-Zero:** Prossegue para o Passo 3.
3.  **Execução Protegida:**
    *   Chama `FUN_10053db0(param_2)`.
    *   *Nota:* Se esta função lançar uma exceção C++ ou SEH, o controle passa para `LAB_100ced21` (que decide unwind ou filter).
4.  **Epilogo & Restauração SEH (Finally/Unwind):**
    *   Restaura `ExceptionList` com o valor salvo em `local_c` (remove o registro atual da lista encadeada).
    *   Retorna ao chamador.

## 7. Pseudocódigo Limpo (Reconstruído)

```c
// Inferência: Assinatura baseada em uso de SEH (Structured Exception Handling) x86 MSVC.
// O bloco __try/__except/__finally é uma representação lógica do assembly gerado pelo compilador.

void ExecuteWithExceptionHandler(int bEnableProtection, void* pCallbackArg)
{
    // Registros SEH na stack (inferência de layout: _EXCEPTION_REGISTRATION_RECORD)
    // struct { void* Next; void* Handler; int Scope; } local_reg;
    
    // Salva topo da lista SEH atual (FS:[0])
    EXCEPTION_REGISTRATION_RECORD* pPrevHandler = (EXCEPTION_REGISTRATION_RECORD*)__readfsdword(0);
    
    // Prepara novo registro (inferência: compilador insere isso automaticamente para __try)
    // local_reg.Handler = (void*)LAB_100ced21; // __except_handler3 ou similar
    // local_reg.Scope = 0;
    
    // Instala novo handler no topo da lista
    __writefsdword(0, (DWORD)&local_reg); // Conceitualmente: ExceptionList = &local_c;

    __try 
    {
        // Bloco protegido condicional (inferência: if (param_1) { ... })
        if (bEnableProtection != 0)
        {
            // Chama a lógica principal passando o argumento
            FUN_10053db0(pCallbackArg);
        }
    }
    __except (ExceptionFilter(GetExceptionCode(), GetExceptionInformation())) // Lógica em LAB_100ced21
    {
        // O handler em LAB_100ced21 decide: EXCEPTION_EXECUTE_HANDLER, 
        // EXCEPTION_CONTINUE_SEARCH ou EXCEPTION_CONTINUE_EXECUTION.
        // Como a função retorna void e não há código no bloco 'except' visível aqui,
        // assume-se que o handler faz unwind/log ou repassa a exceção.
    }
    // __finally (implícito na restauração do FS:[0] no epílogo)
    {
        // Restaura a lista de exceção original (Desinstala handler)
        __writefsdword(0, (DWORD)pPrevHandler); // ExceptionList = local_c;
    }
}
```

## 8. Observações Finais
*   **Padrão MSVC Clássico:** Esta é a implementação padrão do Visual C++ 6.0 / VS2003 para blocos `__try { ... } __except(...) { ... }` quando há variáveis locais ou chamadas de função dentro do bloco `try`.
*   **`param_1` como Guarda:** O uso de `if (param_1)` envolvendo a chamada sugere que esta função é um wrapper genérico: "Se `param_1` for verdadeiro, execute `FUN_10053db0` de forma segura (com SEH); caso contrário, apenas configure/remova o frame SEH rapidamente (overhead mínimo)".
*   **`LAB_100ced21`:** Provavelmente aponta para `__except_handler3` do `MSVCRT.dll` ou uma cópia estática linkada no binário (comum em jogos Blitz3D/BlitzPlus compilados com BB2C/BCC).