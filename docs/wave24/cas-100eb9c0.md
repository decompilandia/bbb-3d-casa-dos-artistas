# Relatório de Análise: `FUN_100eb9c0` (Blitz3D - BBB3D/Casa dos Artistas)

## 1. Identificação e Assinatura

| Item | Detalhes |
| :--- | :--- |
| **Nome Provável** | `DecodeAudioFrame` / `ProcessSubbandSynthesis` (inferência) |
| **Endereço** | `0x100eb9c0` |
| **Convenção de Chamada** | `__cdecl` (padrão Blitz3D/BB) |
| **Retorno** | `int` (0 = Sucesso, 1 = Erro/Underflow de bits) |

### Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| `param_1` | `short *` | `bitstreamCtx` | Contexto do bitstream (contém ponteiros para buffer de bits, posição atual em `+0x4868` e `+0x486c`). |
| `param_2` | `float *` | `outputBuffer` | Buffer de saída para amostras PCM (float). Tamanho aparente: 0x240 (576) floats base + 0x240 floats extra = 1152 floats (2 canais x 576). |
| `param_3` | `int *` | `scaleFactorIndices` | Ponteiro para array de índices de scalefactor (lidos sequencialmente). |
| `param_4` | `int` | `frameHeader` | Ponteiro para estrutura de cabeçalho do frame (ver Globais/Estruturas). |
| `param_5` | `int` | `channelMode` / `granule` | Índice de modo/canal (0=Ch0, 1=Ch1, 2=Joint Stereo?) usado para indexar tabelas globais. |
| `param_6` | `int` | `bitsAvailable` | Contador de bits restantes no reservatório (bit reservoir). |

---

## 2. Globais e Estruturas (Offsets Conhecidos)

> **Nota:** Nomes de estruturas são inferências baseadas no uso. Offsets são reais do código.

### Estrutura `BitstreamContext` (`param_1` base)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x4868` | `uint` | `bitPos` - Posição atual do bit dentro do byte (0-7). |
| `+0x486c` | `char **` | `bytePtr` - Ponteiro para byte atual no buffer de bits. |

### Estrutura `FrameHeader` (`param_4` base)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x04` | `int` | `totalBits` / `reservoirSize` - Tamanho total/reservatório. |
| `+0x08` | `int` | `headerSizeBits` - Tamanho do header em bits (usado para calcular `iVar22`). |
| `+0x10` | `int` | `blockType` - Tipo de bloco (2 = Short Block / Mixed). |
| `+0x14` | `int` | `mixedBlockFlag` - Flag de bloco misto (0 ou 1). |
| `+0x18` | `int[3]` | `regionCount` / `subblock_gain` - Contadores de região por janela (3 shorts/ints). |
| `+0x30` | `int` | `out_region0` - Escrito no final (região 0 + 1). |
| `+0x34` | `int` | `out_region1` - Escrito no final (região 1 + 1). |
| `+0x38` | `int` | `out_region2` - Escrito no final (região 2 + 1). |
| `+0x3c` | `int` | `out_region3` - Escrito no final (região 3 + 1). |
| `+0x40` | `int` | `out_address` - Endereço/offset final calculado. |
| `+0x4c` | `int` | `intensityStereoFlag` / `msStereoFlag` - Flag para modo estéreo (0/1). |
| `+0x50` | `int` | `scaleFactorCompress` - Índice de compressão de scalefactor (0-3). |
| `+0x54` | `int` | `regionTableIndex` - Índice para tabela de região `DAT_10121f64`. |
| `+0x58` | `int[3]` | `scaleFactorTablePtr` - Ponteiros para tabelas de scalefactor (long/short). |
| `+0x64` | `int` | `preFlag` / `scaleFactorScale` - Usado no índice `(*param_3 << shift)`. |

