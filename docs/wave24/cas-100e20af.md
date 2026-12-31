# Relatório de Análise: Função de Inicialização de Módulo de Música (FMOD/Blitz3D)

## 1. Nome Provável
`Music_LoadModule` ou `FMOD_LoadMusicModule` (inferência)  
Função responsável por carregar um arquivo de música modular (formato tracker tipo .mod/.xm/.it) a partir de um stream, inicializando estruturas de padrões, instrumentos, samples e canais.

---

## 2. Parâmetros
| Nome | Tipo | Descrição |
|------|------|-----------|
| `param_1` | `uint` (ptr) | Ponteiro para **MusicContext** — estrutura de estado do módulo de música (tamanho ≥ 0x610 bytes). |
| `param_2` | `int *` | Ponteiro para **FileStream** — handle/estrutura de leitura de arquivo (usado por `FUN_100d3156`, `FUN_100d2ed8`, etc.). |

**Retorno**: `undefined4` — `1` em sucesso, `0` em falha (código de erro em `DAT_101337d8`).

---

## 3. Passo a Passo (Resumo Lógico)

1. **Validação de assinatura**  
   - Lê 4 bytes do stream (offset 0) e compara com `DAT_1011f840` (assinatura "MOD?" ou similar).  
   - Falha → `DAT_101337d8 = 10` (assinatura inválida).

2. **Leitura do cabeçalho principal**  
   - Seek para offset 4, lê `local_18` (tamanho total do arquivo ou data size).  
   - Seek para offset 0, inicializa campos fixos do contexto:
     - `ctx->max_channels = 64` (0x40)
     - `ctx->format_version = 4`
     - Callbacks em `0x60c` e `0x608`
     - `ctx->buffer_size = 0x100`
     - Zera múltiplas regiões (0x1f0, 0x234, 0x274, 0x2b4, 0x2f4, 0x334 — cada 0x40 bytes)
     - `DAT_1013ce74` (array global de 0x100 ints) preenchido com -1.

3. **Leitura de metadados básicos**  
   - Lê 0x1a bytes para `ctx+0x34` (nome/título do módulo).  
   - Lê 3 `uint16`: `num_instruments` (0x14c), `num_patterns` (0x158), `num_samples` (0x15c).  
   - Lê 2 `uint16`: `ctx+0x32` (versão/flags), `ctx+0x5c8` (outra versão).  
   - Lê 5 bytes: flags em `0x1ec`, `buffer_size` recalculado em `0x4b4`, `0x164`, `0x168`.

4. **Tabelas de nomes/índices**  
   - Lê 0x40 bytes para `ctx+0x16c` (nomes de instrumentos?) e `ctx+0x1ac` (nomes de patterns?).  
   - Lê `num_instruments` bytes para `ctx+0x4c5` (mapa de instrumento → sample).  
   - Encontra o maior índice de sample referenciado → `ctx->max_instrument_index = max_idx + 1`.

5. **Tabelas de offsets (globais)**  
   - Lê `num_patterns` `uint32` para `DAT_1013ca74` (offsets de patterns no arquivo).  
   - Lê `num_samples` `uint32` para `DAT_1013d674` (offsets de samples).  
   - Lê `max_instrument_index` `uint32` para `DAT_1013d274` (offsets de dados de sample).

6. **Alocações principais**  
   - `ctx->channels = alloc(num_channels * 0x7c)` (0x140)  
   - `ctx->patterns = alloc(num_patterns * 0x2c8)` (0x13c)  
   - `ctx->sample_ptrs = alloc(num_samples * 4)` (0x138) — array de ponteiros para Sample.

