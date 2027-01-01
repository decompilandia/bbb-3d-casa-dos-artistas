## Relatório de Análise: `__fptrap`

### 1. Nome Provável
**`__fptrap`** (Nome original da biblioteca de runtime C - CRT)
*   **Significado:** *Floating Point Trap* (Tratador de Exceção de Ponto Flutuante).
*   **Contexto:** Função interna do Microsoft Visual C++ Runtime (VS 2003 / .NET 2003) chamada automaticamente pelo processador/SO quando ocorre uma exceção de ponto flutuante não mascarada (ex: divisão por zero, overflow, underflow, operação inválida) e não há um manipulador de sinal (`signal(SIGFPE, ...)`) definido pelo usuário.

### 2. Parâmetros
**Nenhum.** (`void`)
*   A função segue a convenção de chamada `__cdecl` padrão da CRT para manipuladores internos de exceção.

### 3. Passo a Passo (Análise Comportamental)
1.  **Entrada:** O controle chega aqui via vetor de interrupção de exceção de ponto flutuante (geralmente INT 0x10 no x86 legacy ou exceção estruturada SEH no Windows NT), acionado pela FPU/SSE.
2.  **Ação Imediata:** Chama a rotina interna de término de mensagem de erro da CRT: `__amsg_exit(2)`.
3.  **Término:** `__amsg_exit` **não retorna**. Ela imprime a mensagem de erro de runtime correspondente no `stderr` e chama `exit(3)` (ou `_exit`/`TerminateProcess`), encerrando o processo abruptamente.
4.  **Retorno Teórico:** O `return` no final do código descompilado é *código morto* (unreachable code), presente apenas para satisfazer a assinatura de função `void` do compilador.

### 4. Globais, Estruturas e Offsets
*   **Nenhum acesso direto a globais/estruturas de jogo identificado.**
*   **Constante Crítica:** `2` (passado para `__amsg_exit`).
    *   **Significado (Inferência baseada em CRT VS 2003):** Índice da mensagem de erro **`_FPE_MSG`** ("Floating point error" / "Erro de ponto flutuante").
    *   *Referência:* `crt/src/amsg_exit.c` / `crt/src/fptrap.c` do VC++ 7.1.

### 5. Chamadas Importantes
| Endereço/Import | Função | Convenção | Descrição |
| :--- | :--- | :--- | :--- |
| `__amsg_exit` | **CRT Internal** | `__cdecl` | Rotina fatal de saída com mensagem. Imprime "Runtime Error! ... Floating point error" e termina o processo com código de saída `3`. **Não retorna.** |

### 6. Pseudocódigo Limpo (Reconstrução Lógica)

```c
/* 
 * Manipulador padrão de exceção de ponto flutuante (CRT VS 2003).
 * Chamado automaticamente pelo kernel/CRT ao ocorrer exceção FPU/SSE não tratada.
 * Não retorna para o chamador.
 */
void __cdecl __fptrap(void)
{
    // Código de erro 2 = _FPE_MSG ("Floating point error")
    // __amsg_exit imprime a mensagem no stderr e chama exit(3).
    __amsg_exit(2); 
    
    // UNREACHABLE: __amsg_exit termina o processo.
    // Instrução presente apenas para conformidade sintática do compilador.
    return; 
}
```

---

### Observações para Engenharia Reversa (BBB3D / Casa dos Artistas)

1.  **Ponto de Falha Comum:** Se o jogo crashar e o log/depurador parar aqui, a causa raiz **não é esta função**, mas uma instrução anterior (ex: `fdiv`, `fsqrt`, `divss`, conversão `cvttsd2si` com valor NaN/Inf) que gerou a exceção.
2.  **Depuração:** Para encontrar a instrução culpada:
    *   Defina breakpoint em `__fptrap` (ou no handler SEH `KiUserExceptionDispatcher`).
    *   Ao quebrar, inspecione o **Contexto de Registros (CONTEXT)** / `EXCEPTION_RECORD`.
    *   O `EIP`/`RIP` no registro de contexto aponta para a instrução *após* a que causou a falha (ou a própria, dependendo da exceção).
    *   Verifique `ST(0)`-`ST(7)` (x87) ou `XMM0`-`XMM15` (SSE) para valores `NaN`, `Inf`, `Denormal` ou divisores zero.
3.  **Mitigação (Modding/Fix):** Se o jogo não instala handler customizado (`_controlfp`, `_control87`, `signal(SIGFPE)`), este é o comportamento padrão "Crash to Desktop". Para evitar o crash, seria necessário injetar código para mascarar exceções (`_controlfp(_MCW_EM, _MCW_EM)`) ou instalar um handler que retorne `EXCEPTION_CONTINUE_EXECUTION` (arriscado) ou logue e ignore.