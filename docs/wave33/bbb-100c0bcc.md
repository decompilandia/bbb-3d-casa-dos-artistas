# Relatório de reversão: `FUN_100c0bcc`

## Nome provável
`png_handle_bKGD` (inferência) — manipulador do chunk PNG `bKGD`.

## Assinatura inferida
```c
void png_handle_bKGD(void *png_ptr, void *info_ptr, unsigned int length);
```

## Parâmetros
- `param_1` (`png_ptr`): estrutura principal do decodificador PNG.
- `param_2` (`info_ptr`): estrutura de informações do PNG; pode ser nulo.
- `param_3` (`length`): tamanho declarado do chunk `bKGD`.

## Visão geral
A função valida o contexto do chunk `bKGD`, verifica duplicidade e tamanho esperado, lê os bytes do chunk, converte o valor de fundo conforme o tipo de cor e armazena o resultado em uma estrutura `png_color_16` embutida em `png_ptr`. Ao final, chama uma rotina provável de atualização da informação de fundo.

## Passo a passo
1. Lê as flags de estado em `param_1 + 0x68`.
2. Se o bit 0 não estiver ativo, sinaliza ausência de `IHDR` antes de `bKGD`.
3. Caso contrário:
   - Se o bit 2 estiver ativo, sinaliza `bKGD` inválido após `IDAT`.
   - Se o tipo de cor for indexado (`3`) e o bit 1 não estiver ativo, sinaliza ausência de `PLTE` antes de `bKGD`.
   - Se `info_ptr` não for nulo e o bit `0x20` de `info_ptr + 8` estiver ativo, sinaliza chunk `bKGD` duplicado.
4. Calcula o tamanho esperado:
   - Tipo de cor `3`: `1` byte.
   - Demais casos: `((color_type & 2) | 1) << 1`.
5. Se `length` for diferente do tamanho esperado, sinaliza tamanho incorreto, descarta o chunk e retorna.
6. Lê `length` bytes esperados para `local_c`/`local_8`.
7. Chama a rotina de finalização/verificação com valor `0`; se retornar diferente de zero, retorna.
8. Processa conforme o tipo de cor:
   - Tipo `3` (indexado):
     - Armazena o índice em `png_ptr + 0x138`.
     - Se houver paleta informada, valida se o índice é menor que a quantidade de entradas.
     - Converte o índice em RGB usando a paleta apontada por `png_ptr + 0x114`.
   - Tipo sem componente de cor (`color_type & 2 == 0`, inferência: tons de cinza):
     - Lê um valor de 16 bits e replica em vermelho, verde, azul e cinza.
   - Demais tipos (inferência: RGB/RGBA):
     - Lê vermelho, verde e azul como valores de 16 bits.
9. Chama `FUN_100c431f(png_ptr, info_ptr, png_ptr + 0x138)`.

## Estruturas e offsets observados
- `param_1 + 0x68`: flags de estado do PNG.
  - bit 0: `IHDR` já processado (inferência).
  - bit 1: `PLTE` já processado (inferência).
  - bit 2: `IDAT` já processado (inferência).
- `param_1 + 0x114`: ponteiro para paleta, com 3 bytes por entrada (inferência).
- `param_1 + 0x126`: tipo de cor PNG.
- `param_1 + 0x138`: estrutura de fundo `png_color_16` (inferência):
  - `+0x138`: índice da paleta.
  - `+0x13a`: componente vermelho.
  - `+0x13c`: componente verde.
  - `+0x13e`: componente azul.
  - `+0x140`: componente cinza.
- `param_2 + 0x08`: flags de chunks válidos em `info_ptr`; bit `0x20` indica `bKGD` já presente (inferência).
- `param_2 + 0x14`: quantidade de entradas da paleta (inferência).
- `local_c`: buffer local de 4 bytes para leitura.
- `local_8`: bytes subsequentes usados quando o chunk tem mais de 4 bytes.

## Chamadas importantes
- `FUN_100bf750`: sinalização de erro para ausência de `IHDR` (inferência: erro fatal).
- `FUN_100bf773`: sinalização de inconsistências recuperáveis (inferência: aviso/erro não fatal).
- `FUN_100bf911`: leitura de bytes do chunk para buffer local.
- `FUN_100bf935`: com `0`, finaliza/verifica o chunk; com `length`, descarta o restante.
- `FUN_100bf8fe`: leitura de inteiro de 16 bits em formato big-endian (inferência).
- `FUN_100c431f`: provável `png_set_bKGD`, atualizando `info_ptr` e estado interno.

## Pseudocódigo limpo
```c
void png_handle_bKGD(png_ptr, info_ptr, length)
{
    uint flags = png_ptr->flags; /* +0x68 */

    if (!(flags & 1)) {
        png_error(png_ptr, "Missing IHDR before bKGD");
    } else {
        if (flags & 4) {
            png_warning(png_ptr, "Invalid bKGD after IDAT");
            goto skip_and_return;
        }
        if (png_ptr->color_type == 3 && !(flags & 2)) {
            png_warning(png_ptr, "Missing PLTE before bKGD");
            goto skip_and_return;
        }
        if (info_ptr != NULL && (info_ptr->valid & 0x20)) {
            png_warning(png_ptr, "Duplicate bKGD chunk");
            goto skip_and_return;
        }
    }

    int expected_length;
    if (png_ptr->color_type == 3) {
        expected_length = 1;
    } else {
        expected_length = ((png_ptr->color_type & 2) | 1) << 1;
    }

    if (length != expected_length) {
        png_warning(png_ptr, "Incorrect bKGD chunk length");
skip_and_return:
        skip_chunk(png_ptr, length);
        return;
    }

    read_chunk_bytes(png_ptr, &local_c, expected_length);

    if (finish_chunk(png_ptr, 0) != 0) {
        return;
    }

    if (png_ptr->color_type == 3) {
        png_ptr->background.index = (unsigned char)local_c;

        if (info_ptr != NULL && info_ptr->num_palette != 0) {
            if (info_ptr->num_palette < png_ptr->background.index) {
                png_warning(png_ptr, "Incorrect bKGD chunk index value");
                return;
            }
        }

        unsigned char *palette = png_ptr->palette; /* +0x114 */
        unsigned char *entry = palette + png_ptr->background.index * 3;

        png_ptr->background.red   = entry[0];
        png_ptr->background.green = entry[1];
        png_ptr->background.blue  = entry[2];
    } else if (!(png_ptr->color_type & 2)) {
        unsigned short gray = read_uint16_be(&local_c);

        png_ptr->background.gray  = gray;
        png_ptr->background.red   = gray;
        png_ptr->background.green = gray;
        png_ptr->background.blue  = gray;
    } else {
        png_ptr->background.red   = read_uint16_be(&local_c);
        png_ptr->background.green = read_uint16_be((unsigned char *)&local_c + 2);
        png_ptr->background.blue  = read_uint16_be(local_8);
    }

    png_set_bKGD(png_ptr, info_ptr, &png_ptr->background); /* FUN_100c431f */
}
```