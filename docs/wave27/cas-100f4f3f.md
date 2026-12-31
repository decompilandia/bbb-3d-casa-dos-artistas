# Relatório de Análise: `FUN_100f4f3f` (Blitz3D - BBB3D/Casa dos Artistas)

## 1. Nome Provável
**`Vorbis_CreateDecodeState`** ou **`vorbis_synthesis_init`** (inferência)
*   Inicializa uma estrutura de estado de decodificação Vorbis (`vorbis_dsp_state` ou similar), configurando tabelas de Huffman, vetores de piso/resíduo e árvores de decodificação acelerada (decode tree).

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4 *` | `pState` | **Saída**: Ponteiro para a estrutura de estado do decodificador (tamanho mínimo 0x28 bytes / 10 DWORDs). Zerada no início. |
| `param_2` | `undefined4 *` | `pInfo` | **Entrada**: Ponteiro para estrutura de info do codec (`vorbis_info` / `codec_setup_info`). Contém contagens de codebooks, floors, residues, maps, etc. |

## 3. Estruturas e Offsets (Inferidos)

### `pState` (param_1) - `vorbis_dsp_state` (parcial)
| Offset | Tipo | Campo Sugerido | Uso Observado |
| :--- | :--- | :--- | :--- |
| `+0x00` | `uint32` | `mode_count` / `vi_modes` | Cópia de `pInfo[0]`. |
| `+0x04` | `int` | `codebook_count` | `pInfo[1]` (total codebooks no header). |
| `+0x08` | `int` | `used_codebook_count` | Contagem de codebooks realmente usados (>0). |
| `+0x0C` | `void **` | `codebooks` | Array de ponteiros para `codebook` decodificados (`FUN_100f57f0`). |
| `+0x10` | `int16 *` | `map_codebook_idx` | Índice do codebook para cada mapping (short). Tamanho `used_codebook_count`. |
| `+0x14` | `void *` | `floor_data` | Buffer bruto alocado para dados de floor (`FUN_100d244c`). |
| `+0x18` | `int` | `max_codebook_dim` | Dimensão máxima encontrada nos codebooks. |
| `+0x1C` | `int` | `decode_tree_depth` | Profundidade da árvore de decodificação rápida (clamp 5..8). |
| `+0x20` | `uint32 *` | `decode_tree` | Tabela de aceleração (size `1 << depth`). |
| `+0x24` | `int` | `decode_tree_max_val` | Maior valor de codebook index encontrado. |

### `pInfo` (param_2) - `vorbis_info` / `codec_setup_info` (parcial)
| Offset | Tipo | Campo Sugerido |
| :--- | :--- | :--- |
| `+0x00` | `uint32` | `modes` / `vi_modes` |
| `+0x04` | `int` | `codebook_count` (total) |
| `+0x08` | `char *` | `codebook_used_flags` (array de bytes/bools, tamanho `codebook_count`) |
| `+0x0C` | `int *` | `map_codebook_indices` (array de ints, tamanho `mode_count`?) |

## 4. Chamadas Importantes (Imports/Internas)

| Endereço | Nome Sugerido | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_100f4aba` | `Vorbis_AllocCodebookArray` | `void *(char *flags, int count, int used)` | Aloca array de ponteiros para codebooks usados. |
| `FUN_100f57f0` | `Vorbis_DecodeCodebook` | `void *(void *raw_data)` | Decodifica/Instancia um codebook a partir de dados brutos. |
| `FUN_100f9314` | `qsort` / `Vorbis_SortCodebooks` | `void(void *base, int n, int size, cmp_func)` | Ordena codebooks (provavelmente por comprimento de código/canonical order). |
| `FUN_100a7530` | `_alloca_probe` / `StackChk` | `void()` | Verificação/ajuste de stack (prologue/epilogue). |
| `FUN_100d244c` | `Vorbis_Malloc` / `_ogg_malloc` | `void *(int pool, size_t size, char *file, int line)` | Alocador de memória do engine (com debug). |
| `FUN_100d2588` | `Vorbis_Free` / `_ogg_free` | `void(int pool, void *ptr, char *file, int line)` | Libera memória temporária. |
| `FUN_100f4c9a` | `Vorbis_InitFloorsResidues` | `void *(pInfo, int count, void *codebooks)` | Inicializa estruturas de Floor/Residue. |
| `FUN_100f52d5` | `Vorbis_CompareCodebooks` | `int(void *, void *)` | Comparador para `qsort` (ordena por `dim` ou `entries`). |
| `FUN_100f4a6c` | `Vorbis_CalcMaxDepth` | `int(void *floor_data)` | Calcula profundidade máxima da árvore de Huffman. |
| `FUN_100f57f0` (reuso) | `Vorbis_ReverseBits` | `uint32(uint32 val)` | Inverte bits (usado para canonical Huffman). |

