# Relatório de Análise: `FUN_100cc3a6`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100cc3a6`
*   **Nome Provável:** `StrLenLimitedW` / `wcsnlen_custom` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão x86, argumentos na pilha)
*   **Retorno:** `int` (comprimento em caracteres `short`/`wchar_t`)

### Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `short *` | Ponteiro para o buffer de string "wide" (16-bit por caractere) a ser medido. |
| `param_2` | `int` | Limite máximo de caracteres a verificar (contagem de `short`, não bytes). |

---

## 2. Passo a Passo (Lógica Interna)

1.  **Inicialização:** Copia `param_1` para `psVar1` (ponteiro de iteração) e `param_2` para `iVar2` (contador regressivo).
2.  **Verificação de Limite Nulo:** Se `param_2` for 0, pula o loop de varredura diretamente para a verificação final.
3.  **Loop de Varredura (`do-while`):**
    *   Decrementa o contador `iVar2`.
    *   Verifica se o caractere atual (`*psVar1`) é nulo (`0x0000`).
    *   Se nulo: **interrompe** o loop (`break`).
    *   Avança o ponteiro `psVar1` para o próximo `short` (`psVar1 + 1`).
    *   Continua enquanto `iVar2 != 0`.
4.  **Pós-Loop - Cálculo do Resultado:**
    *   **Caso 1: Terminador Nulo Encontrado (`*psVar1 == 0`):**
        *   Calcula a diferença de endereços: `(psVar1 - param_1)`.
        *   Como são ponteiros `short*`, a aritmética de ponteiros em C daria a contagem de elementos. No assembly/descompilado bruto, a subtração resulta em **bytes**.
        *   Aplica *shift right* 1 bit (`>> 1`), equivalente a divisão por 2, convertendo offset em bytes para **contagem de caracteres `short`**.
        *   Retorna essa contagem.
    *   **Caso 2: Limite Atingido sem Nulo (`*psVar1 != 0`):**
        *   Retorna o valor original do limite `param_2`.

---

## 3. Globais, Estruturas e Offsets
*   **Nenhuma variável global acessada.**
*   **Nenhuma estrutura (struct) acessada.**
*   **Offsets:** A função opera puramente sobre aritmética de ponteiros locais. O `>> 1` indica tamanho do elemento = **2 bytes** (compatível com `short`, `wchar_t`, `uint16_t`).

---

## 4. Chamadas Importantes (Calls)
*   **Nenhuma chamada de função externa (`CALL`) identificada.** Função *leaf* (folha), puramente computacional.

---

## 5. Pseudocódigo Limpo (C Anotado)

```c
/**
 * Calcula o comprimento de uma string wide (16-bit) com limite máximo.
 * Comportamento idêntico a wcsnlen (C11/POSIX).
 *
 * @param str      Ponteiro para a string wide (short/wchar_t*).
 * @param maxlen   Número máximo de caracteres a examinar.
 * @return         Comprimento da string (em caracteres) se terminador nulo encontrado
 *                 dentro do limite; caso contrário, retorna maxlen.
 */
int StrLenLimitedW(const short *str, int maxlen)
{
    const short *current = str;
    int remaining = maxlen;

    // Varredura limitada
    if (remaining != 0) {
        do {
            remaining--;
            if (*current == 0) {
                break; // Terminador nulo encontrado
            }
            current++;
        } while (remaining != 0);
    }

    // Cálculo do resultado
    if (*current == 0) {
        // (current - str) resulta em diferença de bytes no asm bruto.
        // Shift right 1 (divisão por 2) converte bytes -> contagem de shorts.
        return (int)((char *)current - (char *)str) >> 1; 
    }

    // Limite atingido sem encontrar terminador
    return maxlen;
}
```

---

## 6. Observações e Inferências
*   **(inferência) Tipo de String:** O uso de `short *` e deslocamento `>> 1` (divisão por 2) confirma fortemente strings **UTF-16 / UCS-2 / "Wide"** (comum em Blitz3D para Unicode).
*   **(inferência) Compatibilidade:** Semântica idêntica à função padrão `wcsnlen` (wide-character string length, bounded).
*   **Otimização:** O compilador gerou um `do-while` com pré-decremento do contador, típico de otimização `-O2`/`-Os` para loops de contagem regressiva.
*   **Segurança:** Função segura contra buffer overrun *de leitura*, pois respeita estritamente `maxlen`.