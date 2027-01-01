## Relatório de Análise: Função de Leitura de Bitstream (Blitz3D/BBB3D)

### 1. Identificação e Assinatura
| Item | Detalhe |
| :--- | :--- |
| **Nome Original** | `FUN_100da01f` |
| **Nome Provável** | `BitStream_ReadBits` / `ReadBits` / `GetBits` (inferência) |
| **Endereço** | `0x100DA01F` |
| **Convenção de Chamada** | `__cdecl` (padrão Blitz3D/BBB) |
| **Retorno** | `uint` (bits lidos, alinhados à direita) |
| **Parâmetro** | `byte param_1` → **`numBits`**: Quantidade de bits a ler (1-32). |

---

### 2. Variáveis Globais / Estado do Bitstream (Offsets)
A função opera sobre um estado global (provavelmente uma struct `BitStream` ou variáveis estáticas do módulo).

| Endereço | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_1013ca6c` | `uint *` | `g_bitstream_ptr` / `current_dword_ptr` | Ponteiro para o **DWORD atual** sendo consumido no buffer de entrada. |
| `DAT_1013ca70` | `byte` / `int` | `g_bits_remaining` / `bits_left_in_dword` | Quantidade de bits **válidos restantes** no DWORD apontado por `g_bitstream_ptr` (0 a 32). |

> **Nota:** `DAT_1013ca70` é comparado com `param_1` (byte) e recebe `' '` (0x20 = 32) menos `param_1`. Isso confirma que ele armazena a contagem de bits disponíveis no registrador/buffer atual (max 32).

---

### 3. Análise Passo a Passo (Lógica do Algoritmo)

A função implementa um **leitor de bits "Little Endian" (LSB first)** com buffer de 32 bits (DWORD).

#### Caminho A: *Refill Necessário* (`bits_restantes < numBits`)
1.  **Lê o DWORD atual:** `uVar1 = *ptr`.
2.  **Calcula déficit:** `bits_faltando = numBits - bits_restantes`.
3.  **Avança buffer:** `ptr++` (aponta para o próximo DWORD no stream).
4.  **Busca bits do próximo DWORD:**
    *   Máscara para pegar os `bits_faltando` bits menos significativos do *novo* DWORD: `(1 << bits_faltando) - 1`.
    *   Shift para posicioná-los acima dos bits já lidos: `<< bits_restantes`.
    *   Combina com `uVar1` (OR).
5.  **Atualiza estado:**
    *   `bits_restantes = 32 - bits_faltando` (o novo DWORD tem 32 bits, consumimos `bits_faltando`).
    *   Descarrega bits consumidos do novo DWORD: `*ptr >>= bits_faltando`.

#### Caminho B: *Suficiente no Buffer Atual* (`bits_restantes >= numBits`)
1.  **Extrai bits:** Máscara `(1 << numBits) - 1` aplicada sobre `*ptr` (pega LSBs).
2.  **Descarrega bits consumidos:** `*ptr >>= numBits`.
3.  **Atualiza contador:** `bits_restantes -= numBits`.

#### Retorno
Retorna `uVar1` contendo os `numBits` lidos, alinhados à direita (LSB = bit 0 do stream).

---

### 4. Chamadas Importantes / Dependências
*   **Nenhuma chamada externa** (`CALL`): Função *leaf* (folha), puramente aritmética/ponteiros.
*   **Intrínsecos:** Operações de shift (`<<`, `>>`), máscara bit-a-bit (`&`, `|`).
*   **Acesso Memória:** Leitura/Escrita volátil nos globais `DAT_1013ca6c` e `DAT_1013ca70`.

---

### 5. Pseudocódigo Limpo (C Anotado)

```c
// Estado Global do Bitstream (provavelmente em .bss ou struct estática)
uint32_t *g_bitstream_ptr;      // DAT_1013ca6c: Ponteiro para DWORD atual do buffer
uint8_t   g_bits_remaining;     // DAT_1013ca70: Bits válidos restantes no DWORD atual (0-32)

/**
 * Lê 'numBits' bits do stream (LSB first).
 * Assume: 1 <= numBits <= 32.
 * Retorna: Bits lidos alinhados à direita (bit 0 = primeiro bit lido do stream).
 */
uint32_t BitStream_ReadBits(uint8_t numBits)
{
    uint32_t result;
    uint32_t current_dword;
    uint8_t  bits_available = g_bits_remaining;

    // --- Caminho Precisa Recarregar (Cross-DWORD) ---
    if (bits_available < numBits)
    {
        // 1. Pega o que resta no DWORD atual
        current_dword = *g_bitstream_ptr;
        
        // 2. Quantos bits faltam do próximo DWORD
        uint8_t bits_needed = numBits - bits_available;
        
        // 3. Avança para o próximo DWORD no buffer
        g_bitstream_ptr++;
        
        // 4. Pega os 'bits_needed' LSBs do NOVO DWORD e posiciona acima dos bits antigos
        //    Máscara: (1 << bits_needed) - 1  -> ex: 3 bits -> 0b111
        //    Shift: << bits_available
        uint32_t next_dword = *g_bitstream_ptr;
        uint32_t high_bits = (next_dword & ((1u << bits_needed) - 1u)) << bits_available;
        
        result = current_dword | high_bits;

        // 5. Atualiza estado global para o NOVO DWORD (já consumimos 'bits_needed' dele)
        g_bits_remaining = 32 - bits_needed;      // ' ' (0x20) == 32
        *g_bitstream_ptr = next_dword >> bits_needed; // Descarrega bits consumidos
    }
    // --- Caminho Rápido (Tudo no DWORD Atual) ---
    else
    {
        current_dword = *g_bitstream_ptr;
        
        // Extrai 'numBits' LSBs
        result = current_dword & ((1u << numBits) - 1u);
        
        // Descarrega bits consumidos
        *g_bitstream_ptr = current_dword >> numBits;
        
        // Atualiza contador
        g_bits_remaining = bits_available - numBits;
    }

    return result;
}
```

---

### 6. Observações de Engenharia Reversa (Inferências)

1.  **Endianness do Bitstream:** **Little-Endian (LSB First)**.
    *   O primeiro bit lido do stream torna-se o bit 0 (LSB) do retorno.
    *   O buffer DWORD é consumido da direita para a esquerda (`>>=`).
    *   Ao cruzar DWORDs, os bits do *próximo* DWORD (mais significativos no stream) vão para bits mais altos do resultado (`<< bits_available`).
2.  **Alinhamento:** Não há alinhamento forçado a byte/word. Lê quantidade arbitrária (1-32).
3.  **Segurança:** **Não há verificação de fim de buffer (EOF)**. Assume-se que o chamador garante bits suficientes ou que há padding/sentinela no final do buffer.
4.  **Otimização:** O uso de `' '` (0x20) em vez de `32` é truque de compilador (Blitz3D/BBB costuma usar literais de char para constantes pequenas em codegen x86 para economizar bytes de instrução `mov imm8` vs `mov imm32`).
5.  **Estrutura de Dados:** `DAT_1013ca6c` e `DAT_1013ca70` são quase certamente campos adjacentes de uma struct `BitStream` global ou variáveis estáticas do módulo de descompactação/decodificação (ex: Huffman, LZ, rede).
6.  **Contexto BBB3D/Casa dos Artistas:** Provavelmente usado no loader de assets (texturas, modelos, scripts) ou no sistema de rede/demo playback para ler streams compactados.