7. **Carregamento de Patterns** (loop `num_patterns`)  
   - Para cada pattern: seek para offset em `DAT_1013ca74[i]`, valida assinatura "PATT" (`DAT_1011f80c`).  
   - Lê 7 bytes de header (0x1d0–0x1d6), 1 `uint16` (0x1cc), 2 bytes (0x1ce–0x1cf), 1 byte (0x1c).  
   - Lê 0x1a bytes de nome (offset 0).  
   - Lê 0xf0 bytes para `0x1d7` (dados de notas/efeitos?).  
   - Processa flags de canal (0xc0, 0x117, 0x16f) com mapeamento de bits 0–3 → 1,4,2,8.  
   - Lê 3 blocos de 0x4b bytes cada (pares `byte` + `uint16`) para offsets 0xc2, 0x11a, 0x172.  
   - Zera flags se byte de controle < 2.

8. **Carregamento de Samples** (se `num_samples > 0`)  
   - Aloca array de ponteiros `ctx->sample_ptrs`.  
   - Para cada sample:  
     - Cria objeto som via `FUN_100c5c0b(0xfffffffe, 0x2130)` → armazena em `sample_ptrs[i]`.  
     - Seek para `DAT_1013d674[i]`, valida assinatura "SAMP" (`DAT_1011f804`).  
     - Lê flags, sample rate index, volume, loop start/end/length (6 `uint32` em 0x10c–0x150).  
     - Lê `DAT_1013ce74[i]` (tamanho do dado do sample).  
     - Lê 4 bytes de config (0x154–0x157). Ajusta loop length.  
     - Default `0x148 = 0x20ab` se zero.  
     - Se loop length == 0 ou flag 0x1 set → normaliza loop para sample inteiro.  
     - Calcula tamanho do buffer de áudio (`param_1` local) considerando flags 0x10/0x40 (estéreo/16-bit?).  
     - Aloca buffer (`alloc(size + 0x20)`), armazena ponteiro+0x10 em `0x104`, base em `0x108`.

9. **Finalização de tabelas de sample data**  
   - `DAT_1013ce74[max_instrument_index] = local_18` (sentinela).  
   - `ctx->max_sample_slot = max(max_instrument_index, num_sample_slots)`.  
   - Aloca `ctx->sample_data_ptrs = alloc(max_sample_slot * 8)` (0x134).  
   - Para cada slot:  
     - Se offset == 0 → aloca buffer dummy 0x40.  
     - Senão: seek, lê `uint16` + `uint16` (tamanho comprimido?), seek +4, aloca buffer, lê dados comprimidos.  
   - Preenche slots restantes com buffers dummy 0x40.

10. **Descompressão / Upload de Samples** (loop `num_samples`)  
    - Para cada sample:  
      - Calcula `local_8` = tamanho do dado (diferença de offsets ou loop length ajustado por flags).  
      - Garante buffer temporário `local_10` ≥ `local_8`.  
      - Flags de formato: bit 0 → 0x80/0x100, versão 0x215 → 0x800, ≥0x214 → 0x400.  
      - Seek para offset do sample data.  
      - Se stream tipo 1 (memória?) → ponteiro direto; senão lê para buffer temporário (com possível desintercalação se flags 0x10/0x40).  
      - Chama `FUN_100c6afd(sample_ptr, data_ptr, flags)` → upload para FMOD/sound system.  
    - Libera buffer temporário.

11. **Retorno**  
    - Sucesso → `1`.  
    - Qualquer falha de alocação/leitura → `DAT_101337d8` = 0xC (memória), 0xD (criação som), 0xA (assinatura), etc. → `0`.

---

## 4. Globais / Estruturas (Offsets)

