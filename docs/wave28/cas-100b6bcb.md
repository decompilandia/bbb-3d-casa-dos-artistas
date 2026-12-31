# Relatório de tradução — `FUN_100b6bcb`

## Nome provável
`read_sof_marker` (leitura de marcador SOF do JPEG), provavelmente de `jdmarker.c` do libjpeg — **inferência**.

## Assinatura provável
```c
uint read_sof_marker(j_decompress_ptr cinfo,
                     unsigned char param_2,   // armazenado em cinfo+0xC8
                     unsigned char param_3);  // armazenado em cinfo+0xC9
```
Retorno: `1` em sucesso; `0` se a recarga do buffer de entrada falhar.

## Parâmetros
- `param_1` / `cinfo`: ponteiro para a estrutura de descompressão JPEG.
- `param_2`: gravado no byte de offset `0xC8` da estrutura — **inferência**: flag `is_baseline`.
- `param_3`: gravado no byte de offset `0xC9` — **inferência**: flag `progressive_mode`.

## Passo a passo
1. Obtém o gerenciador de fonte em `cinfo[6]` (`src`), com `next_input_byte`, `bytes_in_buffer` e `fill_input_buffer`.
2. Armazena `param_2` e `param_3` nos offsets `0xC8` e `0xC9`.
3. Garante que haja pelo menos 1 byte disponível; se não houver, chama `src->fill_input_buffer`.
4. Lê dois bytes big-endian: tamanho do segmento SOF (`bVar1`, `bVar2`).
5. Lê 1 byte para `cinfo[0x30]` (offset `0xC0`): precisão dos dados — **inferência**: `data_precision`.
6. Lê 2 bytes big-endian para `cinfo[8]` (offset `0x20`): largura.
7. Lê 2 bytes big-endian para `cinfo[7]` (offset `0x1C`): altura.
8. Lê 1 byte para `cinfo[9]` (offset `0x24`): número de componentes.
9. Preenche parâmetros de mensagem no gerenciador de erro (`err+0x18..+0x24`) com o marcador atual, altura, largura e número de componentes; define `msg_code = 100` e chama `emit_message(cinfo, 1)`.
10. Se a flag em `cinfo[0x65]+0x0D` já estiver ativa, define `msg_code = 0x3A` e chama `error_exit` — **inferência**: SOF duplicado.
11. Valida dimensões e número de componentes; se inválidos, `msg_code = 0x20` e `error_exit`.
12. Valida o tamanho do segmento: `(bVar1<<8 | bVar2) - 8 == num_components * 3`; se não, `msg_code = 0x0B` e `error_exit`.
13. Se `cinfo[0x31]` for nulo, aloca `num_components * 0x54` bytes via `mem->alloc_small`.
14. Para cada componente:
    - define índice em `comp[1]`;
    - lê 1 byte para `comp[0]`: id do componente;
    - lê 1 byte e divide em `comp[2]` (nibble alto, amostragem horizontal) e `comp[3]` (nibble baixo, amostragem vertical);
    - lê 1 byte para `comp[4]`: número da tabela de quantização;
    - preenche parâmetros de mensagem e chama `emit_message(cinfo, 1)` com `msg_code = 0x65`;
    - avança para o próximo descritor de 0x54 bytes.
15. Marca `cinfo[0x65]+0x0D = 1` — **inferência**: `saw_SOF = TRUE`.
16. Atualiza `src->bytes_in_buffer` e `src->next_input_byte`.
17. Retorna `1`.

## Estruturas e offsets relevantes

### `cinfo` (`param_1`)
| Offset | Índice int | Campo provável |
|---|---:|---|
| `0x00` | `[0]` | `err` — gerenciador de erro JPEG |
| `0x04` | `[1]` | `mem` — gerenciador de memória |
| `0x18` | `[6]` | `src` — gerenciador de fonte |
| `0x1C` | `[7]` | altura da imagem |
| `0x20` | `[8]` | largura da imagem |
| `0x24` | `[9]` | número de componentes |
| `0xC0` | `[0x30]` | precisão dos dados |
| `0xC4` | `[0x31]` | `comp_info` — array de descritores de componente |
| `0xC8` | byte em `[0x32]` | flag armazenada de `param_2` |
| `0xC9` | byte em `[0x32]+1` | flag armazenada de `param_3` |
| `0x17C` | `[0x5F]` | código do marcador atual — **inferência** |
| `0x194` | `[0x65]` | ponteiro para leitor de marcadores — **inferência** |

### Gerenciador de fonte (`src = cinfo[6]`)
| Offset | Índice int | Campo |
|---|---:|---|
| `0x00` | `[0]` | `next_input_byte` |
| `0x04` | `[1]` | `bytes_in_buffer` |
| `0x0C` | `[3]` | `fill_input_buffer` |

### Gerenciador de erro (`err = cinfo[0]`)
| Offset | Campo provável |
|---|---|
| `0x00` | `error_exit` |
| `0x04` | `emit_message` |
| `0x14` | `msg_code` |
| `0x18`..`0x24` | `msg_parm` — **inferência** |

