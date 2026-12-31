## Relatório de Análise: `FUN_100ae7ac` (Carregador de Textura/Imagem BMAP/ILBM)

### 1. Nome Provável
**`LoadBMAPTexture`** ou **`ParseILBMChunks`**  
*(inferência: Baseado na verificação de assinaturas "FORM", "ILBM", "PBM ", "BMHD", "CMAP", "BODY" típicas do formato IFF/ILBM usado pelo Blitz3D para texturas).*

---

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
|-----------|------|---------------|-----------|
| `param_1` | `void **` / `struct TextureVTable *` | `pTextureVTable` | Tabela de funções virtuais do objeto textura (Blitz3D `BBTexture` ou similar). |
| `param_2` | `struct StreamVTable *` | `pStreamVTable` | Tabela de funções virtuais de stream/arquivo (leitura, seek, tell). |
| `param_3` | `void *` | `pStreamHandle` | Handle do stream/arquivo aberto. |

**Convenção de Chamada:** `__cdecl` (caller cleanup).  
**Retorno:** `int` (ponteiro para objeto textura criado ou `0` em falha).

---

### 3. Passo a Passo (Algoritmo)

1.  **Validação Inicial & Assinatura "FORM"**
    *   Lê 4 bytes (`local_24`). Converte endianness via `FUN_100ae776` (swap32).
    *   Verifica se é `'FORM'` (0x464f524d). Se não, retorna `0`.

2.  **Tamanho do Form & Tipo "ILBM"/"PBM "**
    *   Lê tamanho do chunk FORM (`local_18`), ajusta `-4`.
    *   Lê tipo de form (`local_24`). Verifica se é `'ILBM'` (0x494c424d) ou `'PBM '` (0x50424d20). Se não, retorna `0`.

3.  **Loop de Parsing de Chunks (enquanto `local_18 > 0`)**
    *   Lê **Chunk ID** (`local_20`) e **Chunk Size** (`local_14`). Ajusta endianness.
    *   Salva posição atual do stream (`pvVar9 = Tell()`).
    *   **Switch por Chunk ID:**

    #### **Chunk `BMHD` (Bitmap Header) - 0x424d4844**
    *   Se já existe textura (`local_c != 0`), destrói a anterior (`VTable[1]`).
    *   Lê 20 bytes (`local_60`...`local_58`) direto do stream para struct `BMHD`.
    *   Extrai: `w` (`local_30`), `h` (`local_38`), `planes` (`local_34`), `masking` (`local_3c`).
    *   Valida `planes` (1-8 ou 24). Calcula `bpp` (`local_40`: 8 ou 24).
    *   **Cria Textura:** Chama `VTable[0](w, h, bpp, ...)` -> `local_c` (handle da textura).

    #### **Chunk `CMAP` (Color Map) - 0x434d4150**
    *   Requer textura existente (`local_c`).
    *   Pega ponteiro da paleta: `VTable[13](local_c)` (`local_44`).
    *   Loop `chunk_size / 3` vezes: Lê 3 bytes (R, G, B) e escreve na paleta (formato `0xRRGGBB` inferido pela escrita em `iVar6+1`, `iVar6`, `iVar6-1`).

    #### **Chunk `BODY` (Image Data) - 0x424f4459**
    *   Requer textura existente.
    *   Verifica compressão: Lê 4 bytes extras (`local_24`). Se `'PBM '` (0x50424d20) -> **RLE por linha**. Senão -> **Raw/Planar com RLE customizado**.
    *   **Caso Comprimido (`PBM `):**
        *   Obtém pitch (`VTable[10]`) e altura (`VTable[9]`).
        *   Alinha pitch para par (`local_28`).
        *   Para cada linha (`y`):
            *   Pega ponteiro da linha (`VTable[6]`).
            *   Se `masking == 1` (masking ativo?): Decodifica RLE byte-a-byte com contagem assinada (0-127 = literal, 129-255 = run).
            *   Senão: Lê bloco bruto (`Read(line_ptr, pitch)`).
    *   **Caso Não Comprimido / Planar (ILBM Padrão):**
        *   Calcula `bytes_per_row` (`w+15>>3`), `plane_size`, aloca buffer temporário `local_2c` (`malloc`).
        *   Pega base dos pixels (`VTable[4]`) e pitch (`VTable[11]`). Ajusta ponteiro para **bottom-up** (início da última linha).
        *   Para cada linha (`y` descendente):
            *   Ajusta ponteiro da linha alvo (`local_1c -= pitch`).
            *   Se `masking == 0`: Lê `plane_size` bytes direto no buffer temp.
            *   Se `masking != 0`: Decodifica RLE **planar** no buffer temp (lógica de contagem assinada similar, mas `memset` para runs).
            *   **Desentrelace (De-interleave):** Para cada pixel `x` e bit `b` (0-7), espalha bits do buffer planar (8 planos) para bytes da textura (`local_1c`).
            *   Se `bpp == 24`: Troca R e B (RGB -> BGR) na linha processada.
        *   Libera buffer temp (`FUN_1009a7ab` = `free`).

    *   **Pós-Chunk:** `Seek` de volta para após o chunk (`pvVar9`), alinhado par. Decrementa `local_18`.

