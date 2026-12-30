# Relatório de tradução — `FUN_100b0fc1`

## Nome provável

`png_read_row` — leitura/decompressão de uma linha de imagem PNG.  
**Inferência:** assinatura, strings (`Invalid attempt to read row data`, `Not enough image data`, `Extra compressed data`, `Decompression error`) e fluxo compatíveis com `libpng`.

## Assinatura inferida

```c
void png_read_row(png_struct *png_ptr, png_byte *row, png_byte *display_row);
// param_1 = png_ptr
// param_2 = row
// param_3 = display_row
```

## Visão geral

A função lê uma linha lógica da imagem PNG a partir do fluxo comprimido `IDAT`, infla os dados, remove o filtro PNG, aplica transformações de leitura e copia o resultado para `row` e/ou `display_row`. Também trata casos de interlace Adam7, em que a linha pode não existir no passo atual.

## Passo a passo

1. `iVar2 = png_ptr`.
2. Se o bit `0x40` de `png_ptr+0x6c` estiver limpo, chama `FUN_100bae29(png_ptr)` para inicializar a leitura de linhas.
3. Se `png_ptr+0x123` for não nulo e o bit `2` de `png_ptr+0x70` estiver ativo, trata interlace:
   - `cVar1 = png_ptr+0x124` é o passo Adam7 atual (`0..6`).
   - Dependendo do passo e de flags em `png_ptr+0xe4`, pode preencher `display_row` com uma cor/tabela e retornar cedo.
4. Valida que `png_ptr+0x68` tem bit `4`; caso contrário, erro `Invalid attempt to read row data`.
5. Inicializa ponteiro e contador da linha atual:
   - `png_ptr+0x80 = png_ptr+0xec`
   - `png_ptr+0x84 = png_ptr+0xdc`
6. Enquanto `png_ptr+0x84 != 0`, infla dados:
   - Se `png_ptr+0x78 == 0`, busca mais dados `IDAT`:
     - lê tamanho do chunk;
     - lê tipo do chunk;
     - compara com `IDAT` (`DAT_1010288c`);
     - lê dados comprimidos para o buffer.
   - Chama `FUN_100b81d1(png_ptr+0x74, 1)` para decodificar/inflar uma parte da linha.
   - Se retornar `1`, fim da imagem: valida dados extras, marca flags e sai.
   - Se retornar erro, reporta `Decompression error`.
7. Copia metadados da linha de campos de passo para campos ativos:
   - `0x10a`, `0x109`, `0x10b`, `0x108`, `0x100`, `0x104`.
8. O primeiro byte de `png_ptr+0xec` é o tipo de filtro PNG.
9. Se o filtro for diferente de zero, chama `FUN_100baa48` para desfazer o filtro.
10. Chama `FUN_100b1af7` para transformações de leitura.
11. Se `png_ptr+0x70 != 0`, chama `FUN_100b2bf4`.
12. Copia a linha processada para `row` e/ou `display_row`:
    - Sem modo especial: copia para `row` com código `0xff`; se `display_row` existir, copia com `0xff`.
    - Com interlace: chama `FUN_100ba6b3` se passo `< 6`; copia `display_row` e `row` usando tabelas de passo.
13. Chama `FUN_100babc1` para finalizar/atualizar contadores.
14. Se existir callback em `png_ptr+0x198`, chama-o com `(png_ptr, png_ptr+0xe4, png_ptr+0x124)`.

## Estruturas / offsets relevantes

| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x68` | flags | bit `4`: leitura de linha válida |
| `+0x6c` | flags | bit `6`: leitura já inicializada |
| `+0x70` | flags | bit `1`: transformações; bit `2`: interlace ativo |
| `+0x74` | `void*` | posição atual no buffer comprimido |
| `+0x78` | `uint` | bytes restantes no buffer atual |
| `+0x80` | `void*` | ponteiro atual da linha em construção |
| `+0x84` | `uint` | bytes restantes da linha atual |
| `+0x8c` | `char*` | mensagem de erro de descompressão |
| `+0xac` | `void*` | base do buffer comprimido |
| `+0xb0` | `uint` | capacidade do buffer comprimido |
| `+0xd8` | `int` | índice/passos auxiliares |
| `+0xdc` | `uint` | bytes por linha |
| `+0xe0` | `uint` | largura ou bytes por linha base |
| `+0xe4` | `uint` | flags/tipo de cor/PNG |
| `+0xe8` | `void*` | linha anterior ou buffer auxiliar |
| `+0xec` | `char*` | buffer da linha atual; byte 0 = filtro |
| `+0x100` | `uint` | bytes da linha atual |
| `+0x104` | `uint` | bytes calculados por passo |
| `+0x108` | byte | campo de linha ativo |
| `+0x109` | byte | campo de linha ativo |
| `+0x10a` | byte | campo de linha ativo |
| `+0x10b` | byte | campo de linha ativo |
| `+0x10c` | `uint` | bytes restantes do chunk `IDAT` |
| `+0x11c` | `char[4]` | buffer do tipo de chunk |
| `+0x123` | `char` | modo interlace/leitura especial ativo |
| `+0x124` | `char` | passo Adam7 atual (`0..6`) |
| `+0x126..+0x12a` | bytes | metadados da linha por passo |
| `+0x198` | `code*` | callback de linha, se houver |

## Globais / constantes relevantes

| Símbodo | Uso provável |
|---|---|
| `DAT_1010288c` | assinatura `"IDAT"` |
| `DAT_1010299c` | tabela de códigos/cores para `row` por passo Adam7 |
| `DAT_101029b8` | tabela de códigos/cores para `display_row` por passo Adam7 |
| `DAT_101029bc`, `29c0`, `29c4`, `29c8`, `29cc` | valores usados conforme passo Adam7 |

## Chamadas importantes

| Função | Papel provável |
|---|---|
| `FUN_100bae29` | inicialização da leitura de linhas (`png_read_start_row`) |
| `FUN_100b8534` | erro fatal (`png_error`) |
| `FUN_100b8719` | leitura de byte/controle do fluxo |
| `FUN_100b61c4` | leitura de bytes do stream |
| `FUN_100b86bf` | conversão big-endian para inteiro |
| `FUN_100b5ce6` | leitura do tipo de chunk |
| `FUN_100b86f5` | leitura de dados para buffer |
| `FUN_100b81d1` | inflação/decodificação de linha |
| `FUN_100baa48` | desfaz filtro PNG (`png_read_filter_row`) |
| `FUN_100b1af7` | transformações de leitura |
| `FUN_100b2bf4` | transformação adicional, possivelmente gamma/cor |
| `FUN_100ba42e` | copia/converte linha para buffer externo |
| `FUN_100ba6b3` | tratamento de interlace/deinterlace |
| `FUN_100babc1` | finalização da linha e atualização de contadores |
| callback `+0x198` | notificação de linha lida |

## Pseudocódigo limpo

```c
void png_read_row(png_struct *png, png_byte *row, png_byte *display_row)
{
    png_byte pass;

    if (!(png->flags_6c & 0x40))
        png_read_start_row(png);

    if (png->interlace_mode && (png->flags_70 & 2)) {
        pass = png->pass;

        /* Tratamento de passos Adam7 em que a linha pode ser preenchida diretamente. */
        if (pass == 0) {
            if (png->color_flags_e4 & 7)
                goto fill_display;
        } else if (pass == 1) {
            if ((png->color_flags_e4 & 7) || png->row_counter_200 < 5)
                goto fill_display;
        } else if (pass == 2) {
            if ((png->color_flags_e4 & 7) != 4) {
                if (display_row == NULL)
                    goto finish;
                png->fill_code = png->color_flags_e4 & 4;
                goto fill_display;
            }
        } else if (pass == 3) {
            if ((png->color_flags_e4 & 3) || png->row_counter_200 < 3)
                goto fill_display;
        } else if (pass == 4) {
            if ((png->color_flags_e4 & 3) != 2) {
                if (display_row == NULL)
                    goto finish;
                png->fill_code = png->color_flags_e4 & 2;
                goto fill_display;
            }
        } else if (pass == 5) {
            if ((png->color_flags_e4 & 1) || png->row_counter_200 < 2)
                goto fill_display;
        } else if (pass == 6 && !(png->color_flags_e4 & 1)) {
            goto finish;
        }

        if (0) {
fill_display:
            if (display_row != NULL)
                png_copy_or_fill_row(png, display_row, png->fill_value);
        }
    }

finish_early:
    /* Continua abaixo apenas se não retornou; no original retorna após FUN_100babc1. */
    (void)0;

    if (!(png->flags_68 & 4))
        png_error(png, "Invalid attempt to read row data");

    png->row_ptr = png->row_buf;
    png->row_bytes_remaining = png->bytes_per_row;

    while (png->row_bytes_remaining != 0) {
        if (png->compressed_bytes_remaining == 0) {
            if (png->idat_bytes_remaining == 0) {
                do {
                    png_read_byte(png, 0);
                    png->idat_bytes_remaining = read_be32(png);
                    png_read_chunk_type(png);
                    png_read_bytes(png, png->chunk_type_buf, 4);
                    if (memcmp(png->chunk_type_buf, "IDAT", 4) != 0)
                        png_error(png, "Not enough image data");
                } while (png->idat_bytes_remaining == 0);
            }

            png->compressed_capacity = png->buffer_size;
            png->compressed_ptr = png->buffer_base;
            if (png->idat_bytes_remaining < png->buffer_size)
                png->compressed_bytes_remaining = png->idat_bytes_remaining;

            png_read_bytes(png, png->buffer_base, png->compressed_bytes_remaining);
            png->idat_bytes_remaining -= png->compressed_bytes_remaining;
        }

        int status = png_inflate_row(png->compressed_ptr, 1);
        if (status == 1) {
            if (png->row_bytes_remaining != 0 ||
                png->compressed_bytes_remaining != 0 ||
                png->idat_bytes_remaining != 0)
                png_error(png, "Extra compressed data");

            png->flags_68 |= 8;
            png->flags_6c |= 0x20;
            break;
        }
        if (status != 0)
            png_error(png, png->decompression_error_msg ? png->decompression_error_msg
                                                      : "Decompression error");
    }

    png->active_row_field_10a = png->pass_row_field_12a;
    png->active_row_field_109 = png->pass_row_field_127;
    png->active_row_field_10b = png->pass_row_field_129;
    png->active_row_field_108 = png->pass_row_field_126;
    png->rowbytes_100 = png->width_or_base_100;
    png->rowbytes_104 = (png->pass_row_field_129 * png->width_or_base_100 + 7) >> 3;

    png_byte filter_type = png->row_buf[0];
    if (filter_type != 0) {
        png_unfilter_row(png, &png->rowbytes_100, png->row_buf + 1,
                         png->prev_row + 1, filter_type);
    }

    png_do_read_transformations(png, png->prev_row, png->row_buf, png->pass + 1);

    if (png->flags_70 != 0)
        png_extra_transform(png);

    if (!(png->interlace_mode) || !(png->flags_70 & 2)) {
        if (row != NULL)
            png_copy_or_fill_row(png, row, 0xFF);
        if (display_row == NULL)
            goto end;
        png->fill_value = 0xFF;
        png->target_row = display_row;
    } else {
        if (png->pass < 6)
            png_deinterlace_setup(png);
        if (display_row != NULL)
            png_copy_or_fill_row(png, display_row, png->pass_fill_table_display[png->pass]);
        if (row == NULL)
            goto end;
        png->fill_value = png->pass_fill_table_row[png->pass];
        png->target_row = row;
    }

    png_copy_or_fill_row(png, png->target_row, png->fill_value);

end:
    png_finish_row(png);

    if (png->row_callback != NULL)
        png->row_callback(png, png->row_number_or_flags_e4, png->pass);

    return;
}
```

**Observação:** os nomes de campos, tabelas e funções auxiliares são inferências baseadas no fluxo descompilado; os offsets foram preservados conforme o código original.