# Relatório de função decompilada

## Nome provável
`png_handle_oFFs` — tratador do chunk `oFFs` (image offset) do decodificador PNG (inferência).

## Assinatura
```c
void png_handle_oFFs(png_structp png_ptr, png_infop info_ptr, png_uint_32 length);
```
- `param_1` (`png_ptr`): ponteiro para a estrutura principal do decodificador PNG.
- `param_2` (`info_ptr`): ponteiro para a estrutura de informações do PNG (pode ser `NULL`).
- `param_3` (`length`): comprimento declarado do chunk.

## Passo a passo
1. Verifica se o chunk `IHDR` já foi processado: testa o bit 0 de `png_ptr + 0x68`. Se não estiver setado, emite erro `"Missing IHDR before oFFs"` e segue para o caminho de erro.
2. Verifica se o chunk `IDAT` já foi processado: testa o bit 2 de `png_ptr + 0x68`. Se setado, emite erro `"Invalid oFFs after IDAT"`.
3. Se `info_ptr != NULL` e o bit 0 de `info_ptr + 9` estiver setado (oFFs já registrado), emite erro `"Duplicate oFFs chunk"`.
4. Se alguma das validações acima falhou, desvia para `LAB_100c0ee7`: chama `FUN_100bf773` (reporta erro) e `FUN_100bf935` (descarta/pula o chunk) com o comprimento informado, retornando.
5. Se `length == 9` (tamanho correto do chunk oFFs):
   - Lê 9 bytes do stream para o buffer local (`FUN_100bf911`).
   - Verifica o CRC (`FUN_100bf935(png_ptr, 0)`); se diferente de zero, retorna (erro de CRC).
   - Decodifica dois inteiros de 32 bits big-endian: `x_offset` (bytes 0–3) e `y_offset` (bytes 4–7) via `FUN_100bf8db`.
   - O byte 8 (`local_8`) é a unidade (`0` = pixels, `1` = micrômetros).
   - Chama `FUN_100c47b9(png_ptr, info_ptr, x_offset, y_offset, unit)` para armazenar os valores.
6. Se `length != 9`, emite erro `"Incorrect oFFs chunk length"`, pula o chunk e retorna.

## Globais / estruturas (offsets)
- `png_ptr + 0x68`: flags de estado do decodificador (bit 0 = IHDR lido; bit 2 = IDAT lido) (inferência).
- `info_ptr + 9`: flags de chunks já processados em `info_ptr` (bit 0 = oFFs já presente) (inferência).
- Buffer local de 9 bytes: `local_10[4]` (offset X), `local_c[4]` (offset Y), `local_8` (unidade).
- Strings de erro referenciadas: `s_Missing_IHDR_before_oFFs_100f8e68`, `s_Invalid_oFFs_after_IDAT_100f8e34`, `s_Duplicate_oFFs_chunk_100f8e1c`, `s_Incorrect_oFFs_chunk_length_100f8e4c`.

## Chamadas importantes
- `FUN_100bf750(png_ptr, msg)`: reporta erro fatal (inferência).
- `FUN_100bf773(png_ptr, msg)`: reporta erro (inferência).
- `FUN_100bf911(png_ptr, buf, n)`: lê `n` bytes do stream para `buf` (inferência).
- `FUN_100bf935(png_ptr, crc)`: verifica/pula CRC do chunk (inferência).
- `FUN_100bf8db(buf)`: lê uint32 big-endian de 4 bytes (inferência).
- `FUN_100c47b9(png_ptr, info_ptr, x, y, unit)`: armazena os valores do oFFs na estrutura de info (inferência).

## Pseudocódigo limpo
```c
void png_handle_oFFs(png_structp png_ptr, png_infop info_ptr, png_uint_32 length)
{
    /* validações de ordem / duplicação */
    if (!(png_ptr->flags & 1)) {            /* IHDR não lido */
        png_error(png_ptr, "Missing IHDR before oFFs");
    } else {
        if (png_ptr->flags & 4) {          /* IDAT já lido */
            goto error;
        }
        if (info_ptr && (info_ptr->valid & 1)) {  /* oFFs duplicado */
            goto error;
        }
    }

    if (length == 9) {
        unsigned char buf[9];
        png_read_data(png_ptr, buf, 9);
        if (png_check_crc(png_ptr, 0) != 0)
            return;  /* erro de CRC */

        png_uint_32 x = png_get_uint_32(buf);
        png_uint_32 y = png_get_uint_32(buf + 4);
        int unit = buf[8];

        png_set_oFFs(png_ptr, info_ptr, x, y, unit);
        return;
    }

error:
    png_error(png_ptr, (length != 9) ? "Incorrect oFFs chunk length"
                                     : (png_ptr->flags & 4) ? "Invalid oFFs after IDAT"
                                                             : "Duplicate oFFs chunk");
    png_skip_chunk(png_ptr, length);
}
```

> Nota: a ramificação exata de mensagens no caminho de erro depende da condição que disparou; o código original seleciona a string apropriada antes do `goto LAB_100c0ee7`. Offsets e nomes de funções auxiliares são inferências baseadas no padrão libpng.