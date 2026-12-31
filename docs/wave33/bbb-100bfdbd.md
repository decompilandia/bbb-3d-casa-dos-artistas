# Relatório de tradução — `FUN_100bfdbd`

## Nome provável

`png_handle_PLTE` (manipulador do chunk `PLTE` do PNG), fortemente inferido a partir das mensagens de erro/aviso e da assinatura compatível com libpng.

## Parâmetros

| Parâmetro | Tipo provável | Papel |
|---|---|---|
| `param_1` | `png_structp` / ponteiro para estrutura PNG principal | contexto do decodificador PNG |
| `param_2` | `png_infop` / ponteiro para estrutura de informações | informações do PNG; pode ser `NULL` |
| `param_3` | `png_uint_32` | tamanho do chunk `PLTE` em bytes |

## Visão geral

A função valida e processa o chunk `PLTE` de um PNG. Ela verifica a ordem dos chunks, evita duplicidade, ignora `PLTE` em imagens em escala de cinza, lê a paleta RGB para um buffer temporário, registra a paleta via `png_set_PLTE` e, se houver transparência `tRNS`, ajusta contadores de transparência para não excederem o número de cores da paleta.

## Estruturas e offsets observados

### Em `param_1` (estrutura principal do PNG)

| Offset | Tipo | Interpretação provável |
|---|---|---|
| `+0x68` | `uint32` | campo `mode`, com flags de estado: bit `0x01` = `IHDR` visto, bit `0x02` = `PLTE` visto, bit `0x04` = `IDAT` visto |
| `+0x11a` | `uint16` | contador de entradas `tRNS` na estrutura principal (`num_trans`), inferência |
| `+0x126` | `byte` | tipo de cor (`color_type`); o bit `0x02` indica tipo RGB/paleta, não escala de cinza |

### Em `param_2` (estrutura de informações)

| Offset | Tipo | Interpretação provável |
|---|---|---|
| `+0x08` | `uint32` | campo `valid`; bit `0x10` indica presença de informações `tRNS` (`PNG_INFO_tRNS`) |
| `+0x16` | `uint16` | contador de entradas `tRNS` na estrutura de informações (`num_trans`) |

### Buffer local

- `local_304[2]` + `local_302[766]` formam um buffer contíguo de 768 bytes.
- Interpretação provável: paleta temporária com até 256 cores RGB (`png_color[256]`).

## Chamadas importantes

| Função decompilada | Nome provável | Papel |
|---|---|---|
| `FUN_100bf750` | `png_error` | erro fatal |
| `FUN_100bf773` | `png_warning` | aviso não fatal |
| `FUN_100bf911` | `png_crc_read` | leitura de dados do chunk com CRC |
| `FUN_100bf935` | `png_crc_finish` | finalização/verificação do CRC do chunk |
| `FUN_100c4940` | `png_set_PLTE` | registra a paleta lida na estrutura PNG |

## Passo a passo

1. Salva `param_1` em `iVar1` e lê `mode = *(uint *)(param_1 + 0x68)`.
2. Se `IHDR` ainda não foi visto (`mode & 1 == 0`):
   - emite erro fatal `"Missing IHDR before PLTE"`;
   - o fluxo decompilado continua para o processamento, embora `png_error` possa não retornar em execução real (inferência).
3. Se `IDAT` já foi visto (`mode & 4 != 0`):
   - emite aviso `"Invalid PLTE after IDAT"`;
   - descarta o chunk com `png_crc_finish(png_ptr, length)`;
   - retorna.
4. Se `PLTE` já foi visto (`mode & 2 != 0`):
   - emite erro fatal `"Duplicate PLTE chunk"`;
   - o fluxo decompilado segue para o processamento, embora `png_error` possa não retornar (inferência).
5. Marca `PLTE` como visto: `mode |= 2`.
6. Se o tipo de cor não tem o bit RGB (`color_type & 2 == 0`), ou seja, imagem em escala de cinza:
   - emite aviso `"Ignoring PLTE chunk in grayscale..."`;
   - descarta o chunk;
   - retorna.