## 5. Passo a Passo (Lógica Principal)

1.  **Zerar Estado**: `memset(pState, 0, 0x28)`.
2.  **Contar Codebooks Usados**: Itera `pInfo[2]` (flags de uso) para contar quantos codebooks estão marcados como usados (`iVar13`).
3.  **Preencher Cabeçalho**: Salva `mode_count`, `total_codebooks`, `used_codebooks` em `pState[0..2]`. Copia `pInfo[0]` para `pState[0]`.
4.  **Alocar Array Codebooks**: Chama `FUN_100f4aba` para alocar array de ponteiros (`puVar4`) para os codebooks usados.
5.  **Instanciar Codebooks**:
    *   Para cada codebook usado: chama `FUN_100f57f0` (decode) e armazena ponteiro no array temporário (stack `&stack0xffffffe0`).
    *   Ordena o array temporário via `qsort` (`FUN_100f9314`) usando comparador `LAB_100f52d5`.
6.  **Mapear Índices Originais -> Ordenados**:
    *   Aloca `pState[4]` (`map_codebook_idx`, array de `short`).
    *   Cria mapa inverso: para cada codebook ordenado, descobre seu índice original e salva a posição ordenada no slot do índice original.
    *   Copia mapa ordenado para `pState[4]`.
7.  **Libera Temporários**: Libera array `puVar4` (ponteiros brutos).
8.  **Inicializar Floors/Residues**: Chama `FUN_100f4c9a` -> resultado em `pState[3]`.
9.  **Extrair Mapas de Codebook por Mode**:
    *   Aloca `pState[5]` (short array) e `pState[6]` (char array).
    *   Itera modes (`pInfo[1]`), preenche `pState[5]` com índice do codebook do map e `pState[6]` com flag de uso/raw value.
10. **Construir Árvore de Decodificação Rápida (Fast Huffman Decode)**:
    *   Calcula profundidade ideal via `FUN_100f4a6c` (baseado em `pState[3]` / floor data). Clampa entre 5 e 8 bits (`pState[8]`).
    *   Aloca tabela `pState[7]` tamanho `1 << depth`.
    *   **Passo 1 (Entradas Diretas)**: Para cada codebook usado, se `codelen <= depth`, preenche entradas na tabela (`pState[7]`) com `index+1` (0 = não preenchido). Usa bit-reversal (`FUN_100f57f0`) para índice canônico.
    *   **Passo 2 (Entradas de Overflow/Busca)**: Para entradas vazias na tabela, calcula range de codebooks candidatos (`local_c` a `local_8`) via busca binária/linear nos codebooks ordenados. Codifica `(start_index << 15) | count` no entry da tabela (high bits = offset, low bits = count, sinalizado com bit 31/16 set).
11. **Retorno**: Retorna `0` (sucesso) ou `0xFFFFFFFF` (falha na alocação inicial).

## 6. Pseudocódigo Limpo (C-style)

