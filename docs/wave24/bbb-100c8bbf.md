# Relatório de Análise: Função de Descompressão Inflater (zlib)

## 1. Nome Provável
`InflateDecompress` ou `ZlibInflateLoop` (inferência: implementação do loop principal de descompressão DEFLATE/RFC 1951, compatível com zlib).

## 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (ECX/Stack) | `uint` / `InflaterState*` | `state` | Ponteiro para a estrutura de estado do descompressor (contexto zlib). |
| `param_2` (EDX/Stack) | `int *` / `ZStream*` | `strm` | Ponteiro para a estrutura de stream (z_stream) contendo buffers de entrada/saída e contadores. |
| `param_3` (Stack) | `int` | `flush` / `status` | Código de controle de flush (ex: `Z_NO_FLUSH`, `Z_FINISH`) ou status de retorno anterior. |

## 3. Estruturas e Offsets Identificados (Globais/Contextos)

### Estrutura `InflaterState` (ponteiro `iVar5` / `param_1`)
| Offset | Tipo | Nome Sugerido | Uso Observado |
| :--- | :--- | :--- | :--- |
| `+0x04` | `int *` | `huffman_state` | Ponteiro para array de estado da máquina de Huffman (índice 0 = state atual). |
| `+0x1C` | `uint` | `bitbuf` | Buffer de bits pendentes (bit buffer). |
| `+0x20` | `int *` | `bitcnt_ptr` | Ponteiro para contador de bits válidos no buffer (geralmente `&stream->avail_in` ou similar). |
| `+0x28` | `byte *` | `window_start` | Início da janela deslizante (history buffer). |
| `+0x2C` | `byte *` | `window_end` | Fim da janela deslizante (limite superior). |
| `+0x30` | `byte *` | `write_ptr` | Ponteiro de escrita atual na janela (`next_out`). |
| `+0x34` | `byte *` | `read_ptr` / `next_out` | Ponteiro de leitura/escrita atual (atualizado no loop). |

### Estrutura `ZStream` / `StreamState` (ponteiro `piVar6` / `param_2`)
| Índice | Offset | Tipo | Nome Sugerido | Uso Observado |
| :--- | :--- | :--- | :--- | :--- |
| `[0]` | `+0x00` | `byte *` | `next_in` | Ponteiro para próximo byte de entrada. |
| `[1]` | `+0x04` | `uint` | `avail_in` | Bytes disponíveis na entrada. |
| `[2]` | `+0x08` | `int` | `total_in_offset` | Offset base para cálculo de `total_in` (ponteiro para início do buffer de entrada atual). |
| `[6]` | `+0x18` | `char *` | `msg` | Ponteiro para string de erro (ex: "invalid literal/length code"). |

### Array de Estado Huffman (`piVar3` = `state->huffman_state`)
| Índice | Offset Relativo | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `[0]` | `+0x00` | `int` | `mode` | Estado atual da máquina (0..9). |
| `[1]` | `+0x04` | `int` | `len` / `dist` | Comprimento do match (state 6) ou distância base (state 2,4). |
| `[2]` | `+0x08` | `int` | `ptr` / `table_ptr` | Ponteiro para tabela Huffman atual ou offset. |
| `[3]` | `+0x0C` | `int` | `bits_needed` | Bits necessários para ler da stream. |
| `[4]` | `+0x10` | `int` | `literal_bits` | Bits para códigos literais/comprimento (offset `+0x11` = byte extra). |
| `[5]` | `+0x14` | `int` | `dist_table_ptr` | Ponteiro base tabela de distância. |
| `[6]` | `+0x18` | `int` | `dist_bits` | Bits para códigos de distância. |

### Tabela Global
| Endereço | Nome Sugerido | Descrição |
| :--- | :--- | :--- |
| `DAT_100fa628` | `inflate_mask` | Array de máscaras de bits: `(1 << n) - 1` para `n = 0..16` (inferência: padrão zlib). |

