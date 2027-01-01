## Relatório de Análise: `__math_exit`

### 1. Identificação
*   **Nome Original:** `__math_exit`
*   **Nome Provável:** `_math_exit` / `FinalizarMatematicaFPU` (inferência)
*   **Tipo:** Função de Biblioteca (Runtime C/C++ - Visual Studio)
*   **Contexto:** Chamada automaticamente pelo CRT (C Runtime) durante o encerramento do processo (`atexit` / `_onexit`) para verificar estado da FPU.
*   **Arquitetura:** x86 (32-bit) — indicado pelo uso de registradores `ushort` para palavra de status e endereço de retorno.

---

### 2. Parâmetros
*   **Nenhum parâmetro explícito** (assinatura `void`).
*   **Entradas Implícitas (Registradores/Estado):**
    *   `unaff_retaddr` (`ushort`): Endereço de retorno (lower 16 bits) — passado implicitamente na pilha/registrador `EIP`/`RET`.
    *   `in_FPUStatusWord` (`ushort`): Palavra de Status da FPU (registrador `SW` / `FSTATUS`) — lida via instrução `fnstsw` ou similar antes da chamada.

---

### 3. Globais / Estruturas (Offsets)
*   **Nenhuma global ou estrutura de jogo acessada.** Função puramente de runtime do compilador.
*   **Constantes Mágicas (x87 FPU):**
    *   `0x27F` (639 decimal): Máscara de exceções **não mascaradas** padrão (Invalid Operation, Denormal, Zero Divide, Overflow, Underflow, Precision). Bits 0-5 e 6 (Stack Fault) setados.
    *   `0x20` (Bit 5): Flag de **Precision Exception (PE)** — resultado não exato (arredondamento).
    *   `0x20` em `unaff_retaddr`: Verificação heurística do endereço de retorno (ver Passo a Passo).

---

### 4. Chamadas Importantes
| Endereço/Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `__startOneArgErrorHandling` | `cdecl` / `stdcall` (inferência) | Handler de erro do CRT para exceções de ponto flutuante não tratadas. Não retorna (termina processo ou lança SEH). |

---

### 5. Passo a Passo (Lógica Reconstruída)

1.  **Captura Estado:** Obtém a **Palavra de Status da FPU** (`in_FPUStatusWord`) e o **Endereço de Retorno** (`unaff_retaddr`) — este último provavelmente lido da pilha (`[ESP]`) no prólogo da função.
2.  **Verificação 1 — Endereço de Retorno Válido?**
    *   `unaff_retaddr != 0x27F`: Garante que o endereço de retorno **não** coincide com a máscara padrão de exceções da FPU. (inferência: proteção contra falso positivo se o endereço de retorno por acaso for `0x27F`).
    *   `unaff_retaddr & 0x20 != 0`: Verifica se o **Bit 5 (0x20)** do endereço de retorno está setado. (inferência: heurística para detectar se o chamador estava em região de código que espera tratamento de precisão, ou verificação de alinhamento/convenção de chamada específica do CRT antigo).
3.  **Verificação 2 — Exceção de Precisão Pendente?**
    *   `in_FPUStatusWord & 0x20 != 0`: Verifica se a flag **PE (Precision Exception - Bit 5)** está ativa na FPU. Indica que a última operação de ponto flutuante perdeu precisão (arredondamento).
4.  **Tratamento de Erro:**
    *   Se **TODAS** as condições acima forem verdadeiras → Chama `__startOneArgErrorHandling()`.
    *   Esta rotina tipicamente invoca `_matherr` / `_fpecall` ou termina a aplicação com erro de ponto flutuante (ex: "Floating point error: Precision").
5.  **Saída Normal:** Se qualquer condição falhar, retorna silenciosamente (`return`).

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Biblioteca: Visual C++ Runtime (CRT)
// Arquitetura: x86 (32-bit)
// Convenção: __cdecl (preserva EBP, limpa pilha no chamador)

void __math_exit(void)
{
    // --- Entradas Implícitas (Registradores/Pilha) ---
    // in_FPUStatusWord: Palavra de Status da FPU (registrador SW)
    // unaff_retaddr:    Endereço de retorno (lower 16 bits) lido da pilha [ESP]
    ushort status_fpu   = _get_FPU_status_word();  // (inferência: fnstsw ax / movzx)
    ushort ret_addr_lo  = *(ushort*)(_AddressOfReturnAddress()); // (inferência: leitura de [ESP])

    // --- Constantes x87 ---
    const ushort FPU_EXCEPT_MASK_DEFAULT = 0x27F; // Máscara padrão de exceções não mascaradas (bits 0-6)
    const ushort FPU_PRECISION_FLAG      = 0x0020; // Bit 5: Precision Exception (PE)
    const ushort RET_ADDR_HEURISTIC_BIT  = 0x0020; // Bit 5 do endereço de retorno (heurística CRT)

    // --- Lógica de Verificação ---
    // Condição 1: Endereço de retorno não é o valor mágico 0x27F (evita colisão)
    // Condição 2: Bit 5 do endereço de retorno está setado (heurística de contexto)
    // Condição 3: Flag de Precisão (PE) está ativa na FPU (ocorreu arredondamento)
    if ( (ret_addr_lo != FPU_EXCEPT_MASK_DEFAULT) &&
         (ret_addr_lo & RET_ADDR_HEURISTIC_BIT) &&
         (status_fpu & FPU_PRECISION_FLAG) )
    {
        // Exceção de precisão não mascarada detectada no encerramento.
        // Delega para handler de erro do CRT (não retorna).
        __startOneArgErrorHandling(); 
        // UNREACHABLE
    }

    // Sem erro de precisão pendente relevante -> Encerramento normal
    return;
}
```

---

### 7. Observações Finais (Inferências)
*   **Origem:** Código padrão do **Microsoft Visual C++ 6.0 / VS .NET 2002/2003 CRT** (`math.c` / `fp8.c`). Não é lógica do jogo *Blitz3D/Casa dos Artistas*, mas sim do compilador usado para buildar o executável.
*   **Heurística `ret_addr & 0x20`:** Comportamento documentado em versões antigas do CRT para distinguir chamadas internas de usuário vs. bibliotecas, ou verificar se o caller estava em "modo estrito" de FPU. Pode variar entre versões do VC++.
*   **`__startOneArgErrorHandling`:** Função interna do CRT que formata mensagem de erro (ex: `"Floating point error: Precision"`) e chama `exit()` / `_exit()` ou levanta exceção SEH (`_fpieee_flt`).
*   **Relevância para Reversing:** Se o jogo crashar no fechamento com erro de "Precision", o problema está em código do jogo deixando flag PE setada sem limpar (`fclex`/`fnclex`) ou mascarar exceções (`control87`). Esta função apenas *detecta* o vazamento no shutdown.