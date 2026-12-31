## Relatório de Análise: `FUN_100edd10`

### 1. Nome Provável
**`DecodeHuffmanRLE_And_ExpandRGB`** (inferência)
*   A função realiza duas etapas principais: decodificação de um fluxo de bits estilo Huffman/RLE (com saltos baseados em comprimento de código) para gerar índices/flags, seguida de uma expansão final onde lê componentes de cor (provavelmente 6 bits cada para R, G, B) de um bitstream para um buffer de saída.

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` | `ctx` | Ponteiro para estrutura de contexto global do decodificador (contém estado do bitstream nos offsets `0x4868` e `0x486c`). |
| `param_2` | `undefined4 *` | `hdr` | Cabeçalho/Descritor da tabela de códigos. `hdr[0]`=ptr para tabela de códigos (short*), `hdr[1]`=flag modo (1=single, >1=dual), `hdr[2]`=contagem inicial, `hdr[3]`=contagem total de símbolos (`num_symbols`). |
| `param_3` | `int *` | `tmp_buffer` | Buffer temporário (tamanho `num_symbols`) para armazenar flags/índices decodificados na primeira passada. |
| `param_4` | `uint *` | `out_rgb` | Buffer de saída para cores RGB expandidas (3 `uint` por símbolo ativo: R, G, B). |

---

### 3. Globais / Estruturas (Offsets)

#### Estrutura de Contexto (`ctx` / `param_1`)
| Offset | Tipo | Nome | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x4868` | `int` | `bit_pos` | Posição atual do bit dentro do byte (0-7). |
| `+0x486c` | `undefined1 *` | `bit_ptr` | Ponteiro para byte atual no stream de bits comprimido. |

#### Tabela de Códigos (`hdr[0]` / `psVar6`)
*   Array de `short` (16 bits).
*   **Formato por entrada:** `[code_len]` seguido por `(1 << code_len)` *padding/entries?* (o código avança `psVar6 += (1 << code_len) * 2` bytes).
*   Se `code_len == 0`: símbolo especial (provavelmente "fim de bloco" ou "zero run").

#### Buffer Global Temporário (`DAT_10154e50`)
*   Endereço fixo `0x10154e50`.
*   Usado como buffer intermediário (`piVar16`) na segunda passada para armazenar flags de "cor sólida" vs "cor do stream".

---

### 4. Passo a Passo (Algoritmo)

#### Fase 0: Inicialização
1.  Lê `num_symbols = hdr[3]`.
2.  Calcula `total_codes_dual = num_symbols << (hdr[1] - 1)`. Se `hdr[1]==1`, `total_codes_dual == num_symbols`. Se `hdr[1]>1`, dobra a contagem.
3.  `initial_count = hdr[2]`.

#### Fase 1: Decodificação Primária (Geração de Flags/Índices em `tmp_buffer`)
*   **Objetivo:** Popular `tmp_buffer` com `num_symbols` inteiros (0 ou >0).
*   **Loop Principal:** Itera `total_codes_dual` vezes (ou `num_symbols` se modo single).
*   **Leitura do Código:**
    *   Lê `code_len = *code_table_ptr`.
    *   Se `code_len == 0`: Escreve `0` no buffer.
    *   Senão: Lê `code_len` bits do bitstream (`ctx`) -> `val`.
    *   Escreve `val` (cast para `char`/signed byte) no buffer.
    *   Avança `code_table_ptr` por `(1 << code_len) * 2` bytes (pula entradas da tabela/árvore).
*   **Modo Dual (`hdr[1] > 1`):**
    *   Escreve **dois** valores por iteração (lendo o stream duas vezes com o mesmo `code_len`).
    *   Após o loop principal, processa `num_symbols - initial_count` símbolos restantes lendo um código e duplicando o resultado (escreve `val` duas vezes).
*   **Modo Single (`hdr[1] == 1`):**
    *   Escreve um valor por iteração.
