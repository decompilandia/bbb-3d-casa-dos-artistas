# Relatório de tradução — `FUN_100bdde5`

## Nome provável
`get_sof` / processador de marcador SOF (Start Of Frame) do decodificador JPEG (inferência).

## Parâmetros
- `param_1` (`int *cinfo`): ponteiro para a estrutura de descompressão JPEG (`j_decompress_ptr`).
- `param_2` (`undefined1`): flag de modo progressivo (`progressive_mode`) (inferência).
- `param_3` (`undefined1`): flag de codificação aritmética (`arith_code`) (inferência).

## Retorno
- `1` em sucesso.
- `0` se a recarga do buffer de entrada falhar.

## Passo a passo
1. Obtém o gerenciador de fonte em `cinfo[6]` (`src`) e inicializa ponteiro/contador de bytes.
2. Armazena `param_2` em `cinfo + 0xC8` e `param_3` em `cinfo + 0xC9`.
3. Se não houver bytes no buffer, chama `src->fill_input_buffer`; em falha retorna `0`.
4. Consome dois bytes iniciais (`bVar1`, `bVar2`), usados depois na validação do tamanho do segmento.
5. Lê a precisão de dados para `cinfo[0x30]`.
6. Lê altura para `cinfo[8]` e largura para `cinfo[7]`.
7. Lê número de componentes para `cinfo[9]`.
8. Preenche parâmetros de mensagem no `err`: marcador não lido (`cinfo[0x5f]`), largura, altura e número de componentes; `msg_code = 100`; chama `emit_message`.
9. Se o marcador SOF já tiver sido visto (`cinfo[0x65] + 0x0D != 0`), define `msg_code = 0x3A` e chama `error_exit`.
10. Valida dimensões e número de componentes; em caso inválido define `msg_code = 0x20` e chama `error_exit`.
11. Valida o tamanho do segmento: `(bVar1 << 8 | bVar2) - 8 == num_components * 3`; senão `msg_code = 0x0B` e `error_exit`.
12. Se `cinfo[0x31]` for nulo, aloca `num_components * 0x54` bytes via `cinfo[1]` (memória) e armazena em `cinfo[0x31]`.
13. Para cada componente, lê:
    - ID do componente;
    - fatores de amostragem horizontal/vertical;
    - índice da tabela de quantização.
14. Para cada componente, preenche parâmetros de mensagem e chama `emit_message` com `msg_code = 0x65`.
15. Marca SOF como visto: `*(byte *)(cinfo[0x65] + 0x0D) = 1`.
16. Atualiza `src->bytes_in_buffer` e `src->next_input_byte`.
17. Retorna `1`.

## Globais/estruturas (offsets)

### `cinfo` (`int *`)
| Offset | Campo provável |
|---|---|
| `0` | `err` (`jpeg_error_mgr *`) |
| `4` | `mem` (`jpeg_memory_mgr *`) (inferência) |
| `24` (`[6]`) | `src` (`jpeg_source_mgr *`) |
| `28` (`[7]`) | `image_width` |
| `32` (`[8]`) | `image_height` |
| `36` (`[9]`) | `num_components` |
| `192` (`[0x30]`) | `data_precision` (inferência) |
| `196` (`[0x31]`) | `comp_info` (`jpeg_component_info *`) (inferência) |
| `200` (`+0xC8`) | `progressive_mode` (inferência) |
| `201` (`+0xC9`) | `arith_code` (inferência) |
| `380` (`[0x5F]`) | marcador não lido / `unread_marker` (inferência) |
| `404` (`[0x65]`) | leitor de marcadores / objeto com flag `saw_SOF` em `+0x0D` (inferência) |

### `src` (`puVar3`)
| Offset | Campo |
|---|---|
| `0` | `next_input_byte` |
| `4` (`[1]`) | `bytes_in_buffer` |
| `12` (`[3]`) | `fill_input_buffer` |

### `err` (`*cinfo`)
| Offset | Campo |
|---|---|
| `0` | `error_exit` |
| `4` | `emit_message` |
| `0x14` | `msg_code` |
| `0x18`..`0x24` | `msg_parm[0..3]` |

### Entrada de `comp_info` (tamanho `0x54` = 84 bytes)
| Índice | Campo |
|---|---|
| `0` | `component_id` |
| `1` | índice do componente (`ci`) |
| `2` | fator de amostragem horizontal |
| `3` | fator de amostragem vertical |
| `4` | índice da tabela de quantização |

