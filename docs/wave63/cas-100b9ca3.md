# Relatório de função decompilada

## Nome provável
`png_handle_oFFs` (inferência), manipulador do chunk PNG `oFFs`.

## Assinatura provável
```c
void png_handle_oFFs(png_struct *png_ptr, png_info *info_ptr, png_uint_32 chunk_length);
```
- `param_1`: ponteiro para estrutura principal do PNG (`png_ptr`) (inferência).
- `param_2`: ponteiro para estrutura de informações (`info_ptr`), pode ser `NULL` (inferência).
- `param_3`: tamanho declarado do chunk (`chunk_length`).

## Passo a passo
1. Verifica se o bit 0 de `png_ptr + 0x68` está ativo; esse bit indica que `IHDR` já foi lido (inferência).
   - Se não estiver, chama rotina de erro fatal com a mensagem de `IHDR` ausente antes de `oFFs`.
2. Se `IHDR` estiver presente, verifica se o bit 2 de `png_ptr + 0x68` está ativo; esse bit indica que `IDAT` já foi lido (inferência).
   - Se estiver, trata como `oFFs` inválido após `IDAT`.
3. Se `info_ptr != NULL`, verifica o byte em `info_ptr + 0x09`; se o bit 0 estiver ativo, trata como chunk `oFFs` duplicado (inferência).
4. Se o tamanho do chunk não for exatamente 9 bytes, trata como comprimento incorreto.
5. Nos casos de erro não fatal de validação/comprimento, chama rotina de erro de chunk e consome/verifica os bytes restantes do chunk.
6. Se o tamanho for 9, lê 9 bytes do chunk para buffer local.
7. Verifica o CRC do chunk; se houver erro de CRC, retorna sem aplicar os dados.
8. Interpreta os primeiros 4 bytes como inteiro de 32 bits big-endian (`offset_x`).
9. Interpreta os próximos 4 bytes como inteiro de 32 bits big-endian (`offset_y`).
10. Usa o 9º byte como tipo de unidade (`unit_type`).
11. Chama rotina de armazenamento do `oFFs` em `info_ptr`.

## Globais / estruturas e offsets
- `param_1 + 0x68`: campo de modo/flags do `png_ptr` (inferência).
  - bit 0: `IHDR` já processado.
  - bit 2: `IDAT` já processado.
- `param_2 + 0x09`: byte de flags de validade em `info_ptr` (inferência).
  - bit 0: chunk `oFFs` já presente.
- `local_10[4]`: bytes 0 a 3 do payload do chunk.
- `local_c[4]`: bytes 4 a 7 do payload do chunk.
- `local_8`: byte 8 do payload do chunk, tipo de unidade.

## Chamadas importantes
- `FUN_100b8534`: erro fatal de chunk/sequência, provavelmente `png_error` (inferência).
- `FUN_100b8557`: erro de chunk, provavelmente `png_chunk_error` (inferência).
- `FUN_100b86f5`: leitura de bytes do chunk, provavelmente `png_crc_read` (inferência).
- `FUN_100b8719`: finalização/verificação de CRC, provavelmente `png_crc_finish` (inferência).
- `FUN_100b86bf`: leitura de inteiro de 32 bits big-endian, provavelmente `png_get_uint_32` (inferência).
- `FUN_100bd5a7`: armazenamento do `oFFs` na estrutura de informação, provavelmente `png_set_oFFs` (inferência).

## Pseudocódigo limpo
```c
void png_handle_oFFs(png_struct *png_ptr, png_info *info_ptr, png_uint_32 length)
{
    if (!(png_ptr->mode & 1)) {                 /* IHDR ausente */
        png_error(png_ptr, "Missing IHDR before oFFs");
        /* Em implementação real, png_error normalmente não retorna. */
    } else {
        if (png_ptr->mode & 4) {                /* IDAT já visto */
            png_chunk_error(png_ptr, "Invalid oFFs after IDAT");
            png_crc_finish(png_ptr, length);
            return;
        }

        if (info_ptr != NULL && (info_ptr->valid & 1)) {
            png_chunk_error(png_ptr, "Duplicate oFFs chunk");
            png_crc_finish(png_ptr, length);
            return;
        }
    }

    if (length == 9) {
        unsigned char buf[9];

        png_crc_read(png_ptr, buf, 9);

        if (png_crc_finish(png_ptr, 0) != 0) {
            return; /* erro de CRC */
        }

        png_uint_32 offset_x = png_get_uint_32(buf + 0);
        png_uint_32 offset_y = png_get_uint_32(buf + 4);
        int unit_type = buf[8];

        png_set_oFFs(png_ptr, info_ptr, offset_x, offset_y, unit_type);
        return;
    }

    png_chunk_error(png_ptr, "Incorrect oFFs chunk length");
    png_crc_finish(png_ptr, length);
}
```