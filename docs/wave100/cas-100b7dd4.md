# Relatório de função decompilada

## Nome provável
`jpeg_read_scanlines` (inferência: comportamento compatível com leitura de scanlines do libjpeg).

## Assinatura provável
```c
JDIMENSION jpeg_read_scanlines(j_decompress_ptr cinfo,
                               JSAMPARRAY scanlines,
                               JDIMENSION max_lines);
```

- `param_1` / `cinfo`: ponteiro para estrutura de descompressão JPEG (`j_decompress_ptr`).
- `param_2` / `scanlines`: array de buffers de saída (`JSAMPARRAY`).
- `param_3` / `max_lines`: número máximo de scanlines a ler (`JDIMENSION`).
- Retorno: quantidade de scanlines efetivamente lidas (`JDIMENSION`).

## Passo a passo
1. Guarda `cinfo` em variável local.
2. Verifica se `cinfo->global_state == 0xcd` (`DSTATE_SCANNING`, inferência).
   - Se não for, define `cinfo->err->msg_code = 0x14`, preenche parâmetro com o estado atual e chama `cinfo->err->error_exit(cinfo)` (erro fatal).
3. Se `output_scanline < output_height` (campos inferidos pelos offsets `0x78` e `0x60`):
   - Se o monitor de progresso (`cinfo->progress`, offset `8`) não for nulo:
     - define `pass_counter = output_scanline`;
     - define `pass_limit = output_height`;
     - chama `progress_monitor(cinfo)`.
   - Inicializa contador local de linhas lidas como `0`.
   - Chama `cinfo->main->process_data(cinfo, scanlines, &contador, max_lines)` (inferência para o controlador principal).
   - Atualiza `output_scanline += contador`.
   - Retorna `contador`.
4. Caso contrário:
   - Define `cinfo->err->msg_code = 0x7b`.
   - Chama `cinfo->err->emit_message(cinfo, -1)` (aviso/mensagem, inferência).
   - Retorna `0`.

## Globais / estruturas e offsets relevantes
- `cinfo->err`: offset `0` (`piVar1[0]`).
- `cinfo->progress`: offset `8` (`piVar1[2]`).
- `cinfo->global_state`: offset `20` (`piVar1[5]`); valor esperado `0xcd`.
- Campo inferido como `output_scanline`: offset `0x78` (`piVar1[0x1e]`).
- Campo inferido como `output_height`/limite: offset `0x60` (`piVar1[0x18]`).
- Campo inferido como `cinfo->main`: offset `0x184` (`piVar1[0x61]`).
- `progress->pass_counter`: offset `+4`.
- `progress->pass_limit`: offset `+8`.
- `progress->progress_monitor`: offset `+0`.
- `main->process_data`: offset `+4`.
- `err->error_exit`: offset `+0`.
- `err->emit_message`: offset `+4`.
- `err->msg_code`: offset `+0x14`.

## Chamadas importantes
- `cinfo->err->error_exit(cinfo)` no caso de estado inválido.
- `progress->progress_monitor(cinfo)`, se houver monitor de progresso.
- `cinfo->main->process_data(cinfo, scanlines, &row_ctr, max_lines)`.
- `cinfo->err->emit_message(cinfo, -1)` quando não há mais scanlines a ler.

## Pseudocódigo limpo
```c
JDIMENSION jpeg_read_scanlines(j_decompress_ptr cinfo,
                               JSAMPARRAY scanlines,
                               JDIMENSION max_lines)
{
    JDIMENSION row_ctr = 0;

    if (cinfo->global_state != DSTATE_SCANNING) { /* 0xcd */
        cinfo->err->msg_code = 0x14;
        cinfo->err->msg_parm.i[0] = cinfo->global_state;
        cinfo->err->error_exit(cinfo);
    }

    if (cinfo->output_scanline < cinfo->output_height) {
        if (cinfo->progress != NULL) {
            cinfo->progress->pass_counter = cinfo->output_scanline;
            cinfo->progress->pass_limit = cinfo->output_height;
            cinfo->progress->progress_monitor(cinfo);
        }

        cinfo->main->process_data(cinfo, scanlines, &row_ctr, max_lines);
        cinfo->output_scanline += row_ctr;
        return row_ctr;
    } else {
        cinfo->err->msg_code = 0x7b;
        cinfo->err->emit_message(cinfo, -1);
        return 0;
    }
}
```