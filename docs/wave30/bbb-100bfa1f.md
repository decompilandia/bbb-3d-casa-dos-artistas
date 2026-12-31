# Relatório de tradução — `FUN_100bfa1f`

## Nome provável

Manipulador/decompressor de texto comprimido no estilo PNG `zTXt` (inferência: `png_handle_zTXt` ou equivalente). A função valida o método de compressão, executa `inflate`, gerencia buffers temporários/finais e retorna um buffer alocado com o resultado.

## Parâmetros (inferências)

| Parâmetro | Papel provável |
|---|---|
| `param_1` | Ponteiro para a estrutura principal do decodificador PNG (`png_struct`-like), contendo `zstream`, buffers e mensagens. |
| `param_2` | Método de compressão do chunk (`0` = deflate/zlib válido; outro valor = erro). |
| `param_3` | Ponteiro para os dados de entrada do chunk, começando pela chave/prefixo. |
| `param_4` | Tamanho total disponível dos dados de entrada. |
| `param_5` | Tamanho do prefixo inicial copiado para o resultado (inferência: comprimento da chave/prefixo). |
| `param_6` | Ponteiro para `uint` que recebe o tamanho final do buffer retornado. |

## Passo a passo

1. Se `param_2 != 0`, formata `"Unknown zTXt compression type %d"`, avisa via `FUN_100bf773`, termina `param_3[param_5] = 0`, define `*param_6 = param_5` e retorna `param_3`.
2. Configura a stream de entrada:
   - `next_in = param_3 + param_5`
   - `avail_in = param_4 - param_5`
   - `next_out = zbuf` (`param_1 + 0xac`)
   - `avail_out = zbuf_size` (`param_1 + 0xb0`)
3. Se não houver entrada (`avail_in == 0`), trata como fluxo incompleto.
4. Em loop, chama `FUN_100bf3ed(stream, 1)` (inferência: `inflate`).
5. Se o status for diferente de `Z_OK` e `Z_STREAM_END`, reporta erro, finaliza a stream, zera `avail_in` e monta um buffer de erro:
   - se ainda não houver saída, aloca `param_5 + 0x20`, copia `param_5` bytes do prefixo;
   - termina o bloco com `0`;
   - calcula um limite de até `0x1f` e copia parte da mensagem `"Error decoding compressed text"` após o prefixo.
6. Se `avail_out == 0` ou o inflate terminou (`status == 1`):
   - se for a primeira saída, aloca `param_5 + (zbuf_size - avail_out) + 1`, copia o prefixo e depois os bytes já descomprimidos do `zbuf`;
   - se já houver saída anterior, aloca novo buffer, copia a saída anterior, libera a anterior e acrescenta os novos bytes do `zbuf`;
   - atualiza `uVar4` com o tamanho acumulado;
   - termina com `0`;
   - se `status == 1`, encerra o processamento;
   - caso contrário, reinicia `next_out/avail_out` para o `zbuf`.
7. Repete enquanto `avail_in != 0`.
8. Após o loop:
   - se terminou com sucesso (`status == 1`), segue para finalização;
   - se `status == -5`, usa `"Buffer error in compressed datastream"`;
   - se `status == -3`, usa `"Data error in compressed datastream"`;
   - caso contrário, usa `"Incomplete compressed datastream"`.
9. Em caminhos de erro pós-loop, avisa, e se não houver buffer de saída, aloca `param_5 + 1`, copia o prefixo e termina com `0`; define tamanho final como `param_5`.
10. Finalização:
    - chama `FUN_100bf26f` (inferência: `inflateEnd`);
    - zera `avail_in`;
    - libera o buffer original `param_3` via `FUN_100b8d85`;
    - define `*param_6 = tamanho_final`;
    - retorna o buffer alocado (`iVar3`).

## Globais/estruturas e offsets

Estrutura apontada por `param_1` (inferência):

| Offset | Uso |
|---|---|
| `+0x74` | `next_in` da stream de entrada. |
| `+0x78` | `avail_in` da stream de entrada. |
| `+0x80` | `next_out` da stream de saída. |
| `+0x84` | `avail_out` da stream de saída. |
| `+0x8c` | Ponteiro para mensagem de erro específica, ou `NULL`. |
| `+0xac` | Buffer temporário de saída (`zbuf`). |
| `+0xb0` | Tamanho do buffer temporário de saída (`zbuf_size`). |
| `+0x11c` | Argumento usado na formatação da mensagem de erro (inferência: contexto/nome associado). |

