# Relatório de função (PNG/PLTE)

## Nome provável
`png_handle_PLTE` / handler do chunk `PLTE` do decodificador PNG embutido (inferência).

## Parâmetros
- `param_1`: ponteiro para a estrutura principal do decodificador PNG (`png_ptr`) (inferência).
- `param_2`: ponteiro para a estrutura de informações da imagem (`info_ptr`) (inferência).
- `param_3`: tamanho, em bytes, do chunk `PLTE` (inferência).

## Passo a passo
1. Lê as flags de estado em `param_1 + 0x68`.
2. Se o bit 0 não estiver setado, considera que `IHDR` ainda não foi visto e chama erro fatal `Missing IHDR before PLTE`; em seguida o fluxo continua para o processamento do chunk.
3. Se o bit 2 estiver setado, considera que `IDAT` já foi visto e emite aviso `Invalid PLTE after IDAT`, depois descarta o chunk.
4. Se o bit 1 já estiver setado, considera `PLTE` duplicado e emite erro fatal `Duplicate PLTE chunk`, depois descarta o chunk.
5. Caso contrário, seta o bit 1, marcando que `PLTE` foi visto.
6. Se o tipo de cor tiver componente de cor (`*(byte*)(param_1 + 0x126) & 2`), processa a paleta:
   - Valida se o tamanho é menor que `0x301` e múltiplo de 3.
   - Se inválido:
     - Se o tipo de cor for `3`, emite erro fatal `Invalid palette chunk` e ainda tenta processar com divisão inteira do tamanho por 3 (inferência).
     - Caso contrário, emite aviso e descarta o chunk.
   - Lê 3 bytes por entrada em um buffer local de 768 bytes.
   - Finaliza/consome o chunk via chamada de skip/CRC.
   - Instala a paleta na estrutura de informações.
   - Se o tipo de cor não for `3`, retorna.
   - Se `param_2 == NULL`, retorna.
   - Se a informação não indicar `tRNS` válido (`param_2 + 8`, bit `0x10`), retorna.
   - Ajusta contadores de transparência:
     - Se a quantidade de entradas da paleta for menor que `param_1 + 0x11a`, emite aviso e trunca esse contador.
     - Se `param_2 + 0x16` for maior que a quantidade de entradas da paleta, emite aviso e trunca esse contador.
7. Se o tipo de cor for grayscale, emite aviso `Ignoring PLTE chunk in grayscale...` e descarta o chunk.

## Globais / estruturas (offsets observados)
- `param_1 + 0x68` (`uint`): flags de estado do PNG (inferência: bit 0 = IHDR visto, bit 1 = PLTE visto, bit 2 = IDAT visto).
- `param_1 + 0x11a` (`ushort`): contador de entradas transparentes associado ao decodificador (`num_trans`) (inferência).
- `param_1 + 0x126` (`byte`): tipo de cor PNG (inferência: bit 1 indica presença de cor; valor 3 indica paleta/indexado).
- `param_2 + 0x08` (`byte/flags`): flags de informação válida (inferência: bit `0x10` indica `tRNS` válido).
- `param_2 + 0x16` (`ushort`): contador de entradas transparentes na estrutura de informações (inferência).
- Buffer local: 768 bytes (`local_304[2] + local_302[766]`), usado para até 256 entradas RGB.

## Chamadas importantes
- `FUN_100b8534`: erro fatal (inferência: equivalente a `png_error`).
- `FUN_100b8557`: aviso (inferência: equivalente a `png_warning`); uma chamada aparece sem argumentos visíveis, possivelmente artefato do decompilador.
- `FUN_100b86f5`: leitura de bytes do stream de entrada (inferência).
- `FUN_100b8719`: consumo/skip do restante do chunk e/ou finalização de CRC (inferência).
- `FUN_100bd72e`: instalação da paleta na estrutura de informações (inferência: equivalente a `png_set_PLTE`).

## Pseudocódigo limpo

```c
void png_handle_PLTE(png_ptr, info_ptr, chunk_len)
{
    uint flags = png_ptr->flags;          /* +0x68 */
    uint len = chunk_len;

    if (!(flags & 1)) {                  /* IHDR não visto */
        png_error(png_ptr, "Missing IHDR before PLTE");
    }

    if (flags & 4) {                     /* IDAT já visto */
        png_warning(png_ptr, "Invalid PLTE after IDAT");
        png_skip_chunk(png_ptr, len);
        return;
    }

    if (flags & 2) {                     /* PLTE duplicado */
        png_error(png_ptr, "Duplicate PLTE chunk");
        png_skip_chunk(png_ptr, len);
        return;
    }

    png_ptr->flags |= 2;                 /* PLTE visto */

    if (png_ptr->color_type & 2) {       /* tipo com cor */
        if (len >= 0x301 || len % 3 != 0) {
            if (png_ptr->color_type == 3) {
                png_error(png_ptr, "Invalid palette chunk");
            } else {
                png_warning(png_ptr, ...);
                png_skip_chunk(png_ptr, len);
                return;
            }
        }

        int num_entries = len / 3;
        unsigned char palette[768];      /* buffer local */

        for (int i = 0; i < num_entries; i++) {
            unsigned char rgb[3];
            png_read_data(png_ptr, rgb, 3);
            palette[i * 3 + 0] = rgb[0];
            palette[i * 3 + 1] = rgb[1];
            palette[i * 3 + 2] = rgb[2];
        }

        png_crc_finish(png_ptr, 0);
        png_set_PLTE(png_ptr, info_ptr, palette, num_entries);

        if (png_ptr->color_type != 3)
            return;
        if (info_ptr == NULL)
            return;
        if (!(info_ptr->valid & 0x10))   /* sem tRNS válido */
            return;

        unsigned short n = (unsigned short)num_entries;

        if (n < png_ptr->num_trans) {    /* +0x11a */
            png_warning(png_ptr, "Truncating incorrect tRNS chunk length");
            png_ptr->num_trans = n;
        }

        if (info_ptr->num_trans > n) {   /* +0x16 */
            png_warning(png_ptr, "Truncating incorrect info tRNS chunk");
            info_ptr->num_trans = n;
        }
    } else {
        png_warning(png_ptr, "Ignoring PLTE chunk in grayscale...");
        png_skip_chunk(png_ptr, len);
    }
}
```