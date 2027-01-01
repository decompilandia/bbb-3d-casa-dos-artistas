# Relatório de Análise: `FUN_100bce38`

## 1. Informações Gerais
*   **Endereço:** `0x100BCE38`
*   **Convenção de Chamada:** `__cdecl` (padrão Ghidra x86, parâmetros na pilha, limpeza pelo chamador)
*   **Nome Provável:** `CheckPNGSignature` / `ValidatePNGHeader` / `MemCmpPartialPNG` (inferência)
*   **Propósito:** Verifica se um buffer de memória contém a assinatura mágica (magic bytes) de um arquivo PNG (`89 50 4E 47 0D 0A 1A 0A`), permitindo comparação parcial a partir de um offset específico.

---

## 2. Assinatura e Parâmetros

| Registrador/Pilha | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` (ptr) | `buffer` | Ponteiro para o buffer de dados a ser verificado. |
| `param_2` | `uint` | `offset` | Offset inicial (em bytes) dentro do buffer onde a comparação deve começar. |
| `param_3` | `uint` | `length` / `maxBytes` | Número de bytes a comparar a partir do `offset` (limitado ao tamanho restante da assinatura). |

**Retorno:** `int` (Resultado do `memcmp`: `0` se igual, `< 0` ou `> 0` se diferente). Retorna `0` se parâmetros inválidos (fora dos limites da assinatura).

---

## 3. Análise Passo a Passo

1.  **Inicialização da Assinatura PNG (Stack):**
    *   Reserva 8 bytes na pilha (`local_c`, `local_8`).
    *   Carrega a assinatura padrão PNG em *little-endian*:
        *   `local_c` = `0x474E5089` → Bytes: `89 50 4E 47` (`‰PNG`)
        *   `local_8` = `0x0A1A0A0D` → Bytes: `0D 0A 1A 0A` (`\r\n\x1A\n`)
    *   Assinatura completa esperada: `89 50 4E 47 0D 0A 1A 0A`.

2.  **Validação de Parâmetros (`if` complexo):**
    *   Condição para prosseguir: `((8 < param_3) || (param_3 != 0)) && (param_2 < 8)`.
    *   **Lógica efetiva (inferência):** Permite a execução se:
        1.  `offset` (`param_2`) for **menor que 8** (início dentro da assinatura).
        2.  `length` (`param_3`) for **diferente de 0** (há bytes para checar). *Nota: A checagem `8 < param_3` parece redundante ou destinada a tratar `length` grande, mas o bloco `if` interno limita o tamanho copiado.*
    *   Se falhar (offset >= 8 ou length == 0): Retorna `0` imediatamente (sucesso/falso positivo ou "nada a comparar").

3.  **Ajuste do Tamanho da Comparação (`_Size`):**
    *   Inicial: `_Size = 8` (tamanho total da assinatura).
    *   Se `param_3 != 0`: `_Size = param_3` (usa o length passado).
    *   **Proteção de Limite:** Se `param_2 + _Size > 8`, trunca `_Size = 8 - param_2`.
    *   Garante que a leitura não ultrapasse os 8 bytes da assinatura na pilha.

4.  **Comparação de Memória (`_memcmp`):**
    *   Compara `_Size` bytes.
    *   **Origem 1:** `buffer + offset` (`param_1 + param_2`).
    *   **Origem 2:** `&local_c + offset` (Endereço da assinatura na pilha + `param_2`).
    *   Retorna o resultado bruto do `memcmp`.

---

## 4. Globais, Estruturas e Offsets

*   **Nenhuma variável global acessada diretamente.**
*   **Estrutura Local (Pilha):** Assinatura PNG de 8 bytes (`PNG_SIGNATURE`).
    *   Offset `+0`: `0x89`
    *   Offset `+1`: `0x50` ('P')
    *   Offset `+2`: `0x4E` ('N')
    *   Offset `+3`: `0x47` ('G')
    *   Offset `+4`: `0x0D` (\r)
    *   Offset `+5`: `0x0A` (\n)
    *   Offset `+6`: `0x1A` (EOF/Substitute)
    *   Offset `+7`: `0x0A` (\n)

---

## 5. Chamadas Importantes

| Endereço | Função | Propósito |
| :--- | :--- | :--- |
| `FUN_100xxxxx` (Import) | **`_memcmp`** | Comparação binária segura (CRT). Essencial para validação do header. |

---

## 6. Pseudocódigo Limpo (C)

```c
#include <string.h>
#include <stdint.h>

/**
 * Verifica se 'buffer' contém a assinatura PNG a partir de 'offset'.
 * 
 * @param buffer   Ponteiro para dados de entrada.
 * @param offset   Offset inicial (0-7) dentro da assinatura PNG.
 * @param length   Quantidade de bytes a comparar (limitado a 8 - offset).
 * @return         0 se os bytes conferem (ou params inválidos), != 0 se diferem (memcmp).
 * 
 * @note Comportamento estranho: retorna 0 (sucesso) se offset >= 8 ou length == 0.
 *       Provavelmente usado para pular validação se já passou do header.
 */
int CheckPNGSignature(const void* buffer, uint32_t offset, uint32_t length)
{
    // Assinatura PNG padrão (Little Endian na pilha x86)
    // 89 50 4E 47 0D 0A 1A 0A
    const uint32_t sig_part1 = 0x474E5089; // "PNG\x89" invertido
    const uint32_t sig_part2 = 0x0A1A0A0D; // "\n\x1A\n\r" invertido
    // Equivalente a: const uint8_t png_sig[8] = {0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A};

    // Validação de limites: offset deve ser < 8 e length > 0
    // (inferência: condição original ((8 < length) || (length != 0)) && (offset < 8) simplifica para:)
    if (offset >= 8 || length == 0) {
        return 0; // Semelhança forçada / Nada a verificar
    }

    // Calcula tamanho real da comparação sem estourar a assinatura (8 bytes)
    uint32_t cmp_size = length;
    if (offset + cmp_size > 8) {
        cmp_size = 8 - offset;
    }

    // Compara buffer[offset ... offset+cmp_size] com png_sig[offset ... offset+cmp_size]
    return memcmp(
        (const uint8_t*)buffer + offset,
        (const uint8_t*)&sig_part1 + offset, // Aponta para início da struct local
        cmp_size
    );
}
```

---

## 7. Observações Finais (Inferências)

1.  **Uso Provável:** Função auxiliar no carregamento de texturas/assets (Blitz3D suporta PNG). Provavelmente chamada após ler os primeiros bytes de um arquivo ou stream para confirmar formato antes de delegar ao decoder.
2.  **Bug/Lógica Estranha:** O retorno `0` para `offset >= 8` ou `length == 0` faz a função reportar "sucesso" (bytes iguais) quando na verdade **não houve comparação**. O chamador deve garantir `offset < 8` e `length > 0` para validação real.
3.  **Otimização:** O compilador inlinou a constante da assinatura como dois `DWORD` imediatos (`mov [ebp-0xC], 0x474E5089` etc.) em vez de ler de `.rdata`.
4.  **Endianness:** Os valores hexadecimais (`0x474E5089`, `0x0A1A0A0D`) confirmam arquitetura **Little Endian** (x86), onde o byte menos significativo (`0x89`) fica no endereço mais baixo.