```c
// Tipos inferidos
typedef struct VorbisCodebook VorbisCodebook;
typedef struct VorbisDspState VorbisDspState;
typedef struct VorbisInfo VorbisInfo;

// Assinaturas auxiliares (inferência)
void *Vorbis_AllocCodebookArray(char *used_flags, int total, int used_count);
void *Vorbis_DecodeCodebook(void *raw_data); // Também usado para ReverseBits
void Vorbis_SortCodebooks(void *base, int count, int size, int (*cmp)(void*, void*));
void *Vorbis_Malloc(int pool, size_t size, char *file, int line);
void Vorbis_Free(int pool, void *ptr, char *file, int line);
void *Vorbis_InitFloorsResidues(VorbisInfo *info, int used_cb_count, void **codebooks);
int Vorbis_CalcMaxDepth(void *floor_data);
int Vorbis_CompareCodebooks(void *a, void *b); // Compara dim/entries

// Estrutura Principal (inferência)
struct VorbisDspState {
    uint32_t mode_count;          // +0x00
    int total_codebooks;          // +0x04
    int used_codebook_count;      // +0x08
    VorbisCodebook **codebooks;   // +0x0C (Ordenados)
    int16_t *map_codebook_idx;    // +0x10 [used_codebook_count] Mapeia idx original -> idx ordenado
    void *floor_residue_data;     // +0x14 (Resultado de InitFloorsResidues)
    int max_codebook_dim;         // +0x18
    int decode_tree_depth;        // +0x1C (5..8)
    uint32_t *decode_tree;        // +0x20 [1 << depth]
    int decode_tree_max_val;      // +0x24
    // ... mais campos seguem
};

struct VorbisInfo {
    uint32_t modes;               // +0x00
    int total_codebooks;          // +0x04
    char *codebook_used_flags;    // +0x08 [total_codebooks]
    int *map_codebook_indices;    // +0x0C [modes] - Índice do codebook para cada mode
    // ...
};

int Vorbis_CreateDecodeState(VorbisDspState *state, VorbisInfo *info)
{
    // 1. Zerar Estado
    memset(state, 0, sizeof(VorbisDspState)); // 0x28 bytes

    int total_cbs = info->total_codebooks;
    char *used_flags = info->codebook_used_flags;

    // 2. Contar Codebooks Usados
    int used_cbs = 0;
    for (int i = 0; i < total_cbs; i++) {
        if (used_flags[i] > 0) used_cbs++;
    }

    state->mode_count = info->modes;
    state->total_codebooks = total_cbs;
    state->used_codebook_count = used_cbs;

    // 3. Alocar Array Temporário para Codebooks Usados
    VorbisCodebook **temp_cb_ptrs = Vorbis_AllocCodebookArray(used_flags, total_cbs, used_cbs);
    if (!temp_cb_ptrs) return -1; // 0xFFFFFFFF

    // 4. Decodificar Codebooks Usados para Stack/Temp Array
    //    Usa stack local (&stack0xffffffe0) como array de ponteiros temporário
    VorbisCodebook **sorted_cbs = (VorbisCodebook **)alloca(used_cbs * sizeof(void*));
    int idx = 0;
    for (int i = 0; i < total_cbs; i++) {
        if (used_flags[i] > 0) {
            // FUN_100f57f0 decodifica o codebook bruto
            sorted_cbs[idx] = Vorbis_DecodeCodebook(temp_cb_ptrs[idx]); 
            idx++;
        }
    }

    // 5. Ordenar Codebooks (Canonical Huffman Order)
    Vorbis_SortCodebooks(sorted_cbs, used_cbs, 4, Vorbis_CompareCodebooks);

    // 6. Alocar e Preencher Mapa: Original Index -> Sorted Index
    //    state->map_codebook_idx (short[])
    state->map_codebook_idx = Vorbis_Malloc(0, used_cbs * 2, "vorbis.c", 0x16A);
    
    // Inverte mapeamento: Para cada codebook ordenado, acha índice original
    int *original_indices = (int *)alloca(used_cbs * sizeof(int)); // Reusa stack
    idx = 0;
    for (int i = 0; i < total_cbs; i++) {
        if (used_flags[i] > 0) {
            original_indices[idx++] = i;
        }
    }
    
    // Para cada posição ordenada 'k', o codebook veio de original_indices[k]
    // Salva 'k' no slot do índice original.
    for (int k = 0; k < used_cbs; k++) {
        state->map_codebook_idx[original_indices[k]] = (int16_t)k;
    }

    // 7. Liberar array temporário bruto
    Vorbis_Free(0, temp_cb_ptrs, "vorbis.c", 0x173);
    
    // Atualiza ponteiro codebooks do estado para o array ORDENADO
    state->codebooks = Vorbis_Malloc(0, used_cbs * 4, "vorbis.c", 0x16A); // Realloc? Não, aloca novo e copia?
    // O código original copia de 'sorted_cbs' (stack) para 'state->codebooks' (heap) no loop final do bloco 6.
    // Correção: O código aloca state[4] (map), state[5], state[6]. state[4] é o map.
    // state->codebooks (offset 0x0C) é preenchido no loop: *(state[4] + i*4) = *puVar1 (do stack).
    // Assumindo que state[4] aqui é o array de codebooks ordenados (heap).
    // NOTA: Offsets 0x0C, 0x10, 0x14, 0x18 são usados sequencialmente para allocations.
    // 0x0C: Codebooks Ordenados (ptr array)
    // 0x10: Map Idx (short)
    // 0x14: Floor Data
    // 0x18: Max Dim
    
    // Pseudocódigo simplificado para alocações sequenciais:
    state->codebooks = Vorbis_Malloc(0, used_cbs * 4, "vorbis.c", 0x16A); // Offset 0x0C
    memcpy(state->codebooks, sorted_cbs, used_cbs * 4);

    // 8. Inicializar Floors/Residues
    state->floor_residue_data = Vorbis_InitFloorsResidues(info, used_cbs, state->codebooks); // Offset 0x14

    // 9. Processar Maps (Modes) -> Extrair Codebook Index por Mode
    int mode_count = info->modes; // pInfo[0]? Não, pInfo[1] é total_cbs. pInfo[0] é modes.
    int *map_cb_indices = info->map_codebook_indices; // pInfo[2]? Offset 0x0C?
    
    // Aloca state[5] (short array mode_count) e state[6] (char array mode_count)
    state->map_codebook_idx = Vorbis_Malloc(0, mode_count * 2, "vorbis.c", 0x177); // Offset 0x10 (Short)
    state->max_codebook_dim = Vorbis_Malloc(0, mode_count, "vorbis.c", 0x17D);     // Offset 0x18 (Char) - Nome confuso, é array de flags/vals
    
    int used_map_count = 0;
    for (int i = 0; i < mode_count; i++) {
        // Verifica flag no info? O código checa *(char*)(pInfo[2] + i) > 0
        // pInfo[2] parece ser array de flags por mode.
        if (info->mode_flags[i] > 0) { // Inferência: mode_flags
            state->map_codebook_idx[used_map_count] = (int16_t)map_cb_indices[i]; // Salva codebook index do map
            state->max_codebook_dim[used_map_count] = info->mode_flags[i];        // Salva flag/valor
            used_map_count++;
        }
    }
    // Ajusta contagem real de maps usados? O código usa 'param_2' (reusado) como contador.
    // state->used_codebook_count (0x08) não muda. 'used_map_count' vira 'param_2' local.

    // 10. Construir Fast Decode Tree (Huffman Accelerator)
    // Calcula profundidade baseada no floor_data (max codeword length?)
    int depth = Vorbis_CalcMaxDepth(state->floor_residue_data) - 4;
    if (depth < 5) depth = 5;
    if (depth > 8) depth = 8;
    state->decode_tree_depth = depth; // Offset 0x1C

    int tree_size = 1 << depth;
    state->decode_tree = Vorbis_Malloc(0, tree_size * 4, "vorbis.c", 0x187); // Offset 0x20
    memset(state->decode_tree, 0, tree_size * 4);
    state->decode_tree_max_val = 0; // Offset 0x24

    // Passo 1: Preencher entradas diretas (codelen <= depth)
    for (int i = 0; i < used_map_count; i++) {
        int cb_idx = state->map_codebook_idx[i]; // Índice do codebook ordenado
        VorbisCodebook *cb = state->codebooks[cb_idx];
        int codelen = cb->max_length; // Inferido: *(char*)(state[6] + i) -> comprimento max
        
        // Atualiza max_val
        if (state->decode_tree_max_val < cb_idx) state->decode_tree_max_val = cb_idx; // Ou valor do codebook?
        // O código compara com *(char*)(puVar3[6] + iVar10) que é o 'codelen' ou 'val'.
        // Se codelen <= depth:
        if (codelen <= depth) {
            uint32_t codeword = cb->codeword; // Inferido: FUN_100f57f0(*(state[4] + i*4)) -> pega codeword base?
            // FUN_100f57f0 aqui atua como ReverseBits(codeword) para canonical huffman.
            uint32_t rev_code = Vorbis_DecodeCodebook((void*)cb->codeword); // Reverse bits
            
            int spread = 1 << (depth - codelen);
            for (int k = 0; k < spread; k++) {
                uint32_t index = (k << codelen) | rev_code;
                state->decode_tree[index] = i + 1; // +1 para distinguir de 0 (empty)
            }
        }
    }

    // Passo 2: Preencher entradas vazias com ponteiros para busca linear (Overflow)
    // Estrutura da entrada: (StartIndex << 15) | Count | 0xFFFF0000 (Flag high bits)
    for (uint32_t i = 0; i < tree_size; i++) {
        if (state->decode_tree[i] == 0) {
            // Busca binária/linear nos codebooks ordenados para achar range [start, end)
            // cujos codewords (reversos) tem prefixo 'i'.
            // Codebooks estão ordenados por codeword (canonical).
            
            int start = 0; // lower_bound
            int end = used_map_count; // upper_bound
            
            // Lógica original complexa com local_c, local_8, FUN_100f57f0(i) (reverse bits de i)
            // Simplificado:
            uint32_t rev_prefix = Vorbis_DecodeCodebook((void*)i); // Reverse bits do índice da árvore
            
            // Acha primeiro codebook >= rev_prefix (considerando apenas bits relevantes)
            // Acha primeiro codebook >= rev_prefix com bits de padding (mask)
            
            int count = end - start;
            if (count > 0) {
                if (start > 0x7FFF) start = 0x7FFF;
                if (count > 0x7FFF) count = 0x7FFF;
                // Flag 0xFFFF0000 indica "overflow entry"
                state->decode_tree[i] = ((start | 0xFFFF0000) << 15) | count;
            }
        }
    }

    return 0; // Sucesso
}
```

## 7. Observações Finais
*   **Otimização de Stack**: Uso intensivo de `alloca` (`&stack0xffffffe0`) para arrays temporários de ponteiros (`sorted_cbs`, `original_indices`) evitando `malloc`/`free` internos.
*   **Canonical Huffman**: A ordenação (`qsort`) + bit-reversal (`FUN_100f57f0`) + preenchimento da `decode_tree` é implementação padrão de *Fast Huffman Decoding* (tabela de aceleração + fallback para busca linear/árvore).
*   **Gerenciamento de Memória**: Todas alocações usam pool `0` e passam arquivo/linha (`vorbis.c` linhas ~0x16A-0x187) para debug tracking.
*   **Estrutura `state`**: Parece ser uma struct "flat" (array de `uint32_t`/`void*`) onde offsets são calculados manualmente (`param_1[0]`, `param_1[1]`...), típica de C compilado para Blitz3D/BlitzMax ou engine C puro otimizado.