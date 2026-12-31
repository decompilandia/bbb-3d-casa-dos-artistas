# Relatório de tradução — `FUN_100b9e7b`

## Nome provável

`png_do_read_transformations` (inferência), rotina de aplicação de transformações de leitura sobre uma linha PNG já decodificada.

## Parâmetros

| Parâmetro | Tipo inferido | Uso |
|---|---|---|
| `param_1` | `png_struct *` / ponteiro para estrutura principal do decodificador | Estrutura que contém flags, buffers, metadados da linha e callbacks |

## Passo a passo

1. Verifica se o buffer da linha atual (`param_1 + 0xec`) é nulo.
   - Se for nulo, formata mensagem de erro usando `param_1 + 0xe4` e `param_1 + 0x124`, depois chama rotina de erro.
2. Se a flag em `param_1 + 0x71`, bit `0x10`, estiver ativa:
   - Se `param_1 + 0x108` for igual a `3`, chama transformação de expansão de paleta.
   - Caso contrário, chama transformação de expansão genérica, usando `param_1 + 0x18c` quando `param_1 + 0x11a` não for zero.
3. Se a flag em `param_1 + 0x72`, bit `0x04`, estiver ativa:
   - Chama rotina de remoção/ajuste de canal com valor `0x80`.
4. Se a flag em `param_1 + 0x72`, bits `0x60`, estiver ativa:
   - Chama rotina de conversão RGB para cinza.
   - Se retornar valor não zero, marca `param_1 + 0x228 = 1`.
   - Emite aviso ou erro conforme `param_1 + 0x70` for `0x400000` ou `0x200000`.
5. Se `param_1 + 0x70` tiver bit `0x4000` e `param_1 + 0x68` não tiver bit `0x800`:
   - Chama transformação associada a cinza/RGB.
6. Se `param_1 + 0x70` tiver bit `0x80` e houver transparência/paleta relevante (`param_1 + 0x11a != 0` ou bit `0x04` em `param_1 + 0x126`):
   - Chama transformação de composição/background com vários campos da estrutura.
7. Se `param_1 + 0x70` tiver bit `0x2000` e as condições auxiliares forem satisfeitas, e `param_1 + 0x126 != 3`:
   - Chama transformação de gama/correção.
8. Se a flag em `param_1 + 0x71`, bit `0x04`, estiver ativa:
   - Chama transformação de remoção de filler/alpha.
9. Se `param_1 + 0x70` tiver bit `0x40`:
   - Chama dither.
   - Se `param_1 + 0x104` ficar zero, emite erro de dither.
10. Se `param_1 + 0x70` tiver bit `0x20`:
    - Chama transformação de inversão mono.
11. Se `param_1 + 0x70` tiver bit `0x08`:
    - Chama transformação de shift.
12. Se `param_1 + 0x70` tiver bit `0x04`:
    - Chama transformação de unpack/pack.
13. Se `param_1 + 0x70` tiver bit `0x01`:
    - Chama transformação BGR.
14. Se `param_1 + 0x72` tiver bit `0x01`:
    - Chama transformação de troca de alpha.
15. Se `param_1 + 0x70` tiver bit `0x4000` e `param_1 + 0x68` tiver bit `0x800`:
    - Chama novamente a transformação associada a cinza/RGB.
16. Se `param_1 + 0x71` tiver bit `0x80`:
    - Chama transformação de quantização.
17. Se `param_1 + 0x72` tiver bit `0x08`:
    - Chama transformação auxiliar de shift/ajuste.
18. Se `param_1 + 0x72` tiver bit `0x02`:
    - Chama transformação de inversão de alpha.
19. Se `param_1 + 0x70` tiver bit `0x10`:
    - Chama transformação de troca de bytes.
20. Se `param_1 + 0x72` tiver bit `0x10`:
    - Se existir callback em `param_1 + 0x58`, chama callback do usuário.
    - Atualiza campos de metadados da linha em `param_1 + 0x100` a `param_1 + 0x10b`.
    - Recalcula `param_1 + 0x104` (rowbytes) a partir de largura, canais e profundidade de bit.

## Globais / estruturas (offsets observados)