*   **Passada Final (Comum):**
    *   Itera `num_symbols` vezes sobre `tmp_buffer`.
    *   Se `tmp_buffer[i] != 0`: Lê **2 bits** do stream -> `flag` (0 a 3). Escreve `flag` no buffer global `DAT_10154e50`.
    *   Se `tmp_buffer[i] == 0`: Não consome bits, não escreve no buffer global (ou pula).

#### Fase 2: Expansão RGB (Escrita em `out_rgb`)
*   **Estado:** `piVar16` aponta para `DAT_10154e50` (flags da fase anterior). `param_3` aponta para `tmp_buffer` (contadores/flags originais). `iVar17` = `total_codes_dual` (contador de símbolos de saída).
*   **Loop:** Enquanto `iVar17 > 0`:
    1.  `cnt = *tmp_buffer++`; `iVar17--`.
    2.  Se `cnt == 0`: Continua (pula símbolo, não escreve RGB).
    3.  Se `cnt != 0`:
        *   `flag = *global_flag_buffer++`.
        *   **Caso `flag == 0`:** Lê **3 componentes de 6 bits** (R, G, B) do stream. Escreve em `out_rgb[0], [1], [2]`.
        *   **Caso `flag == 1`:** Lê **1 componente de 6 bits** (provavelmente Grayscale/Índice). Escreve o mesmo valor em `out_rgb[0], [1], [2]`. (Inferência: Cor sólida).
        *   **Caso `flag == 2`:** Lê **1 componente de 6 bits**. Escreve em `out_rgb[0]` e `out_rgb[1]`. `out_rgb[2]` recebe o mesmo valor (ou lê de novo? Código mostra `param_4[1] = uVar14` logo após `*param_4 = uVar14`).
        *   **Caso `flag >= 3` (default/3):** Lê **1 componente de 6 bits** -> `out_rgb[0]`. Lê **outro componente de 6 bits** -> `out_rgb[1]`. Lê **terceiro componente de 6 bits** -> `out_rgb[2]`.
        *   Avança `out_rgb += 3`.

---

### 5. Chamadas Importantes / Rotinas de Bitstream
Não há chamadas de função externas (`CALL`). A leitura de bits é **inline** (open-coded) repetidamente:
```c
// Padrão genérico: Ler N bits
puVar9 = ctx->bit_ptr;
bit_pos = ctx->bit_pos;
// Carrega até 3 bytes (24 bits) para segurança
uVar2 = puVar9[0]; uVar3 = puVar9[1]; uVar4 = puVar9[2]; 
new_bit_pos = bit_pos + N;
ctx->bit_pos = new_bit_pos & 7;
ctx->bit_ptr = puVar9 + (new_bit_pos >> 3);
// Extrai bits (big-endian bit order dentro do little-endian byte order? Ver CONCAT)
val = ( (uVar2 | uVar3<<8 | uVar4<<16) << bit_pos ) >> (32 - N); // Lógica aproximada do CONCAT/SHR
```
*   **Offsets de Estado:** `ctx+0x4868` (bit_pos), `ctx+0x486c` (bit_ptr).
*   **Tamanhos de Leitura Variáveis:** `code_len` (1-24?), `2 bits` (flags), `6 bits` (componentes RGB).

---

### 6. Pseudocódigo Limpo (C Style)

