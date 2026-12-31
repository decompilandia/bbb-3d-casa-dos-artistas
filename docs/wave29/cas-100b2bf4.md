# Relatório de função `FUN_100b2bf4`

## Nome provável

`png_do_read_transformations` — **inferência**, com base no padrão de aplicação sequencial de transformações de leitura de linha PNG sobre `row_info` e `row_buf`.

## Assinatura observada

```c
void FUN_100b2bf4(int param_1)
```

- `param_1`: ponteiro para a estrutura principal do decodificador PNG (inferência: `png_structp`/`png_ptr`).
- Não há outros parâmetros explícitos; a função obtém internamente o buffer da linha, informações da linha e flags de transformação a partir de `param_1`.

## Visão geral

A função aplica, em ordem fixa, as transformações de leitura configuradas para a linha PNG atual. Antes disso, valida se o buffer da linha existe. Ao final, se houver transformação de usuário, recalcula metadados da linha (`channels`, `bit_depth`, `pixel_depth`, `rowbytes`).

## Passo a passo

1. Verifica se o ponteiro de buffer da linha atual (`param_1 + 0xec`) é nulo.
   - Se for nulo, formata a mensagem `"NULL row buffer for row %ld, pass %d"` usando `row_number` (`+0xe4`) e `pass` (`+0x124`), e reporta erro fatal.
2. Se o bit `0x10` do byte em `+0x71` estiver ativo:
   - Se `color_type` (`+0x108`) for `3` (paleta), chama transformação de expansão de paleta com parâmetros de transparência/paleta.
   - Caso contrário, escolhe ponteiro de tabela de transparência (`+0x18c`) se `num_trans` (`+0x11a`) não for zero; senão usa `NULL`.
3. Se o bit `0x04` do byte em `+0x72` estiver ativo, aplica transformação com constante `0x80`.
4. Se os bits `0x60` do byte em `+0x72` estiverem ativos:
   - Chama rotina de conversão/verificação RGB para cinza.
   - Se retornar não zero, marca flag em `+0x228` e reporta aviso/erro conforme `transformations` (`+0x70`) for `0x400000` ou `0x200000`.
5. Se `transformations & 0x4000` e não (`flags & 0x800`), aplica uma transformação de ajuste de linha.
6. Se `transformations & 0x80` e houver transparência de paleta ou flag em `+0x126 & 0x04`, aplica transformação de fundo/transparência com vários parâmetros de paleta e gamma.
7. Se `transformations & 0x2000` e as condições de não aplicação da transformação anterior forem satisfeitas e `+0x126 != 3`, aplica outra transformação de gamma/correção.
8. Se o bit `0x04` do byte em `+0x71` estiver ativo, aplica transformação de deslocamento/shift.
9. Se `transformations & 0x40`, aplica dither; se `rowbytes` (`+0x104`) virar zero, reporta erro.
10. Se `transformations & 0x20`, aplica transformação de preenchimento/filler.
11. Se `transformations & 0x08`, aplica inversão mono com parâmetro em `+0x181`.
12. Se `transformations & 0x04`, aplica transformação de empacotamento.
13. Se `transformations & 0x01`, aplica transformação de shift/quantização.
14. Se o bit `0x01` do byte em `+0x72` estiver ativo, aplica troca de bytes.
15. Se `transformations & 0x4000` e `flags & 0x800`, aplica novamente a transformação de ajuste de linha.
16. Se o bit `0x80` do byte em `+0x71` estiver ativo, aplica quantização com parâmetros em `+0x12e` e `+0x6c`.
17. Se o bit `0x08` do byte em `+0x72` estiver ativo, aplica transformação de usuário/auxiliar.
18. Se o bit `0x02` do byte em `+0x72` estiver ativo, aplica outra transformação auxiliar.
19. Se `transformations & 0x10`, aplica transformação de expansão.
20. Se o bit `0x10` do byte em `+0x72` estiver ativo:
    - Chama callback de transformação do usuário em `+0x58`, se não nulo.
    - Atualiza `channels` (`+0x109`) a partir de `+0x64` decimal, se não zero.
    - Atualiza `bit_depth` (`+0x10a`) a partir de `+0x65`, se não zero.
    - Recalcula `pixel_depth` (`+0x10b`) = `channels * bit_depth`.
    - Recalcula `rowbytes` (`+0x104`) = `(width * pixel_depth + 7) >> 3`.