| Offset | Tipo observado | Uso inferido |
|---|---|---|
| `+0x58` | ponteiro de função | callback de transformação do usuário |
| `+0x64` | `char` | profundidade de bit da estrutura principal |
| `+0x65` | `char` | número de canais da estrutura principal |
| `+0x68` | `uint` | flags internas; bit `0x800` controla chamada tardia de transformação cinza/RGB |
| `+0x6c` | `int/uint` | parâmetro para transformação de quantização |
| `+0x70` | `uint` | flags principais de transformação |
| `+0x71` | `byte` | flags secundárias de transformação |
| `+0x72` | `byte` | flags terciárias de transformação |
| `+0xe4` | `uint` | número da linha, usado em mensagem de erro |
| `+0xec` | ponteiro | buffer da linha atual; se nulo, erro |
| `+0x100` | `uint` | largura da linha (`row_info.width`) |
| `+0x104` | `uint` | bytes por linha (`row_info.rowbytes`) |
| `+0x108` | `char` | tipo de cor da linha (`row_info.color_type`) |
| `+0x109` | `char` | profundidade de bit da linha |
| `+0x10a` | `char` | canais da linha |
| `+0x10b` | `byte` | profundidade de pixel da linha |
| `+0x114` | `uint` | parâmetro para expansão de paleta |
| `+0x11a` | `short` | quantidade de transparências/paleta, usado em condições |
| `+0x124` | `char/byte` | passo/pass, usado em mensagem de erro |
| `+0x126` | `char` | tipo de cor auxiliar, usado em condições |
| `+0x12e` | `short` | parâmetro para quantização |
| `+0x138`, `+0x142`, `+0x158`, `+0x164`, `+0x168`, `+0x16c`, `+0x170`, `+0x174`, `+0x178` | vários | parâmetros para composição/background e gama |
| `+0x181` | `byte` | parâmetro para transformação de shift/pack |
| `+0x188` | `uint` | parâmetro para expansão de paleta |
| `+0x18c` | ponteiro/array | tabela ou buffer auxiliar para expansão/gama |
| `+0x1ec`, `+0x1f0` | ponteiros | tabelas/parâmetros de dither |
| `+0x228` | `byte` | flag “encontrado pixel não-cinza” na conversão RGB→cinza |

Strings observadas:

- `s_NULL_row_buffer_for_row__ld__pas_100f70a8`
- `s_png_do_rgb_to_gray_found_nongray_100f7080`
- `s_png_do_dither_returned_rowbytes__100f705c`

## Chamadas importantes

| Chamada | Papel inferido |
|---|---|
| `FUN_1007ab53` | formatação de mensagem de erro |
| `FUN_100bf750` | erro fatal do decodificador |
| `FUN_100bf773` | aviso do decodificador |
| `FUN_100bc19f` | expansão de paleta |
| `FUN_100bc3b6` | expansão genérica |
| `FUN_100b90cd` | remoção/ajuste de canal com `0x80` |
| `FUN_100baa63` | conversão RGB para cinza |
| `FUN_100ba92c` | transformação cinza/RGB |
| `FUN_100bb020` | composição/background |
| `FUN_100bbe2f` | gama/correção |
| `FUN_100ba507` | remoção de filler/alpha |
| `FUN_100bc719` | dither |
| `FUN_100b902d` | inversão mono |
| `FUN_100ba383` | shift |
| `FUN_100ba274` | unpack/pack |
| `FUN_100b926f` | BGR |
| `FUN_100b9080` | troca de alpha |
| `FUN_100ba6eb` | quantização |
| `FUN_100ba641` | ajuste auxiliar |
| `FUN_100ba54b` | inversão de alpha |
| `FUN_100b9053` | troca de bytes |
| callback em `+0x58` | transformação definida pelo usuário |

## Pseudocódigo limpo

