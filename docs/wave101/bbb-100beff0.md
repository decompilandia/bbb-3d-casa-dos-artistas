# Relatório de tradução — `FUN_100beff0`

## Nome provável
`jpeg_read_scanlines` (libjpeg), **inferência**.

## Assinatura provável
```c
JDIMENSION jpeg_read_scanlines(j_decompress_ptr cinfo,
                               JSAMPARRAY scanlines,
                               JDIMENSION max_lines);
```

- `param_1` / `cinfo`: objeto de descompressão JPEG (`j_decompress_ptr`).
- `param_2`: buffer de scanlines de saída (`JSAMPARRAY`), **inferência**.
- `param_3`: número máximo de scanlines a ler (`JDIMENSION`), **inferência**.
- Retorno: quantidade de scanlines efetivamente lidas (`JDIMENSION`); o tipo `int *` do decompilado é artefato de reutilização de `param_1`.

## Passo a passo
1. Guarda `cinfo = param_1`.
2. Valida o estado global: se `cinfo[5]` (`global_state`, offset `0x14`) não for `0xcd` (205, provável `DSTATE_SCANNING`), monta erro `0x14` (20, provável `JERR_BAD_STATE`) em `cinfo->err`, armazena o estado em `err+0x18` e chama `err->error_exit(cinfo)`.
3. Se `cinfo[0x1e]` (`output_scanline`, offset `0x78`) for menor que `cinfo[0x18]` (`output_height`, offset `0x60`):
   - Se existir monitor de progresso em `cinfo[2]` (offset `0x08`):
     - define `progress+0x04` (`pass_counter`) como `output_scanline`;
     - define `progress+0x08` (`pass_limit`) como `output_height`;
     - chama `progress->progress_monitor(cinfo)`.
   - Zera o contador local de linhas (`param_1 = 0`).
   - Chama o método em `cinfo[0x61]+0x04` (offset `0x184`, provável controlador principal / `process_data`), passando `cinfo`, `scanlines`, `&contador`, `max_lines`.
   - Atualiza `output_scanline += contador`.
   - Retorna `contador`.
4. Caso contrário, não há mais scanlines:
   - Define `err->msg_code = 0x7b` (123, provável aviso de excesso de dados de entrada).
   - Chama `err->emit_message(cinfo, -1)` via `*cinfo->err + 0x04`.
   - Retorna `0`.

## Globais / estruturas (offsets observados)
- `param_1[0]` / offset `0x00`: ponteiro para `jpeg_error_mgr` (`err`).
- `param_1[2]` / offset `0x08`: ponteiro para `jpeg_progress_mgr` (`progress`), pode ser nulo.
- `param_1[5]` / offset `0x14`: `global_state`.
- `param_1[0x18]` / offset `0x60`: contador limite de scanlines, interpretado como `output_height` (**inferência**).
- `param_1[0x1e]` / offset `0x78`: contador atual de scanlines, interpretado como `output_scanline` (**inferência**).
- `param_1[0x61]` / offset `0x184`: ponteiro para controlador principal; método chamado em `+0x04` (**inferência**).
- `err + 0x00`: `error_exit`.
- `err + 0x04`: `emit_message`.
- `err + 0x14`: `msg_code`.
- `err + 0x18`: parâmetro da mensagem (`msg_parm.i[0]`), usado para o estado global.
- `progress + 0x04`: `pass_counter`.
- `progress + 0x08`: `pass_limit`.

## Chamadas importantes
- `err->error_exit(cinfo)` — aborta por estado inválido.
- `progress->progress_monitor(cinfo)` — atualização de progresso, se houver.
- Método em `cinfo[0x61]+0x04` — processamento dos dados (`process_data`, **inferência**).
- `err->emit_message(cinfo, -1)` — aviso quando não há mais scanlines.

## Pseudocódigo limpo
```c
JDIMENSION jpeg_read_scanlines(j_decompress_ptr cinfo,
                               JSAMPARRAY scanlines,
                               JDIMENSION max_lines)
{
    JDIMENSION row_ctr;

    if (cinfo->global_state != DSTATE_SCANNING) { /* 0xcd */
        cinfo->err->msg_code = JERR_BAD_STATE;     /* 0x14 */
        cinfo->err->msg_parm.i[0] = cinfo->global_state;
        cinfo->err->error_exit(cinfo);
    }

    if (cinfo->output_scanline < cinfo->output_height) {
        if (cinfo->progress != NULL) {
            cinfo->progress->pass_counter = cinfo->output_scanline;
            cinfo->progress->pass_limit = cinfo->output_height;
            cinfo->progress->progress_monitor(cinfo);
        }

        row_ctr = 0;
        cinfo->main->process_data(cinfo, scanlines, &row_ctr, max_lines);
        cinfo->output_scanline += row_ctr;

        return row_ctr;
    }

    cinfo->err->msg_code = JWRN_TOO_MUCH_DATA; /* 0x7b, inferência */
    cinfo->err->emit_message(cinfo, -1);
    return 0;
}
```