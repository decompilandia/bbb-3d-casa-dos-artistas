# Relatório de Análise: `FUN_100b3dc5` (Blitz3D - BBB3D/Casa dos Artistas)

## 1. Nome Provável
**`ProcessPixelBuffer`** ou **`ApplyTextureBlit`** (inferência)
*   Função de processamento de buffer de pixels de baixo nível, responsável por cópia, substituição de cor (chroma key), alpha blending e conversão de formato entre superfícies/texturas.

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| `param_1` | `int *` | `surface` | Ponteiro para estrutura de superfície/destino (contém largura, flags, bpp, pitch, etc.). |
| `param_2` | `byte *` | `dest_ptr` | Ponteiro para dados do buffer de destino (write). |
| `param_3` | `int` | `src_key_or_pal` | Ponteiro para cor-chave (chroma key) ou tabela de paleta (leitura em offsets +8, +2, +4, +6). |
| `param_4` | `int` | `repl_color` | Ponteiro para cor de substituição / cor sólida / cor de fundo (leitura em offsets +8, +2, +4, +6, +9). |
| `param_5` | `int` | `blend_factors` | Ponteiro para fatores de blend/alpha (offsets +2, +4, +6, +8). |
| `param_6` | `int` | `remap_table_8bpp` | Tabela de remapeamento de índices (8bpp) ou LUT. |
| `param_7` | `int` | `lut_dest_8bpp` | Lookup table final para saída 8bpp (pós-blend). |
| `param_8` | `int` | `lut_src_8bpp` | Lookup table para fonte 8bpp (pré-blend). |
| `param_9` | `int` | `remap_table_16bpp` | Ponteiro para array de tabelas de remapeamento 16bpp (indexado por byte alto). |
| `param_10` | `int` | `lut_dest_16bpp` | Lookup table final para saída 16bpp. |
| `param_11` | `int` | `lut_src_16bpp` | Lookup table para fonte 16bpp. |
| `param_12` | `byte` | `shift_high_byte` | Valor de shift para indexar byte alto em tabelas 16bpp (geralmente 8). |

## 3. Estruturas e Globais (Offsets de `param_1` - `Surface`)

| Offset | Tipo | Nome | Descrição |
| :--- | :--- | :--- | :--- |
| `+0` | `int` | `width` / `pixel_count` | Largura em pixels ou contagem total de pixels a processar. |
| `+4` | `byte` | `flags` | **Bit 2 (0x4)**: "Dirty/Decrement Counter" flag. **Bits 0-1**: Tipo de operação/formato? |
| `+8` | `char` | `bpp` | Bits por pixel: `1` (1bpp), `2` (2bpp), `4` (4bpp), `8` (8bpp), `16` (0x10, 16bpp). |
| `+9` | `char` | `height` / `rows` | Altura em linhas (usado no decremento final). |
| `+10` (`+A`) | `char` | `counter` | Contador decrementado quando flag 0x4 ativa. |
| `+11` (`+B`) | `byte` | `bytes_per_row` | Calculado: `(bpp * width + 7) >> 3` (pitch em bytes). |

**Estruturas Auxiliares (Offsets de parâmetros):**
*   `param_3` (Chroma Key): `+2` (R/Idx1), `+4` (G/Idx2), `+6` (B/Idx3), `+8` (Valor único 8bpp/1bpp/2bpp/4bpp).
*   `param_4` (Cor Substituição): Mesmos offsets que `param_3`.
*   `param_5` (Fatores Blend): `+2` (Fator R), `+4` (Fator G), `+6` (Fator B), `+8` (Fator Global/Alpha).

## 4. Passo a Passo (Lógica Geral)

1.  **Guarda Inicial & Validação**:
    *   Carrega `width` (`iVar4 = *param_1`).
    *   Verifica se `param_4 != 0` (cor de substituição válida).
    *   Verifica flags: Se flag `0x4` **não** setada **OU** (`flags != 3` E `param_3 != 0`). Se falhar, retorna.