## Estruturas e offsets observados

Base: `param_1` (estrutura principal, inferência: `png_struct`).

| Offset | Tipo observado | Uso / nome provável (inferência) |
|---|---:|---|
| `+0x58` | ponteiro de função | callback de transformação do usuário |
| `+0x64` (decimal 100) | `char` | canais de entrada para recálculo final |
| `+0x65` | `char` | profundidade de bits de entrada para recálculo final |
| `+0x68` | `uint` | flags internas |
| `+0x6c` | `uint`/ponteiro | parâmetro de quantização |
| `+0x70` | `uint` | máscara principal de transformações |
| `+0x71` | `byte` | byte alto/bits da máscara de transformações |
| `+0x72` | `byte` | byte adicional da máscara de transformações |
| `+0xe4` | `uint` | número da linha atual (`row_number`) |
| `+0xec` | `int`/ponteiro | buffer da linha atual (`row_buf`) |
| `+0x100` | base de `row_info` | informações da linha |
| `+0x100` (dentro de row_info) | `int` | largura da linha (`width`) |
| `+0x104` | `uint` | bytes por linha (`rowbytes`) |
| `+0x108` | `char` | tipo de cor (`color_type`) |
| `+0x109` | `char` | canais (`channels`) |
| `+0x10a` | `char` | profundidade de bits (`bit_depth`) |
| `+0x10b` | `byte` | profundidade de pixel (`pixel_depth`) |
| `+0x114` | `undefined4` | parâmetro de paleta/transparência |
| `+0x11a` | `short` | número de entradas transparentes (`num_trans`) |
| `+0x124` | `byte` | passo atual (`pass`) |
| `+0x126` | `byte` | flags/condições de transparência |
| `+0x12e` | `short` | parâmetro de quantização |
| `+0x138`, `+0x142` | ponteiros/offsets | dados de paleta/fundo |
| `+0x158`, `+0x164`, `+0x168`, `+0x16c`, `+0x170`, `+0x174`, `+0x178` | vários | parâmetros de gamma/fundo/paleta |
| `+0x181` | `byte` | parâmetro de inversão mono |
| `+0x188` | `int` | parâmetro de paleta |
| `+0x18c` | ponteiro | tabela de transparência/paleta |
| `+0x1ec`, `+0x1f0` | `int` | parâmetros de dither |
| `+0x228` | `byte` | flag de detecção de não-cinza em RGB→gray |

## Chamadas importantes

| Função | Papel provável (inferência) |
|---|---|
| `FUN_1009dd2f` | formatação de string de erro |
| `FUN_100b8534` | erro fatal PNG |
| `FUN_100b8557` | aviso PNG |
| `FUN_100b4f7a` | expansão de paleta com transparência |
| `FUN_100b5191` | expansão de paleta/transparência alternativa |
| `FUN_100b1e28` | transformação com constante `0x80` |
| `FUN_100b3807` | conversão/verificação RGB para cinza |
| `FUN_100b36ca` | ajuste de linha/gamma |
| `FUN_100b3dc5` | fundo/transparência |
| `FUN_100b4c02` | correção/gamma condicional |
| `FUN_100b3280` | shift/deslocamento |
| `FUN_100b54f5` | dither |
| `FUN_100b1d88` | filler |
| `FUN_100b30fc` | inversão mono |
| `FUN_100b2fed` | empacotamento |
| `FUN_100b1fcc` | shift/quantização |
| `FUN_100b1ddb` | troca de bytes |
| `FUN_100b3472` | quantização |
| `FUN_100b33c8` | transformação auxiliar/usuário |
| `FUN_100b32c4` | transformação auxiliar |
| `FUN_100b1dae` | expansão |
| callback em `+0x58` | transformação do usuário |

## Pseudocódigo limpo