## Chamadas importantes
- `src->fill_input_buffer(cinfo)` quando o buffer se esgota.
- `cinfo->err->emit_message(cinfo, 1)` para mensagens de rastreamento.
- `cinfo->err->error_exit(cinfo)` para erros fatais.
- `cinfo->mem->alloc_small(cinfo, 1, num_components * 0x54)` para alocar `comp_info` (inferência).

## Pseudocódigo limpo

```c
uint get_sof(j_decompress_ptr cinfo, int is_prog, int is_arith)
{
    jpeg_source_mgr *src = cinfo->src;
    const unsigned char *inptr = src->next_input_byte;
    size_t remaining = src->bytes_in_buffer;

    cinfo->progressive_mode = (unsigned char)is_prog;   /* inferência */
    cinfo->arith_code = (unsigned char)is_arith;        /* inferência */

    if (remaining == 0) {
        if (!src->fill_input_buffer(cinfo))
            return 0;
        inptr = src->next_input_byte;
        remaining = src->bytes_in_buffer;
    }

    unsigned char marker_hi = *inptr++;
    remaining--;
    if (remaining == 0) { /* recarga omitida para brevidade */ }

    unsigned char marker_lo = *inptr++;
    remaining--;
    if (remaining == 0) { /* recarga */ }

    remaining--; /* consome precisão */
    cinfo->data_precision = *inptr++;

    if (remaining == 0) { /* recarga */ }
    remaining--;
    cinfo->image_height = (*inptr++ << 8);
    if (remaining == 0) { /* recarga */ }
    remaining--;
    cinfo->image_height += *inptr++;

    if (remaining == 0) { /* recarga */ }
    remaining--;
    cinfo->image_width = (*inptr++ << 8);
    if (remaining == 0) { /* recarga */ }
    remaining--;
    cinfo->image_width += *inptr++;

    if (remaining == 0) { /* recarga */ }
    cinfo->num_components = *inptr++;
    remaining--;

    /* mensagem JTRC_SOF */
    cinfo->err->msg_parm[0] = cinfo->unread_marker; /* inferência */
    cinfo->err->msg_parm[1] = cinfo->image_width;
    cinfo->err->msg_parm[2] = cinfo->image_height;
    cinfo->err->msg_parm[3] = cinfo->num_components;
    cinfo->err->msg_code = 100;
    cinfo->err->emit_message(cinfo, 1);

    if (cinfo->marker->saw_SOF) { /* inferência */
        cinfo->err->msg_code = 0x3A;
        cinfo->err->error_exit(cinfo);
    }

    if (cinfo->image_width == 0 || cinfo->image_height == 0 ||
        cinfo->num_components < 1) {
        cinfo->err->msg_code = 0x20;
        cinfo->err->error_exit(cinfo);
    }

    if (((marker_hi << 8) | marker_lo) - 8 != cinfo->num_components * 3) {
        cinfo->err->msg_code = 0x0B;
        cinfo->err->error_exit(cinfo);
    }

    if (cinfo->comp_info == NULL) {
        cinfo->comp_info = cinfo->mem->alloc_small(
            cinfo, 1, cinfo->num_components * 0x54);
    }

    jpeg_component_info *comp = cinfo->comp_info;
    for (int ci = 0; ci < cinfo->num_components; ci++) {
        if (remaining == 0) { /* recarga */ }

        remaining--;
        comp->component_index = ci;
        comp->component_id = *inptr++;

        if (remaining == 0) { /* recarga */ }
        unsigned char samp = *inptr++;
        remaining--;
        comp->h_samp_factor = samp >> 4;
        comp->v_samp_factor = samp & 0x0F;

        if (remaining == 0) { /* recarga */ }
        comp->quant_tbl_no = *inptr++;
        remaining--;

        cinfo->err->msg_parm[0] = comp->component_id;
        cinfo->err->msg_parm[1] = comp->h_samp_factor;
        cinfo->err->msg_parm[2] = comp->v_samp_factor;
        cinfo->err->msg_parm[3] = comp->quant_tbl_no;
        cinfo->err->msg_code = 0x65;
        cinfo->err->emit_message(cinfo, 1);

        comp = (jpeg_component_info *)((char *)comp + 0x54);
    }

    cinfo->marker->saw_SOF = 1; /* inferência */
    src->bytes_in_buffer = remaining;
    src->next_input_byte = inptr;
    return 1;
}
```