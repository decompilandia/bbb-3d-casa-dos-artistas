## Relatório de Análise: `FUN_10004aaa`

### 1. Nome Provável
**`ThrowObjectNotExistException`** (inferência)  
*Função auxiliar dedicada a lançar uma exceção C++ padrão indicando que um objeto referenciado não existe.*

---

### 2. Parâmetros
**Nenhum.**  
A função utiliza uma string literal hardcoded e informações de tipo globais.

---

### 3. Passo a Passo
1.  **Log/Debug (inferência):** Chama `FUN_1001fe83` passando a string `"Object does not exist"`. Provavelmente registra o erro em log, console ou depurador antes de abortar o fluxo normal.
2.  **Preparação da Exceção:** Carrega o endereço da string de erro (`s_Object_does_not_exist_100de89c`) na variável local `local_8` (ponteiro para o objeto de exceção).
3.  **Lançamento:** Chama `__CxxThrowException_8` (runtime MSVC) passando:
    *   Ponteiro para o objeto de exceção (`&local_8`).
    *   Ponteiro para a estrutura `TypeDescriptor` / `ThrowInfo` (`DAT_100d5be0`).
4.  **Não Retorno:** A função não retorna ao chamador (controle transferido para o manipulador de exceção `catch` mais próximo ou término do programa).

---

### 4. Globais / Estruturas (Offsets)

| Endereço | Símbolo / Descrição | Tipo / Uso |
| :--- | :--- | :--- |
| `100de89c` | `s_Object_does_not_exist_100de89c` | `char *` — String literal: **"Object does not exist"**. Usada como mensagem da exceção. |
| `100d5be0` | `DAT_100d5be0` | `void *` — Provavelmente **`_ThrowInfo`** ou **`TypeDescriptor`** para `char const *` (ou classe de exceção customizada). Necessário pelo runtime C++ para unwinding e `catch`. |

---

### 5. Chamadas Importantes

| Endereço | Função | Convenção / Notas |
| :--- | :--- | :--- |
| `1001fe83` | `FUN_1001fe83` | **LogError / DebugPrint** (inferência). Recebe `const char *`. Provavelmente `void` ou `int`. |
| `100xxxxx` | `__CxxThrowException_8` | **MSVC CRT** (importada). Lança exceção C++ (EH). Não retorna. Assinatura: `void __cdecl _CxxThrowException(void *pExceptionObject, _ThrowInfo *pThrowInfo)`. |

---

### 6. Pseudocódigo Limpo

```cpp
// Tipo opaco para informações de tipo do runtime C++ (MSVC)
struct _ThrowInfo; 

// Forward declaration da rotina de log (inferência)
void LogError(const char* message);

// Variáveis globais (offsets originais)
extern const char g_szErrObjectNotExist[];        // 0x100DE89C: "Object does not exist"
extern const _ThrowInfo g_ThrowInfo_CharPtr;      // 0x100D5BE0: TypeInfo para (const char*)

// Atributo noreturn informa ao compilador/analisador que o fluxo não continua
__declspec(noreturn) void ThrowObjectNotExistException(void)
{
    // 1. Registra a ocorrência (log/console/debugger)
    LogError(g_szErrObjectNotExist);

    // 2. Prepara o objeto da exceção (ponteiro para a string)
    //    O runtime espera o endereço do objeto (char**).
    const char* pExceptionObject = g_szErrObjectNotExist;

    // 3. Lança a exceção C++ nativa
    //    __CxxThrowException_8 é o helper interno do MSVC (x86).
    __CxxThrowException_8(&pExceptionObject, &g_ThrowInfo_CharPtr);

    // UNREACHABLE
}
```

---

### Observações Finais
*   **Convencao de Chamada:** `__cdecl` (padrão x86 MSVC, limpeza de stack pelo chamador — irrelevante aqui pois não retorna).
*   **Tipo da Exceção:** Pelo uso de `DAT_100d5be0` e passagem de `char*`, o jogo lança exceções do tipo **`const char*`** (C-style string) em vez de classes `std::exception` derivadas. O `catch` correspondente no código original provavelmente é `catch (const char* msg)` ou `catch (...)`.
*   **`FUN_1001fe83`:** Se esta função apenas loga, a exceção serve para desembrulhar a pilha (*stack unwinding*) até um gerenciador de erros de alto nível (ex: loop principal do jogo/menu de erro).