# Relatório de função `FUN_100b1b8d`

## Nome provável (inferência)
`png_get_IHDR` ou wrapper de leitura/validação de cabeçalho PNG (libpng), dada a mensagem `"Width too large for libpng to process"` associada à verificação de largura.

## Assinatura observada
```c
undefined4 FUN_100b1b8d(
    int param_1,
    uint *param_2,
    uint *param_3,
    uint *param_4,
    uint *param_5,
    uint *param_6,
    uint *param_7,
    uint *param_8,
    uint *param_9
);
```

## Parâmetros
- `param_1`: contexto/objeto usado para reportar erro, provavelmente `png_ptr` (inferência), passado para `FUN_100b8557`.
- `param_2`: ponteiro para estrutura de cabeçalho/imagem PNG (inferência), da qual os campos são copiados.
- `param_3`: saída obrigatória para largura (`width`).
- `param_4`: saída obrigatória para altura (`height`).
- `param_5`: saída obrigatória para profundidade de bits (`bit_depth`), lida de `param_2[6]` como byte.
- `param_6`: saída obrigatória para tipo de cor (`color_type`), lido do byte no offset `+0x19`.
- `param_7`: saída opcional, lida de `param_2[7]` como byte, offset `+0x1c`.
- `param_8`: saída opcional, lida do byte no offset `+0x1a`.
- `param_9`: saída opcional, lida do byte no offset `+0x1b`.

## Comportamento passo a passo
1. Valida ponteiros obrigatórios: `param_1`, `param_2`, `param_3`, `param_4`, `param_5`, `param_6`.
2. Se algum for nulo, retorna `0`.
3. Copia `width` de `param_2[0]` para `*param_3`.
4. Copia `height` de `param_2[1]` para `*param_4`.
5. Copia profundidade de bits de `param_2[6]` (byte) para `*param_5`.
6. Copia tipo de cor do byte em `param_2 + 0x19` para `*param_6`.
7. Se `param_8` não for nulo, copia byte em `param_2 + 0x1a`.
8. Se `param_9` não for nulo, copia byte em `param_2 + 0x1b`.
9. Se `param_7` não for nulo, copia byte de `param_2[7]`, offset `+0x1c`.
10. Interpreta `*param_6` como tipo de cor e calcula número de canais em `uVar2`:
    - se tipo de cor == 3: 1 canal;
    - caso contrário: `(color_type & 2) | 1`;
    - se `(color_type & 4)` for diferente de zero, incrementa em 1.
11. Calcula bytes por pixel aproximados: `(*param_5 * canais + 7) >> 3`.
12. Verifica se a largura excede o limite seguro para processamento:
    - se `0x7fffffff / bytes_por_pixel < *param_3`, chama `FUN_100b8557(param_1, s_Width_too_large_for_libpng_to_pr_10117f2c)`.
13. Retorna `1`.

## Globais / estruturas / offsets
- `param_2` parece apontar para estrutura com:
  - offset `0x00`: `width` (`uint`)
  - offset `0x04`: `height` (`uint`)
  - offset `0x18` (`param_2[6]`): campo lido como byte, usado como `bit_depth` (inferência)
  - offset `0x19`: campo lido como byte, usado como `color_type` (inferência)
  - offset `0x1a`: campo opcional lido como byte
  - offset `0x1b`: campo opcional lido como byte
  - offset `0x1c` (`param_2[7]`): campo opcional lido como byte
- String global: `s_Width_too_large_for_libpng_to_pr_10117f2c`.
- Função chamada: `FUN_100b8557(param_1, mensagem)` para reportar erro de largura excessiva.

## Chamadas importantes
- `FUN_100b8557`: reporta erro associado ao contexto `param_1`, usando a string de largura excessiva.

## Pseudocódigo limpo
```c
int obter_cabecalho_png(void *png_ptr,
                        struct png_header *hdr,
                        uint *out_width,
                        uint *out_height,
                        uint *out_bit_depth,
                        uint *out_color_type,
                        uint *out_field_28,
                        uint *out_field_26,
                        uint *out_field_27)
{
    uint color_type;
    uint channels;
    uint bytes_per_pixel;

    if (png_ptr == NULL || hdr == NULL ||
        out_width == NULL || out_height == NULL ||
        out_bit_depth == NULL || out_color_type == NULL) {
        return 0;
    }

    *out_width = hdr->width;
    *out_height = hdr->height;
    *out_bit_depth = (uint)(unsigned char)hdr->bit_depth;
    *out_color_type = (uint)(unsigned char)hdr->color_type_offset_0x19;

    if (out_field_26 != NULL)
        *out_field_26 = (uint)(unsigned char)hdr->field_0x1a;

    if (out_field_27 != NULL)
        *out_field_27 = (uint)(unsigned char)hdr->field_0x1b;

    if (out_field_28 != NULL)
        *out_field_28 = (uint)(unsigned char)hdr->field_0x1c;

    color_type = *out_color_type;

    if (color_type == 3) {
        channels = 1;
    } else {
        channels = ((int)(signed char)color_type & 2) | 1;
    }

    if ((color_type & 4) != 0) {
        channels++;
    }

    bytes_per_pixel = (*out_bit_depth * channels + 7) >> 3;

    if (0x7fffffffU / bytes_per_pixel < *out_width) {
        reportar_erro(png_ptr, "Width too large for libpng to process");
    }

    return 1;
}
```