### Tabelas Globais (Endereços Fixos)
| Endereço | Nome Sugerido | Descrição |
| :--- | :--- | :--- |
| `0x10100498` | `g_globalScale` | Fator de escala global (float). |
| `0x10121e60` | `g_huffmanExtraBits` | Tabela de bits extras por Huffman codebook (short/int). |
| `0x10121e64` | `g_huffmanTablePtrs` | Ponteiros para tabelas Huffman (short *). |
| `0x10121f64` | `g_regionTablePtrs` | Ponteiros para tabelas de região (short *). |
| `0x10122008` | `g_defaultScaleFactorTable` | Tabela padrão de scalefactor (long block). |
| `0x101485b0` | `g_shortBlockInfo` | Info blocos curtos (mixed=0) [count, offset, type, region] x N. |
| `0x101485b4` | `g_shortBlockInfoMixed` | Info blocos curtos (mixed=1). |
| `0x101485b8` | `g_longBlockInfo` | Info blocos longos [count, region, ptrOffset] x N. |
| `0x1014c118` | `g_isfTable` | Tabela ISF (Inverse Scale Factor) - 16 entradas (float). |
| `0x1014c154` | `g_huffmanDecodeTable` | Tabela de valores decodificados Huffman (float). |
| `0x10154160` | `g_shortBlockEndPtrs` | Ponteiros de fim para blocos curtos. |
| `0x101549f8` | `g_intensityScaleFactorTable` | Tabela scalefactor para Intensity Stereo. |
| `0x1015a440` | `g_addressTableLong` | Tabela de endereços saída (Long Block). |
| `0x1015a444` | `g_addressTableShort` | Tabela de endereços saída (Short Block). |
| `0x1015a780` | `g_addressTableRegion` | Tabela de endereços por região. |

---

## 3. Passo a Passo (Algoritmo)

A função implementa a **decodificação de side-information e dados espectrais (Huffman) + Síntese de Subbandas (Inverso de PQMF/MDCT)** para **Layer III (MP3)**, separando lógica para **Short Blocks (Tipo 2)** e **Long Blocks**.

### Fase 1: Inicialização Comum
1.  Calcula `bVar12 = scaleFactorCompress + 1` (shift para leitura de scalefactors).
2.  Ajusta `param_6` (bits disponíveis) subtraindo header size.
3.  Calcula `iVar22` = amostras restantes para preenchimento zero (576 - header_bits/2).
4.  Aponta `pfVar18` para `outputBuffer + 576` (segunda metade do buffer, canal 1 ou segunda granularidade).

### Fase 2: Ramificação por Block Type (`param_4 + 0x10`)

#### Caminho A: Short Block / Mixed Block (`blockType == 2`)
**Objetivo:** Processar 3 janelas curtas (sub-blocks) com 2 canais (estéreo) ou intensidade.
1.  **Setup Tabelas:** Seleciona `g_shortBlockInfo` ou `g_shortBlockInfoMixed` baseado em `mixedBlockFlag` (`+0x14`). Inicializa contadores de região `local_1c[3..6] = -1` (ou 2 se mixed).
2.  **Loop Principal (3 Regiões/Janelas):**
    *   Itera sobre `regionCount` (do header `+0x18`).
    *   **Gerenciamento de Codebook:** Quando `local_4c == 0`, lê próximo codebook da tabela (`piVar23`): `count`, `offset`, `regionType`, `regionEnd`. Atualiza `local_54` (stride: 1 para intensity/stereo, 3 para normal).
    *   **Leitura Scalefactor:** Lê `scaleFactorIndex` via `param_3`. Calcula `fVar2` (scalefactor real) usando tabelas em `+0x58` ou `+0x64` com shift `bVar12`.
    *   **Decodificação Huffman (Pares de Coeficientes):**
        *   Pega tabela Huffman `g_huffmanTablePtrs[region]`.
        *   **Loop Escape/Codeword:** Lê bits (`getbits` inline em `param_1`). Trata codewords negativos (escape/linha de tabela).
        *   **Decodifica Par (x, y):**
            *   High nibble (`iVar17`), Low nibble (`uVar14`).
            *   Se `== 15` (Escape): Lê bits extras (`g_huffmanExtraBits`), lê valor linear (`local_38`), aplica sinal (bit extra).
            *   Se `== 0`: Coeficiente = 0 (copia `pfVar21` para `pfVar18`).
            *   Senão: Usa `g_isfTable[index]`, aplica sinal (bit extra).
        *   **Butterfly / Síntese Parcial:**
            *   `pfVar18[0] = pfVar21[0] - fVar2 * val` (ou `+`)
            *   `pfVar21[0] = pfVar21[0] + fVar2 * val` (ou `-`)
            *   Repete para segundo coeficiente (stride `local_54`).
    *   Atualiza contadores de região `local_1c[regionType+3] = regionEnd`.