### Strings de Erro
| Endereço | Conteúdo |
| :--- | :--- |
| `s_invalid_literal_length_code_100f9410` | `"invalid literal/length code"` |
| `s_invalid_distance_code_100f93f8` | `"invalid distance code"` |

## 4. Passo a Passo (Lógica do Algoritmo)

A função implementa uma **máquina de estados baseada em `switch`** para descompressão DEFLATE streaming. O loop principal (`do...while(true)`) processa bits do stream de entrada (`param_2`) e escreve na janela de saída (`param_1`).

1.  **Inicialização do Frame**: Carrega variáveis locais (`local_8`=next_in, `local_c`=avail_in, `puVar10`=write_ptr, `param_1`=bitbuf, `param_2`=bitcnt_ptr) da estrutura de estado. Calcula `local_10` (espaço livre contíguo na janela circular até o fim ou até `write_ptr`).
2.  **Switch Principal (`*piVar3` = `mode`)**:
    *   **Case 0 (START/INIT)**: Verifica espaço mínimo (257 bytes) e bits (10). Chama `FUN_100ca060` (inferência: `inflate_dynamic`/`inflate_fixed` - setup de tabelas Huffman). Se falha, vai para erro (state 7/8). Inicializa `bits_needed` e `table_ptr` para state 1.
    *   **Case 1 (DECODE_LIT_LEN)**: Loop para garantir `bits_needed` no buffer. Lê da tabela de literal/comprimento (`piVar3[2]` + índice mascarado).
        *   Se código == 0 (Literal): Vai para **State 6** (emitir byte).
        *   Se código tem bit 0x40 (Length): Calcula bits extras, vai para **State 2**.
        *   Se código tem bit 0x20 (Invalid): Erro **State 9**.
        *   Senão (End of Block): Vai para **State 7**.
    *   **Case 2 (DECODE_LEN_EXTRA)**: Lê bits extras de comprimento. Atualiza `len`. Prepara `bits_needed` e `table_ptr` para distância. Vai para **State 3**.
    *   **Case 3 (DECODE_DIST)**: Loop para bits de distância. Lê da tabela de distância.
        *   Se inválido (bit 0x40 sem 0x10): Erro **State 9**.
        *   Senão: Calcula bits extras de distância, vai para **State 4**.
    *   **Case 4 (DECODE_DIST_EXTRA)**: Lê bits extras de distância. Atualiza `dist`. Vai para **State 5**.
    *   **Case 5 (COPY_MATCH)**: Copia `len` bytes de `write_ptr - dist` para `write_ptr` (janela circular).
        *   Gerencia wrap-around da janela (`window_end` -> `window_start`).
        *   Se buffer de saída cheio: Chama `FUN_100c96ce` (flush output), atualiza ponteiros, continua.
        *   Fim da cópia: Volta para **State 0**.
    *   **Case 6 (EMIT_LITERAL)**: Escreve 1 byte literal em `write_ptr`. Gerencia wrap/flush igual ao Case 5. Volta para **State 0**.
    *   **Case 7 (BLOCK_DONE/FLUSH)**: Alinha bits (byte-align). Chama `FUN_100c96ce` (flush final). Se `write_ptr == window_end` (buffer cheio): **State 8** (retorna `Z_STREAM_END`/1). Senão: Retorna `Z_OK`/0 (precisa mais saída).
    *   **Case 8 (STREAM_END)**: Retorna `Z_STREAM_END` (1).
    *   **Case 9 (ERROR)**: Retorna `Z_DATA_ERROR` (-3).
    *   **Default**: Retorna `Z_STREAM_ERROR` (-2).
3.  **Saídas de Falta de Dados (Labels `LAB_100c902d`, `LAB_100c9095`)**: Se `avail_in == 0` durante leitura de bits, salva estado atual nas structs e retorna `Z_BUF_ERROR` (0 ou -5 dependendo do contexto, aqui parece retornar 0 indicando "precisa mais input").