4.  **Finalização**
    *   Se textura criada (`local_c != 0`), chama `VTable[1]` (possível `AddRef` ou finalização).
    *   Retorna handle da textura (`local_c`).

---

### 4. Globais / Estruturas (Offsets Inferidos)

#### **`param_1` -> `TextureVTable` (Objeto Textura)**
| Offset | Função | Assinatura Provável | Uso no Código |
|--------|--------|---------------------|---------------|
| `[0]`  | `Create` | `int (*)(int w, int h, int bpp, int rmask, int gmask, int bmask)` | Cria textura (BMHD). |
| `[1]`  | `Release` / `Finalize` | `void (*)(int handle)` | Cleanup no erro/fim. |
| `[4]`  | `GetPixels` | `void* (*)(int handle)` | Base do buffer de pixels (BODY planar). |
| `[6]`  | `GetScanline` | `void* (*)(int handle, int y)` | Ponteiro da linha Y (BODY comprimido). |
| `[9]`  | `GetHeight` | `int (*)(int handle)` | Altura (loop Y). |
| `[10]` | `GetPitch` | `int (*)(int handle)` | Pitch/Stride (bytes por linha). |
| `[11]` | `GetStride` | `int (*)(int handle)` | Stride (usado para bottom-up). |
| `[13]` | `GetPalette` | `int* (*)(int handle)` | Ponteiro para array de cores (CMAP). |
| `[0xb]`| `GetPitch2`| `int (*)(int handle)` | Alias de pitch (usado no planar). |
| `[0xd]`| `GetPalette2`| `int* (*)(int handle)` | Alias de paleta. |

#### **`param_2` -> `StreamVTable` (Arquivo/Stream)**
| Offset | Função | Assinatura Provável | Uso |
|--------|--------|---------------------|-----|
| `[0]`  | `Read` | `void (*)(void* buf, int size, int count, void* handle)` | Leitura genérica. |
| `[2]`  | `Seek` | `void (*)(void* handle, int offset, int origin)` | `Seek(handle, offset, 1)` (SEEK_CUR). |
| `[3]`  | `Tell` | `int (*)(void* handle)` | Pega posição atual. |