7. Valida o tamanho do chunk:
   - deve ser `<= 768` e múltiplo de `3`;
   - se inválido:
     - se `color_type == 3` (imagem indexada): emite erro fatal `"Invalid palette chunk"` e, no decompilado, segue para o processamento;
     - caso contrário: emite aviso com argumento não visível no decompilado, descarta o chunk e retorna.
8. Calcula `num = length / 3`.
9. Lê `num` triplas RGB do chunk para o buffer temporário de 768 bytes, usando leitura de 3 bytes por entrada.
10. Finaliza o CRC do chunk com tamanho restante `0`.
11. Registra a paleta com `png_set_PLTE(png_ptr, info_ptr, buffer, num)`.
12. Se `color_type != 3`, retorna.
13. Se `info_ptr == NULL`, retorna.
14. Se a estrutura de informações não tem flag `tRNS` (`valid & 0x10 == 0`), retorna.
15. Se `num < png_ptr->num_trans` (`+0x11a`):
    - emite aviso `"Truncating incorrect tRNS chunk length"`;
    - define `png_ptr->num_trans = num`.
16. Se `info_ptr->num_trans` (`+0x16`) for maior que `num`:
    - emite aviso `"Truncating incorrect info tRNS chunk length"`;
    - define `info_ptr->num_trans = num`.

## Pseudocódigo limpo

```c
void png_handle_PLTE(png_structp png_ptr, png_infop info_ptr, png_uint_32 length)
{
    png_uint32 mode = png_ptr->mode; /* +0x68 */

    /* Ordem dos chunks */
    if (!(mode & PNG_HAVE_IHDR)) {
        png_error(png_ptr, "Missing IHDR before PLTE");
        /* No decompilado o fluxo segue; png_error pode não retornar. */
    }

    if (mode & PNG_HAVE_IDAT) {
        png_warning(png_ptr, "Invalid PLTE after IDAT");
        png_crc_finish(png_ptr, length);
        return;
    }

    if (mode & PNG_HAVE_PLTE) {
        png_error(png_ptr, "Duplicate PLTE chunk");
        /* No decompilado o fluxo segue; png_error pode não retornar. */
    }

    png_ptr->mode |= PNG_HAVE_PLTE;

    /* PLTE não é válido para tipos de cor em escala de cinza */
    if (!((png_ptr->color_type) & 0x02)) { /* +0x126 */
        png_warning(png_ptr, "Ignoring PLTE chunk in grayscale PNG");
        png_crc_finish(png_ptr, length);
        return;
    }

    /* Validação do tamanho: até 256 cores RGB */
    if (!(length <= 768 && (length % 3) == 0)) {
        if (png_ptr->color_type == 3) {
            png_error(png_ptr, "Invalid palette chunk");
            /* No decompilado o fluxo segue para o processamento. */
        } else {
            png_warning(png_ptr, /* argumento não visível no decompilado */);
            png_crc_finish(png_ptr, length);
            return;
        }
    }

    int num_palette = length / 3;
    png_color palette[256]; /* buffer local de 768 bytes */

    for (int i = 0; i < num_palette; i++) {
        png_uint32 tmp;
        png_crc_read(png_ptr, (png_bytep)&tmp, 3);
        palette[i].red   = (png_byte)(tmp & 0xFF);
        palette[i].green = (png_byte)((tmp >> 8) & 0xFF);
        palette[i].blue  = (png_byte)((tmp >> 16) & 0xFF);
    }

    png_crc_finish(png_ptr, 0);
    png_set_PLTE(png_ptr, info_ptr, palette, num_palette);

    /* Ajustes de tRNS apenas para imagem indexada */
    if (png_ptr->color_type != 3) {
        return;
    }

    if (info_ptr == NULL) {
        return;
    }

    if (!(info_ptr->valid & PNG_INFO_tRNS)) { /* +0x08, bit 0x10 */
        return;
    }

    if ((png_uint16)num_palette < png_ptr->num_trans) { /* +0x11a */
        png_warning(png_ptr, "Truncating incorrect tRNS chunk length");
        png_ptr->num_trans = (png_uint16)num_palette;
    }

    if (info_ptr->num_trans > (png_uint16)num_palette) { /* +0x16 */
        png_warning(png_ptr, "Truncating incorrect info tRNS chunk length");
        info_ptr->num_trans = (png_uint16)num_palette;
    }
}
```