```c
// ------------------------------------------------------------
// Estruturas Inferidas
// ------------------------------------------------------------
typedef struct {
    // ... outros campos ...
    int bit_pos;          // Offset 0x4868: Posição do bit (0-7)
    uint8_t *bit_ptr;     // Offset 0x486c: Ponteiro do stream de bits
} BitstreamContext;

typedef struct {
    uint16_t *code_table; // hdr[0]
    int mode_flag;        // hdr[1]: 1=Single, >1=Dual
    int initial_count;    // hdr[2]
    int num_symbols;      // hdr[3]
} CodeHeader;

// Buffer global temporário (Inferência: endereço fixo 0x10154E50)
extern int g_temp_flags[/* MAX_SYMBOLS */]; 

// ------------------------------------------------------------
// Helpers de Bitstream (Inferidos do padrão inline)
// ------------------------------------------------------------
static inline uint32_t ReadBits(BitstreamContext *ctx, int n_bits) {
    uint8_t *p = ctx->bit_ptr;
    int pos = ctx->bit_pos;
    
    // Carrega 24 bits (3 bytes) para cobrir leituras de até 16-24 bits cross-byte
    // Ordem: p[0] = MSB do primeiro byte? O código usa CONCAT11(p[0], p[1]) << pos ...
    // Isso sugere Little Endian byte order, mas bits consumidos MSB-first dentro do word.
    uint32_t window = (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16);
    
    uint32_t val = (window << pos) >> (32 - n_bits); // Ajuste exato depende de 32 vs 24 bits no shift original
    
    pos += n_bits;
    ctx->bit_ptr = p + (pos >> 3);
    ctx->bit_pos = pos & 7;
    return val;
}

// ------------------------------------------------------------
// Função Principal
// ------------------------------------------------------------
void DecodeHuffmanRLE_And_ExpandRGB(BitstreamContext *ctx, CodeHeader *hdr, int *tmp_buffer, uint32_t *out_rgb) {
    uint16_t *code_ptr = hdr->code_table;
    int num_symbols = hdr->num_symbols;
    int mode = hdr->mode_flag;
    int initial_count = hdr->initial_count;
    
    // Contagem total de códigos a processar na Fase 1
    int total_codes = (mode == 1) ? num_symbols : (num_symbols << (mode - 1));
    int codes_processed = 0;

    // ========================================================
    // FASE 1: Decodificação Huffman/RLE -> tmp_buffer
    // ========================================================
    int *tmp_ptr = tmp_buffer;

    if (mode == 1) {
        // --- MODO SINGLE ---
        for (int i = 0; i < num_symbols; i++) {
            uint16_t code_len = *code_ptr;
            int val = 0;
            if (code_len != 0) {
                val = (int8_t)ReadBits(ctx, code_len); // Cast para char (signed 8-bit)
            }
            *tmp_ptr++ = val;
            
            // Avança tabela: pula (1 << code_len) entradas de 2 bytes (short)
            code_ptr += (1 << code_len);
        }
    } else {
        // --- MODO DUAL ---
        // Parte 1: 'initial_count' pares
        for (int i = 0; i < initial_count; i++) {
            uint16_t code_len = *code_ptr;
            int val1 = 0, val2 = 0;
            if (code_len != 0) {
                val1 = (int8_t)ReadBits(ctx, code_len);
                val2 = (int8_t)ReadBits(ctx, code_len); // Mesmo comprimento, lê duas vezes
            }
            *tmp_ptr++ = val1;
            *tmp_ptr++ = val2;
            code_ptr += (1 << code_len);
        }
        
        // Parte 2: Restante (num_symbols - initial_count) símbolos, cada um duplicado
        int remaining = num_symbols - initial_count;
        for (int i = 0; i < remaining; i++) {
            uint16_t code_len = *code_ptr;
            int val = 0;
            if (code_len != 0) {
                val = (int8_t)ReadBits(ctx, code_len);
            }
            *tmp_ptr++ = val;
            *tmp_ptr++ = val; // Duplica
            code_ptr += (1 << code_len);
        }
    }

    // --- Passada de Flags (Comum) ---
    // Lê 2 bits para cada símbolo não-zero no tmp_buffer
    // Escreve flags no buffer global g_temp_flags
    int *flag_dst = g_temp_flags;
    tmp_ptr = tmp_buffer;
    for (int i = 0; i < num_symbols; i++) {
        if (*tmp_ptr++ != 0) {
            *flag_dst++ = ReadBits(ctx, 2); // Flag 0, 1, 2, 3
        }
    }

    // ========================================================
    // FASE 2: Expansão RGB
    // ========================================================
    int *flag_src = g_temp_flags;
    tmp_ptr = tmp_buffer;
    uint32_t *rgb_ptr = out_rgb;
    int symbols_left = total_codes; // Contador total de saídas RGB (num_symbols ou 2*num_symbols)

    while (symbols_left > 0) {
        int cnt = *tmp_ptr++;
        symbols_left--;

        if (cnt == 0) continue; // Símbolo transparente/nulo? Pula escrita RGB.

        int flag = *flag_src++;
        uint32_t c1, c2, c3;

        switch (flag) {
            case 0: // RGB Completo do Stream (3x 6 bits)
                c1 = ReadBits(ctx, 6);
                c2 = ReadBits(ctx, 6);
                c3 = ReadBits(ctx, 6);
                rgb_ptr[0] = c1;
                rgb_ptr[1] = c2;
                rgb_ptr[2] = c3;
                break;

            case 1: // Cor Sólida / Grayscale (1x 6 bits replicado)
                c1 = ReadBits(ctx, 6);
                rgb_ptr[0] = c1;
                rgb_ptr[1] = c1;
                rgb_ptr[2] = c1;
                break;

            case 2: // Dois componentes? (R=G, B=R?) 
                    // Código original: *param_4 = uVar14; param_4[1] = uVar14; ... param_4[2] = uVar14 (próxima leitura)
                    // Na verdade, o código lê 1 vez, escreve em [0] e [1], depois lê de novo para [2].
                c1 = ReadBits(ctx, 6);
                rgb_ptr[0] = c1;
                rgb_ptr[1] = c1;
                c2 = ReadBits(ctx, 6); // Leitura extra para o 3º componente
                rgb_ptr[2] = c2;
                break;

            default: // case 3 e outros: RGB Independente (3x 6 bits) 
                     // Nota: Código faz fallback idêntico a case 0 mas com leituras separadas.
                c1 = ReadBits(ctx, 6);
                c2 = ReadBits(ctx, 6);
                c3 = ReadBits(ctx, 6);
                rgb_ptr[0] = c1;
                rgb_ptr[1] = c2;
                rgb_ptr[2] = c3;
                break;
        }
        rgb_ptr += 3;
    }
}
```