3.  **Preenchimento Restante (Zero Stuffing):**
    *   Enquanto `iVar22 > 0` e `bits > 0`: Lê região final (`g_regionTablePtrs`), decodifica coeficientes restantes (similar, mas stride fixo 2), zera buffer.
4.  **Flush Tabelas:** Copia valores restantes de `pfVar21` para `pfVar18` (stride 1 ou 3).
5.  **Finalização Header:** Escreve `region+1` em `+0x30..+0x3c`. Calcula endereço final `+0x40` usando `g_addressTableShort` ou `g_addressTableRegion`.

#### Caminho B: Long Block (`blockType != 2`)
**Objetivo:** Processar 1 bloco longo (576 amostras) com 2 canais (MS/Intensity Stereo).
1.  **Setup Tabelas:** Seleciona `g_defaultScaleFactorTable` ou `g_intensityScaleFactorTable` baseado em `+0x4c`. Usa `g_longBlockInfo`.
2.  **Loop Principal (4 Regiões - `local_38` 3->0):**
    *   Similar ao Short Block, mas stride fixo 2 (estéreo).
    *   Lê scalefactor com offset da tabela global (`*local_4c`).
    *   Decodifica Huffman par a par (stride 2).
    *   Aplica butterfly/síntese nos dois canais simultaneamente (`pfVar18[0]`, `pfVar18[1]`).
3.  **Preenchimento Restante:** Zera resto do buffer (`pfVar18` até `outputBuffer + 1440`).
4.  **Finalização Header:** Escreve `region3+1` em `+0x3c`. Calcula endereço `+0x40` via `g_addressTableLong`.

### Fase 3: Alinhamento de Bitstream (Byte Align)
1.  Se `param_6 > 16`: Descarta bits em blocos de 16 (otimização).
2.  Descarta bits restantes (`param_6`) para alinhar ao byte.
3.  Retorna `1` se underflow (`param_6 < 0`), senão `0`.

---

## 4. Chamadas Importantes
**Nenhuma chamada de função externa (`CALL`) detectada.**
Toda a lógica de leitura de bits (`getbits`), tabelas e matemática é **inline** (típico de Blitz3D compilado para performance).

Operações inline críticas:
*   **Leitura de 1 bit:** `cVar4 = **bytePtr; iVar = bitPos; bitPos = (iVar+1)&7; bytePtr += (iVar+1)>>3; flag = (cVar4 << (iVar&0x1f)) & 0x80;`
*   **Leitura de N bits (até 24):** Concatena 3 bytes (`uVar7, uVar5, uVar6`), shift/mask.

---

## 5. Pseudocódigo Limpo (C-style)