Outros:

| Símbodo | Uso |
|---|---|
| `local_38[52]` | Buffer local para mensagem formatada. |

## Chamadas importantes

| Função | Papel provável |
|---|---|
| `FUN_100bf3ed(param_1 + 0x74, 1)` | `inflate` / descompressão zlib. |
| `FUN_100bf26f(param_1 + 0x74)` | `inflateEnd`. |
| `FUN_100bf773(param_1, msg)` | Aviso/erro no contexto PNG. |
| `FUN_1007ab53(local_38, fmt, ...)` | `sprintf`/formatação de mensagem. |
| `FUN_100b8d4f(param_1, size)` | Alocação (`png_malloc`-like). |
| `FUN_10076400(dest, src, n)` | `memcpy`. |
| `FUN_100b8d85(param_1, ptr)` | Liberação (`png_free`-like). |

## Pseudocódigo limpo

```c
int handle_zTXt(png_ptr, method, src, total_len, prefix_len, out_len)
{
    char tmp[52];
    void *out = NULL;
    uint out_size = 0;

    if (method != 0) {
        sprintf(tmp, "Unknown zTXt compression type %d", method);
        png_warning(png_ptr, tmp);
        src[prefix_len] = 0;
        *out_len = prefix_len;
        return src;
    }

    png_ptr->next_in = src + prefix_len;
    png_ptr->avail_in = total_len - prefix_len;
    png_ptr->next_out = png_ptr->zbuf;
    png_ptr->avail_out = png_ptr->zbuf_size;

    if (png_ptr->avail_in == 0)
        goto incomplete;

    do {
        int status = inflate(png_ptr->stream, 1);

        if (status != Z_OK && status != Z_STREAM_END) {
            char *msg = png_ptr->error_msg ? png_ptr->error_msg
                                          : "Error decoding compressed text";
            sprintf(tmp, msg, png_ptr + 0x11c);
            png_warning(png_ptr, tmp);
            inflateEnd(png_ptr->stream);
            png_ptr->avail_in = 0;

            if (out == NULL) {
                out_size = prefix_len + 0x20;
                out = malloc(out_size);
                memcpy(out, src, prefix_len);
            }
            out[out_size - 1] = 0;

            uint limit = total_len + (uint)src - (uint)out - 1;
            if (limit > 0x1e)
                limit = 0x1f;
            memcpy(out + prefix_len, "Error decoding compressed text", limit + 1);

            break;
        }

        uint avail_out = png_ptr->avail_out;

        if (avail_out == 0 || status == Z_STREAM_END) {
            if (out == NULL) {
                out_size = prefix_len - avail_out + png_ptr->zbuf_size;
                out = malloc(out_size + 1);
                memcpy(out + prefix_len, png_ptr->zbuf, out_size - prefix_len);
                memcpy(out, src, prefix_len);
            } else {
                void *old_out = out;
                out = malloc((out_size - avail_out) + 1 + png_ptr->zbuf_size);
                memcpy(out, old_out, out_size);
                free(old_out);
                memcpy(out + out_size, png_ptr->zbuf,
                       png_ptr->zbuf_size - avail_out);
                out_size += png_ptr->zbuf_size - avail_out;
            }

            out[out_size] = 0;

            if (status == Z_STREAM_END)
                goto finish;

            png_ptr->next_out = png_ptr->zbuf;
            png_ptr->avail_out = png_ptr->zbuf_size;
        }
    } while (png_ptr->avail_in != 0);

    if (status == Z_STREAM_END)
        goto finish;

    if (status == Z_BUF_ERROR)
        msg = "Buffer error in compressed datastream";
    else if (status == Z_DATA_ERROR)
        msg = "Data error in compressed datastream";
    else
        goto incomplete;

    sprintf(tmp, msg, png_ptr + 0x11c);
    png_warning(png_ptr, tmp);

incomplete:
    if (out == NULL) {
        out = malloc(prefix_len + 1);
        memcpy(out, src, prefix_len);
    }
    out[prefix_len] = 0;
    out_size = prefix_len;

finish:
    inflateEnd(png_ptr->stream);
    png_ptr->avail_in = 0;
    free(src);

    *out_len = out_size;
    return out;
}
```