```c
void FUN_100b2bf4(PngStruct *png)  /* inferência */
{
    char *msg = local_38;

    if (png->row_buf == NULL) {  /* +0xec */
        sprintf(msg, "NULL row buffer for row %ld, pass %d",
                png->row_number, png->pass);  /* +0xe4, +0x124 */
        png_error(png, msg);  /* inferência */
    }

    if (png->transformations_byte1 & 0x10) {  /* +0x71 */
        if (png->row_info.color_type == 3) {  /* +0x108 */
            png_expand_palette_with_trans(...);  /* FUN_100b4f7a */
        } else {
            void *trans_ptr = (png->num_trans != 0) ? png->trans_table : NULL;  /* +0x11a, +0x18c */
            png_expand_palette_alt(..., trans_ptr);  /* FUN_100b5191 */
        }
    }

    if (png->transformations_byte2 & 0x04) {  /* +0x72 */
        transform_const_0x80(...);  /* FUN_100b1e28 */
    }

    if (png->transformations_byte2 & 0x60) {  /* +0x72 */
        int changed = rgb_to_gray_check(...);  /* FUN_100b3807 */
        if (changed) {
            png->nongray_flag = 1;  /* +0x228 */
            if (png->transformations == 0x400000) png_warning(...);
            if (png->transformations == 0x200000) png_error(...);
        }
    }

    if ((png->transformations & 0x4000) && !(png->flags & 0x800)) {  /* +0x70, +0x68 */
        adjust_row(...);  /* FUN_100b36ca */
    }

    if ((png->transformations & 0x80) &&
        (png->num_trans != 0 || (png->byte_126 & 0x04))) {  /* +0x11a, +0x126 */
        background_transform(...);  /* FUN_100b3dc5 */
    }

    if ((png->transformations & 0x2000) &&
        (((png->transformations & 0x80) == 0) ||
         (png->num_trans == 0 && !(png->byte_126 & 0x04))) &&
        png->byte_126 != 3) {
        gamma_transform(...);  /* FUN_100b4c02 */
    }

    if (png->transformations_byte1 & 0x04) {  /* +0x71 */
        shift_transform(...);  /* FUN_100b3280 */
    }

    if (png->transformations & 0x40) {  /* +0x70 */
        dither_transform(...);  /* FUN_100b54f5 */
        if (png->row_info.rowbytes == 0) png_error(...);  /* +0x104 */
    }

    if (png->transformations & 0x20) filler_transform(...);  /* FUN_100b1d88 */
    if (png->transformations & 0x08) invert_mono_transform(...);  /* FUN_100b30fc */
    if (png->transformations & 0x04) pack_transform(...);  /* FUN_100b2fed */
    if (png->transformations & 0x01) shift_quantize_transform(...);  /* FUN_100b1fcc */
    if (png->transformations_byte2 & 0x01) byte_swap_transform(...);  /* FUN_100b1ddb */

    if ((png->transformations & 0x4000) && (png->flags & 0x800)) {  /* +0x70, +0x68 */
        adjust_row(...);  /* FUN_100b36ca */
    }

    if (png->transformations_byte1 & 0x80) {  /* +0x71 */
        quantize_transform(...);  /* FUN_100b3472 */
    }

    if (png->transformations_byte2 & 0x08) aux_transform_1(...);  /* FUN_100b33c8 */
    if (png->transformations_byte2 & 0x02) aux_transform_2(...);  /* FUN_100b32c4 */
    if (png->transformations & 0x10) expand_transform(...);  /* FUN_100b1dae */

    if (png->transformations_byte2 & 0x10) {  /* +0x72 */
        if (png->user_transform_fn != NULL) {  /* +0x58 */
            png->user_transform_fn(png, &png->row_info, png->row_buf + 1);  /* inferência */
        }
        if (png->channels_input != 0) {  /* +0x64 decimal */
            png->row_info.channels = png->channels_input;  /* +0x109 */
        }
        if (png->bit_depth_input != 0) {  /* +0x65 */
            png->row_info.bit_depth = png->bit_depth_input;  /* +0x10a */
        }
        png->row_info.pixel_depth = png->row_info.channels * png->row_info.bit_depth;  /* +0x10b */
        png->row_info.rowbytes =
            (png->row_info.width * png->row_info.pixel_depth + 7) >> 3;  /* +0x100, +0x104 */
    }
}
```