## Relatório de Análise: `FUN_10084cef`

### 1. Nome Provável
**`CheckBitsClearFromIndex`** / **`IsBitRangeEmpty`** (inferência)
*Verifica se um bit específico está limpo (0) e se todos os "words" (inteiros de 32 bits) subsequentes no array (até o índice 2) também são zero.*

---

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `uint32_t *` | `bitArray` | Ponteiro para a base de um array de inteiros de 32 bits (bitmap/flags). |
| `param_2` | `int` | `bitIndex` | Índice global do bit a ser testado (0 a N). |

---

### 3. Passo a Passo (Lógica)

1.  **Calcular Word e Bit Interno:**
    *   `wordIndex = bitIndex / 32` (divisão inteira por `0x20`).
    *   `bitPos = bitIndex % 32` (resto da divisão por `0x20`).
2.  **Teste do Bit Alvo (Word Atual):**
    *   Cria uma máscara com **apenas o bit `bitPos` setado**: `mask = 1 << (31 - bitPos)`.
        *   *Nota: A ordem dos bits é **Big-Endian dentro do word** (bit 0 = MSB / bit 31 = LSB).*
    *   Verifica se `(bitArray[wordIndex] & mask) != 0`.
    *   **Se TRUE (bit está setado):** Retorna `0` (Falha/Não está vazio).
3.  **Verificação dos Words Subsequentes (Limpeza Total):**
    *   Inicia `i = wordIndex + 1`.
    *   Loop enquanto `i < 3` (ou seja, verifica índices `wordIndex+1` e `wordIndex+2`, se existirem dentro dos 3 primeiros words).
    *   Se `bitArray[i] != 0` para qualquer `i` nesse range: Retorna `0` (Falha/Existe lixo nos words seguintes).
4.  **Sucesso:**
    *   Se o bit alvo é 0 **E** todos os words seguintes (até o índice 2) são 0: Retorna `1` (Sucesso/Região limpa).

---

### 4. Globais / Estruturas (Offsets)

| Expressão | Offset (Bytes) | Descrição |
| :--- | :--- | :--- |
| `param_1 + (param_2 / 32) * 4` | `wordIndex * 4` | Acesso ao word base que contém o bit alvo. |
| `param_1 + 4` | `+4` | Segundo word do array (índice 1). |
| `param_1 + 8` | `+8` | Terceiro word do array (índice 2). |
| **Tamanho Mínimo do Array** | **12 bytes (3 x uint32)** | A função assume que existem pelo menos 3 words válidos a partir de `param_1`. |

---

### 5. Chamadas Importantes
*Nenhuma. Função puramente aritmética/lógica (leaf function).*

---

### 6. Pseudocódigo Limpo (C)

```c
/**
 * Verifica se um bit específico está limpo (0) e se todos os words subsequentes
 * (até o índice 2 do array) também são zero.
 * 
 * Convenção de bits: Big-Endian dentro do word (bit 0 = 0x80000000, bit 31 = 0x00000001).
 * Limite hardcoded: Verifica apenas até o 3º word (índice 2).
 * 
 * @param bitArray Ponteiro para array de uint32_t (mínimo 3 elementos).
 * @param bitIndex Índice global do bit (0 a 95 para array de 3 words).
 * @return 1 se bit alvo == 0 E words seguintes == 0; 0 caso contrário.
 */
int CheckBitsClearFromIndex(uint32_t *bitArray, int bitIndex)
{
    // 1. Localiza word e posição do bit (Big Endian: bit 0 é MSB)
    int wordIndex = bitIndex / 32;          // param_2 / 0x20
    int bitPos    = bitIndex % 32;          // param_2 % 0x20
    
    // Máscara: 1 << (31 - bitPos). Ex: bitPos=0 -> 0x80000000; bitPos=31 -> 0x00000001
    uint32_t mask = 1u << (31 - bitPos);

    // 2. Testa o bit alvo no word correspondente
    if ((bitArray[wordIndex] & mask) != 0) {
        return 0; // Bit está setado (sujo)
    }

    // 3. Verifica se words seguintes (wordIndex+1 até índice 2) são zero
    // Loop original: for (i = wordIndex + 1; i < 3; i++)
    for (int i = wordIndex + 1; i < 3; i++) {
        if (bitArray[i] != 0) {
            return 0; // Lixo encontrado em word superior
        }
    }

    // 4. Região limpa
    return 1;
}
```

---

### 7. Observações Finais (Inferências)

*   **Arquitetura de Dados:** Provavelmente um **bitmap de 96 bits (3 x 32 bits)** usado para alocação de recursos, slots de entidades, ou flags de estado globais do jogo (inferência).
*   **Semântica do Retorno:**
    *   `1` (True): "Pode usar / Slot livre / Área limpa".
    *   `0` (False): "Ocupado / Sujo / Não pode usar".
*   **Hardcoding:** O limite `3` (índices 0, 1, 2) está queimado no código (`iVar2 < 3`). Se o array for maior que 96 bits, bits além do índice 95 **não são verificados** nos words subsequentes (inferência de limitação/bug potencial).
*   **Endianness dos Bits:** A máscara `~(-1 << (31 - bitPos))` prova que o bit 0 é o **Most Significant Bit (MSB)**. Isso é comum em engines Blitz3D/BlitzMax ou formatos de rede/arquivo Big Endian.