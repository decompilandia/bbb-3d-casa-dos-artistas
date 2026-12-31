# Relatório de Análise: Carregador de Módulo XM (Extended Module)

## 1. Nome Provável
**`LoadXMModule`** / **`CarregarModuloXM`**  
*(inferência: baseada na assinatura "Extended Module" e estrutura de dados compatível com formato XM)*

---

## 2. Parâmetros
| Nome | Tipo | Descrição |
|------|------|-----------|
| `param_1` | `uint` (endereço) | Ponteiro para estrutura **`MusicModule`** (contexto do módulo de música) |
| `param_2` | `int` (handle) | Handle de arquivo/stream aberto (origem dos dados) |

---

## 3. Passo a Passo

### 3.1 Validação de Assinatura
1. Posiciona stream no início (`FUN_100d3156(param_2, 0, 0)`).
2. Lê 17 bytes (0x11) para buffer local.
3. Compara com string **"Extended Module"** (assinatura XM).
4. Se falhar → erro `DAT_101337d8 = 10` (assinatura inválida).

### 3.2 Inicialização da Estrutura Principal (`param_1`)
| Offset | Valor | Significado (inferência) |
|--------|-------|--------------------------|
| `+0x15c` | 0 | Contador total de samples |
| `+0x30` | 3 | Tipo/formato do módulo (3 = XM) |
| `+0x60c` | `LAB_100e4468` | Ponteiro para função de callback/player |
| `+0x4b4` | 0x100 | Buffer size / flags de reprodução |
| `+0x1ec` | 0x40 | Flags de estado inicial |

### 3.3 Leitura do Cabeçalho Principal (20 bytes em `+0x34`)
Lê 0x14 bytes contendo metadados do módulo.

### 3.4 Verificação de Versão
- Lê byte de versão; espera **0x1A** (versão 1.04 do formato XM).
- Se diferente → erro `DAT_101337d8 = 0xB`.

### 3.5 Leitura de Metadados Principais (pula 0x3C bytes de header estendido)
| Offset | Fonte | Descrição |
|--------|-------|-----------|
| `+0x14c` | word | Número de patterns (`num_patterns`) |
| `+0x5c6` | word | Versão do formato (ex: 0x0104) |
| `+0x160` | word | Número de canais (`num_channels`) |
| `+0x158` | word | Número de instrumentos (`num_instruments`) |
| `+0x5c8` | word | Flags globais / default global volume |
| `+0x164` | word | Tempo padrão |
| `+0x168` | word | BPM padrão |

### 3.6 Tabela de Pan por Canal (256 bytes em `+0x4C5`)
Lê 0x100 bytes → posições de pan por canal (0-255).  
Calcula `max_channel_used` (`+0x150`) = maior índice de canal não-zero + 1.

### 3.7 Alocação e Leitura de **Patterns** (ordens + dados)
- `num_orders` = word lido anteriormente (armazenado em `local_20`).
- `num_orders_effective` = `max(num_orders, max_channel_used)` → `+0x154`.
- Aloca array de **pattern slots** em `+0x134`: `num_orders_effective * 8` bytes.
  - Cada slot: `[uint16 num_rows, uint32 data_ptr]`.
- Para cada order (pattern):
  1. Lê header do pattern (4 bytes: packed size, num_rows).
  2. Aloca buffer de dados: `num_rows * num_channels * 5` bytes (5 bytes/canal/linha: note, ins, vol, fx, fxparam).
  3. Descompacta dados linha a linha:
     - **Modo normal** (bit 7 = 0): lê 5 bytes brutos por canal.
     - **Modo compactado** (bit 7 = 1): bits 0-4 indicam quais dos 5 bytes estão presentes; lê apenas os marcados.
  4. Pós-processa: note `0x61` → `0xFF` (note off); volume > `0x80` → 0.

### 3.8 Preenchimento de Patterns Vazios
Se `num_orders < max_channel_used`, preenche slots restantes com pattern vazio (64 linhas, dados zerados).

### 3.9 Alocação e Leitura de **Instrumentos**
- Aloca buffer em `+0x13C`: `num_instruments * 0x2C8` (712 bytes/ins).
- Para cada instrumento:
  1. Lê header do sample (tamanho + nome 22 bytes).
  2. Lê `num_samples` (word, máx 16).
  3. Lê 96 bytes de envelope/volume/pan + 48 bytes de key-map + bytes de config (vibrato, fadeout, etc.).
  4. Ajusta flags: se envelope points < 2 → desliga sustain/loop.
  5. Para cada sample (até 16):
     - Cria handle via `FUN_100c5c0b` (engine de som).
     - Lê header do sample (length, loop start/end, volume, flags, fine tune, pan, etc.).
     - Processa flags: 16-bit, loop, ping-pong, ping-pong forward, etc.
     - Aloca buffer de áudio se length > 0.
     - Lê dados de áudio do stream → buffer temporário → converte/processa via `FUN_100c6710` / `FUN_100c6afd`.
     - Samples não usados → marcados "Invalid Sample".