```c
// Tipos inferidos
typedef struct {
    uint bitPos;        // +0x4868
    uint8_t *bytePtr;   // +0x486c
} BitstreamContext;

typedef struct {
    int reservoirBits;      // +0x04
    int headerBits;         // +0x08
    int blockType;          // +0x10
    int mixedBlockFlag;     // +0x14
    int regionCount[3];     // +0x18
    int scaleFactorCompress;// +0x50
    int regionTableIdx;     // +0x54
    int sfTablePtrs[3];     // +0x58
    int preFlagScale;       // +0x64
    // Outputs:
    int outRegion[4];       // +0x30
    int outAddress;         // +0x40
} FrameHeader;

// Globals (Endereços reais mantidos)
extern float g_globalScale;                 // 0x10100498
extern short *g_huffmanTablePtrs[];         // 0x10121e64
extern int g_huffmanExtraBits[];            // 0x10121e60
extern short *g_regionTablePtrs[];          // 0x10121f64
extern float g_isfTable[16];                // 0x1014c118
extern float g_huffmanValues[];             // 0x1014c154
extern int *g_shortBlockInfo[];             // 0x101485b0 / 0x101485b4
extern int *g_longBlockInfo;                // 0x101485b8
extern int g_addressTableShort[];           // 0x1015a444
extern int g_addressTableLong[];            // 0x1015a440
extern int g_addressTableRegion[];          // 0x1015a780

// Helpers inline (inferência)
static inline int GetBit(BitstreamContext *bs) {
    uint8_t b = *bs->bytePtr;
    int pos = bs->bitPos;
    bs->bitPos = (pos + 1) & 7;
    bs->bytePtr += (pos + 1) >> 3;
    return (b << (pos & 0x1f)) & 0x80;
}

static inline uint GetBits(BitstreamContext *bs, int n) { // n <= 24
    if (n == 0) return 0;
    uint8_t *p = bs->bytePtr;
    int pos = bs->bitPos;
    uint val = (p[0] << 16) | (p[1] << 8) | p[2];
    val = (val << (pos & 0x1f)) & 0xFFFFFF;
    val >>= (24 - n);
    bs->bitPos = (pos + n) & 7;
    bs->bytePtr += (pos + n) >> 3;
    return val;
}

int DecodeAudioFrame(BitstreamContext *bs, float *outBuf, int *sfIndices, 
                     FrameHeader *hdr, int chMode, int bitsAvail)
{
    int shift = (hdr->scaleFactorCompress + 1) & 0x1F;
    bitsAvail = hdr->reservoirBits - bitsAvail; // Ajuste reservoir
    int remainingSamples = (0x120 - hdr->headerBits) >> 1; // 576/2 - header/2
    float *ch1Buf = outBuf + 0x240; // Offset 576 floats
    float scale = g_globalScale;
    int *sfPtr = sfIndices;
    int regionCounts[3] = {hdr->regionCount[0], hdr->regionCount[1], hdr->regionCount[2]};
    int regionEnds[4] = {-1, -1, -1, -1}; // Regiões 0,1,2,3

    // ---------------------------------------------------------
    // SHORT / MIXED BLOCK (Type 2)
    // ---------------------------------------------------------
    if (hdr->blockType == 2) {
        int **blockInfo = (hdr->mixedBlockFlag == 0) ? g_shortBlockInfo : g_shortBlockInfoMixed;
        int *infoPtr = blockInfo[chMode * 3]; // Inferência: índice complexo
        int *infoEnd = g_shortBlockEndPtrs[chMode * 3];
        
        int stride = 0; // 1 (intensity) ou 3 (normal)
        int count = 0;
        int regionType = 0;
        int regionEnd = 0;
        
        for (int regionIdx = 0; regionIdx < 3; regionIdx++) {
            for (int i = regionCounts[regionIdx]; i > 0; i--) {
                // Load Codebook Info
                if (count == 0) {
                    count = *infoPtr++;
                    int offset = *infoPtr++;
                    regionType = *infoPtr++;
                    regionEnd = *infoPtr++;
                    float *src = outBuf + offset;
                    float *dst = ch1Buf + offset;
                    
                    if (regionType == 3) { stride = 1; scale = g_huffmanValues[(*sfPtr++ << shift)]; } // Intensity?
                    else { stride = 3; scale = g_huffmanValues[hdr->sfTablePtrs[regionType] + (*sfPtr++ << shift)]; }
                }
                count--;

                short *huffTab = g_huffmanTablePtrs[regionIdx];
                short code = huffTab[0]; // Primeira entrada? Não, indexado por região.
                // Correção: huffTab = g_huffmanTablePtrs[regionIdx * 2]? Código usa [iVar16 * 2].
                // Assumindo huffTab selecionado corretamente.
                
                // Decode Pair Loop
                while (1) {
                    // Read Huffman Code (simplificado: assume decodeHuffmanPair retorna x,y, bitsUsed)
                    // O código real faz inline bitstream parsing com escapes (0xF).
                    // Aqui abstraímos:
                    int x, y;
                    // ... complex bit parsing logic from asm ...
                    // Aplica Butterfly:
                    *dst = *src - scale * x; *src += scale * x; dst += stride; src += stride;
                    *dst = *src - scale * y; *src += scale * y; dst += stride; src += stride;
                }
                regionEnds[regionType + 1] = regionEnd; // +3, +4, +5 no original
            }
        }
        
        // Zero stuffing / Remaining bits
        while (remainingSamples > 0 && bitsAvail > 0) {
            // Decodifica região final (count=4 fixo?) com stride 2
            // ...
            remainingSamples--;
        }
        
        // Flush remaining coefficients (copy src to dst)
        while (infoPtr < infoEnd) {
            // copy logic
        }
        
        // Write back region bounds
        hdr->outRegion[0] = regionEnds[1] + 1;
        hdr->outRegion[1] = regionEnds[2] + 1;
        hdr->outRegion[2] = regionEnds[3] + 1;
        hdr->outRegion[3] = regionEnds[0] + 1; // regionEnds[6] no original? Confuso. Original: local_1c[3..6].
        // Original: local_1c[3]=r0, [4]=r1, [5]=r2, [6]=r3.
        // Address calc:
        int maxReg = max(regionEnds[1], regionEnds[2], regionEnds[3]);
        if (maxReg == -1) hdr->outAddress = g_addressTableShort[chMode * 0x17 + regionEnds[0]];
        else hdr->outAddress = g_addressTableRegion[maxReg + 1 + chMode * 0xE];
    }
    // ---------------------------------------------------------
    // LONG BLOCK (Type 0, 1, 3)
    // ---------------------------------------------------------
    else {
        int *sfTable = (hdr->preFlagScale == 0) ? g_defaultScaleFactorTable : g_intensityScaleFactorTable;
        int *blockInfo = g_longBlockInfo + chMode * 0xC; // Inferência offset
        int regionIdx = 3; // 3, 2, 1, 0
        
        int count = 0, region = 0;
        int *infoPtr = blockInfo;
        
        do {
            for (int i = regionCounts[regionIdx]; i > 0; i--) { // regionCounts usado diferente?
                if (count == 0) {
                    count = *infoPtr++;
                    region = *infoPtr++;
                    infoPtr += 2; // Pula 2 ints? Original: piVar23 + 2
                    scale = g_huffmanValues[hdr->preFlagScale + (*sfPtr++ + *sfTable++) << shift]; // Complex index
                }
                count--;
                
                short *huffTab = g_huffmanTablePtrs[regionIdx]; // Inferência
                // Decode Pair (Stride 2 fixed for stereo)
                // ...
                // Butterfly on ch0 and ch1 simultaneously
                float val = g_isfTable[...]; // or g_huffmanValues
                ch1Buf[0] = outBuf[0] - scale * val; outBuf[0] += scale * val;
                ch1Buf[1] = outBuf[1] - scale * val; outBuf[1] += scale * val; // Simplificado
                outBuf += 2; ch1Buf += 2;
            }
            regionIdx--;
        } while (regionIdx >= 0);

        // Zero fill rest
        while (ch1Buf < outBuf + 0x480) { // 1152 total?
            *ch1Buf++ = *outBuf++;
            *ch1Buf++ = *outBuf++;
        }
        
        hdr->outRegion[3] = region + 1; // last region
        hdr->outAddress = g_addressTableLong[chMode * 0x17 + region + 1];
    }

    // ---------------------------------------------------------
    // BYTE ALIGN
    // ---------------------------------------------------------
    if (bitsAvail > 16) {
        int chunks = (bitsAvail - 1) >> 4;
        bitsAvail -= chunks * 16;
        bs->bytePtr += (bs->bitPos + chunks * 16) >> 3;
        bs->bitPos = (bs->bitPos + chunks * 16) & 7;
    }
    if (bitsAvail > 0) {
        bs->bytePtr += (bs->bitPos + bitsAvail) >> 3;
        bs->bitPos = (bs->bitPos + bitsAvail) & 7;
    } else if (bitsAvail < 0) {
        return 1; // Error: Bit reservoir underflow
    }
    return 0;
}
```

---

## 6. Observações Finais (Inferências)

1.  **Formato:** Implementa **MPEG Layer III (MP3)** decode: Huffman decode + Inverse Quantization (scalefactor) + Aliasing Reduction / Butterfly (pré-IMDCT). A síntese de subbandas (PQMF) provavelmente ocorre *após* esta função.
2.  **Estéreo:** Processa 2 canais simultaneamente (`outBuf` e `outBuf+576`). `stride=1` indica *Intensity Stereo* (canais compartilham coeficientes, só mudam escala). `stride=3` ou `2` indica *Stereo* ou *MS Stereo* (canais independentes).
3.  **Bitstream:** O contexto `param_1` é global do motor de áudio (offsets `0x4868/6c` fixos), não passado como struct isolada.
4.  **Tabelas:** Endereços `0x1014c118` (ISF) e `0x1014c154` (Huffman Values) são tabelas `float` padrão MPEG.
5.  **Performance:** Todo parsing de bitstream é *inline* com manipulação de ponteiros `bytePtr`/`bitPos` para evitar overhead de função — característico de Blitz3D compilado para x86.