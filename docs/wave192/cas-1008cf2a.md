## Relatório de Análise: `FUN_1008cf2a` (Lançador de Exceção Preparado)

### 1. Nome Provável
**`ThrowPreparedException`** / **`RaiseSpecificError`** / `FUN_1008cf2a`
*(Inferência: Função wrapper que prepara um objeto de exceção via helper e o lança imediatamente usando o runtime C++ da Microsoft Visual C++)*

---

### 2. Assinatura e Parâmetros
| Atributo | Detalhe |
| :--- | :--- |
| **Convenção** | `__fastcall` (Primeiro argumento em `ECX`) |
| **Retorno** | `void` (Não retorna — `noreturn`) |
| **Parâmetro** | `param_1` (`undefined4` / `void*` / `int`) — Provavelmente um ponteiro para contexto, código de erro, string de mensagem ou objeto de estado do jogo a ser encapsulado na exceção. |

```cpp
// Assinatura Reconstruída
void __fastcall ThrowPreparedException(void* pContextOrErrorCode);
```

---

### 3. Análise Passo a Passo

1.  **Prólogo / Stack Frame**: Reserva `0x1C` (28 bytes) na stack (`local_20`). Este buffer serve para construir o **objeto de exceção** (provavelmente uma classe C++ com tamanho de 28 bytes, ex: `struct ExceptionObject { vtable*; int code; void* context; ... }`).
2.  **Preparação do Objeto (`FUN_1008cf63`)**:
    *   Chama `FUN_1008cf63(param_1)` passando o argumento original.
    *   *(Inferência)*: Esta função auxiliar popula o buffer `local_20` (passado implicitamente via `ECX` ou stack) com o tipo correto (vtable), código de erro, mensagem ou ponteiros de contexto derivados de `param_1`.
3.  **Lançamento da Exceção (`__CxxThrowException_8`)**:
    *   Chama o helper interno do MSVC CRT: `__CxxThrowException_8(&local_20, &DAT_10109160)`.
    *   **Arg1 (`&local_20`)**: Ponteiro para o objeto de exceção construído na stack.
    *   **Arg2 (`&DAT_10109160`)**: Ponteiro para a estrutura **`_ThrowInfo`** (RTTI/Type Info) que descreve o tipo da exceção (nome da classe, destructors, catch handlers compatíveis, etc.).
4.  **Não Retorno**: A função `__CxxThrowException_8` desenrola a stack (stack unwinding) e transfere controle para o bloco `catch` correspondente mais próximo. O código após a chamada é inalcançável.

---

### 4. Globais, Estruturas e Offsets Relevantes

| Endereço / Símbolo | Tipo / Tamanho | Descrição |
| :--- | :--- | :--- |
| **`DAT_10109160`** | `struct _ThrowInfo *` | **Estrutura de Metadados da Exceção (RTTI)**. Contém: ponteiro para `type_info` da classe, lista de `catch` handlers compatíveis, flags (ex: `const`, `volatile`), ponteiro para destrutor do objeto. Essencial para o mecanismo de `catch` do C++. |
| **`local_20` (Stack `-0x1C`)** | `char[28]` / `ExceptionObj` | **Buffer do Objeto de Exceção**. Tamanho fixo de 28 bytes (0x1C). Provavelmente layout: `vptr` (4) + `errorCode` (4) + `pContext` (4) + `padding/extra` (16) = 28. *(Inferência baseada no tamanho)*. |
| **`FUN_1008cf63`** | `void __fastcall(void* param, ExceptionObj* this)` | **Construtor/Inicializador da Exceção**. Provavelmente `__thiscall` implícito onde `ECX` aponta para `local_20` (objeto) e argumento em stack/reg é `param_1`. |

---

### 5. Chamadas Importantes (Call Graph)

```mermaid
graph TD
    A[FUN_1008cf2a<br/>ThrowPreparedException] --> B[FUN_1008cf63<br/>InitializeExceptionObject]
    A --> C[__CxxThrowException_8<br/>MSVC CRT Throw Helper]
    C --> D[DAT_10109160<br/>_ThrowInfo / RTTI]
    B --> A
    C --> A
```

