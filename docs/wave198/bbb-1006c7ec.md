## Relatório de Análise: `FUN_1006c7ec` (Lançador de Exceção Wrapper)

### 1. Identificação
| Item | Detalhe |
| :--- | :--- |
| **Nome Provável** | `ThrowWrapperException` / `RaiseErrorWithCleanup` (inferência) |
| **Endereço** | `0x1006C7EC` |
| **Convenção de Chamada** | `__fastcall` (parâmetro em `ECX`) |
| **Tipo de Retorno** | `void` (Não retorna - `__CxxThrowException_8` é `noreturn`) |

---

### 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `undefined4` (provavelmente `void*` ou `int`) | Contexto/objeto passado para a função de preparação `FUN_1006c825`. Provavelmente um ponteiro para uma estrutura de erro ou estado do jogo. |

---

### 3. Variáveis Locais & Stack Frame
| Offset (EBP) | Nome | Tamanho | Tipo | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `-0x10` | `local_10` | `12 bytes` | `undefined1[12]` | Buffer temporário na stack usado para construir o objeto de exceção C++ (provavelmente cabeçalho + ponteiros de dados). |

---

### 4. Globais & Estruturas Referenciadas
| Endereço | Símbolo | Descrição |
| :--- | :--- | :--- |
| `0x100DAA88` | `DAT_100daa88` | **`_ThrowInfo` / Type Descriptor** da exceção. Aponta para a estrutura de metadados RTTI (Run-Time Type Information) que identifica o tipo da exceção sendo lançada (ex: `class GameException`, `struct ErrorInfo`, etc.). |
| `0x1006C825` | `FUN_1006c825` | Função auxiliar de preparação/limpeza chamada imediatamente antes do lançamento. |

---

### 5. Chamadas Importantes
| Endereço | Função | Convenção | Observações |
| :--- | :--- | :--- | :--- |
| `0x1006C825` | `FUN_1006c825` | `__fastcall` (assumido) | Recebe `param_1`. Provavelmente preenche `local_10` com dados do erro, incrementa contadores de referência, ou faz logging/cleanup antes do *throw*. |
| `___CxxThrowException_8` | `__CxxThrowException_8` | `cdecl` (MSVC x86) | **Não retorna**. Lança a exceção C++ estruturada (SEH). Argumentos: 1. Ponteiro para objeto exceção (`&local_10`), 2. Ponteiro para `_ThrowInfo` (`&DAT_100daa88`). |

---

### 6. Passo a Passo (Lógica Reconstruída)
1.  **Entrada**: Recebe `param_1` em `ECX`.
2.  **Preparação**: Chama `FUN_1006c825(param_1)`.
    *   *Hipótese*: Esta função popula o buffer `local_10` na stack com os dados específicos da exceção (código de erro, mensagem, ponteiro para objeto causador) usando `param_1` como fonte.
3.  **Construção do Objeto Exceção**: O buffer `local_10` (12 bytes) atua como o objeto de exceção na stack.
    *   *Layout típico MSVC x86 (12 bytes)*: `[0-3] vftable/TypeInfo*`, `[4-7] Atributos/Flags`, `[8-11] Ponteiro para dados do usuário (param_1 ou struct preenchida)]`. (inferência baseada no tamanho).
4.  **Lançamento**: Chama `__CxxThrowException_8(&local_10, &DAT_100daa88)`.
    *   O runtime do C++ captura a exceção, copia o objeto para heap seguro (se necessário) e inicia o *stack unwinding*.
5.  **Fim**: A função **nunca retorna** ao chamador.

---

### 7. Pseudocódigo Limpo (C++ Estilo)

```cpp
// Estrutura inferida para o buffer de exceção na stack (12 bytes)
struct ExceptionObject {
    const void* pTypeInfo;   // Offset 0: Preenchido pelo runtime ou aponta para DAT_100daa88
    int         attributes;  // Offset 4: Flags (ex: 0x1 = const, 0x2 = volatile, etc.)
    void*       pData;       // Offset 8: Ponteiro para dados reais do erro (preenchido por FUN_1006c825)
};

// _ThrowInfo global em 0x100DAA88 (opaco para o reverser, define tipo, catch handlers, etc.)
extern "C" void* _ThrowInfo_GameException; // DAT_100daa88

// Função auxiliar de preparação (0x1006C825)
// Provavelmente: void __fastcall PrepareExceptionData(void* pContext, ExceptionObject* pOutObj);
extern "C" void __fastcall PrepareExceptionData(void* pContext, ExceptionObject* pOutObj);

void __fastcall ThrowWrapperException(void* pContext) 
{
    // 1. Buffer local para o objeto de exceção (alocado na stack)
    ExceptionObject exceptionObj = { 0 }; 

    // 2. Prepara/Preenche o objeto de exceção com dados do contexto
    //    'pContext' é passado em ECX.
    PrepareExceptionData(pContext, &exceptionObj);

    // 3. Lança a exceção C++ (NÃO RETORNA)
    //    __CxxThrowException_8(void* pExceptionObject, void* pThrowInfo)
    __CxxThrowException_8(&exceptionObj, &_ThrowInfo_GameException);
    
    // UNREACHABLE
}
```

---

### 8. Observações Finais & Inferências
*   **(Inferência) Tamanho do Buffer (12 bytes)**: Corresponde exatamente ao tamanho do cabeçalho padrão de objeto de exceção do MSVC x86 (`__ExceptionObject` ou similar) sem dados inline, sugerindo que `pData` (offset 8) aponta para uma estrutura alocada separadamente ou contida em `param_1`.
*   **(Inferência) `FUN_1006c825`**: Função crítica para entender *o que* está sendo lançado. Ela recebe o contexto bruto (`param_1`) e deve popular `local_10` (especificamente o ponteiro em `local_10+8`).
*   **(Inferência) `DAT_100daa88`**: Se o jogo usa classes C++ personalizadas para erros (ex: `B3D::RuntimeError`), este endereço aponta para o `_ThrowInfo` gerado pelo compilador para essa classe. Análise desse endereço revela a hierarquia de `catch` aceita.
*   **Padrão Blitz3D (BBB3D)**: Comum em engines C++ que expõem scripting (BlitzBasic) para converter erros de script/engine em exceções C++ estruturadas para serem capturadas no loop principal ou debugger.