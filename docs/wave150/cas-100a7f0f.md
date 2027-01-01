## Relatório de Análise: `FUN_100a7f0f`

### 1. Nome Provável
**`CheckBitsClearFromIndex`** ou **`IsBitRangeEmpty`** (inferência)
*Verifica se um range de bits (do índice `param_2` até o final do array de 3 DWORDs) está zerado.*

---

### 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` (ponteiro) | Endereço base de um array de **3 `DWORD`s (96 bits)** atuando como um *bitset* (inferência). |
| `param_2` | `int` | Índice do bit inicial (0 a 95) a partir do qual a verificação deve ocorrer (inferência). |

---

### 3. Passo a Passo (Lógica Interna)

1.  **Cálculo do Índice do DWORD (`dword_idx`):**
    *   `dword_idx = param_2 / 32` (divisão inteira por `0x20`).
    *   Identifica qual dos 3 `DWORDs` (índices 0, 1 ou 2) contém o bit inicial.

2.  **Cálculo da Posição do Bit (`bit_pos`):**
    *   `bit_pos = param_2 % 32` (resto da divisão por `0x20`).
    *   Identifica a posição (0-31) dentro do `DWORD` alvo.

3.  **Construção da Máscara "Bits Inferiores" (`lower_mask`):**
    *   `shift = 31 - bit_pos` (calculado como `0x1fU - (char)(param_2 % 0x20) & 0x1f`).
    *   `lower_mask = ~(-1 << shift)`.
    *   **Resultado:** Uma máscara com bits `1` da posição 0 até `bit_pos - 1` (bits *abaixo* do bit alvo) e `0` a partir do `bit_pos` em diante.
    *   *Exemplo:* Se `bit_pos = 5`, `shift = 26`. `-1 << 26` = `0xFC000000`. `~` = `0x03FFFFFF` (bits 0-25 setados).

4.  **Verificação do Primeiro DWORD (Parcial):**
    *   Lê `array[dword_idx]`.
    *   Aplica `& lower_mask`: isola apenas os bits *anteriores* ao `param_2` neste `DWORD`.
    *   **Se resultado != 0:** Existe bit setado "atrás" do índice inicial dentro do mesmo `DWORD` -> **Retorna 0 (Falso)**.

5.  **Verificação dos DWORDs Subsequentes (Completos):**
    *   Inicia `i = dword_idx + 1`.
    *   Loop enquanto `i < 3` (índices válidos: 0, 1, 2).
    *   Verifica se `array[i] != 0`.
    *   **Se qualquer um != 0:** Existe bit setado nos `DWORDs` seguintes -> **Retorna 0 (Falso)**.

6.  **Sucesso:**
    *   Se passou nas duas verificações, nenhum bit está setado a partir de `param_2` até o bit 95.
    *   **Retorna 1 (Verdadeiro)**.

---

### 4. Globais / Estruturas (Offsets)

Nenhuma global acessada diretamente. A função opera sobre uma estrutura de dados passada por ponteiro (`param_1`).

**Estrutura Inferida: `BitSet96` (ou `BitArray3`)**
```c
// Tamanho: 12 bytes (0xC)
struct BitSet96 {
    uint32_t dwords[3]; // Offsets: +0x0, +0x4, +0x8
    // Total: 96 bits (índices 0 a 95)
};
```
*   **Offset `+0x0`**: `dwords[0]` (Bits 0-31)
*   **Offset `+0x4`**: `dwords[1]` (Bits 32-63)
*   **Offset `+0x8`**: `dwords[2]` (Bits 64-95)

---

### 5. Chamadas Importantes
**Nenhuma.** Função *leaf* (apenas aritmética de ponteiros, bitwise e controle de fluxo).

---

### 6. Pseudocódigo Limpo (C)

```c
#include <stdint.h>
#include <stdbool.h>

/**
 * Verifica se todos os bits a partir de 'start_bit' (inclusive) até o final 
 * do bitset de 96 bits (3 DWORDs) estão zerados (limpos).
 * 
 * @param bitset Ponteiro para array de 3 uint32_t (96 bits).
 * @param start_bit Índice do bit inicial (0-95).
 * @return true (1) se range vazio, false (0) se algum bit setado.
 */
bool CheckBitsClearFromIndex(const uint32_t *bitset, int start_bit)
{
    // Validação implícita: assume start_bit < 96.
    
    int dword_idx = start_bit / 32;        // 0, 1 ou 2
    int bit_pos   = start_bit % 32;        // 0 a 31

    // 1. Máscara para bits ABAIXO de 'bit_pos' (0 a bit_pos-1).
    //    Queremos garantir que ESTES bits estão limpos no DWORD atual,
    //    pois a verificação começa EM 'start_bit'.
    //    shift = 31 - bit_pos.
    //    lower_mask = (1 << (31 - bit_pos)) - 1  ==  ~(-1 << (31 - bit_pos))
    uint32_t lower_mask = ~(-1 << (31 - bit_pos));

    // Verifica bits "anteriores" ao start_bit dentro do mesmo DWORD.
    // Se houver lixo nos bits baixos, falha.
    if ((bitset[dword_idx] & lower_mask) != 0) {
        return false;
    }

    // 2. Verifica DWORDs seguintes (dword_idx + 1 até 2) completamente.
    //    Devem ser estritamente zero.
    for (int i = dword_idx + 1; i < 3; i++) {
        if (bitset[i] != 0) {
            return false;
        }
    }

    // Range [start_bit, 95] está limpo.
    return true;
}
```

---

### 7. Observações Finais (Inferências)

1.  **Sentido dos Bits (Endianness Lógico):** A máscara `~(-1 << (31 - bit_pos))` indica que o **bit 31 é o "primeiro" (menos significativo logicamente)** e o bit 0 é o "último" dentro do `DWORD`. Ou seja, o índice global `0` mapeia para o bit 31 do `dwords[0]`, e o índice `95` mapeia para o bit 0 do `dwords[2]`. (Inferência forte baseada na matemática da máscara).
2.  **Tamanho Fixo:** O loop fixo `i < 3` hardcoda o tamanho do bitset em 3 `DWORDs` (96 bits).
3.  **Semântica:** A função **não** verifica se o bit `start_bit` em si está setado; ela verifica se os bits *estritamente anteriores* (índices menores) no mesmo `DWORD` e *todos* os bits nos `DWORDs` seguintes estão zerados. Isso sugere uso para **alocação de slots livres contíguos no final** ou **validação de "cauda vazia"**.