2.  **Dispatch por BPP (`param_1[+8]`)**:
    *   **Caso 0 (1bpp - Monocromático)**: Processa 8 pixels por byte. Loop bit-a-bit (shift 7->0). Substitui bits que batem na `chroma_key` (`param_3+8`) pela `repl_color` (`param_4+8`).
    *   **Caso 1 (2bpp - 4 cores)**: Processa 4 pixels por byte (pares de bits). Shift 6, 4, 2, 0.
        *   *Sem `param_6`*: Substituição direta por chroma key.
        *   *Com `param_6`*: Remapeia pixels que **não** batem na key via tabela `param_6` (expansão nibble).
    *   **Caso 2 (4bpp - 16 cores)**: Processa 2 pixels por byte (nibbles). Shift 4, 0.
        *   *Sem `param_6`*: Substituição direta.
        *   *Com `param_6`*: Remapeia via tabela `param_6` (indexado pelo nibble).
    *   **Caso 3 (8bpp - 256 cores / `bVar6 == 8`)**:
        *   *Sem `param_6`*: Substituição byte-a-byte direta (`*dest == key ? repl : *dest`).
        *   *Com `param_6`*: Remapeia via tabela `param_6` (`dest = param_6[*dest]`).
    *   **Caso 4 (16bpp - High Color / `bVar6 == 0x10`)**:
        *   Lê/Escreve `ushort` (2 bytes). Ordem Big Endian aparente (`byte0 << 8 | byte1`).
        *   *Sem `param_9`*: Substituição direta `ushort`.
        *   *Com `param_9`*: Remapeia via tabela 2D `param_9[high_byte][low_byte*2]`. Usa `param_12` para shift do byte alto.

3.  **Casos Especiais `flags == 2` (Operações de Blit/Blend Complexas)**:
    *   **8bpp (`bpp == 8`)**: Processa 3 bytes por iteração (RGB?).
        *   *Sem `param_6`*: Chroma key RGB triplo (`param_3+2,+4,+6` -> `param_4+2,+4,+6`).
        *   *Com `param_6`*: Remapeia cada canal independentemente via `param_6`.
    *   **16bpp (`bpp != 8`)**: Processa 3 `ushorts` (6 bytes) por iteração.
        *   *Sem `param_9`*: Chroma key 16bpp triplo + substituição direta (swap bytes high/low na escrita).
        *   *Com `param_9`*: Blend/Remap complexo usando `param_9`, `param_10`, `param_11` (tabelas 2D indexadas por byte alto).

4.  **Casos `flags == 4` (Alpha Blending / Transparência 8bpp e 16bpp)**:
    *   Formato fonte: **Byte Alpha + Byte Índice** (2 bytes/pixel). Destino: **1 Byte Índice** (8bpp).
    *   `Alpha == 0xFF`: Cópia direta (ou remap via `param_6`/`param_7`).
    *   `Alpha == 0x00`: Cor sólida `param_4+8`.
    *   `0 < Alpha < 255`: **Alpha Blend**: `Dest = (Src * Alpha + Dst_Factor * (255-Alpha) + 128) >> 8`. Usa `param_5+8` como fator destino.
    *   Tabelas `param_6` (src), `param_7` (dst), `param_8` (src remap) usadas se presentes.

5.  **Casos `flags == 6` (Alpha Blending 16bpp / RGB565?)**:
    *   Formato fonte: **Byte Alpha + 3 UShorts (RGB)** (8 bytes/pixel). Destino: **3 UShorts** (6 bytes/pixel).
    *   Lógica idêntica ao `flags==4` mas por componente R, G, B (16 bits cada).
    *   Fatores de blend em `param_4+2,+4,+6` (dest) e `param_5+2,+4,+6` (src?).
    *   Tabelas `param_9` (src remap), `param_10` (dst remap), `param_11` (src remap 2) para caminhos com LUTs.

6.  **Finalização (Flag 0x4)**:
    *   Se flag `0x4` setada em `param_1+4`:
        *   Decrementa `counter` (`param_1+10`).
        *   Limpa flag `0x4` (`& 0xFB`).
        *   Recalcula `pitch` (`param_1[1]`) = `(bpp * counter * width + 7) >> 3`.

## 5. Chamadas Importantes
*   **`FUN_10099c40(dest, src, size)`**: `memcpy` / `CopyMemory` (inferência). Usada nos caminhos `flags 4/6` quando `Alpha == 0xFFFF` (cópia bruta de bloco).

## 6. Pseudocódigo Limpo