### MusicContext (`param_1`)
| Offset | Tamanho | Nome (inferência) | Descrição |
|--------|---------|-------------------|-----------|
| 0x030  | 1       | `format_version`  | = 4 |
| 0x032  | 2       | `module_version`  | 0x214/0x215 detectado |
| 0x140  | 4       | `channels`        | `alloc(num_channels * 0x7c)` |
| 0x13c  | 4       | `patterns`        | `alloc(num_patterns * 0x2c8)` |
| 0x138  | 4       | `sample_ptrs`     | `alloc(num_samples * 4)` |
| 0x134  | 4       | `sample_data_ptrs`| `alloc(max_sample_slot * 8)` |
| 0x14c  | 2       | `num_instruments` | |
| 0x158  | 2       | `num_patterns`    | |
| 0x15c  | 2       | `num_samples`     | |
| 0x160  | 4       | `max_channels`    | = 64 |
| 0x164  | 1       | `byte_164`        | |
| 0x168  | 1       | `byte_168`        | |
| 0x1ec  | 1       | `flags`           | |
| 0x4b4  | 4       | `buffer_size`     | Inicial 0x100, depois `(byte<<1)` |
| 0x1f0  | 0x40    | `zero_1f0`        | Zerado |
| 0x234  | 0x40    | `zero_234`        | Zerado |
| 0x274  | 0x40    | `zero_274`        | Zerado |
| 0x2b4  | 0x40    | `zero_2b4`        | Zerado |
| 0x2f4  | 0x40    | `zero_2f4`        | Zerado |
| 0x334  | 0x40    | `zero_334`        | Zerado |
| 0x16c  | 0x40    | `instrument_names`| |
| 0x1ac  | 0x40    | `pattern_names`   | |
| 0x4c5  | var     | `instrument_map`  | `num_instruments` bytes |
| 0x150  | 4       | `max_instrument_index` | max(map)+1 |
| 0x154  | 4       | `max_sample_slot` | max(max_instrument_index, num_sample_slots) |
| 0x5c8  | 2       | `version2`        | |
| 0x608  | 4       | `callback2`       | = `LAB_100e204b` |
| 0x60c  | 4       | `callback1`       | = `LAB_100e1e10` |

### Pattern (tamanho 0x2c8, em `ctx->patterns[i]`)
| Offset | Tamanho | Descrição |
|--------|---------|-----------|
| 0x000  | 0x1a    | Nome |
| 0x01c  | 1       | Byte de controle |
| 0x0c0  | 1       | Flags canais (bits 0-3 mapeados) |
| 0x0c1  | 1       | Byte controle bloco 1 |
| 0x0c2  | 0x4b    | 25 pares: `byte` + `uint16` |
| 0x113  | 4       | Bytes controle |
| 0x117  | 1       | Flags bloco 2 |
| 0x118  | 1       | Byte controle bloco 2 |
| 0x11a  | 0x4b    | 25 pares: `byte` + `uint16` |
| 0x16b  | 4       | Bytes controle |
| 0x16f  | 1       | Flags bloco 3 (bit 7 zera tudo) |
| 0x170  | 1       | Byte controle bloco 3 |
| 0x172  | 0x4b    | 25 pares: `byte` + `uint16` |
| 0x1cc  | 2       | `uint16` |
| 0x1ce  | 2       | Bytes |
| 0x1d0  | 7       | Header bytes |
| 0x1d7  | 0xf0    | Dados de pattern (notas/efeitos) |

### Sample (tamanho 0x2130, alocado por `FUN_100c5c0b`)
| Offset | Tamanho | Descrição |
|--------|---------|-----------|
| 0x104  | 4       | `data_ptr_aligned` (base+0x10) |
| 0x108  | 4       | `data_ptr` (base) |
| 0x10c  | 4       | `loop_start` |
| 0x110  | 4       | `loop_end` |
| 0x114  | 4       | `sample_length` / `loop_length` |
| 0x124  | 4       | `flags` (bits: 0=loop, 4=16-bit?, 6=stereo?, 7=ping-pong?, 8=?, 9=?, 10=?, 11=?) |
| 0x12c  | 1       | `sample_rate_idx` (0x145 no código) |
| 0x130  | 1       | `volume` |
| 0x145  | 1       | `flags2` (bits 1,4,6 usados) |
| 0x148  | 4       | `default_freq` = 0x20AB (8363 Hz?) |
| 0x14c  | 4       | ? |
| 0x150  | 4       | ? |
| 0x154  | 4       | Bytes de config |
| 0x156  | 1       | Byte |
| 0x157  | 1       | Byte |

