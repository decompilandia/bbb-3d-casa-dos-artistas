# Relatório de função decompilada

## Nome provável
`get_dht` (processamento de marcador DHT — Define Huffman Table), inferência baseada no formato lido e na estrutura de tabelas de Huffman.

## Assinatura provável
```c
boolean get_dht(j_decompress_ptr cinfo);   // FUN_100be3d3(int *param_1)
```
- `param_1` / `cinfo`: ponteiro para estrutura de descompressão JPEG (`j_decompress_ptr`), inferência.
- Retorno: booleano (`0` = falha, `1` = sucesso).

## Passo a passo
1. Obtém o gerenciador de entrada `cinfo->src` em `param_1[6]`.
2. Se o buffer de entrada estiver vazio, chama `fill_input_buffer`; se falhar, retorna `0`.
3. Lê os 2 bytes de comprimento do segmento DHT em big-endian e subtrai `2`, obtendo `local_c` (bytes restantes do payload).
4. Enquanto `local_c > 16`, processa uma tabela de Huffman:
   - Lê o byte de cabeçalho `local_28` (classe DC/AC e índice da tabela).
   - Emite mensagem de trace com código `0x50`, usando `local_28` como parâmetro.
   - Lê 16 contadores de comprimento de código em `local_24[1..16]`, com `local_24[0] = 0`.
   - Acumula em `local_8` o total de símbolos.
   - Subtrai `17` de `local_c`.
   - Emite duas mensagens de trace com código `0x56`, contendo os contadores.
   - Valida: total de símbolos não pode exceder `256` e deve caber em `local_c`; caso contrário chama `error_exit` com código `0x08`.
   - Lê os símbolos para `local_128[0..total-1]`.
   - Subtrai o total de símbolos de `local_c`.
   - Determina o slot da tabela:
     - DC: `cinfo + 0x28` em unidades de `int` (offset de bytes `0xA0`), para índices `0..3`.
     - AC: `cinfo + 0x2C` em unidades de `int` (offset de bytes `0xB0`), para índices `0x10..0x13`.
   - Valida o índice derivado (`0..3`); caso inválido chama `error_exit` com código `0x1E`.
   - Se o slot estiver vazio, aloca uma tabela via `FUN_100bf253` (inferência: `jpeg_alloc_huff_table`).
   - Copia os 17 contadores para `bits[0..16]` da tabela.
   - Copia os 256 bytes de símbolos para `huffval` da tabela, a partir do offset `0x11`.
5. Após o loop, se `local_c != 0`, chama `error_exit` com código `0x0B`.
6. Sincroniza o gerenciador de entrada: atualiza `next_input_byte` e `bytes_in_buffer`.
7. Retorna `1`.

## Globais / estruturas e offsets
### `cinfo` (`j_decompress_ptr`, tratado como `int *`)
- `cinfo[0]` (`*piVar3`): ponteiro para `jpeg_error_mgr`.
- `cinfo[6]` (`param_1[6]`): ponteiro para `jpeg_source_mgr` (`src`), offset de bytes `0x18`, inferência.
- `cinfo + 0x28` (`int *`): `dc_huff_tbl_ptrs`, offset de bytes `0xA0`, inferência.
- `cinfo + 0x2C` (`int *`): `ac_huff_tbl_ptrs`, offset de bytes `0xB0`, inferência.

### `jpeg_source_mgr` (`puVar2`)
- `puVar2[0]`: `next_input_byte`.
- `puVar2[1]`: `bytes_in_buffer`.
- `puVar2[3]`: `fill_input_buffer`.

### `jpeg_error_mgr` (`*piVar3`)
- offset `0`: `error_exit`.
- offset `4`: `emit_message`.
- offset `0x14`: `msg_code`.
- offset `0x18`: `msg_parm_i[0..7]`.

### Tabela de Huffman (`JHUFF_TBL`, inferência)
- offset `0`: `bits[17]`, recebe 17 bytes.
- offset `0x11`: `huffval[256]`, recebe 256 bytes.

