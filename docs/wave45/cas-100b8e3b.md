# Relatório de tradução — `FUN_100b8e3b`

## Nome provável
`png_handle_sBIT` (tratador do chunk `sBIT` do PNG), inferência baseada nas mensagens de erro e na estrutura manipulada.

## Assinatura provável
```c
void png_handle_sBIT(png_structp png_ptr, png_infop info_ptr, png_uint_32 length);
```
- `param_1`: ponteiro para a estrutura principal do PNG (`png_ptr`).
- `param_2`: ponteiro para a estrutura de informações (`info_ptr`), pode ser nulo.
- `param_3`: tamanho declarado do chunk `sBIT` (`length`).

## Passo a passo
1. Lê as flags de estado em `png_ptr + 0x68`.
2. Se o bit 0 não estiver ativo, avisa que falta `IHDR` antes de `sBIT`.
3. Se o bit 2 (valor 4) estiver ativo, trata como `sBIT` inválido após `IDAT`.
4. Se o bit 1 (valor 2) não estiver ativo:
   - se `info_ptr` não for nulo e tiver a flag de `sBIT` duplicado em `info_ptr + 8`, trata como chunk duplicado.
5. Se o bit 1 estiver ativo, trata o chunk como fora de ordem.
6. Calcula o tamanho esperado do `sBIT`:
   - se `color_type != 3`, usa `png_ptr + 0x12a` (número de canais, inferência);
   - se `color_type == 3` (paleta), usa `3`.
7. Se `length` for diferente do tamanho esperado, reporta comprimento incorreto, consome o chunk e retorna.
8. Lê `length` bytes para `local_8`.
9. Verifica CRC/final do chunk; se falhar, retorna.
10. Preenche a estrutura `sig_bit` em `png_ptr + 0x17c`:
    - se o tipo de cor não tem componente RGB (bit 1 de `color_type` desligado): grava o primeiro byte em vermelho, verde, azul e cinza; grava o segundo byte em alfa.
    - se tem componente RGB: grava os três primeiros bytes em vermelho, verde e azul; grava o quarto byte em alfa.
11. Chama rotina auxiliar para registrar o `sBIT` em `png_ptr`/`info_ptr`.

## Globais / estruturas (offsets)
- `param_1 + 0x68`: flags de estado do PNG (uint). Bit 0 = `IHDR` visto; bit 1 = estado relacionado a `sBIT`/ordem; bit 2 = `IDAT` visto (inferência).
- `param_1 + 0x126`: `color_type` (byte).
- `param_1 + 0x12a`: número de canais/componentes (byte), inferência.
- `param_1 + 0x17c`: início da estrutura `sig_bit` (`png_color_8`), inferência:
  - `+0x17c`: vermelho
  - `+0x17d`: verde
  - `+0x17e`: azul
  - `+0x17f`: cinza
  - `+0x180`: alfa
- `param_2 + 8`: flags da estrutura de informação, usada para detectar `sBIT` duplicado (inferência).

## Chamadas importantes
- `FUN_100b8534`: aviso/erro “Missing IHDR before sBIT”.
- `FUN_100b8557`: reporta erros como chunk inválido, duplicado, fora de ordem ou comprimento incorreto.
- `FUN_100b86f5`: lê dados do chunk para buffer.
- `FUN_100b8719`: verifica CRC/final do chunk.
- `FUN_100bd797`: registra o `sBIT` processado na estrutura PNG/info.

## Pseudocódigo limpo
```c
void png_handle_sBIT(png_structp png_ptr, png_infop info_ptr, png_uint_32 length)
{
    uint flags = png_ptr->mode; // offset 0x68, inferência
    uint expected;

    if (!(flags & 1)) {
        png_warning(png_ptr, "Missing IHDR before sBIT");
    } else {
        if (flags & 4) {
            png_error(png_ptr, "Invalid sBIT after IDAT");
            goto consume;
        }
        if (!(flags & 2)) {
            if (info_ptr != NULL && (info_ptr->flags & 2)) {
                png_error(png_ptr, "Duplicate sBIT chunk");
                goto consume;
            }
        } else {
            png_error(png_ptr, "Out of place sBIT chunk");
        }
    }

    expected = 3;
    if (png_ptr->color_type != 3) { // offset 0x126
        expected = png_ptr->channels; // offset 0x12a, inferência
    }

    if (length != expected) {
        png_error(png_ptr, "Incorrect sBIT chunk length");
        goto consume;
    }

    png_crc_read(png_ptr, &local_value, expected); // FUN_100b86f5, inferência
    if (png_crc_finish(png_ptr, 0) != 0) { // FUN_100b8719, inferência
        return;
    }

    if (!(png_ptr->color_type & 2)) { // não RGB/RGBA
        png_ptr->sig_bit.red   = (png_byte)local_value;
        png_ptr->sig_bit.green = (png_byte)local_value;
        png_ptr->sig_bit.blue  = (png_byte)local_value;
        png_ptr->sig_bit.gray  = (png_byte)local_value;
        png_ptr->sig_bit.alpha = (png_byte)(local_value >> 8);
    } else {
        png_ptr->sig_bit.red   = (png_byte)local_value;
        png_ptr->sig_bit.green = (png_byte)(local_value >> 8);
        png_ptr->sig_bit.blue  = (png_byte)(local_value >> 16);
        png_ptr->sig_bit.alpha = (png_byte)(local_value >> 24);
    }

    png_set_sBIT(png_ptr, info_ptr, &png_ptr->sig_bit); // FUN_100bd797, inferência
    return;

consume:
    png_crc_finish(png_ptr, length); // FUN_100b8719, inferência
    return;
}
```