```c
// Tipos inferidos
typedef struct Surface {
    int width;          // +0
    byte flags;         // +4  (0x4 = DecrementCounter)
    char bpp;           // +8  (1, 2, 4, 8, 16)
    char height;        // +9  (rows)
    char counter;       // +A
    byte pitch_bytes;   // +B  (calculado)
} Surface;

void ProcessPixelBuffer(
    Surface* surf,        // param_1
    byte* dest,           // param_2
    const ushort* key,    // param_3 (chroma key components +2,+4,+6,+8)
    const byte* repl,     // param_4 (replacement color components)
    const short* blend,   // param_5 (blend factors +2,+4,+6,+8)
    const byte* remap8,   // param_6 (8bpp remap / LUT src)
    const byte* lutDst8,  // param_7 (8bpp LUT dst)
    const byte* lutSrc8,  // param_8 (8bpp LUT src)
    const ushort** remap16, // param_9 (array[256] de ushort* para 16bpp)
    const ushort* lutDst16, // param_10
    const ushort* lutSrc16, // param_11
    byte shiftHighByte    // param_12 (geralmente 8)
) {
    int w = surf->width;
    if (!repl) return;
    
    byte flags = surf->flags;
    // Condição de entrada: (flags & 4) == 0  OU  (flags != 3 && key != NULL)
    if ((flags & 4) == 0 || (flags != 3 && key)) {
        
        switch (surf->bpp) {
            // ---------------------------------------------------------
            case 1: // 1bpp (Monochrome) - 8 pixels/byte
                for (int i = 0, bit = 7; i < w; i++, bit--) {
                    byte mask = 1 << bit;
                    byte pixel = (*dest & mask) != 0;
                    if (pixel == key[4]) { // key[8] é ushort, mas compara byte
                        *dest = (*dest & ~mask) | (repl[4] << bit);
                    }
                    if (bit == 0) { bit = 8; dest++; }
                }
                break;

            // ---------------------------------------------------------
            case 2: // 2bpp (4 colors) - 4 pixels/byte (2 bits each)
                for (int i = 0, shift = 6; i < w; i++, shift -= 2) {
                    if (shift < 0) { shift = 6; dest++; }
                    byte pixel = (*dest >> shift) & 3;
                    if (pixel == key[4]) {
                        *dest = (*dest & ~(3 << shift)) | (repl[4] << shift);
                    } else if (remap8) {
                        // Expande índice 0-3 para byte via tabela mágica (inferência: param_6 tem 16 entradas?)
                        byte mapped = remap8[pixel * 5]; // (idx<<2 | idx)<<2 | idx ... aprox
                        *dest = (*dest & ~(3 << shift)) | (mapped << shift);
                    }
                }
                break;

            // ---------------------------------------------------------
            case 4: // 4bpp (16 colors) - 2 pixels/byte (nibbles)
                for (int i = 0, shift = 4; i < w; i++, shift -= 4) {
                    if (shift < 0) { shift = 4; dest++; }
                    byte pixel = (*dest >> shift) & 0xF;
                    if (pixel == key[4]) {
                        *dest = (*dest & ~(0xF << shift)) | (repl[4] << shift);
                    } else if (remap8) {
                        byte mapped = remap8[pixel * 17]; // (idx<<4 | idx)
                        *dest = (*dest & ~(0xF << shift)) | (mapped << shift);
                    }
                }
                break;

            // ---------------------------------------------------------
            case 8: // 8bpp (256 colors) - 1 pixel/byte
                if (flags == 2) { // Special 3-byte RGB mode (flags==2)
                    dest += 2; // Alinhamento estranho no original
                    for (int i = 0; i < w; i++, dest += 3) {
                        if (dest[-2]==key[1] && dest[-1]==key[2] && dest[0]==key[3]) {
                            dest[-2]=repl[1]; dest[-1]=repl[2]; dest[0]=repl[3];
                        } else if (remap8) {
                            dest[-2]=remap8[dest[-2]];
                            dest[-1]=remap8[dest[-1]];
                            dest[0]=remap8[dest[0]];
                        }
                    }
                } else { // Standard 8bpp
                    for (int i = 0; i < w; i++, dest++) {
                        if (*dest == key[4]) {
                            *dest = repl[4];
                        } else if (remap8) {
                            *dest = remap8[*dest];
                        }
                    }
                }
                break;

            // ---------------------------------------------------------
            case 16: // 16bpp - 1 pixel/ushort (Big Endian: Hi, Lo)
                if (flags == 2) { // Special 3-ushort mode (flags==2)
                    dest += 2;
                    for (int i = 0; i < w; i++, dest += 6) {
                        ushort p0 = (dest[-2]<<8) | dest[-1];
                        ushort p1 = (dest[0]<<8)  | dest[1];
                        ushort p2 = (dest[2]<<8)  | dest[3];
                        if (p0==key[1] && p1==key[2] && p2==key[3]) {
                            // Escrita com swap de bytes (Little Endian dest?)
                            dest[-2]=repl[3]; dest[-1]=repl[2];
                            dest[0]=repl[5];  dest[1]=repl[4];
                            dest[2]=repl[7];  dest[3]=repl[6];
                        } else if (remap16) {
                            // Remap complexo via tabelas 2D [high_byte][low_byte*2]
                            // ... (omitted for brevity, similar to below)
                        }
                    }
                } else { // Standard 16bpp
                    for (int i = 0; i < w; i++, dest += 2) {
                        ushort pixel = (dest[0]<<8) | dest[1];
                        if (pixel == key[4]) {
                            dest[0] = repl[5]; // High byte of repl
                            dest[1] = repl[4]; // Low byte of repl
                        } else if (remap16) {
                            byte hi = dest[0];
                            byte lo = dest[1];
                            ushort mapped = remap16[hi >> shiftHighByte][lo * 2]; // Inferência índice
                            dest[0] = mapped >> 8;
                            dest[1] = mapped & 0xFF;
                        }
                    }
                }
                break;

            // ---------------------------------------------------------
            case 4: // Flags == 4: Alpha Blend 8bpp (Src: Alpha+Idx, Dst: Idx)
                // Formato Src: [Alpha, Idx] (2 bytes). Dst: [Idx] (1 byte).
                if (surf->bpp == 8) { // Verificação redundante no original, mas flags==4 implica modo blend
                    byte* src = dest; // param_2 aponta para src? Original usa param_2 como src e pbVar7 como dst.
                    byte* dst = dest; // Inferência: escrita in-place ou buffer separado?
                    // Original: param_2 é fonte, pbVar7 (derivado) é destino.
                    // Assumindo src != dst para clareza.
                    for (int i = 0; i < w; i++, src += 2, dst++) {
                        byte alpha = src[1];
                        byte idx   = src[0];
                        if (alpha == 0xFF) {
                            *dst = remap8 ? remap8[idx] : idx; // Se tem remap8 (param_6), usa. Senão cópia.
                            if (lutDst8) *dst = lutDst8[*dst]; // param_7
                        } else if (alpha == 0) {
                            *dst = repl[4]; // Cor sólida
                        } else {
                            // Blend: Src * Alpha + Dst_Factor * (255-Alpha)
                            // Dst_Factor vem de blend[4] (param_5+8)
                            // Src color vem de lutSrc8[idx] (param_8) se existir, senão idx?
                            // Original: *(byte*)((uint)*param_2 + param_8) -> lutSrc8[idx]
                            int srcVal = lutSrc8 ? lutSrc8[idx] : idx;
                            int dstFactor = blend[4]; // param_5+8
                            int blended = (srcVal * alpha + 0x80 + dstFactor * (255 - alpha)) >> 8;
                            blended = (blended + (blended >> 8)) >> 8; // Arredondamento extra?
                            *dst = lutDst8 ? lutDst8[blended] : blended;
                        }
                    }
                }
                break;

            // ---------------------------------------------------------
            case 6: // Flags == 6: Alpha Blend 16bpp (Src: Alpha + 3xUShort, Dst: 3xUShort)
                // Src stride 8 bytes, Dst stride 6 bytes.
                if (surf->bpp == 8) { // Original checa bpp==8 para flags==6? Parece erro de decompilação ou flags==6 força modo 16bpp.
                    // Lógica idêntica ao caso 4 mas processa R, G, B (ushorts) separadamente.
                    // Fatores blend em blend[1], blend[2], blend[3] (param_5+2,+4,+6).
                    // Cores base em repl[1..6] (param_4+2,+4,+6).
                    // Tabelas remap16 (param_9, 10, 11).
                }
                break;
        }

        // ---------------------------------------------------------
        // Pós-processamento: Flag 0x4 (Decrement Counter / Animated Texture?)
        if (surf->flags & 4) {
            surf->flags &= ~4;           // Limpa flag
            surf->counter--;             // Decrementa altura/contador
            surf->pitch_bytes = (surf->bpp * surf->counter * surf->width + 7) >> 3; // Recalcula pitch
        }
    }
}
```

---
**Notas Finais:**
*   O código original mistura `param_2` como fonte e destino em vários loops (escrita in-place). O pseudocódigo acima separa `src`/`dst` para clareza onde o original usa ponteiros distintos (`pbVar7` vs `param_2`).
*   A indexação das tabelas 16bpp (`param_9`, `param_10`, `param_11`) usa `param_12` como shift do byte alto (`high_byte >> param_12`). Como `param_12` é `byte`, geralmente vale 8 (pegando o byte alto como índice de tabela) ou 0.
*   A matemática de blend `(val >> 8) + val >> 8` equivale a `(val + 128) >> 8` (divisão por 256 com arredondamento), aplicada duas vezes em cascata no original para precisão 16->8 bits.