### Globais (arrays estáticos)
| Símbolo | Offset base | Tamanho/item | Count | Descrição |
|---------|-------------|--------------|-------|-----------|
| `DAT_1013ca74` | — | 4 | `num_patterns` | Offsets de patterns no arquivo |
| `DAT_1013d674` | — | 4 | `num_samples` | Offsets de samples no arquivo |
| `DAT_1013d274` | — | 4 | `max_instrument_index` | Offsets de sample data |
| `DAT_1013ce74` | — | 4 | 0x100 (256) | Tamanhos de sample data / sentinela -1 |
| `DAT_1013ce78` | +4 | 4 | — | Parece ser `DAT_1013ce74[i+1]` (próximo offset) |
| `DAT_101337d8` | — | 4 | 1 | Código de erro global |
| `DAT_1011f840` | — | 4 | 1 | Assinatura módulo ("MOD\0"?) |
| `DAT_1011f80c` | — | 4 | 1 | Assinatura pattern ("PATT") |
| `DAT_1011f804` | — | 4 | 1 | Assinatura sample ("SAMP") |
| `DAT_1011f814` | — | string | — | Caminho source: `"F:\\dev\\fmodsrc372win\\src\\music_f..."` |

---

## 5. Chamadas Importantes

| Endereço | Nome (inferência) | Assinatura | Uso |
|----------|-------------------|------------|-----|
| `FUN_100d3156` | `Stream_Seek` | `(stream, offset, whence)` | Posiciona leitura |
| `FUN_100d2ed8` | `Stream_Read` | `(dst, size, count, stream)` | Lê bloco |
| `FUN_100d2fcc` | `Stream_ReadU16` | `(stream)` → `uint16` | Lê word little-endian |
| `FUN_100d2fa7` | `Stream_ReadU8` | `(stream)` → `byte` | Lê byte |
| `FUN_100d1d07` | `Mem_Cmp` / `Str_Cmp` | `(buf, sig, len)` → `int` | Compara assinatura (0=igual) |
| `FUN_100d25e1` | `Mem_Alloc` | `(zero, size, file, line)` → `ptr` | Alocação com debug |
| `FUN_100d2588` | `Mem_Free` | `(zero, ptr, file, line)` | Liberação |
| `FUN_100c5c0b` | `Sound_Create` | `(id, size)` → `Sample*` | Cria objeto sample FMOD |
| `FUN_100c6afd` | `Sound_Upload` | `(sample, data, flags)` | Envia dados de áudio |
| `FUN_100d244c` | `Mem_Realloc` / `Alloc` | `(zero, size, file, line)` → `ptr` | Buffer temporário |

---

## 6. Pseudocódigo Limpo

