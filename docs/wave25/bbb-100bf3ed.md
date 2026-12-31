# Relatório de tradução — `FUN_100bf3ed`

## Nome provável
`inflate` (descompressão de stream zlib/deflate embutida no motor) — **inferência**.

## Assinatura provável
```c
int inflate_like(void *stream, int flush);
```
- `param_1`: ponteiro para estrutura de stream (estilo `z_stream`).
- `param_2`: código de flush/controle (valores observados: `4` tem tratamento especial) — **inferência**.

## Retornos observados
- `-2`: erro de stream / caso padrão.
- `-3`: erro de dados.
- `-5`: ausência/bloqueio de entrada (buffer).
- `0`: progresso/OK.
- `1`: fim do stream.
- `2` não aparece diretamente; o caso de dicionário retorna `-2` no código, embora a mensagem seja “need dictionary” — **inferência/ambiguidade**.

## Estruturas e offsets

### `param_1` (stream)
| Offset | Campo provável |
|---|---|
| `[0]` | `next_in` (ponteiro de entrada) |
| `[1]` | `avail_in` |
| `[2]` | `total_in` |
| `[6]` | `msg` (mensagem de erro) |
| `[7]` | `state` (ponteiro para estado interno) |
| `[12]` | campo de verificação/Adler (inferência) |

### Estado interno (`param_1[7]`)
| Offset | Campo provável |
|---|---|
| `[0]` | modo da máquina de estados |
| `[1]` | acumulador de verificação/cabeçalho |
| `[2]` | valor comparado ao final (inferência: verificação calculada) |
| `[3]` | flag de controle (se zero, segue para leitura do trailer) |
| `[4]` | bits máximos de janela (`wbits`) |
| `[5]` | ponteiro para estado de blocos de deflate |
| `[8]` | acumulador de 4 bytes (ID de dicionário ou trailer) |
| `[0x14]` | ponteiro usado por `FUN_100c38aa` (inferência: janela/dicionário) |

## Passo a passo

1. Valida `param_1`, `param_1[7]` e `*param_1`; se inválido, retorna `-2`.
2. Normaliza `param_2`:
   - se `param_2 != 4`, `param_2 = 0`;
   - `iVar5 = -5`.
   - **inferência**: `4` corresponde a um modo de finalização.
3. Executa `switch` sobre `state[0]` (modo).
4. **Modo 0**: lê primeiro byte do cabeçalho (CMF).
   - valida método de compressão `8`;
   - valida tamanho de janela: `(CMF >> 4) + 8 <= state[4]`;
   - se válido, modo `1`; senão modo `13` com erro `invalid window size` / `unknown compression method`.
5. **Modo 1**: lê segundo byte (FLG).
   - valida `(CMF * 256 + FLG) % 31 == 0`;
   - se bit `0x20` ativo, modo `2` (dicionário pré-definido);
   - senão modo `7` (descompressão normal).
6. **Modos 2–5**: lê 4 bytes em big-endian para `state[8]` (ID de dicionário).
7. **Modo 6**: marca “need dictionary”, modo `13`, retorna `-2`.
8. **Modo 7**: chama `FUN_100c39a0(state[5], stream, iVar5)` (núcleo de blocos deflate).
   - se retornar `-3`, modo `13` e retorna `-3`;
   - se retornar `0`, continua;
   - se retornar `1`, chama `FUN_100c38aa(state[0x14], stream, state+4)`;
   - se `state[3] == 0`, modo `8`; senão modo `12`.
9. **Modos 8–11**: lê 4 bytes do trailer/verificação para `state[8]`.
10. **Modo 11**: compara `state[1] == state[2]`.
    - se iguais, modo `12`, retorna `1`;
    - senão modo `13` com erro `incorrect data check`.
11. **Modo 12**: retorna `1` (fim do stream).
12. **Modo 13**: retorna `-3` (erro de dados).
13. Caso padrão: retorna `-2`.

## Chamadas importantes
- `FUN_100c39a0`: processamento dos blocos deflate (inferência).
- `FUN_100c38aa`: inicialização/associação de dicionário ou janela (inferência).
- Strings de erro:
  - `s_invalid_window_size_100f8464`
  - `s_unknown_compression_method_100f8478`
  - `s_incorrect_header_check_100f844c`
  - `s_need_dictionary_100f8424`
  - `s_incorrect_data_check_100f8434`

## Pseudocódigo limpo

```c
int inflate_like(int *stream, int flush) {
    int *state;
    int status;

    if (!stream || !stream[7] || !stream[0])
        return -2;

    if (flush != 4)
        flush = 0;
    status = -5;

loop:
    state = (int *)stream[7];

    switch (state[0]) {
    case 0: // cabeçalho: CMF
        if (stream[1] == 0) return status;
        stream[2]++;
        stream[1]--;
        state[1] = *(unsigned char *)stream[0];
        stream[0]++;
        if ((state[1] & 0x0F) == 8) {
            if (((state[1] >> 4) + 8) <= (unsigned)state[4]) {
                state[0] = 1;
                status = flush;
                goto case1;
            }
            state[0] = 13;
            stream[6] = (int)"invalid window size";
        } else {
            state[0] = 13;
            stream[6] = (int)"unknown compression method";
        }
        goto error;

    case 1: // FLG
    case1:
        if (stream[1] == 0) return status;
        stream[2]++;
        stream[1]--;
        {
            unsigned char flg = *(unsigned char *)stream[0];
            stream[0]++;
            if ((state[1] * 256 + flg) % 31 == 0) {
                if (flg & 0x20) {
                    state[0] = 2;
                    status = flush;
                    goto case2;
                }
                state[0] = 7;
                status = flush;
            } else {
                state[0] = 13;
                stream[6] = (int)"incorrect header check";
                state[4] = 5; // inferência: campo de erro/status
                status = flush;
            }
        }
        goto loop;

    case 2: case 3: case 4: case 5: // ID de dicionário
        // lê 4 bytes em big-endian para state[8]
        ...
        if (stream[1] == 0) return status;
        ...
        state[0] = 6;
        stream[12] = state[2]; // inferência
        break;

    case 6: // need dictionary
        state[0] = 13;
        stream[6] = (int)"need dictionary";
        state[4] = 0;
        return -2;

    case 7: // blocos deflate
        status = FUN_100c39a0(state[5], stream, status);
        if (status == -3) {
            state[0] = 13;
            state[4] = 0;
            return -3;
        }
        if (status == 0)
            status = flush;
        if (status != 1)
            return status;
        FUN_100c38aa(state[0x14], stream, state + 4);
        if (state[3] == 0) {
            state[0] = 8;
            status = flush;
        } else {
            state[0] = 12;
            status = flush;
        }
        goto loop;

    case 8: case 9: case 10: case 11: // trailer de 4 bytes
        // lê 4 bytes em big-endian para state[8]
        ...
        if (state[1] == state[2]) {
            state[0] = 12;
            return 1;
        }
        state[0] = 13;
        stream[6] = (int)"incorrect data check";
        state[4] = 5;
        status = flush;
        goto loop;

    case 12:
        return 1;

    case 13:
        return -3;

    default:
        return -2;
    }

    return status;
}
```