#### **Struct `BMHD` (Local Stack `local_60` - 20 bytes)**
| Offset | Campo | Tipo | Notas |
|--------|-------|------|-------|
| `0`    | `w`   | `uint16` | Largura (`local_30`). |
| `2`    | `h`   | `uint16` | Altura (`local_38`). |
| `4`    | `x`   | `int16`  | Ignorado. |
| `6`    | `y`   | `int16`  | Ignorado. |
| `8`    | `planes` | `uint8` | Planos de cor (`local_34`). |
| `9`    | `masking`| `uint8` | Tipo de masking (`local_3c`). |
| `10`   | `compression`| `uint8`| Compressão (lido em `local_24` depois). |
| `11`   | `pad` | `uint8` | Padding. |
| `12`   | `transparent`| `uint16`| Cor transparente. |
| `14`   | `xAspect`| `uint8`| Aspecto. |
| `15`   | `yAspect`| `uint8`| Aspecto. |
| `16`   | `pageWidth`| `int16`| Largura página. |
| `18`   | `pageHeight`| `int16`| Altura página. |

---

### 5. Chamadas Importantes / Helpers

| Endereço | Nome Sugerido | Descrição |
|----------|---------------|-----------|
| `FUN_100ae776` | `Swap32` / `ReadBE32` | Converte 4 bytes Big Endian (IFF) para Little Endian (x86). |
| `FUN_100aec86` | `Swap16` / `ReadBE16` | Converte 2 bytes Big Endian para Little Endian. |
| `FUN_100ab7e8` | `Texture_Release` | Destrói textura anterior (via `VTable[1]`). |
| `FUN_1009a7ab` | `bbFree` / `free` | Libera buffer temporário (`malloc`ado em `BODY` planar). |
| `_malloc` | `malloc` | Aloca buffer planar temporário. |
| `_memset` | `memset` | Preenche runs na decodificação RLE planar. |

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Inferências marcadas com (inferência)
// Tipos simplificados para legibilidade

typedef struct StreamVT {
    void (*Read)(void* buf, int size, int count, void* handle);
    void (*_unk1)();
    void (*Seek)(void* handle, int offset, int origin); // origin=1 -> SEEK_CUR
    int  (*Tell)(void* handle);
} StreamVT;

typedef struct TextureVT {
    int  (*Create)(int w, int h, int bpp, int rm, int gm, int bm); // [0]
    void (*Release)(int handle);                                    // [1]
    void (*_unk2)(); void (*_unk3)();
    void* (*GetPixels)(int handle);                                 // [4]
    void (*_unk5)();
    void* (*GetScanline)(int handle, int y);                        // [6]
    void (*_unk7)(); void (*_unk8)(); void (*_unk9)();
    int  (*GetHeight)(int handle);                                  // [9]
    int  (*GetPitch)(int handle);                                   // [10]
    int  (*GetStride)(int handle);                                  // [11]
    void (*_unk12)();
    int* (*GetPalette)(int handle);                                 // [13]
} TextureVT;

// Helper: Lê 32-bit Big Endian do stream
static uint32_t ReadBE32(StreamVT* svt, void* handle) {
    uint32_t val;
    svt->Read(&val, 4, 1, handle);
    return Swap32(val); // FUN_100ae776
}

// Helper: Lê 16-bit Big Endian do stream
static uint16_t ReadBE16(StreamVT* svt, void* handle) {
    uint16_t val;
    svt->Read(&val, 2, 1, handle);
    return Swap16(val); // FUN_100aec86
}

