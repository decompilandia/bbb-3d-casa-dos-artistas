# Relatório de tradução — `FUN_100bd56f`

## Nome provável
`next_marker` (rotina de leitura do próximo marcador JPEG), provavelmente de `jdmarker.c` do libjpeg. *(inferência)*

## Assinatura provável
```c
int next_marker(j_decompress_ptr cinfo);  /* param_1 */
```

## Parâmetros
- `param_1` / `cinfo`: ponteiro para a estrutura principal de descompressão JPEG (`j_decompress_ptr`).

## Retorno
- `1` (`TRUE`): um marcador JPEG válido foi encontrado e armazenado em `cinfo->unread_marker`.
- `0` (`FALSE`): fim de dados / falha ao reabastecer o buffer de entrada.

## Passo a passo
1. Obtém o gerenciador de fonte de entrada em `cinfo->src` (`param_1[6]`).
2. Entra em laço principal lendo bytes até encontrar `0xFF`.
3. Se o buffer de entrada estiver vazio, chama `src->fill_input_buffer`; se falhar, retorna `0`.
4. Cada byte diferente de `0xFF` é considerado dado extrâneo e incrementa `discarded_bytes` do leitor de marcadores.
5. Ao encontrar `0xFF`, entra em laço para descartar `0xFF` duplicados (padding).
6. Lê o byte seguinte:
   - Se for `0x00`: é byte de stuffing JPEG; incrementa `discarded_bytes` em `2` e volta ao laço principal.
   - Se for diferente de zero: é um código de marcador.
7. Se havia bytes descartados (`discarded_bytes != 0`), emite aviso `JWRN_EXTRANEOUS_DATA` (código `0x74`) com os parâmetros `discarded_bytes` e código do marcador, depois zera `discarded_bytes`.
8. Armazena o código do marcador em `cinfo->unread_marker` (`param_1[0x5f]`).
9. Atualiza os ponteiros do buffer de entrada e retorna `1`.

## Globais / estruturas e offsets
- `param_1[6]` (`+0x18`): `src`, gerenciador de fonte JPEG (`jpeg_source_mgr *`).
  - `src[0]` (`+0x00`): `next_input_byte` (`byte *`).
  - `src[1]` (`+0x04`): `bytes_in_buffer` (`int`).
  - `src[3]` (`+0x0C`): `fill_input_buffer` (ponteiro de função).
- `param_1[0x65]` (`+0x194`): leitor de marcadores (`jpeg_marker_reader *`). *(inferência)*
  - `+0x14`: `discarded_bytes` (`unsigned int`).
- `param_1[0x5f]` (`+0x17C`): `unread_marker` (`int`).
- `*param_1` (`+0x00`): gerenciador de erros (`jpeg_error_mgr *`).
  - `+0x04`: `emit_message`.
  - `+0x14`: `msg_code`.
  - `+0x18`: `msg_parm.i[0]`.
  - `+0x1C`: `msg_parm.i[1]`.

## Chamadas importantes
- `src->fill_input_buffer(cinfo)`: reabastece o buffer de entrada.
- `err->emit_message(cinfo, -1)`: emite aviso de dados extrâneos antes do marcador.

## Pseudocódigo limpo
```c
int next_marker(j_decompress_ptr cinfo)
{
    jpeg_source_mgr *src = cinfo->src;
    jpeg_marker_reader *marker = cinfo->marker; /* inferência */
    byte *next = src->next_input_byte;
    int bytes_left = src->bytes_in_buffer;

    for (;;) {
        /* pula bytes até 0xFF */
        while (bytes_left > 0) {
            byte b = *next;
            bytes_left--;
            next++;

            if (b == 0xFF)
                goto found_ff;

            marker->discarded_bytes++;
        }

        if (!src->fill_input_buffer(cinfo))
            return 0;

        next = src->next_input_byte;
        bytes_left = src->bytes_in_buffer;
    }

found_ff:
    /* descarta 0xFF duplicados */
    unsigned int code;
    do {
        if (bytes_left == 0) {
            if (!src->fill_input_buffer(cinfo))
                return 0;
            next = src->next_input_byte;
            bytes_left = src->bytes_in_buffer;
        }
        code = *next;
        bytes_left--;
        next++;
    } while (code == 0xFF);

    if (code != 0) {
        /* marcador encontrado */
        if (marker->discarded_bytes != 0) {
            cinfo->err->msg_code = 0x74; /* JWRN_EXTRANEOUS_DATA (inferência) */
            cinfo->err->msg_parm.i[0] = marker->discarded_bytes;
            cinfo->err->msg_parm.i[1] = code;
            cinfo->err->emit_message(cinfo, -1);
            marker->discarded_bytes = 0;
        }

        cinfo->unread_marker = code;

        src->next_input_byte = next;
        src->bytes_in_buffer = bytes_left;
        return 1;
    }

    /* 0xFF 0x00 = byte stuffed */
    marker->discarded_bytes += 2;

    src->next_input_byte = next;
    src->bytes_in_buffer = bytes_left;
}
```