### 3.10 Construção da Tabela Global de Samples
- Conta total de samples válidos (`+0x15C`).
- Aloca array em `+0x138`: `total_samples * 4` (ponteiros para handles).
- Preenche sequencialmente percorrendo instrumentos.

### 3.11 Retorno
- Sucesso → `return 1`.
- Qualquer falha de alocação/leitura → `DAT_101337d8 = 0xC` (out of memory / erro I/O) → `return 0`.

---

## 4. Globais / Estruturas (Offsets)

### 4.1 Estrutura `MusicModule` (base `param_1`)
| Offset | Tipo | Nome (inferência) | Descrição |
|--------|------|-------------------|-----------|
| `+0x30` | `byte` | `module_type` | 3 = XM |
| `+0x34` | `byte[20]` | `header_raw` | Header bruto do módulo |
| `+0x134` | `uint` | `pattern_slots_ptr` | Array de `PatternSlot[num_orders_eff]` |
| `+0x138` | `uint` | `sample_table_ptr` | Array de `SampleHandle*[total_samples]` |
| `+0x13C` | `uint` | `instruments_ptr` | Buffer `Instrument[num_instruments]` |
| `+0x140` | `uint` | `pattern_data_pool` | Pool temporário? (não usado depois) |
| `+0x14C` | `uint16` | `num_patterns` | |
| `+0x150` | `uint16` | `max_channel_used` | |
| `+0x154` | `uint16` | `num_orders_effective` | |
| `+0x158` | `uint16` | `num_instruments` | |
| `+0x15C` | `int` | `total_samples` | Contador global |
| `+0x160` | `uint16` | `num_channels` | |
| `+0x164` | `uint16` | `default_tempo` | |
| `+0x168` | `uint16` | `default_bpm` | |
| `+0x4B4` | `uint` | `playback_flags` | Inicializado com 0x100 |
| `+0x4C5` | `byte[256]` | `channel_pan` | Pan por canal (0-255) |
| `+0x5C6` | `uint16` | `format_version` | Ex: 0x0104 |
| `+0x5C8` | `uint16` | `global_volume` / flags | |
| `+0x60C` | `void*` | `player_callback` | `LAB_100e4468` |
| `+0x1EC` | `byte` | `state_flags` | Inicializado com 0x40 |

### 4.2 `PatternSlot` (8 bytes, em `+0x134`)
| Offset | Tipo | Nome |
|--------|------|------|
| `+0x0` | `uint16` | `num_rows` |
| `+0x4` | `uint32*` | `row_data` | Ponteiro para `RowData[num_rows * num_channels]`

### 4.3 `RowData` (5 bytes por canal)
| Offset | Tipo | Nome |
|--------|------|------|
| `+0x0` | `byte` | `note` (0xFF = note off) |
| `+0x1` | `byte` | `instrument` |
| `+0x2` | `byte` | `volume` (0-64, 0xFF = none) |
| `+0x3` | `byte` | `effect_type` |
| `+0x4` | `byte` | `effect_param` |

### 4.4 `Instrument` (0x2C8 = 712 bytes, em `+0x13C`)
| Offset | Tipo | Nome |
|--------|------|------|
| `+0x00` | `char[22]` | `name` |
| `+0x16` | `uint16` | `num_samples` |
| `+0x18` | `uint32` | `sample_header_size` |
| `+0x1C` | `uint16*` | `sample_map[16]` | Índices na tabela global de samples |
| `+0x20` | `SampleHandle*[16]` | `sample_handles` | Ponteiros para handles de sample |
| `+0x60` | `byte[96]` | `envelope_data` | Volume/pan envelopes |
| `+0xC0` | `byte` | `vol_sustain` |
| `+0xC1` | `byte` | `vol_loop_start` |
| `+0x112` | `byte` | `pan_sustain` |
| `+0x113` | `byte` | `pan_loop_start` |
| `+0x117` | `byte` | `vol_fadeout` |
| `+0x118` | `byte` | `vibrato_type` |
| `+0x16A` | `byte` | `vibrato_sweep` |
| `+0x16B` | `byte` | `vibrato_depth` |
| `+0x16C` | `byte` | `vibrato_rate` |
| `+0x1C7` | `uint16` | `volume` (0-64) |
| `+0x1C8` | `uint16` | `panning` (0-255) |
| `+0x1CC` | `uint16` | `fadeout` |

