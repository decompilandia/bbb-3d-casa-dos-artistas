## Relatório de Análise: `FUN_1007b8dc`

### 1. Nome Provável
**`ShutdownRuntime`** ou **`CleanupAndExitProcess`** (inferência)
*   **Justificativa:** A função executa um callback de finalização registrado globalmente (`PTR_FUN_100e56ac`) e chama `FUN_1007b87b` (provavelmente limpeza de runtime/Blitz3D) dentro de um bloco `try/finally` (estrutura SEH), típica de rotinas de desligamento ordenado do motor.

---

### 2. Parâmetros
**Nenhum** (`void`).

---

### 3. Passo a Passo (Análise Lógica)

1.  **Configuração de SEH (Structured Exception Handling):**
    *   Salva o ponteiro atual da `ExceptionList` (FS:[0]) na stack (`pvStack_14`).
    *   Instala um novo manipulador de exceção (`LAB_10080c24`) com escopo (`DAT_100d2690`).
    *   Atualiza `ExceptionList` para apontar para o novo registro na stack.

2.  **Verificação e Execução de Callback de Finalização:**
    *   Verifica se o ponteiro global `PTR_FUN_100e56ac` não é nulo.
    *   Se válido:
        *   Define `local_8 = 1` (marcador de estado/escopo para o unwinder).
        *   Reafirma `ExceptionList` (redundante, mas comum em prologues de escopo aninhado gerados por compilador).
        *   Chama a função apontada por `PTR_FUN_100e56ac` (**Callback de Shutdown**).

3.  **Finalização Garantida (Bloco `finally` / Unwind):**
    *   Define `local_8 = 0xffffffff` (indica fim do escopo protegido / início do unwind).
    *   Chama `FUN_1007b87b` (**Limpeza Principal do Runtime**).
    *   *Nota:* `FUN_1007b87b` é chamada independentemente de `PTR_FUN_100e56ac` existir ou ter lançado exceção, graças à estrutura SEH.

4.  **Retorno:** Restauração implícita da `ExceptionList` via epílogo da função (padrão `__except_handler3` / compilador MSVC).

---

### 4. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo Provável | Descrição |
| :--- | :--- | :--- |
| `PTR_FUN_100e56ac` | `void (*)()` **| **Ponteiro global para callback de shutdown personalizado.** Registrado pelo jogo/motor para liberar recursos específicos (ex: scripts, assets, rede) antes do core do motor. |
| `DAT_100d2690` | `SCOPETABLE_ENTRY *` | **Tabela de escopo SEH (Scope Table).** Define os blocos `try`/`finally` para o unwinder (`LAB_10080c24`). |
| `LAB_10080c24` | `EXCEPTION_DISPOSITION (*)()` | **Função manipuladora de exceção (Filter/Handler).** Geralmente `__except_handler3` ou wrapper do CRT. |
| `FUN_1007b87b` | `void ()` | **Função de limpeza central do Runtime Blitz3D.** (inferência: libera memória, fecha subsistemas gráficos/áudio, fecha arquivos de log). |

---

### 5. Chamadas Importantes

1.  **`(*(code *)PTR_FUN_100e56ac)()`** → **Callback de Usuário/Jogo.**
    *   Ponto de extensão para o script/jogo liberar seus próprios handles.
2.  **`FUN_1007b87b()`** → **Core Shutdown.**
    *   Essencial. Provavelmente destrói o device Direct3D/DirectSound, libera pools de memória Blitz3D, fecha `stdout`/`stderr`.

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Globals (inferidos)
typedef void (*ShutdownCallback_t)(void);
extern ShutdownCallback_t PTR_FUN_100e56ac; // 0x100E56AC: Callback opcional de finalização do jogo
extern void FUN_1007b87b(void);             // 0x1007B87B: Limpeza core do Runtime Blitz3D

void ShutdownRuntime(void)
{
    // --- Prólogo SEH (MSVC x86) ---
    // struct _EXCEPTION_REGISTRATION_RECORD reg;
    // reg.prev = FS:[0]; reg.handler = __except_handler3; reg.scopetable = &DAT_100d2690;
    // FS:[0] = &reg;
    // int __scope_state = -1; // local_8

    __scope_state = -1; // Estado inicial

    // --- Bloco Try (Escopo 0) ---
    // __scope_state = 0; // Entrada no escopo protegido (implícito na scopetable)

    if (PTR_FUN_100e56ac != NULL)
    {
        __scope_state = 1; // Estado: Executando Callback Usuário (Escopo 1 na scopetable)
        
        // Chamada perigosa: pode lançar exceção (access violation, etc)
        PTR_FUN_100e56ac(); 
    }

    // --- Bloco Finally / Unwind (Garantido via SEH) ---
    // O compilador insere salto para cá tanto no fluxo normal quanto no unwind de exceção
    __scope_state = -1; // Estado: Finalizando / Fora de escopos protegidos

    // Limpeza obrigatória do motor
    FUN_1007b87b(); 

    // --- Epílogo SEH ---
    // FS:[0] = reg.prev; (Restaurado automaticamente pelo __except_handler3 no retorno)
    return;
}
```

---

### 7. Observações Finais
*   **Padrão Blitz3D:** Este padrão (SEH wrapper em torno de `ShutdownCallback` + `CoreCleanup`) é característico do **Blitz3D/BlitzPlus** compilado com **MSVC 6.0 / VS .NET 2003**. O motor usa SEH para garantir que `FUN_1007b87b` (destruidor do `TBBRuntime` ou similar) rode mesmo se o código do usuário (`PTR_FUN_100e56ac`) crashe ao sair.
*   **`local_8`**: Corresponde à variável de estado do unwinder (`__$EHRec$.State` ou similar). Valores `1` e `-1` mapeiam para índices na `DAT_100d2690` (Scope Table).
*   **Segurança:** Se `PTR_FUN_100e56ac` corromper a stack/heap, o `__except_handler3` captura, executa o `finally` (`FUN_1007b87b`) e propaga a exceção para o handler superior (geralmente o crash handler do jogo ou `UnhandledExceptionFilter`).