---

### Observações Finais / Inferências Críticas
1.  **Tabela de Códigos (`code_ptr` advance):** O avanço `code_ptr += (1 << code_len)` implica que a tabela é uma **árvore de Huffman achatada** ou **tabela de decodificação direta** onde cada entrada de comprimento `L` ocupa `2^L` slots de `short`. O valor lido (`val`) é o índice/folha.
2.  **Signedness do Valor Decodificado:** O cast para `char` (`(int8_t)`) sugere que os valores da tabela podem ser negativos (ex: deltas assinados) ou apenas índices pequenos (0-127).
3.  **Flag `mode` (hdr[1]):**
    *   `1`: Stream simples (ex: textura 1D, ou canal único).
    *   `2`: Stream duplo (ex: textura 2D processada em scanlines pares/ímpares, ou estéreo, ou RLE duplo). O cálculo `num_symbols << (mode - 1)` suporta `mode=2` (2x), `mode=3` (4x), etc.
4.  **Buffer Global `0x10154E50`:** Conflito potencial de reentrância. Se esta função for chamada recursivamente ou em threads, corrompe estado. Típico de engines single-threaded antigos (Blitz3D).
5.  **Formato Saída RGB:** `uint32_t` por componente (6 bits significativos: 0-63). Provavelmente expandido depois para 8 bits (<< 2) ou 16 bits pelo renderer.
6.  **Leitura de Bits (Endianess):** O uso de `CONCAT11(*puVar9, puVar9[1])` (byte0, byte1) e shift left `<< bit_pos` indica **Little Endian Byte Order, MSB-first Bit Order** (padrão "Bitstream LSB" ou "RFC 1951 DEFLATE style" mas em word de 16/24 bits). O helper `ReadBits` acima aproxima essa lógica.