```c
// Tipos inferidos
typedef struct { uint32_t offset; uint32_t size; uint8_t *data; } SampleDataSlot;
typedef struct { /* 0x2c8 bytes */ } Pattern;
typedef struct { /* 0x2130 bytes */ uint32_t flags; uint32_t loop_start, loop_end, length; uint32_t data_ptr; } Sample;
typedef struct {
    uint8_t  format_version;        // +0x30
    uint16_t module_version;        // +0x32
    uint16_t version2;              // +0x5c8
    uint16_t num_instruments;       // +0x14c
    uint16_t num_patterns;          // +0x158
    uint16_t num_samples;           // +0x15c
    uint32_t max_channels;          // +0x160 = 64
    uint32_t buffer_size;           // +0x4b4
    uint8_t  flags;                 // +0x1ec
    uint8_t  byte_164, byte_168;    // +0x164, +0x168
    uint32_t max_instrument_index;  // +0x150
    uint32_t max_sample_slot;       // +0x154
    void    *channels;              // +0x140  [max_channels * 0x7c]
    Pattern *patterns;              // +0x13c  [num_patterns]
    Sample **sample_ptrs;           // +0x138  [num_samples]
    SampleDataSlot *sample_data;    // +0x134  [max_sample_slot]
    uint8_t  instrument_names[0x40];// +0x16c
    uint8_t  pattern_names[0x40];   // +0x1ac
    uint8_t  instrument_map[];      // +0x4c5  [num_instruments]
    void (*callback1)(void);        // +0x60c
    void (*callback2)(void);        // +0x608
} MusicContext;

// Globais
extern uint32_t g_pattern_offsets[];      // DAT_1013ca74
extern uint32_t g_sample_offsets[];       // DAT_1013d674
extern uint32_t g_sample_data_offsets[];  // DAT_1013d274
extern uint32_t g_sample_data_sizes[256]; // DAT_1013ce74 (init -1)
extern int      g_error_code;             // DAT_101337d8
extern char     g_sig_module[4];          // DAT_1011f840
extern char     g_sig_pattern[4];         // DAT_1011f80c
extern char     g_sig_sample[4];          // DAT_1011f804

int Music_LoadModule(MusicContext *ctx, FileStream *fs)
{
    uint8_t  tmp_buf[256];
    uint32_t temp_alloc = 0, temp_size = 0;
    uint32_t i, max_idx = 0;

    // 1. Verifica assinatura do módulo
    Stream_Seek(fs, 0, SEEK_SET);
    Stream_Read(tmp_buf, 1, 4, fs);
    if (Mem_Cmp(tmp_buf, g_sig_module, 4) != 0) {
        g_error_code = 10; return 0;
    }

    // 2. Cabeçalho principal
    Stream_Seek(fs, 4, SEEK_SET);
    uint32_t file_data_size = Stream_ReadU32(fs); // local_18
    Stream_Seek(fs, 0, SEEK_SET);

    ctx->max_channels = 64;
    ctx->format_version = 4;
    ctx->callback1 = (void*)LAB_100e1e10;
    ctx->callback2 = (void*)LAB_100e204b;
    ctx->buffer_size = 0x100;
    memset(ctx+0x1f0, 0, 0x40*6); // 6 regiões
    memset(g_sample_data_sizes, 0xFF, 256*4);

    Stream_Read(ctx+0x34, 1, 0x1A, fs); // título

    ctx->num_instruments = Stream_ReadU16(fs);
    ctx->num_patterns    = Stream_ReadU16(fs);
    ctx->num_samples     = Stream_ReadU16(fs);

    ctx->module_version = Stream_ReadU16(fs); // +0x32
    ctx->version2       = Stream_ReadU16(fs); // +0x5c8

    ctx->flags          = Stream_ReadU8(fs);  // +0x1ec
    ctx->buffer_size    = (Stream_ReadU8(fs) & 0xFF) << 1; // +0x4b4
    ctx->byte_164       = Stream_ReadU8(fs);
    ctx->byte_168       = Stream_ReadU8(fs);

    Stream_Seek(fs, 0xC, SEEK_CUR); // skip 12?
    Stream_Read(ctx+0x16C, 1, 0x40, fs); // instrument names
    Stream_Read(ctx+0x1AC, 1, 0x40, fs); // pattern names
    Stream_Read(ctx+0x4C5, 1, ctx->num_instruments, fs); // instrument->sample map

    // Acha maior índice de sample referenciado
    for (i = 0; i < ctx->num_instruments; i++) {
        uint8_t idx = ctx->instrument_map[i];
        if (idx != 0xFF && max_idx < idx) max_idx = idx;
    }
    ctx->max_instrument_index = max_idx + 1;

    // 3. Tabelas de offsets
    Stream_Read(g_pattern_offsets, 4, ctx->num_patterns, fs);
    Stream_Read(g_sample_offsets,  4, ctx->num_samples, fs);
    Stream_Read(g_sample_data_offsets, 4, ctx->max_instrument_index, fs);

    // 4. Alocações principais
    ctx->channels      = Mem_Alloc(0, ctx->max_channels * 0x7C, __FILE__, __LINE__);
    ctx->patterns      = Mem_Alloc(0, ctx->num_patterns * 0x2C8, __FILE__, __LINE__);
    if (ctx->num_samples)
        ctx->sample_ptrs = Mem_Alloc(0, ctx->num_samples * 4, __FILE__, __LINE__);

    // 5. Carrega Patterns
    for (i = 0; i < ctx->num_patterns; i++) {
        Pattern *p = &ctx->patterns[i];
        Stream_Seek(fs, g_pattern_offsets[i], SEEK_SET);
        Stream_Read(tmp_buf, 1, 4, fs);
        if (Mem_Cmp(tmp_buf, g_sig_pattern, 4) != 0) { g_error_code = 10; return 0; }

        Stream_Seek(fs, 0xC, SEEK_CUR);
        Stream_ReadU8(fs); Stream_ReadU8(fs); // skip 2
        p->byte_1D0 = Stream_ReadU8(fs);
        p->byte_1D1 = Stream_ReadU8(fs);
        p->byte_1D2 = Stream_ReadU8(fs);
        p->word_1CC = Stream_ReadU16(fs);
        p->byte_1CE = Stream_ReadU8(fs);
        p->byte_1CF = Stream_ReadU8(fs);
        p->byte_1D5 = Stream_ReadU8(fs);
        p->byte_1D6 = Stream_ReadU8(fs);
        p->byte_1C  = Stream_ReadU8(fs);

        Stream_Read(p->name, 1, 0x1A, fs);

        Stream_Seek(fs, 2, SEEK_CUR);
        Stream_ReadU8(fs); Stream_ReadU8(fs); // skip
        Stream_Seek(fs, 2, SEEK_CUR);
        Stream_Read(p+0x1D7, 1, 0xF0, fs);

        // Flags canais (0xC0)
        uint8_t b = Stream_ReadU8(fs);
        p->flags_c0 = 0;
        if (b & 1) p->flags_c0 |= 1;
        if (b & 2) p->flags_c0 |= 4;
        if (b & 4) p->flags_c0 |= 2;
        if (b & 8) p->flags_c0 |= 8;

        p->byte_C1 = Stream_ReadU8(fs);
        p->byte_113 = Stream_ReadU8(fs);
        p->byte_114 = Stream_ReadU8(fs);
        p->byte_115 = Stream_ReadU8(fs);
        p->byte_116 = Stream_ReadU8(fs);

        // Bloco 0xC2: 25 pares (byte, uint16)
        for (int k = 0; k < 25; k++) {
            p->block1[k].byte = Stream_ReadU8(fs);
            p->block1[k].word = Stream_ReadU16(fs);
        }
        Stream_ReadU8(fs); // skip
        if (p->byte_C1 < 2) p->flags_c0 = 0;

        // Flags 0x117
        p->byte_117 = 0;
        b = Stream_ReadU8(fs);
        if (b & 1) p->byte_117 |= 1;
        if (b & 2) p->byte_117 |= 4;
        if (b & 4) p->byte_117 |= 2;
        if (b & 8) p->byte_117 |= 8;

        p->byte_118 = Stream_ReadU8(fs);
        p->byte_16B = Stream_ReadU8(fs);
        p->byte_16C = Stream_ReadU8(fs);
        p->byte_16D = Stream_ReadU8(fs);
        p->byte_16E = Stream_ReadU8(fs);

        // Bloco 0x11A: 25 pares
        for (int k = 0; k < 25; k++) {
            p->block2[k].byte = Stream_ReadU8(fs);
            p->block2[k].word = Stream_ReadU16(fs);
        }
        Stream_ReadU8(fs);
        if (p->byte_118 < 2) p->byte_117 = 0;

        // Flags 0x16F
        p->byte_16F = 0;
        b = Stream_ReadU8(fs);
        if (b & 1) p->byte_16F |= 1;
        if (b & 2) p->byte_16F |= 4;
        if (b & 4) p->byte_16F |= 2;
        if (b & 8) p->byte_16F |= 8;
        if (b & 0x80) p->byte_16F = 0;

        p->byte_170 = Stream_ReadU8(fs);
        p->byte_1C3 = Stream_ReadU8(fs);
        p->byte_1C4 = Stream_ReadU8(fs);
        p->byte_1C5 = Stream_ReadU8(fs);
        p->byte_1C6 = Stream_ReadU8(fs);

        // Bloco 0x172: 25 pares
        for (int k = 0; k < 25; k++) {
            p->block3[k].byte = Stream_ReadU8(fs);
            p->block3[k].word = Stream_ReadU16(fs);
        }
        Stream_ReadU8(fs);
        if (p->byte_170 < 2) p->byte_16F = 0;
    }

    // 6. Carrega Samples (metadados)
    if (ctx->num_samples) {
        for (i = 0; i < ctx->num_samples; i++) {
            Sample *s = Sound_Create(0xFFFFFFFE, 0x2130);
            ctx->sample_ptrs[i] = s;
            if (!s) { g_error_code = 0xD; return 0; }

            Stream_Seek(fs, g_sample_offsets[i], SEEK_SET);
            Stream_Read(tmp_buf, 1, 4, fs);
            if (Mem_Cmp(tmp_buf, g_sig_sample, 4) != 0) { g_error_code = 10; return 0; }

            Stream_Seek(fs, 0xC, SEEK_CUR);
            Stream_ReadU8(fs); Stream_ReadU8(fs);
            s->byte_145 = Stream_ReadU8(fs);

            uint8_t b = Stream_ReadU8(fs);
            s->flags = (s->flags & 0xFFFFFFE0) | 0x20;
            if (b & 2) s->flags |= 8;
            if (!(b & 0x10)) s->flags |= 0x21;
            else if (!(b & 0x40)) s->flags |= 0x22;
            else s->flags |= 0x24;

            s->byte_12C = Stream_ReadU8(fs); // sample rate idx
            Stream_Read(p->name, 1, 0x1A, fs); // nome do sample

            Stream_ReadU8(fs); Stream_ReadU8(fs);
            s->loop_start = Stream_ReadU32(fs);
            s->loop_end   = Stream_ReadU32(fs);
            s->length     = Stream_ReadU32(fs);
            s->dword_148  = Stream_ReadU32(fs);
            s->dword_14C  = Stream_ReadU32(fs);
            s->dword_150  = Stream_ReadU32(fs);
            g_sample_data_sizes[i] = Stream_ReadU32(fs);

            s->byte_154 = Stream_ReadU8(fs);
            s->byte_155 = Stream_ReadU8(fs);
            s->byte_157 = Stream_ReadU8(fs);
            s->length  -= s->loop_end;
            s->byte_156 = Stream_ReadU8(fs);

            if (s->dword_148 == 0) s->dword_148 = 0x20AB;
            if (s->length == 0 || (s->flags & 1)) {
                s->loop_end = 0;
                s->length   = s->loop_start;
                s->flags    = (s->flags & ~8) | 1;
            }

            // Calcula tamanho do buffer de áudio
            uint32_t buf_size = s->loop_start;
            if (s->flags & 0x10) buf_size <<= 1; // 16-bit
            if (s->flags & 0x40) buf_size <<= 1; // stereo

            if (s->data_ptr) Mem_Free(0, s->data_ptr, __FILE__, __LINE__);
            if (buf_size == 0) {
                s->data_ptr = 0;
            } else {
                s->data_ptr_aligned = 0;
                void *raw = Mem_Alloc(0, buf_size + 0x20, __FILE__, __LINE__);
                if (!raw) { g_error_code = 0xC; return 0; }
                s->data_ptr = (uint8_t*)raw + 0x10;
                s->data_ptr_aligned = (uint32_t)s->data_ptr;
            }
        }
    }

    // 7. Tabela de sample data (slots)
    g_sample_data_sizes[ctx->max_instrument_index] = file_data_size;
    ctx->max_sample_slot = max(ctx->max_instrument_index, g_sample_data_sizes[ctx->max_instrument_index]? ...); // inferido
    ctx->sample_data = Mem_Alloc(0, ctx->max_sample_slot * 8, __FILE__, __LINE__);
    if (!ctx->sample_data) { g_error_code = 0xC; return 0; }

    for (i = 0; i < ctx->max_sample_slot; i++) {
        if (g_sample_data_offsets[i] == 0) {
            ctx->sample_data[i].size = 0x40;
            ctx->sample_data[i].data = Mem_Alloc(0, 0x40, __FILE__, __LINE__);
            if (!ctx->sample_data[i].data) { g_error_code = 0xC; return 0; }
        } else {
            Stream_Seek(fs, g_sample_data_offsets[i], SEEK_SET);
            uint16_t w1 = Stream_ReadU16(fs);
            uint16_t w2 = Stream_ReadU16(fs);
            Stream_Seek(fs, 4, SEEK_CUR);
            ctx->sample_data[i].size = w2;
            ctx->sample_data[i].data = Mem_Alloc(0, w1, __FILE__, __LINE__);
            if (!ctx->sample_data[i].data) { g_error_code = 0xC; return 0; }
            Stream_Read(ctx->sample_data[i].data, 1, w1, fs);
        }
    }
    // Preenche slots restantes com dummy
    for (; i < ctx->max_sample_slot; i++) { ... same dummy ... }

    // 8. Descompressão / Upload dos samples
    for (i = 0; i < ctx->num_samples; i++) {
        Sample *s = ctx->sample_ptrs[i];
        uint32_t data_size;
        if (g_sample_data_sizes[i] < g_sample_data_sizes[i+1])
            data_size = g_sample_data_sizes[i+1] - g_sample_data_sizes[i];
        else {
            data_size = s->loop_start;
            if (s->flags & 0x10) data_size <<= 1;
            if (s->flags & 0x40) data_size <<= 1;
        }

        if (s->loop_start) {
            // Garante buffer temporário
            if (temp_size < data_size) {
                if (temp_alloc) Mem_Free(0, temp_alloc, __FILE__, __LINE__);
                temp_alloc = Mem_Alloc(0, data_size, __FILE__, __LINE__);
                if (!temp_alloc) { g_error_code = 0xC; return 0; }
                temp_size = data_size;
            }

            uint32_t upload_flags = s->flags;
            if (!(g_instrument_map[i] & 1)) upload_flags |= 0x80;
            else upload_flags |= 0x100;

            if (ctx->module_version == 0x215) upload_flags |= 0x800;
            else if (ctx->module_version >= 0x214) upload_flags |= 0x400;

            Stream_Seek(fs, g_sample_data_offsets[g_instrument_map[i]], SEEK_SET);
            void *src;
            if (*(int*)fs == 1) { // memory stream?
                src = fs[3] + fs[2] + g_sample_data_offsets[...];
            } else {
                if ((upload_flags & 0xC00) == 0 && (upload_flags & 0x10)) {
                    Stream_Read(temp_alloc, 2, data_size >> 1, fs); // deinterleave?
                } else {
                    Stream_Read(temp_alloc, 1, data_size, fs);
                }
                src = temp_alloc;
            }
            Sound_Upload(s, src, upload_flags);
        }
    }
    if (temp_alloc) Mem_Free(0, temp_alloc, __FILE__, __LINE__);

    return 1;
}
```

---

## 7. Observações Finais
- O formato parece ser um **módulo tracker proprietário** (assinaturas "MOD", "PATT", "SAMP") com suporte a compressão de sample data (blocos com `uint16` size + data).
- A estrutura `MusicContext` é grande e mantém tudo em memória: patterns, samples, buffers de áudio, tabelas de mapeamento.
- O código usa **FMOD 3.72** (string de caminho `fmodsrc372win`) — `FUN_100c5c0b`/`FUN_100c6afd` são wrappers da API FMOD (`FSOUND_Sample_Alloc`, `FSOUND_Sample_Upload`).
- Flags de sample (`0x10`, `0x40`, `0x1`, `0x8`, `0x20`) correspondem a `FSOUND_16BITS`, `FSOUND_STEREO`, `FSOUND_LOOP_NORMAL`, `FSOUND_LOOP_BIDI`, etc.
- **Inferências marcadas** nos comentários e nomes de campos. Offsets exatos vêm do código; nomes são baseados em padrões conhecidos de trackers/FMOD.