### 4.5 `SampleHandle` (criado via `FUN_100c5c0b`, offsets observados)
| Offset | Tipo | Nome |
|--------|------|------|
| `+0x104` | `uint32` | `data_ptr_aligned` | `data_ptr + 0x10` |
| `+0x108` | `uint32` | `data_ptr` | Buffer de áudio |
| `+0x10C` | `uint32` | `length` | Em bytes/amostras |
| `+0x110` | `uint32` | `loop_start` | |
| `+0x114` | `uint32` | `loop_end` | |
| `+0x124` | `uint32` | `flags` | Bitfield: 1=16bit, 2=loop, 4=pingpong, 8=?, 0x10=stereo?, 0x40=?, 0x800=?, 0x1000=? |
| `+0x125` | `byte` | `flags2` | Bit 7 limpo após load |
| `+0x130` | `byte` | `volume` | 0-64 |
| `+0x146` | `byte` | `fine_tune` | -128..127 |
| `+0x147` | `byte` | `panning` | 0-255 |
| `+0x158` | `uint32` | `original_length` | |

---

## 5. Chamadas Importantes (Funções de Engine / I/O)

| Endereço | Nome (inferência) | Descrição |
|----------|-------------------|-----------|
| `FUN_100d3156` | `Stream_Seek` | Posiciona stream (offset, whence) |
| `FUN_100d2ed8` | `Stream_Read` | Lê `count * size` bytes para buffer |
| `FUN_100d2fa7` | `Stream_ReadByte` | Lê 1 byte (retorna `byte`) |
| `FUN_100d2fcc` | `Stream_ReadWord` | Lê 2 bytes little-endian (retorna `uint16`) |
| `FUN_100d1d07` | `Mem_Cmp` / `Str_Cmp` | Compara memória/string |
| `FUN_100d25e1` | `Mem_Alloc` | Aloca memória (size, debug_file, debug_line) |
| `FUN_100d2588` | `Mem_Free` | Libera memória |
| `FUN_100d3235` | `Stream_Tell` | Retorna posição atual |
| `FUN_100c5c0b` | `Sound_CreateSample` | Cria handle de sample no mixer |
| `FUN_100c6710` | `Sound_LoadSampleData` | Carrega/converte dados de áudio no handle |
| `FUN_100c6afd` | `Sound_ProcessSample` | Processa sample (compressão, conversão) |
| `FUN_100c6028` | `Sound_FreeSample` | Libera handle de sample |
| `DAT_101337d8` | `g_last_error` | Código de erro global (0xB=bad format, 0xC=OOM/IO, 10=bad sig) |

---

## 6. Pseudocódigo Limpo