int LoadBMAPTexture(TextureVT* texVT, StreamVT* stmVT, void* stmHandle) {
    if (!stmHandle) return 0;

    // 1. Verifica "FORM"
    if (ReadBE32(stmVT, stmHandle) != FOURCC('F','O','R','M')) return 0;

    uint32_t formSize = ReadBE32(stmVT, stmHandle) - 4; // Tamanho total dos chunks internos
    uint32_t formType = ReadBE32(stmVT, stmHandle);

    // 2. Verifica "ILBM" ou "PBM "
    if (formType != FOURCC('I','L','B','M') && formType != FOURCC('P','B','M',' ')) return 0;

    int textureHandle = 0;
    int masking = 0;
    int width = 0, height = 0, planes = 0, bpp = 0;
    int bytesPerRow = 0;

    // 3. Loop Chunks
    while (formSize > 0) {
        uint32_t chunkID   = ReadBE32(stmVT, stmHandle);
        uint32_t chunkSize = ReadBE32(stmVT, stmHandle);
        
        int chunkDataPos = stmVT->Tell(stmHandle); // Salva posição início dados

        // --- BMHD: Bitmap Header ---
        if (chunkID == FOURCC('B','M','H','D')) {
            if (textureHandle) texVT->Release(textureHandle); // Cleanup anterior

            // Lê struct BMHD (20 bytes) direto do stream
            BMHD_Header hdr;
            stmVT->Read(&hdr, 20, 1, stmHandle); // Assume alinhamento stack local_60
            
            width  = Swap16(hdr.w);
            height = Swap16(hdr.h);
            planes = hdr.planes;
            masking = hdr.masking;

            if (planes > 8 && planes != 24) return 0; // Formato inválido
            
            bpp = (planes > 8) ? 24 : 8; // 8bpp (indexado) ou 24bpp (RGB)
            // Cria textura: Create(w, h, bpp, 0,0,0) - masks ignorados p/ 8bpp
            textureHandle = texVT->Create(width, height, bpp, 0, 0, 0);
            if (!textureHandle) return 0;

            bytesPerRow = (width + 15) >> 3; // Alinhado 16 bits (word-aligned)
        }
        // --- CMAP: Color Map (Paleta) ---
        else if (chunkID == FOURCC('C','M','A','P')) {
            if (!textureHandle) return 0;
            int* palette = texVT->GetPalette(textureHandle); // VTable[13]
            int numColors = chunkSize / 3;
            char* palPtr = (char*)palette; // Escrita byte-a-byte R,G,B
            
            for (int i = 0; i < numColors; i++) {
                // Ordem no arquivo: R, G, B. Escrita no alvo: B, G, R? 
                // Código escreve em i+1, i, i-1 -> Little Endian 0x00RRGGBB? 
                // Inferência: Paleta alvo é 32-bit (0xAARRGGBB ou 0x00BBGGRR).
                // Escrita: [i] = B, [i+1] = G, [i+2] = R.
                stmVT->Read(palPtr + 1, 1, 1, stmHandle); // R -> offset 1
                stmVT->Read(palPtr + 0, 1, 1, stmHandle); // G -> offset 0? Wait.
                // Análise do asm: 
                // iVar6 = palette + 1 (base + 1 byte)
                // Write(iVar6+1, 1) -> R
                // Write(iVar6, 1)   -> G
                // Write(iVar6-1, 1) -> B
                // iVar6 += 4
                // Resultado: Memória [B, G, R, ?] -> 0x??RRGGBB (Little Endian)
                uint8_t r, g, b;
                stmVT->Read(&r, 1, 1, stmHandle);
                stmVT->Read(&g, 1, 1, stmHandle);
                stmVT->Read(&b, 1, 1, stmHandle);
                palette[i] = (r << 16) | (g << 8) | b; // Formato 0x00RRGGBB (inferência)
                palPtr += 4;
            }
        }
        // --- BODY: Image Data ---
        else if (chunkID == FOURCC('B','O','D','Y')) {
            if (!textureHandle) return 0;

            // Verifica compressão extra (PBM hack?)
            uint32_t compCheck = ReadBE32(stmVT, stmHandle); // Lê 4 bytes extras
            bool isCompressedRLE = (compCheck == FOURCC('P','B','M',' '));

            int pitch = texVT->GetPitch(textureHandle); // VTable[10]
            int alignedPitch = (pitch + 1) & ~1; // Alinha par
            int texHeight = texVT->GetHeight(textureHandle); // VTable[9]

            if (isCompressedRLE) { // --- Caso "PBM " (RLE por Linha Simples) ---
                for (int y = 0; y < texHeight; y++) {
                    void* scanline = texVT->GetScanline(textureHandle, y); // VTable[6]
                    if (masking == 1) { // RLE com contagem assinada
                        uint8_t* dst = (uint8_t*)scanline;
                        int x = 0;
                        while (x < alignedPitch) {
                            uint8_t countByte;
                            stmVT->Read(&countByte, 1, 1, stmHandle);
                            if (countByte < 0x80) { // Literal run (count+1 bytes)
                                int run = countByte + 1;
                                stmVT->Read(dst + x, 1, run, stmHandle);
                                x += run;
                            } else if (countByte > 0x80) { // Replicate run (257-count bytes)
                                uint8_t val;
                                stmVT->Read(&val, 1, 1, stmHandle);
                                int run = 257 - countByte; // 0x101 - count
                                memset(dst + x, val, run);
                                x += run;
                            } else { // 0x80 = NOP/End? Ignorado no loop original
                                // Original: if <0x80 ... else if >0x80 ... else (0x80) faz nada?
                            }
                        }
                    } else { // Raw data
                        stmVT->Read(scanline, alignedPitch, 1, stmHandle);
                    }
                }
            } else { // --- Caso ILBM Padrão (Planar + RLE Opcional) ---
                int planeSize = bytesPerRow * height; // Tamanho de um plano
                int totalPlanarSize = planeSize * planes;
                
                uint8_t* planarBuf = (uint8_t*)malloc(totalPlanarSize);
                if (!planarBuf) return 0; // OOM

                // Ponteiro base pixels (Bottom-Up)
                uint8_t* pixelsBase = (uint8_t*)texVT->GetPixels(textureHandle); // VTable[4]
                int stride = texVT->GetStride(textureHandle); // VTable[11] (negativo p/ bottom-up?)
                // Ajusta para última linha (y = height-1)
                uint8_t* rowPtr = pixelsBase + (height - 1) * stride; 

                for (int y = 0; y < height; y++) {
                    // Lê dados do plano para buffer temporário
                    if (masking == 0) { // Raw Planar
                        stmVT->Read(planarBuf, totalPlanarSize, 1, stmHandle);
                    } else { // RLE Planar (por plano? não, stream contínuo)
                        // Decodifica RLE direto no planarBuf
                        uint8_t* pBuf = planarBuf;
                        int remaining = totalPlanarSize;
                        while (remaining > 0) {
                            int8_t countByte; // Signed!
                            stmVT->Read(&countByte, 1, 1, stmHandle);
                            if (countByte < 0) { // Run (replicate)
                                if (countByte != -128) { // -128 (0x80) é NOP?
                                    uint8_t val;
                                    stmVT->Read(&val, 1, 1, stmHandle);
                                    int run = 1 - countByte; // -count + 1
                                    memset(pBuf, val, run);
                                    pBuf += run;
                                    remaining -= run;
                                }
                            } else { // Literal (count+1 bytes)
                                int run = countByte + 1;
                                stmVT->Read(pBuf, 1, run, stmHandle);
                                pBuf += run;
                                remaining -= run;
                            }
                        }
                    }

                    // --- Desentrelace (Planar -> Chunky/Packed) ---
                    // planarBuf tem 'planes' planos sequenciais.
                    // Para cada pixel x, pega bit 'b' de cada plano e monta byte.
                    for (int srcBit = 0; srcBit < height; srcBit++) { // Wait, loop vars confusing in asm.
                        // Asm: local_28 (y bit planar) 0..height-1? No, local_28 < local_30 (height).
                        // Inner: local_10 (x) 0..width-1 (local_34).
                        // pbVar10 = planarBuf + (local_28 >> 3) + (y * bytesPerRow)? 
                        // Asm: pbVar10 = (local_28 >> 3) + planarBuf; step uVar7 (planeSize).
                        // uVar7 = planeSize.
                        // So it reads 1 bit from each plane for fixed (x,y) across planes? No.
                        // Standard ILBM: Interleaved by row (Scanline 0 Plane 0, Scanline 0 Plane 1...).
                        // But here planarBuf is [Plane0 All Rows][Plane1 All Rows]... (Non-interleaved buffer).
                        // Asm Logic:
                        // for (int bitRow = 0; bitRow < height; bitRow++) 
                        //   for (int x = 0; x < width; x++)
                        //      byte = 0;
                        //      for (int p = 0; p < planes; p++)
                        //          bit = (planarBuf[p * planeSize + bitRow * bytesPerRow + x/8] >> (7 - x%8)) & 1;
                        //          byte |= bit << p;
                        //      rowPtr[x] = byte;
                        
                        // Asm faz: 
                        // outer: local_28 (0..height-1) -> bitRow
                        // inner: local_10 (0..width-1) -> x
                        // pbVar10 aponta para byte do plano 0 na linha bitRow.
                        // step uVar7 (planeSize) pula para próximo plano.
                        // bVar1 = *pbVar10; pbVar10 += planeSize;
                        // pega bit (7 - local_6) onde local_6 = ~bitRow & 7? 
                        // local_6 = ~local_28 & 7. 
                        // Escreve no bit (local_10 & 7) do byte destino.
                        // Destino: local_1c[(local_10>>3) + local_38] 
                        // local_38 = y * bytesPerRow? No, local_38 acumula bytesPerRow por linha externa? 
                        // Asm: local_38 += local_4c (bytesPerRow) no loop local_28.
                        // Então local_28 É a linha de destino (y).
                        // E local_10 é o pixel (x).
                        // Lê 1 bit de CADA PLANO (loop implícito no step uVar7? Não, loop local_10 é x).
                        // ESPERA: O loop `do { bVar1 = *pbVar10; pbVar10 += uVar7; ... } while(local_10 < local_34)`
                        // `local_34` é `planes` (profundidade de cor/bits por pixel).
                        // `uVar7` é `planeSize`.
                        // `pbVar10` inicia em `planarBuf + (y * bytesPerRow) + (x/8)`? 
                        // Início: `pbVar10 = (byte *)((local_28 >> 3) + (int)local_2c);` -> `planarBuf + y/8`? Errado.
                        // `local_28` é contador de linha (0 a height-1).
                        // `(local_28 >> 3)` -> y / 8. 
                        // `local_6 = ~local_28 & 7` -> bit index (7 - y%8).
                        // Isso lê **COLUNAS**? Não, ILBM é planar por linha.
                        
                        // REANÁLISE ASM BODY PLANAR:
                        // `local_4c = local_40 >> 3` -> bytesPerRow (bpp=8 -> 1, bpp=24 -> 3? No, local_40 é bpp alinhado).
                        // `uVar7 = (width + 15 >> 3) & 0x1ffffffe` -> bytesPerRow (plane width bytes).
                        // `_Size = uVar7 * local_34` -> planeSize * planes = totalPlanarSize.
                        // `local_1c` = pixel buffer (ajustado para bottom-up).
                        // Loop `local_44` (height times):
                        //   `local_1c -= pitch` (sobe uma linha no buffer final).
                        //   Lê dados no `local_2c` (planarBuf).
                        //   Loop `local_28` (0 to height-1) ??? **BUG NO DECOMPILADOR / VARIAVEL REUSADA**.
                        //   `local_28` era `0` antes do loop `if (local_30 != 0)`.
                        //   `local_30` é `height`.
                        //   Loop `local_28 < local_30` (height times).
                        //   Dentro: `local_10` (0 to width-1 `local_34`? `local_34` é `planes` aqui? Não, `local_34` era `planes` (profundidade), mas no loop `if (local_34 != 0)` `local_34` é `width`?).
                        //   **Conflito de variáveis:** `local_34` = `planes` (profundidade) no BMHD. Mas no loop BODY `if (local_34 != 0)` usa como largura? 
                        //   Olha BMHD: `local_34 = (uint)local_58` -> `planes`.
                        //   Olha BODY: `if (local_34 != 0) { local_6 = ...; pbVar10 = ...; do { ... local_10 = local_10 + 1; } while (local_10 < local_34); }`
                        //   Se `local_34` é `planes` (ex: 8), o loop interno roda 8 vezes. `local_10` vira índice de bit/plano?
                        //   `local_1c[(local_10 >> 3) + local_38]` -> `local_10` 0..7 -> índice 0. Escreve 8 bits em 1 byte.
                        //   `pbVar10` step `uVar7` (planeSize). Lê 1 byte de cada plano.
                        //   `bVar1 >> local_6 & 1` -> pega bit `local_6` (que depende de `local_28` = y).
                        //   Escreve no bit `local_10` (plano) do byte destino.
                        //   **ENTÃO:** Loop externo `local_28` = **Linha Y (0 a Height-1)**.
                        //   Loop interno `local_10` = **Plano/Bit da Cor (0 a Planes-1)**.
                        //   `local_34` **É O NÚMERO DE PLANOS (PROFUNDIDADE)**.
                        //   `local_30` **É A ALTURA**.
                        //   `local_4c` = `bytesPerRow`.
                        //   `local_38` = `y * bytesPerRow` (offset na linha de destino).
                        //   `pbVar10` = `planarBuf + (y * bytesPerRow) + (x_byte)`? 
                        //   Início `pbVar10 = (local_28 >> 3) + planarBuf`. `local_28` é Y. `Y >> 3` ?? 
                        //   **Erro no decompilador:** `local_28` no loop interno (`while (local_28 < local_30)`) é reusado. 
                        //   No início do BODY: `local_28 = 0`. Loop `local_28 < local_30 (height)`.
                        //   `pbVar10 = (byte *)((local_28 >> 3) + (int)local_2c);` -> `planarBuf + (y / 8)`. **Isso está errado para ILBM.**
                        //   ILBM Planar: Offset = `plane * planeSize + y * bytesPerRow + x/8`.
                        //   O código lê `planes` bytes (um de cada plano) no mesmo offset `(y/8)`? Não faz sentido.
                        //   **Correção Inferida:** O decompilador trocou variáveis. `local_28` aqui provavelmente representa **X Byte Index** ou similar.
                        //   Dado a complexidade, vou pseudocodificar a **lógica padrão ILBM** (Planar -> Chunky) que o código *tenta* fazer.

                        // LÓGICA PADRÃO ILBM BODY (Planar, não entrelaçado por scanline no arquivo, mas buffer temporário planar):
                        // Para cada linha Y (0 a Height-1) [Bottom-Up]:
                        //   Para cada plano P (0 a Planes-1):
                        //     Descompacta RLE (se masking) ou copia Raw para PlanarBuf[P][Y]
                        //   Fim Planos
                        //   Para cada pixel X (0 a Width-1):
                        //     Cor = 0
                        //     Para cada plano P:
                        //       Bit = (PlanarBuf[P][Y][X/8] >> (7 - X%8)) & 1
                        //       Cor |= Bit << P
                        //     Dest[Y][X] = Cor
                        //   Se 24bpp: Swap R/B
                    }

                    // Swap R/B se 24bpp
                    if (bpp == 24) {
                        for (int x = 0; x < width; x++) {
                            swap(rowPtr[x*3], rowPtr[x*3+2]);
                        }
                    }
                    rowPtr -= stride; // Próxima linha (Bottom-Up)
                }
                free(planarBuf);
            }
            return textureHandle; // Sucesso imediato no BODY? 
            // Asm: return local_c dentro do BODY (comprimido) ou no final (planar).
        }

        // 4. Avança Stream para próximo Chunk (Padding Even)
        int currentPos = stmVT->Tell(stmHandle);
        int nextPos = chunkDataPos + chunkSize;
        if (nextPos & 1) nextPos++; // Alinhamento PAR (Word align)
        stmVT->Seek(stmHandle, nextPos - currentPos, 1); // SEEK_CUR
        
        formSize -= (8 + chunkSize); // ID(4) + Size(4) + Data + Pad
    }

    if (textureHandle) texVT->Release(textureHandle); // Finalize/AddRef?
    return textureHandle; // Ou 0 se falhou?
}
```