## 5. Chamadas Importantes

| Endereço | Nome Sugerido | Protótipo Estimado | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_100ca060` | `InflateSetupTables` / `inflate_table` | `int (char literal_bits, char dist_bits, int lit_table, int dist_table, InflaterState* state, ZStream* strm)` | Inicializa tabelas Huffman (bloco dinâmico/fixo). Retorna 0=OK, !=0=Erro. |
| `FUN_100c96ce` | `InflateFlushWindow` / `updatewindow` | `int (InflaterState* state, ZStream* strm, int flush)` | Esvazia janela de saída para `next_out` do usuário. Atualiza `write_ptr`, `read_ptr`, `total_out`. Retorna status. |

## 6. Pseudocódigo Limpo

```c
// Inferência de tipos baseada no uso zlib padrão
typedef struct {
    byte *next_in;      // +0x00
    uint  avail_in;     // +0x04
    int   total_in_base;// +0x08 (offset para cálculo total_in)
    // ... outros campos z_stream ...
    char *msg;          // +0x18
} ZStream;

typedef struct {
    int  *huffman_state;// +0x04
    uint  bitbuf;       // +0x1C
    int  *bitcnt_ptr;   // +0x20 (aponta para avail_in ou similar)
    byte *window_start; // +0x28
    byte *window_end;   // +0x2C
    byte *write_ptr;    // +0x30 (next_out interno)
    byte *read_ptr;     // +0x34 (posição de escrita atual)
} InflaterState;

// Máscaras globais: inflate_mask[n] = (1u << n) - 1
extern uint inflate_mask[]; // DAT_100fa628