```c
// Tipos inferidos
typedef struct { uint16 num_rows; uint8* row_data; } PatternSlot;
typedef struct { uint8 note, ins, vol, fx, fxp; } PatternNote;
typedef struct { /* 712 bytes */ } Instrument;
typedef struct { /* offsets vistos em FUN_100c5c0b */ } SampleHandle;

int LoadXMModule(MusicModule* mod, StreamHandle stream) {
    // 1. Verifica assinatura "Extended Module"
    Stream_Seek(stream, 0, SEEK_SET);
    char sig[17];
    if (Stream_Read(stream, sig, 1, 17) != 17) return SetError(ERR_IO);
    if (memcmp(sig, "Extended Module", 17) != 0) return SetError(ERR_BAD_SIGNATURE);

    // 2. Inicializa estrutura
    memset(mod, 0, sizeof(*mod));
    mod->module_type = 3;                    // +0x30
    mod->player_callback = PlayerCallback;   // +0x60C = LAB_100e4468
    mod->playback_flags = 0x100;             // +0x4B4
    mod->state_flags = 0x40;                 // +0x1EC

    // 3. Lê header principal (20 bytes em +0x34)
    if (Stream_Read(stream, mod->header_raw, 1, 20) != 20) return SetError(ERR_IO);

    // 4. Versão (byte 0x1A = 1.04)
    if (Stream_ReadByte(stream) != 0x1A) return SetError(ERR_BAD_VERSION);

    // 5. Pula extended header (tamanho lido como dword)
    uint32 ext_header_len = Stream_ReadDWord(stream);
    Stream_Seek(stream, 0x3C + ext_header_len, SEEK_SET);

    // 6. Metadados principais
    mod->num_patterns      = Stream_ReadWord(stream); // +0x14C
    mod->format_version    = Stream_ReadWord(stream); // +0x5C6
    mod->num_channels      = Stream_ReadWord(stream); // +0x160
    mod->num_orders        = Stream_ReadWord(stream); // local_20
    mod->num_instruments   = Stream_ReadWord(stream); // +0x158
    mod->global_volume     = Stream_ReadWord(stream); // +0x5C8
    mod->default_tempo     = Stream_ReadWord(stream); // +0x164
    mod->default_bpm       = Stream_ReadWord(stream); // +0x168

    // 7. Tabela de pan por canal (256 bytes)
    Stream_Read(stream, mod->channel_pan, 1, 256);    // +0x4C5
    mod->max_channel_used = 0;
    for (int i = 0; i < mod->num_channels; i++)
        if (mod->channel_pan[i]) mod->max_channel_used = i + 1;

    // 8. Aloca slots de pattern (orders efetivos)
    mod->num_orders_effective = max(mod->num_orders, mod->max_channel_used);
    mod->pattern_slots = Mem_Alloc(mod->num_orders_effective * sizeof(PatternSlot));
    if (!mod->pattern_slots) return SetError(ERR_OOM);

    // 9. Lê cada pattern
    for (int ord = 0; ord < mod->num_orders; ord++) {
        uint32 pattern_header_pos = Stream_Tell(stream);
        uint16 packed_size = Stream_ReadWord(stream);
        uint16 num_rows    = Stream_ReadWord(stream);

        PatternSlot* slot = &mod->pattern_slots[ord];
        slot->num_rows = num_rows;
        slot->row_data = Mem_Alloc(num_rows * mod->num_channels * sizeof(PatternNote));
        if (!slot->row_data) return SetError(ERR_OOM);

        // Descompacta linhas
        PatternNote* dst = (PatternNote*)slot->row_data;
        for (int row = 0; row < num_rows; row++) {
            for (int ch = 0; ch < mod->num_channels; ch++) {
                uint8 flag = Stream_ReadByte(stream);
                if ((flag & 0x80) == 0) { // modo normal: 5 bytes
                    dst->note = flag;
                    dst->ins  = Stream_ReadByte(stream);
                    dst->vol  = Stream_ReadByte(stream);
                    dst->fx   = Stream_ReadByte(stream);
                    dst->fxp  = Stream_ReadByte(stream);
                } else {                  // modo compactado
                    dst->note = (flag & 1) ? Stream_ReadByte(stream) : 0;
                    dst->ins  = (flag & 2) ? Stream_ReadByte(stream) : 0;
                    dst->vol  = (flag & 4) ? Stream_ReadByte(stream) : 0;
                    dst->fx   = (flag & 8) ? Stream_ReadByte(stream) : 0;
                    dst->fxp  = (flag & 0x10) ? Stream_ReadByte(stream) : 0;
                }
                // Fixups
                if (dst->note == 0x61) dst->note = 0xFF; // note off
                if (dst->vol > 0x80)   dst->vol = 0;
                dst++;
            }
        }
        Stream_Seek(stream, pattern_header_pos + packed_size, SEEK_SET);
    }

    // 10. Preenche patterns vazios se necessário
    for (int ord = mod->num_orders; ord < mod->num_orders_effective; ord++) {
        mod->pattern_slots[ord].num_rows = 64;
        mod->pattern_slots[ord].row_data = Mem_Alloc(64 * mod->num_channels * sizeof(PatternNote));
        if (!mod->pattern_slots[ord].row_data) return SetError(ERR_OOM);
        memset(mod->pattern_slots[ord].row_data, 0, 64 * mod->num_channels * sizeof(PatternNote));
    }

    // 11. Aloca e lê instrumentos
    mod->instruments = Mem_Alloc(mod->num_instruments * sizeof(Instrument));
    if (!mod->instruments) return SetError(ERR_OOM);

    mod->total_samples = 0;
    for (int ins_idx = 0; ins_idx < mod->num_instruments; ins_idx++) {
        Instrument* ins = &mod->instruments[ins_idx];
        uint32 ins_header_pos = Stream_Tell(stream);
        uint32 ins_header_size = Stream_ReadDWord(stream);

        Stream_Read(stream, ins->name, 1, 22);
        ins->num_samples = Stream_ReadWord(stream);
        if (ins->num_samples > 16) return SetError(ERR_BAD_FORMAT);

        // Sample map (16 words) + envelope data (96) + keymap (48) + config bytes
        Stream_Read(stream, ins->sample_map, 2, 16);
        Stream_Read(stream, ins->envelope_data, 1, 96);
        Stream_Read(stream, ins->keymap, 1, 48);
        // ... lê bytes de config (vibrato, fadeout, etc.) nos offsets conhecidos ...

        // Ajusta flags de envelope
        if (ins->vol_sustain < 2) ins->vol_loop_start = 0;
        if (ins->pan_sustain < 2) ins->pan_loop_start = 0;

        // 12. Processa samples do instrumento
        for (int smp = 0; smp < ins->num_samples; smp++) {
            SampleHandle* sh = Sound_CreateSample(-1, 0x2130); // FUN_100c5c0b
            if (!sh) return SetError(ERR_OOM);
            mod->total_samples++;
            ins->sample_handles[smp] = sh;

            // Lê header do sample
            Stream_Read(stream, &sh->length, 4, 1);      // +0x10C
            Stream_Read(stream, &sh->loop_start, 4, 1);  // +0x110
            Stream_Read(stream, &sh->loop_end, 4, 1);    // +0x114
            sh->flags = Stream_ReadByte(stream) & 0xFF;  // +0x124 (low byte)
            sh->fine_tune = Stream_ReadByte(stream);     // +0x147
            sh->volume = Stream_ReadByte(stream);        // +0x130
            sh->panning = Stream_ReadByte(stream);       // +0x146
            // ... lê nome do sample (22 bytes) ...

            // Processa flags de formato
            uint8 fmt = Stream_ReadByte(stream);
            if (fmt & 1) sh->flags |= 0x2;   // 16-bit
            if (fmt & 2) sh->flags |= 0x4;   // loop
            if (fmt & 0x10) sh->flags |= 0x10; // stereo?
            if (fmt & 0x20) sh->flags |= 0x40; // ping-pong?

            // Ajusta loop se não loop
            if ((sh->flags & 1) && sh->loop_end == 0) {
                sh->loop_start = 0;
                sh->loop_end = sh->length;
                sh->flags |= 1;
            }

            sh->original_length = sh->length;
            if (sh->flags & 0x10) sh->length <<= 1; // stereo
            if (sh->flags & 0x40) sh->length <<= 1; // 16-bit

            // Aloca buffer de áudio
            if (sh->length > 0) {
                sh->data_ptr = Mem_Alloc(sh->length + 0x20);
                if (!sh->data_ptr) return SetError(ERR_OOM);
                sh->data_ptr_aligned = sh->data_ptr + 0x10;
            } else {
                sh->data_ptr = 0;
            }

            // Lê dados de áudio do stream para buffer temporário
            uint8* tmp_buf = Mem_Alloc(sh->original_length + 0x10);
            Stream_Read(stream, tmp_buf, 1, sh->original_length);
            Sound_LoadSampleData(-1, tmp_buf, sh->flags | 0xA130, 0, sh->original_length);
            Mem_Free(tmp_buf);
        }

        // Samples não usados -> "Invalid Sample"
        for (int smp = ins->num_samples; smp < 16; smp++) {
            ins->sample_handles[smp] = (SampleHandle*)"Invalid Sample";
        }

        Stream_Seek(stream, ins_header_pos + ins_header_size, SEEK_SET);
    }

    // 13. Constrói tabela global de samples
    if (mod->total_samples > 0) {
        mod->sample_table = Mem_Alloc(mod->total_samples * sizeof(SampleHandle*));
        if (!mod->sample_table) return SetError(ERR_OOM);

        int idx = 0;
        for (int ins_idx = 0; ins_idx < mod->num_instruments; ins_idx++) {
            Instrument* ins = &mod->instruments[ins_idx];
            for (int smp = 0; smp < ins->num_samples; smp++) {
                mod->sample_table[idx++] = ins->sample_handles[smp];
            }
        }
    }

    return 1; // Sucesso
}

// Helpers
int SetError(int code) {
    g_last_error = code; // DAT_101337d8
    return 0;
}
```

---

## 7. Observações Finais
- O código implementa **carregamento completo de módulos XM (FastTracker 2)** com suporte a:
  - Compactação de patterns (delta encoding por canal)
  - Envelopes de volume/pan
  - Vibrato, fadeout, panning
  - Samples 8/16-bit, mono/stereo, loop/ping-pong
- A estrutura `MusicModule` parece ser o contexto principal do **player de música do jogo**.
- Funções `FUN_100c5c0b` / `FUN_100c6710` / `FUN_100c6afd` pertencem ao **subsistema de som (FMOD-like ou engine próprio)**.
- Offsets marcados como **(inferência)** baseiam-se em padrões de uso e conhecimento do formato XM.