# Relatório de Análise de Função Descompilada (Blitz3D/BBB3D)

## 1. Identificação
- **Nome Provável**: `Stream_ReadCompressedInt` ou `BB3D_DecodeValue`
- **Origem**: Motor Blitz3D (Casa dos Artistas/BBB3D), tratamento de arquivos .bb3d.
- **Classe/Contexto**: Sistema de leitura de streams compactados (rápido/estatístico).

## 2. Parâmetros
- `param_1` (uint): Ponteiro para a estrutura do objeto **Stream/Reader**.
- `param_2` (int*): Ponteiro para variável externa (provável destino do valor lido ou contador de ciclo).

## 3. Passo a Passo da Execução
1.  **Inicialização**: Carrega ponteiros internos do Stream (`+0x170`, `+0x198`) e verifica o estado atual (`+0xfc`, `+0x28`).
2.  **Verificação de Buffer**: Se o buffer interno (`+0x14`) estiver vazio, inicia um loop de leitura de bits.
3.  **Loop de Decodificação**:
    *   Lê bits do stream usando `FUN_100bf30f` para determinar o tamanho do dado.
    *   Usa uma tabela de consulta (LUT) em `local_14 + 0x90/0x490` para decodificar valores compactados (provável Huffman ou formato estatístico).
    *   Trata diferentes tipos de token (zero, extenso, literal).
4.  **Escrita**: Grava o valor decodificado (mascarado e deslocado) em `param_2` ou na estrutura apontada por offsets.
5.  **Atualização**: Atualiza ponteiros de leitura e contadores de bits (`iVar4`, `iVar7`) na estrutura principal.

## 4. Dependências e Estruturas (Offsets Inferidos)
### Estrutura do Stream (`param_1`)
| Offset | Tipo | Descrição Inferida |
|--------|------|--------------------|
| `+0x18` | Ptr* | Ponteiro para o buffer de leitura (duplo ponteiro). |
| `+0xFC` | Int | Flag de status ou tipo de arquivo. |
| `+0x16C` | Int | Início do intervalo de buffer. |
| `+0x170` | Int | Fim/Marker do buffer. |
| `+0x198` | Ptr | Ponteiro para objeto "Decoder" ou estado interno. |

### Estrutura Decoder (`iVar1` em `+0x198`)
| Offset | Tipo | Descrição Inferida |
|--------|------|--------------------|
| `+0x08` | Char | Flag de buffer carregado/pronto. |
| `+0x0C` | Int | `BitBuffer` (valor atual dos bits sendo lidos). |
| `+0x10` | Int | `BitCount` (contador de bits restantes). |
| `+0x14` | Int | Contador de repetição ou valor pendente. |
| `+0x28` | Int | Contador de blocos ou referência de loop. |
| `+0x3C` | Ptr | Ponteiro para tabela de decodificação (LUT). |

### Funções Auxiliares
- `FUN_100bff15`: Verificação de integridade ou leitura de cabeçalho de bloco.
- `FUN_100bf30f`: `ReadBits` - Lê bits brutos do stream.
- `FUN_100bf40f`: Tratamento de escape ou leitura estendida.

## 5. Pseudocódigo Limpo

```c
int Stream_ReadCompressedInt(Stream* stream, int* out_value) {
    Decoder* dec = stream->decoder; // +0x198
    
    // Verifica se precisa recarregar ou se há blocos pendentes
    if (stream->status_flag == 0 || dec->block_counter != 0 || !Stream_CheckState(stream)) {
        
        if (dec->is_ready == false) { // +0x08
            if (dec->repeat_count == 0) { // +0x14
                // Inicializa buffer e ponteiros
                BufferState buf;
                buf.ptr = *stream->buffer_ptr; // +0x18
                buf.end = stream->buffer_end; // +0x170
                
                int bit_buff = dec->bit_buffer;
                int bit_count = dec->bit_count;
                int value_read = 0;
                
                // Loop de Leitura de Bits
                while (stream->current_pos <= stream->buffer_end) {
                    
                    // Se bits insuficientes, busca mais (mínimo 8)
                    if (bit_count < 8) {
                        if (!ReadBits(&buf, bit_buff, bit_count, 0)) return 0;
                        // Atualiza vars locais
                        bit_count = buf.new_count;
                        bit_buff = buf.new_buff;
                    }

                    // Decodificação via Tabela (Huffman-like)
                    int index = (bit_buff >> (bit_count - 8)) & 0xFF;
                    int lookup_val = dec->lookup_table[index]; // +0x90 offset na tabela
                    int token_type = lookup_val & 0xF;
                    int token_size = lookup_val >> 4;
                    
                    bit_count -= token_size; // Consome bits

                    if (token_type == 0) { //izador Literal ou Zero
                        if (token_size == 0xF) {
                            stream->current_pos += 0xF; // Skip
                            continue;
                        }
                        value_read = (1 << token_size) - 1;
                        // Leitura complementar se necessário...
                        break; 
                    } else {
                        // Leitura de valor escalar
                        stream->current_pos += token_size;
                        if (bit_count < token_type) { /* Reabastece bits... */ }
                        
                        int mask = (1 << token_type) - 1;
                        int raw_val = (bit_buff >> bit_count) & mask;
                        
                        // Aplica LUT secundária se valor pequeno
                        if (raw_val < thresholds[token_type]) 
                            raw_val += bases[token_type];

                        // Escreve resultado ajustando shift
                        *out_value = raw_val << stream->shift_offset;
                        return 1;
                    }
                }
                // Atualiza estado do decoder
                dec->bit_count = bit_count;
                dec->bit_buffer = bit_buff;
            } else {
                value_read = dec->repeat_count - 1;
            }
            dec->repeat_count = value_read;
        }
        dec->block_counter--; // +0x28
        return 1;
    }
    return 0; // Falha/End-of-stream
}
```

## 6. Inferências
- A lógica de shift (`<< local_1c`) e tabelas em `DAT_10103...` sugere leitura de **vértices compactados** ou **índices de malha**.
- O padrão `param_1 + 0x490` refere-se a uma tabela de símbolos estáticos do executável.
- A função lida com "bit stuffing" (alinhamento de bits) típico de formatos proprietários de jogos antigos para economizar espaço em disco.