```c
void png_do_read_transformations(png_struct *png_ptr)  // nome inferido
{
    if (png_ptr->row_buf == NULL) {
        char msg[52];
        format(msg, "NULL row buffer for row %ld, pass %d",
               png_ptr->row_number, png_ptr->pass);
        png_error(png_ptr, msg);
    }

    if (png_ptr->transformations_secondary & 0x10) {
        if (png_ptr->row_info.color_type == 3) {
            png_do_expand_palette(png_ptr->row_info, png_ptr->row_buf + 1,
                                 png_ptr->palette_params, png_ptr->palette_table,
                                 png_ptr->num_trans);
        } else {
            int use_table = (png_ptr->num_trans == 0) ? 0 : png_ptr->aux_table;
            png_do_expand(png_ptr->row_info, png_ptr->row_buf + 1, use_table);
        }
    }

    if (png_ptr->transformations_tertiary & 0x04) {
        png_do_strip_channel(png_ptr->row_info, png_ptr->row_buf + 1, 0x80);
    }

    if (png_ptr->transformations_tertiary & 0x60) {
        int rgb_error = png_do_rgb_to_gray(png_ptr, png_ptr->row_info,
                                          png_ptr->row_buf + 1);
        if (rgb_error != 0) {
            png_ptr->found_nongray = 1;
            if (png_ptr->transformations == 0x400000)
                png_warning(png_ptr, "png_do_rgb_to_gray found nongray...");
            if (png_ptr->transformations == 0x200000)
                png_error(png_ptr, "png_do_rgb_to_gray found nongray...");
        }
    }

    if ((png_ptr->transformations & 0x4000) &&
        !(png_ptr->flags & 0x800)) {
        png_do_gray_to_rgb(png_ptr->row_info, png_ptr->row_buf + 1);
    }

    if ((png_ptr->transformations & 0x80) &&
        (png_ptr->num_trans != 0 || (png_ptr->aux_color_type & 0x04))) {
        png_do_compose(png_ptr->row_info, png_ptr->row_buf + 1,
                       png_ptr->aux_table, png_ptr->compose_params...);
    }

    if ((png_ptr->transformations & 0x2000) &&
        (((png_ptr->transformations & 0x80) == 0) ||
         (png_ptr->num_trans == 0 && !(png_ptr->aux_color_type & 0x04))) &&
        png_ptr->aux_color_type != 3) {
        png_do_gamma(png_ptr->row_info, png_ptr->row_buf + 1,
                     png_ptr->gamma_params...);
    }

    if (png_ptr->transformations_secondary & 0x04) {
        png_do_strip_filler(png_ptr->row_info, png_ptr->row_buf + 1);
    }

    if (png_ptr->transformations & 0x40) {
        png_do_dither(png_ptr->row_info, png_ptr->row_buf + 1,
                      png_ptr->dither_table, png_ptr->dither_params);
        if (png_ptr->row_info.rowbytes == 0)
            png_error(png_ptr, "png_do_dither returned rowbytes 0...");
    }

    if (png_ptr->transformations & 0x20)
        png_do_invert_mono(png_ptr->row_info, png_ptr->row_buf + 1);

    if (png_ptr->transformations & 0x08)
        png_do_shift(png_ptr->row_info, png_ptr->row_buf + 1, png_ptr->shift_params);

    if (png_ptr->transformations & 0x04)
        png_do_unpack(png_ptr->row_info, png_ptr->row_buf + 1);

    if (png_ptr->transformations & 0x01)
        png_do_bgr(png_ptr->row_info, png_ptr->row_buf + 1);

    if (png_ptr->transformations_tertiary & 0x01)
        png_do_swap_alpha(png_ptr->row_info, png_ptr->row_buf + 1);

    if ((png_ptr->transformations & 0x4000) &&
        (png_ptr->flags & 0x800)) {
        png_do_gray_to_rgb(png_ptr->row_info, png_ptr->row_buf + 1);
    }

    if (png_ptr->transformations_secondary & 0x80)
        png_do_quantize(png_ptr->row_info, png_ptr->row_buf + 1,
                        png_ptr->quantize_params, png_ptr->bit_depth_main);

    if (png_ptr->transformations_tertiary & 0x08)
        png_do_adjust(png_ptr->row_info, png_ptr->row_buf + 1);

    if (png_ptr->transformations_tertiary & 0x02)
        png_do_invert_alpha(png_ptr->row_info, png_ptr->row_buf + 1);

    if (png_ptr->transformations & 0x10)
        png_do_swap_bytes(png_ptr->row_info, png_ptr->row_buf + 1);

    if (png_ptr->transformations_tertiary & 0x10) {
        if (png_ptr->read_user_transform_fn != NULL)
            png_ptr->read_user_transform_fn(png_ptr, png_ptr->row_info,
                                           png_ptr->row_buf + 1);

        if (png_ptr->main_bit_depth != 0)
            png_ptr->row_info.bit_depth = png_ptr->main_bit_depth;

        if (png_ptr->main_channels != 0)
            png_ptr->row_info.channels = png_ptr->main_channels;

        png_ptr->row_info.pixel_depth =
            png_ptr->row_info.channels * png_ptr->row_info.bit_depth;

        png_ptr->row_info.rowbytes =
            (png_ptr->row_info.width * png_ptr->row_info.pixel_depth + 7) >> 3;
    }
}
```