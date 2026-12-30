# Relatório de tradução — `FUN_100b0af9`

## Nome provável
`png_read_info` / rotina equivalente de leitura do cabeçalho PNG até o primeiro `IDAT`  
*(inferência: fluxo de leitura de assinatura, chunks `IHDR`, `PLTE`, chunks auxiliares e parada em `IDAT`)*

## Parâmetros
- `param_1`: estado/estrutura principal do decodificador PNG (`png_ptr`-like).
- `param_2`: estrutura secundária de informações/imagem (`info_ptr`-like).

## Passo a passo
1. Se ainda não foram lidos 8 bytes da assinatura PNG, lê os bytes faltantes em `param_2 + 0x20`.
2. Compara os bytes lidos com a assinatura PNG esperada.
3. Se menos de 3 bytes já tinham sido lidos, marca bit `0x10` em `param_1 + 0x69`.
4. Entra em loop principal de chunks.
5. Para cada chunk:
   - lê tamanho de 4 bytes e converte para inteiro;
   - inicializa/verifica CRC;
   - lê os 4 bytes do tipo do chunk em `param_1 + 0x11c`;
   - trata `IHDR` com `FUN_100b8a95`;
   - trata `PLTE` com `FUN_100b8ce5`;
   - valida nome de chunk com `FUN_100b6173`;
   - lê/ignora dados e CRC com `FUN_100ba2c7`;
   - trata vários chunks auxiliares (`gAMA`, `sBIT`, `cHRM`, `sRGB`, `iCCP`, `tRNS`, `bKGD`, `pHYs`, `tEXt`, etc. — *inferência*);
   - para quando encontra `IDAT`.
6. Valida que `IHDR` foi lido antes de `IDAT`.
7. Se cor for indexada (`color_type == 3`), valida que `PLTE` foi lido.
8. Marca flag de `IDAT` e armazena o tamanho do primeiro `IDAT` em `param_1 + 0x10c`.

## Globais / estruturas (offsets)
| Offset | Tipo | Uso inferido |
|---|---|---|
| `param_1 + 0x68` | `uint32` | flags: bit0 = IHDR lido, bit1 = PLTE lido, bit2 = IDAT encontrado |
| `param_1 + 0x69` | `byte` | flags auxiliares; bit `0x10` marcado se assinatura parcial < 3 bytes |
| `param_1 + 0x10c` | `uint32` | tamanho do primeiro chunk `IDAT` |
| `param_1 + 0x11c` | `char[4]` | tipo do chunk atual |
| `param_1 + 0x126` | `char` | tipo de cor (`color_type`), comparado com `3` |
| `param_1 + 300` (`0x12c`) | `byte` | quantidade de bytes da assinatura PNG já lidos |
| `param_2 + 0x20` | `byte[8]` | buffer da assinatura PNG |

## Chamadas importantes
- `FUN_100b61c4`: leitura de bytes do fluxo PNG.
- `FUN_100b5c19`: comparação da assinatura PNG.
- `FUN_100b86bf`: leitura big-endian de 32 bits.
- `FUN_100b5ce6`: inicialização/verificação de CRC.
- `FUN_100b86f5`: leitura do tipo do chunk.
- `FUN_100b6173`: validação do nome do chunk *(inferência)*.
- `FUN_100ba2c7`: leitura/ignorar dados do chunk e CRC *(inferência)*.
- `FUN_100b8534`: erro fatal de decodificação.
- `FUN_100b8a95`: tratamento de `IHDR`.
- `FUN_100b8ce5`: tratamento de `PLTE`.
- `FUN_100b8ba2`: tratamento de chunk especial *(provável `IEND` ou similar — inferência)*.
- Diversos `FUN_100b8xxx`/`FUN_100b9xxx`: tratamento de chunks auxiliares.

## Pseudocódigo limpo
```c
void png_read_info_like(PngState *png, PngInfo *info)
{
    /* Verificação da assinatura PNG */
    if (png->sig_bytes < 8) {
        uint8_t n = png->sig_bytes;
        read_bytes(png, info->signature + n, 8 - n);
        png->sig_bytes = 8;

        if (!signature_matches(info->signature, n))
            png_error(png, "Not a PNG file / PNG corrupted by ASCII conversion");

        if (n < 3)
            png->state_flags |= 0x10;
    }

    /* Loop principal de chunks */
    for (;;) {
        uint32_t chunk_len = read_u32_be(png);
        init_crc(png);
        read_bytes(png, png->chunk_type, 4);

        if (memcmp(png->chunk_type, "IHDR", 4) == 0) {
            handle_IHDR(png, info, chunk_len);
            continue;
        }

        if (memcmp(png->chunk_type, "PLTE", 4) == 0) {
            handle_PLTE(png, info, chunk_len);
            continue;
        }

        if (!chunk_name_is_valid(png, png->chunk_type))
            break_to_special_handling;

        if (memcmp(png->chunk_type, "IDAT", 4) == 0)
            png->flags |= 4; /* IDAT visto */

        read_or_skip_chunk_data_and_crc(png, info, chunk_len);

        if (memcmp(png->chunk_type, "IDAT", 4) == 0) {
            /* validações de IHDR/PLTE antes de IDAT */
            if (!(png->flags & 1))
                png_error(png, "Missing IHDR before IDAT");
            if (png->color_type == 3 && !(png->flags & 2))
                png_error(png, "Missing PLTE before IDAT");
        }

        if (memcmp(png->chunk_type, "IDAT", 4) == 0)
            break;

        /* Tratamento de chunks auxiliares */
        handle_ancillary_chunk(png, info, png->chunk_type, chunk_len);
    }

    if (!(png->flags & 1))
        png_error(png, "Missing IHDR before IDAT");
    else if (png->color_type == 3 && !(png->flags & 2))
        png_error(png, "Missing PLTE before IDAT");

    png->flags |= 4;
    png->idat_size = chunk_len;
    return;
}
```