### Descritor de componente (`comp_info`, tamanho `0x54` bytes)
| Offset | Índice int | Campo provável |
|---|---:|---|
| `0x00` | `[0]` | `component_id` |
| `0x04` | `[1]` | `component_index` |
| `0x08` | `[2]` | fator de amostragem horizontal |
| `0x0C` | `[3]` | fator de amostragem vertical |
| `0x10` | `[4]` | número da tabela de quantização |

### Leitor de marcadores (`cinfo[0x65]`)
| Offset | Campo provável |
|---|---|
| `+0x0D` | flag `saw_SOF` — **inferência** |

## Chamadas importantes
- `src->fill_input_buffer(cinfo)` — recarga do buffer de entrada.
- `cinfo->err->emit_message(cinfo, 1)` — mensagem de rastreamento/aviso.
- `cinfo->err->error_exit(cinfo)` — erro fatal para dados inválidos.
- `cinfo->mem->alloc_small(cinfo, 1, num_components * 0x54)` — alocação dos descritores de componente.

## Pseudocódigo limpo
```c
uint read_sof_marker(j_decompress_ptr cinfo,
                     unsigned char param_2,
                     unsigned char param_3)
{
    jpeg_source_mgr *src = cinfo->src;
    int bytes_left = src->bytes_in_buffer;
    const JOCTET *p = src->next_input_byte;

    cinfo->is_baseline = param_2;      // offset 0xC8, inferência
    cinfo->progressive_mode = param_3; // offset 0xC9, inferência

    if (bytes_left == 0) {
        if (!src->fill_input_buffer(cinfo))
            return 0;
        p = src->next_input_byte;
        bytes_left = src->bytes_in_buffer;
    }

    bytes_left--;
    unsigned char b1 = *p++;

    if (bytes_left == 0) {
        if (!src->fill_input_buffer(cinfo)) return 0;
        p = src->next_input_byte;
        bytes_left = src->bytes_in_buffer;
    }

    bytes_left--;
    unsigned char b2 = *p++;

    if (bytes_left == 0) { /* refill */ }

    bytes_left--;
    cinfo->data_precision = *p++;   // offset 0xC0

    /* leitura da largura */
    if (bytes_left == 0) { /* refill */ }
    bytes_left--;
    cinfo->image_width = (unsigned int)(*p++) << 8;
    if (bytes_left == 0) { /* refill */ }
    bytes_left--;
    cinfo->image_width += *p++;

    /* leitura da altura */
    if (bytes_left == 0) { /* refill */ }
    bytes_left--;
    cinfo->image_height = (unsigned int)(*p++) << 8;
    if (bytes_left == 0) { /* refill */ }
    bytes_left--;
    cinfo->image_height += *p++;

    if (bytes_left == 0) { /* refill */ }
    bytes_left--;
    cinfo->num_components = *p++;

    /* mensagem de rastreamento: SOF */
    cinfo->err->msg_parm[0] = cinfo->current_marker; // offset 0x17C, inferência
    cinfo->err->msg_parm[1] = cinfo->image_height;
    cinfo->err->msg_parm[2] = cinfo->image_width;
    cinfo->err->msg_parm[3] = cinfo->num_components;
    cinfo->err->msg_code = 100;
    cinfo->err->emit_message(cinfo, 1);

    if (cinfo->marker_reader->saw_SOF) { // offset +0x0D, inferência
        cinfo->err->msg_code = 0x3A;
        cinfo->err->error_exit(cinfo);
    }

    if (cinfo->image_width == 0 ||
        cinfo->image_height == 0 ||
        cinfo->num_components < 1) {
        cinfo->err->msg_code = 0x20;
        cinfo->err->error_exit(cinfo);
    }

    if (((b1 << 8) | b2) - 8 != cinfo->num_components * 3) {
        cinfo->err->msg_code = 0x0B;
        cinfo->err->error_exit(cinfo);
    }

    if (cinfo->comp_info == NULL) {
        cinfo->comp_info = cinfo->mem->alloc_small(
            cinfo, 1, cinfo->num_components * 0x54);
    }

    jpeg_component_info *comp = cinfo->comp_info;
    for (int i = 0; i < cinfo->num_components; i++) {
        comp->component_index = i;

        if (bytes_left == 0) { /* refill */ }
        bytes_left--;
        comp->component_id = *p++;

        if (bytes_left == 0) { /* refill */ }
        bytes_left--;
        unsigned char s = *p++;
        comp->h_samp_factor = s >> 4;
        comp->v_samp_factor = s & 0x0F;

        if (bytes_left == 0) { /* refill */ }
        bytes_left--;
        comp->quant_tbl_no = *p++;

        cinfo->err->msg_parm[0] = comp->component_id;
        cinfo->err->msg_parm[1] = comp->h_samp_factor;
        cinfo->err->msg_parm[2] = comp->v_samp_factor;
        cinfo->err->msg_parm[3] = comp->quant_tbl_no;
        cinfo->err->msg_code = 0x65;
        cinfo->err->emit_message(cinfo, 1);

        comp = (jpeg_component_info *)((char *)comp + 0x54);
    }

    cinfo->marker_reader->saw_SOF = 1; // inferência

    src->bytes_in_buffer = bytes_left;
    src->next_input_byte = p;
    return 1;
}
```