*   **`FUN_1008cf63`**: Função "irmã" adjacente (offset +0x39). Responsável por popular o objeto.
*   **`__CxxThrowException_8`**: Importação do `MSVCRT.dll` / `VCRUNTIME`. Ponto de entrada do *Stack Unwinding*.

---

### 6. Pseudocódigo Limpo (C++ Reconstruído)

```cpp
// Estrutura inferida do objeto de exceção (Tamanho 0x1C = 28 bytes)
struct GameException {
    // Provavelmente herda de std::exception ou classe base do engine (BBB3D)
    void* vftable;          // +0x00  Ponteiro para tabela virtual (RTTI)
    int   errorCode;        // +0x04  Código de erro específico do jogo
    void* pContextData;     // +0x08  Ponteiro para dados extras (param_1 processado)
    char  padding[0x14];    // +0x0C  Preenchimento para totalizar 0x1C (20 bytes)
    // Total: 4 + 4 + 4 + 20 = 32? Ajuste: 28 bytes total.
    // Layout mais provável para 28 bytes:
    // void* vftable; (4)
    // int   code;    (4)
    // void* ptr1;    (4)
    // void* ptr2;    (4)
    // int   val1;    (4)
    // int   val2;    (4)
    // int   val3;    (4)  -> 7 * 4 = 28 bytes.
};

// Metadados globais da exceção (em .rdata)
extern const _ThrowInfo ExceptionTypeInfo_10109160; // DAT_10109160

// Helper: Inicializa o objeto de exceção na stack
// Convenção provável: __thiscall (this em ECX), arg em stack/EDX
void __fastcall InitializeExceptionObject(GameException* thisPtr, void* pUserContext);

// ---------------------------------------------------------
// FUN_1008cf2a
// ---------------------------------------------------------
void __fastcall ThrowPreparedException(void* pUserContext)
{
    // 1. Aloca objeto na stack (28 bytes)
    GameException exceptionObj; // local_20

    // 2. Preenche o objeto (vftable, código, contexto, etc.)
    // ECX = &exceptionObj, Arg = pUserContext
    InitializeExceptionObject(&exceptionObj, pUserContext);

    // 3. Lança a exceção C++ nativa
    // Não retorna (noreturn)
    __CxxThrowException_8(
        &exceptionObj,              // Ponteiro para o objeto instanciado
        &ExceptionTypeInfo_10109160 // TypeInfo (_ThrowInfo) para catch type matching
    );

    // UNREACHABLE
}
```

---

### 7. Notas de Engenharia Reversa & Inferências

*   **(Inferência) Tamanho do Objeto (28 bytes)**: O array `local_20 [28]` define rigidamente o tamanho do objeto de exceção. Classes de exceção Blitz3D/engine costumam carregar `vftable`, código de erro, ponteiro de dispositivo/contexto e possivelmente uma string ou buffer pequeno inline.
*   **(Inferência) `FUN_1008cf63`**: Por estar no endereço imediatamente seguinte (`0x1008CF2A + 0x39 = 0x1008CF63`), é quase certamente o construtor/lógica de init dedicado a este tipo de exceção. Espera-se que ele escreva o `vftable` correto (apontando para `DAT_10109160` ou vtable associada) em `[ECX]`.
*   **(Inferência) `DAT_10109160`**: Aponta para `_ThrowInfo`. Se dumpado, revela o nome mangled da classe (ex: `?Exception@BBB3D@@...`), permitindo renomear a struct `GameException` para o nome real da classe do engine.
*   **Blitz3D / BBB3D**: O engine usa C++ nativo com exceções habilitadas (`/EHsc`). Este padrão (função wrapper `ThrowX` -> `Init` -> `__CxxThrowException`) é padrão do codegen MSVC para `throw MyException(args);`.
*   **Contexto do Jogo**: `param_1` provavelmente vem de uma verificação de falha (ex: `if (!device) ThrowPreparedException(ERR_DEVICE_LOST);`).