# Relatório de tradução — `FUN_100b7aa2`

## Nome provável (inferência)
`default_decompress_parms` — rotina de parâmetros padrão de descompressão JPEG (libjpeg/IJG), chamada após a leitura do cabeçalho para definir espaços de cor e valores padrão.

## Parâmetros
- `param_1` (`int *`): ponteiro para estrutura de descompressão JPEG (`j_decompress_ptr` / `cinfo`).

## Passo a passo
1. Lê `num_components` em `param_1[9]` (offset `0x24`).
2. Se for `1` componente:
   - define `jpeg_color_space = JCS_GRAYSCALE` (`param_1[10] = 1`);
   - define `out_color_space = JCS_GRAYSCALE` (`param_1[0xb] = 1`).
3. Se for `3` componentes:
   - se `saw_JFIF_marker` (`param_1[0x40]`) for falso:
     - se `saw_Adobe_marker` (`param_1[0x42]`) for falso:
       - obtém `comp_info` em `param_1[0x31]`;
       - lê `component_id` do primeiro componente e campos associados;
       - se os IDs forem `1, 2, 3`, trata como YCbCr;
       - se os IDs forem `R, G, B` (`0x52, 0x47, 0x42`), define `jpeg_color_space = JCS_RGB`;
       - caso contrário, emite aviso `0x6f` via `emit_message`;
       - define `jpeg_color_space = JCS_YCbCr`.
     - se `saw_Adobe_marker` for verdadeiro:
       - lê o código de transformação Adobe no byte de offset `0x109`;
       - `0` → `JCS_RGB`;
       - `1` → `JCS_YCbCr`;
       - outro valor → emite aviso `0x72`.
   - se `saw_JFIF_marker` for verdadeiro:
     - define `jpeg_color_space = JCS_YCbCr`.
   - define `out_color_space = JCS_RGB` (`param_1[0xb] = 2`).
4. Se for `4` componentes:
   - se não houver marcador Adobe, define `jpeg_color_space = JCS_CMYK`;
   - se houver marcador Adobe:
     - transformação `0` → `JCS_CMYK`;
     - transformação `2` → `JCS_YCCK`;
     - outro valor → emite aviso `0x72`.
   - define `out_color_space = JCS_CMYK` (`param_1[0xb] = 4`).
5. Se o número de componentes não for `1`, `3` ou `4`:
   - define ambos os espaços de cor como `JCS_UNKNOWN` (`0`).
6. Redefine parâmetros padrão:
   - `scale_num = 1`, `scale_denom = 1`;
   - `output_gamma = 1.0`;
   - zera dimensões/contadores/flags internos listados nos offsets;
   - define valores padrão de componentes, amostragem e buffers.

## Globais/estruturas (offsets)
| Campo (inferência) | Acesso | Offset |
|---|---:|---:|
| `err` (jpeg_error_mgr *) | `param_1[0]` | `0x00` |
| `num_components` | `param_1[9]` | `0x24` |
| `jpeg_color_space` | `param_1[10]` | `0x28` |
| `out_color_space` | `param_1[0xb]` | `0x2C` |
| `scale_num` | `param_1[0xc]` | `0x30` |
| `scale_denom` | `param_1[0xd]` | `0x34` |
| `output_gamma` (double) | `param_1[0xe]`, `param_1[0xf]` | `0x38`, `0x3C` |
| campo/flag em offset 64 | `*(byte *)(param_1 + 0x10)` | `0x40` |
| campo em offset 65 | `*(byte *)((int)param_1 + 0x41)` | `0x41` |
| `output_height`/campo | `param_1[0x11]` | `0x44` |
| campo em offset 72 | `*(byte *)(param_1 + 0x12)` | `0x48` |
| campo em offset 73 | `*(byte *)((int)param_1 + 0x49)` | `0x49` |
| campo em offset 74 | `*(byte *)((int)param_1 + 0x4A)` | `0x4A` |
| campo | `param_1[0x13]` | `0x4C` |
| campo | `param_1[0x14]` (byte) | `0x50` |
| campo | `param_1[0x15]` | `0x54` |
| campo | `param_1[0x16]` (byte) | `0x58` |
| campos em offsets 89/90 | `*(byte *)((int)param_1 + 0x59/0x5A)` | `0x59`, `0x5A` |
| campo | `param_1[0x1d]` | `0x74` |
| `comp_info` | `param_1[0x31]` | `0xC4` |
| `saw_JFIF_marker` (inferência) | `(char)param_1[0x40]` | `0x100` |
| `saw_Adobe_marker` (inferência) | `(char)param_1[0x42]` | `0x1