int InflateDecompress(InflaterState *state, ZStream *strm, int flush) {
    // Locais
    byte *next_in   = strm->next_in;
    uint  avail_in  = strm->avail_in;
    uint  bitbuf    = state->bitbuf;
    int  *bitcnt    = state->bitcnt_ptr; // Usado como contador de bits no buffer
    byte *write_ptr = state->read_ptr;   // +0x34
    byte *window_end= state->window_end; // +0x2C
    byte *window_start = state->window_start; // +0x28
    int  *huf_state = state->huffman_state;   // +0x04

    // Espaço contíguo livre na janela circular
    size_t window_free;
    if (write_ptr < state->write_ptr) // +0x30
        window_free = state->write_ptr - write_ptr - 1;
    else
        window_free = window_end - write_ptr;

    while (true) {
        switch (huf_state[0]) { // mode

        case 0: // INIT_BLOCK
            // Precisa de espaço (257) e bits (10) para header Huffman
            if (window_free > 256 && avail_in >= 10) {
                // Salva estado rápido
                state->bitcnt_ptr = bitcnt;
                state->bitbuf     = bitbuf;
                strm->avail_in    = avail_in;
                strm->next_in     = next_in;
                state->read_ptr   = write_ptr;

                // Setup tabelas (Fixed/Dynamic)
                // huf_state[4]=literal_bits, [5]=dist_table_ptr, [6]=dist_bits
                // byte em (huf_state+0x11) = dist_bits (char)
                int ret = InflateSetupTables(
                    (char)huf_state[4], 
                    *(byte*)((int)huf_state + 0x11), 
                    huf_state[5], 
                    huf_state[6], 
                    state, strm
                );

                // Restaura registradores locais
                next_in   = strm->next_in;
                avail_in  = strm->avail_in;
                bitbuf    = state->bitbuf;
                bitcnt    = state->bitcnt_ptr;
                write_ptr = state->read_ptr;
                // Recalcula window_free
                if (write_ptr < state->write_ptr) window_free = state->write_ptr - write_ptr - 1;
                else window_free = window_end - write_ptr;

                if (ret != 0) {
                    huf_state[0] = (ret != 1) ? 7 : 8; // Bad block / Stream End
                    break;
                }
            }
            // Fallthrough para State 1 se não teve espaço/bits ou setup ok
            huf_state[3] = (uint)*(byte*)(huf_state + 4); // bits_needed = literal_bits
            huf_state[2] = huf_state[5];                  // table_ptr = lit_table_ptr
            huf_state[0] = 1;
            // FALLTHROUGH

        case 1: // DECODE_LIT_OR_LEN
            // Garante bits no buffer
            while ((uint)*bitcnt < (uint)huf_state[3]) {
                if (avail_in == 0) goto NEED_INPUT;
                *bitcnt += 8;
                bitbuf |= (uint)*next_in << (*bitcnt & 0x1F); // Little-endian bit load
                next_in++;
                avail_in--;
            }
            // Decodifica símbolo
            byte *tbl_entry = (byte*)(huf_state[2] + (inflate_mask[huf_state[3]] & bitbuf) * 8);
            *bitcnt -= tbl_entry[1];
            bitbuf >>= tbl_entry[1];
            byte code = *tbl_entry;
            uint val  = (uint)code;

            if (val == 0) { // Literal
                huf_state[0] = 6;
                huf_state[2] = *(int*)(tbl_entry + 4); // Valor do literal
            }
            else if ((code & 0x10) == 0) { // Length code (bit 4 clear? Inferência: zlib usa bit 4 para length)
                if ((code & 0x40) == 0) { // Tem bits extras
                    huf_state[3] = val;           // bits extras
                    huf_state[2] = (int)(tbl_entry + *(int*)(tbl_entry + 4) * 8); // Tabela extra
                } else { // (code & 0x40) != 0 -> Length base
                    if ((code & 0x20) == 0) { // Invalid code (Reserved)
                        huf_state[0] = 9;
                        strm->msg = "invalid literal/length code";
                        goto ERROR_EXIT;
                    }
                    // End of Block (code & 0x20)
                    huf_state[0] = 7;
                }
            }
            else { // Distance code (bit 4 set) - Inferência: estrutura zlib mistura tabelas ou isso é transição
                huf_state[2] = val & 0xF;       // Dist extra bits
                huf_state[1] = *(int*)(tbl_entry + 4); // Dist base
                huf_state[0] = 2;               // Vai ler extra bits de comprimento primeiro? Não, padrão zlib: Len -> Dist.
                // Correção lógica: Case 1 decodifica Len. Se for Len, vai para Case 2 (Len Extra).
                // O código original no Case 1: se (bVar2 & 0x10)==0 -> Len. Se (bVar2 & 0x40)==0 -> Extra bits. Senão -> Base/End.
                // Se (bVar2 & 0x10)!=0 -> Dist? Não, zlib decodifica Len, depois Dist.
                // O código original Case 1: else { piVar3[2] = uVar7 & 0xf; piVar3[1] = *(int*)(local_18+4); *piVar3 = 2; }
                // Isso sugere que a tabela unificada retorna Distancia direta? Ou é um bug de decompilação.
                // Assumindo padrão zlib: Case 1 = Decode Len. Se Len tem extra -> State 2. Se Len base -> State 3 (Decode Dist).
                // Mas o asm vai para State 2. State 2 lê extra bits para Len. State 3 decodifica Dist.
                // O bloco `else` (bit 0x10 set) no Case 1 original define State 2 com `uVar7 & 0xf` (bits) e base.
                // Isso parece ser o tratamento de **Length com bits extras** (bit 0x10 clear no zlib standard?).
                // Vou seguir o ASM literalmente:
            }
            break;

        case 2: // READ_LEN_EXTRA_BITS
            while ((uint)*bitcnt < (uint)huf_state[2]) { // huf_state[2] = bits needed
                if (avail_in == 0) goto NEED_INPUT;
                *bitcnt += 8;
                bitbuf |= (uint)*next_in << (*bitcnt & 0x1F);
                next_in++; avail_in--;
            }
            val = inflate_mask[huf_state[2]] & bitbuf;
            bitbuf >>= huf_state[2];
            *bitcnt -= huf_state[2];
            huf_state[1] += val; // Length = base + extra
            huf_state[0] = 3;
            // Prepara Decode Distance
            huf_state[3] = (uint)*(byte*)((int)huf_state + 0x11); // dist_bits
            huf_state[2] = huf_state[6];                          // dist_table_ptr
            // FALLTHROUGH

        case 3: // DECODE_DIST
            while ((uint)*bitcnt < (uint)huf_state[3]) {
                if (avail_in == 0) goto NEED_INPUT;
                *bitcnt += 8;
                bitbuf |= (uint)*next_in << (*bitcnt & 0x1F);
                next_in++; avail_in--;
            }
            tbl_entry = (byte*)(huf_state[2] + (inflate_mask[huf_state[3]] & bitbuf) * 8);
            *bitcnt -= tbl_entry[1];
            bitbuf >>= tbl_entry[1];
            code = *tbl_entry;
            val = (uint)code;

            if ((code & 0x10) == 0) { // Dist code com extra bits ou invalido
                if ((code & 0x40) == 0) { // Extra bits
                    huf_state[3] = val;
                    huf_state[2] = (int)(tbl_entry + *(int*)(tbl_entry + 4) * 8);
                } else { // Invalid dist (bit 0x40 set, 0x10 clear)
                    huf_state[0] = 9;
                    strm->msg = "invalid distance code";
                    goto ERROR_EXIT;
                }
            } else { // Dist base (bit 0x10 set)
                huf_state[2] = val & 0xF;       // Extra bits count
                huf_state[3] = *(int*)(tbl_entry + 4); // Base distance
                huf_state[0] = 4;
            }
            break;

        case 4: // READ_DIST_EXTRA_BITS
            while ((uint)*bitcnt < (uint)huf_state[2]) {
                if (avail_in == 0) goto NEED_INPUT;
                *bitcnt += 8;
                bitbuf |= (uint)*next_in << (*bitcnt & 0x1F);
                next_in++; avail_in--;
            }
            val = inflate_mask[huf_state[2]] & bitbuf;
            bitbuf >>= huf_state[2];
            *bitcnt -= huf_state[2];
            huf_state[3] += val; // Distance = base + extra
            huf_state[0] = 5;
            // FALLTHROUGH

        case 5: // COPY_MATCH (Length = huf_state[1], Distance = huf_state[3])
            {
                int len = huf_state[1];
                int dist = huf_state[3];
                byte *src = write_ptr - dist;
                
                // Ajusta src para janela circular (wrap around)
                if ((uint)(write_ptr - window_start) < (uint)dist) {
                    src = window_end - (dist - (write_ptr - window_start));
                }

                while (len > 0) {
                    if (window_free == 0) { // Buffer cheio -> Flush
                        state->bitcnt_ptr = bitcnt;
                        state->bitbuf     = bitbuf;
                        strm->avail_in    = avail_in;
                        strm->next_in     = next_in;
                        state->read_ptr   = write_ptr;
                        
                        flush = InflateFlushWindow(state, strm, flush);
                        
                        write_ptr = state->read_ptr;
                        bitcnt    = state->bitcnt_ptr;
                        bitbuf    = state->bitbuf;
                        // Recalcula window_free
                        if (write_ptr < state->write_ptr) window_free = state->write_ptr - write_ptr - 1;
                        else window_free = window_end - write_ptr;
                        if (window_free == 0) goto NEED_OUTPUT; // Ainda cheio
                    }
                    *write_ptr++ = *src++;
                    if (src == window_end) src = window_start;
                    if (write_ptr == window_end) write_ptr = window_start;
                    window_free--;
                    len--;
                }
                huf_state[0] = 0; // Próximo bloco/símbolo
            }
            break;

        case 6: // EMIT_LITERAL (Value in huf_state[2])
            if (window_free == 0) {
                if (write_ptr == window_end) {
                    window_free = state->write_ptr - window_start; // Wrap?
                    // Lógica complexa de flush no ASM original
                    // Simplificado: Flush se cheio
                    state->bitcnt_ptr = bitcnt; state->bitbuf = bitbuf;
                    strm->avail_in = avail_in; strm->next_in = next_in;
                    state->read_ptr = write_ptr;
                    flush = InflateFlushWindow(state, strm, flush);
                    write_ptr = state->read_ptr; bitcnt = state->bitcnt_ptr; bitbuf = state->bitbuf;
                    if (write_ptr < state->write_ptr) window_free = state->write_ptr - write_ptr - 1;
                    else window_free = window_end - write_ptr;
                    if (window_free == 0) goto NEED_OUTPUT;
                }
            }
            *write_ptr++ = (byte)huf_state[2];
            window_free--;
            if (write_ptr == window_end) write_ptr = window_start;
            huf_state[0] = 0;
            break;

        case 7: // BLOCK_DONE / FLUSH_ALIGN
            // Alinha bitbuf para byte boundary
            if (*bitcnt >= 8) {
                *bitcnt -= 8;
                next_in--;
                avail_in++;
            }
            state->bitcnt_ptr = bitcnt; state->bitbuf = bitbuf;
            strm->avail_in = avail_in; strm->next_in = next_in;
            state->read_ptr = write_ptr;
            flush = InflateFlushWindow(state, strm, flush);
            
            write_ptr = state->read_ptr;
            bitcnt = state->bitcnt_ptr; bitbuf = state->bitbuf;
            
            if (state->write_ptr == write_ptr) { // Janela cheia (output full)
                huf_state[0] = 8; // Precisa de mais espaço de saída
            }
            // FALLTHROUGH para salvar estado e retornar

        case 8: // NEED_OUTPUT_SPACE (Z_STREAM_END ou Z_BUF_ERROR)
            // Salva estado final
            state->bitcnt_ptr = bitcnt; state->bitbuf = bitbuf;
            strm->avail_in = avail_in; strm->next_in = next_in;
            strm->avail_in = avail_in; // duplicado no asm
            state->read_ptr = write_ptr;
            // Atualiza total_in (ponteiro - base)
            // strm->total_in += next_in - strm->total_in_base; // Inferência
            InflateFlushWindow(state, strm, flush); // Final flush
            return (huf_state[0] == 8) ? 1 : 0; // Z_STREAM_END : Z_OK (precisa output)

        case 9: // DATA_ERROR
        ERROR_EXIT:
            state->bitcnt_ptr = bitcnt; state->bitbuf = bitbuf;
            strm->avail_in = avail_in; strm->next_in = next_in;
            state->read_ptr = write_ptr;
            InflateFlushWindow(state, strm, flush);
            return -3; // Z_DATA_ERROR

        default: // STREAM_ERROR
            state->bitcnt_ptr = bitcnt; state->bitbuf = bitbuf;
            strm->avail_in = avail_in; strm->next_in = next_in;
            state->read_ptr = write_ptr;
            InflateFlushWindow(state, strm, flush);
            return -2; // Z_STREAM_ERROR
        }
    }

NEED_INPUT:
    // Salva estado e retorna precisando de input
    state->bitcnt_ptr = bitcnt; state->bitbuf = bitbuf;
    strm->avail_in = avail_in; strm->next_in = next_in;
    strm->avail_in = 0; // Sinaliza fim de input disponível
    state->read_ptr = write_ptr;
    InflateFlushWindow(state, strm, flush);
    return 0; // Z_BUF_ERROR / Z_OK (need input)

NEED_OUTPUT:
    // Similar a NEED_INPUT mas por falta de output
    state->bitcnt_ptr = bitcnt; state->bitbuf = bitbuf;
    strm->avail_in = avail_in; strm->next_in = next_in;
    state->read_ptr = write_ptr;
    InflateFlushWindow(state, strm, flush);
    return 0; // Z_BUF_ERROR (need output)
}
```