## Chamadas importantes
- `puVar2[3]` (`fill_input_buffer`): recarrega buffer de entrada.
- `(*piVar3 + 4)` (`emit_message`): mensagens de trace com códigos `0x50` e `0x56`.
- `*piVar3` (`error_exit`): erros com códigos `0x08`, `0x1E`, `0x0B`.
- `FUN_100bf253`: inferência para alocação de tabela de Huffman.
- `FUN_10076400`: inferência para cópia de memória (`memcpy`-like), usada para `bits` e `huffval`.

## Pseudocódigo limpo
```c
boolean get_dht(j_decompress_ptr cinfo)
{
    jpeg_source_mgr *src = cinfo->src;
    const JOCTET *inptr = src->next_input_byte;
    int bytes_left = src->bytes_in_buffer;

    if (bytes_left == 0) {
        if (!src->fill_input_buffer(cinfo))
            return FALSE;
        inptr = src->next_input_byte;
        bytes_left = src->bytes_in_buffer;
    }

    bytes_left--;
    int segment_len = (*inptr++ << 8);
    if (bytes_left == 0) {
        if (!src->fill_input_buffer(cinfo))
            return FALSE;
        bytes_left = src->bytes_in_buffer;
        inptr = src->next_input_byte;
    }
    bytes_left--;
    inptr++;
    segment_len += inptr[-1] - 2;   // payload restante

    while (segment_len > 16) {
        if (bytes_left == 0) {
            if (!src->fill_input_buffer(cinfo))
                return FALSE;
            bytes_left = src->bytes_in_buffer;
            inptr = src->next_input_byte;
        }
        bytes_left--;
        int table_header = *inptr++;

        cinfo->err->msg_code = 0x50;
        cinfo->err->msg_parm_i[0] = table_header;
        cinfo->err->emit_message(cinfo, 1);

        UINT8 bits[17];
        bits[0] = 0;
        int total_symbols = 0;

        for (int i = 1; i < 17; i++) {
            if (bytes_left == 0) {
                if (!src->fill_input_buffer(cinfo))
                    return FALSE;
                bytes_left = src->bytes_in_buffer;
                inptr = src->next_input_byte;
            }
            bits[i] = *inptr++;
            bytes_left--;
            total_symbols += bits[i];
        }

        segment_len -= 17;

        cinfo->err->msg_code = 0x56;
        for (int i = 0; i < 8; i++)
            cinfo->err->msg_parm_i[i] = bits[i + 1];
        cinfo->err->emit_message(cinfo, 2);

        for (int i = 0; i < 8; i++)
            cinfo->err->msg_parm_i[i] = bits[i + 9];
        cinfo->err->emit_message(cinfo, 2);

        if (total_symbols > 256 || segment_len < total_symbols) {
            cinfo->err->msg_code = 0x08;
            cinfo->err->error_exit(cinfo);
        }

        UINT8 symbols[256];
        for (int i = 0; i < total_symbols; i++) {
            if (bytes_left == 0) {
                if (!src->fill_input_buffer(cinfo))
                    return FALSE;
                bytes_left = src->bytes_in_buffer;
                inptr = src->next_input_byte;
            }
            symbols[i] = *inptr++;
            bytes_left--;
        }
        segment_len -= total_symbols;

        int index;
        JHUFF_TBL **slot;

        if ((table_header & 0x10) == 0) {
            slot = &cinfo->dc_huff_tbl_ptrs[table_header];
            index = table_header;
        } else {
            slot = &cinfo->ac_huff_tbl_ptrs[table_header - 0x10];
            index = table_header - 0x10;
        }

        if (index < 0 || index > 3) {
            cinfo->err->msg_code = 0x1E;
            cinfo->err->msg_parm_i[0] = index;
            cinfo->err->error_exit(cinfo);
        }

        if (*slot == NULL)
            *slot = alloc_huff_table(cinfo);   // inferência

        memcpy((*slot)->bits, bits, 17);       // inferência
        memcpy((*slot)->huffval, symbols, 256); // inferência
    }

    if (segment_len != 0) {
        cinfo->err->msg_code = 0x0B;
        cinfo->err->error_exit(cinfo);
    }

    src->next_input_byte = inptr;
    src->bytes_in_buffer = bytes_left;
    return TRUE;
}
```