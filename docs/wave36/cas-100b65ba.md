# Relatório de tradução — `FUN_100b65ba`

## Nome provável
Processador de marcador **APP0** (JFIF/JFXX), equivalente provável a `get_app0`/tratamento de APP0 da biblioteca JPEG IJG (inferência).

## Parâmetros
- `param_1`: ponteiro para estrutura comum JPEG (`j_common_ptr`/`jpeg_decompress_struct`), cujo primeiro campo é o gerenciador de erros.
- `param_2`: ponteiro para os bytes do payload do marcador APP0.
- `param_3`: tamanho parcial/quantidade de bytes disponíveis (inferência).
- `param_4`: valor combinado com `param_3` para obter o tamanho total do segmento: `param_4 = param_3 + param_4`.

## Passo a passo
1. Calcula o tamanho total do segmento em `param_4`.
2. Se o tamanho for maior que `0x0D` e o cabeçalho for `JFIF\0`:
   - Marca que um marcador JFIF foi visto.
   - Copia versão principal, versão secundária, unidades de densidade e densidades X/Y para a estrutura.
   - Se a versão principal não for `1`, emite aviso (`msg_code = 0x77`, nível `-1`).
   - Emite rastro do marcador JFIF (`msg_code = 0x57`, nível `1`), com versão, densidades e unidades.
   - Se largura/altura de miniatura forem não nulas, emite rastro (`msg_code = 0x5A`, nível `1`).
   - Verifica se os bytes restantes (`total - 14`) correspondem a `3 * largura * altura` da miniatura; se não, emite rastro (`msg_code = 0x58`, nível `1`).
   - Retorna.
3. Senão, se o tamanho for pelo menos `6` e o cabeçalho for `JFXX\0`:
   - Lê o tipo de extensão em `param_2[5]`.
   - `0x10` → `msg_code = 0x6C`.
   - `0x11` → `msg_code = 0x6D`.
   - `0x13` → `msg_code = 0x6E`.
   - Outro valor → `msg_code = 0x59`, com o tipo e o tamanho total como parâmetros.
   - Para os tipos conhecidos, usa o tamanho total como parâmetro.
   - Emite rastro (nível `1`).
4. Caso contrário:
   - Trata como APP0 desconhecido: `msg_code = 0x4D`.
   - Usa o tamanho total como parâmetro.
   - Emite rastro (nível `1`).

## Globais/estruturas (offsets)
Base: `param_1` é ponteiro para a estrutura JPEG; `*param_1` é o gerenciador de erros.

| Offset | Campo provável | Uso |
|---|---|---|
| `*param_1 + 0x00` | `err` | ponteiro para `jpeg_error_mgr` |
| `*param_1 + 0x04` | `emit_message` | função chamada com nível `-1` ou `1` |
| `*param_1 + 0x14` | `msg_code` | código da mensagem JPEG |
| `*param_1 + 0x18` | `msg_parm[0]` | parâmetro 0 da mensagem |
| `*param_1 + 0x1C` | `msg_parm[1]` | parâmetro 1 da mensagem |
| `*param_1 + 0x20` | `msg_parm[2]` | parâmetro 2 da mensagem |
| `*param_1 + 0x24` | `msg_parm[3]` | parâmetro 3 da mensagem |
| `*param_1 + 0x28` | `msg_parm[4]` | parâmetro 4 da mensagem |
| `param_1 + 0x100` (`param_1 + 0x40`) | flag “viu JFIF” | recebe `1` |
| `param_1 + 0x101` | versão principal JFIF (inferência) | recebe `param_2[5]` |
| `param_1 + 0x102` | versão secundária JFIF (inferência) | recebe `param_2[6]` |
| `param_1 + 0x103` | unidades de densidade | recebe `param_2[7]` |
| `param_1 + 0x104` (`param_1 + 0x41`) | densidade X | recebe bytes `param_2[8..9]` big-endian |
| `param_1 + 0x106` | densidade Y | recebe bytes `param_2[10..11]` big-endian |

Campos de `param_2`:
- `[0..4]`: assinatura `JFIF\0` ou `JFXX\0`.
- `[5]`: versão principal JFIF ou tipo de extensão JFXX.
- `[6]`: versão secundária JFIF.
- `[7]`: unidades de densidade.
- `[8..9]`: densidade horizontal.
- `[10..11]`: densidade vertical.
- `[12]`: largura da miniatura.
- `[13]`: altura da miniatura.
- `[14...]`: dados da miniatura (apenas validação de tamanho).

## Chamadas importantes
- `(*err->emit_message)(cinfo, -1)`: aviso de versão JFIF desconhecida.
- `(*err->emit_message)(cinfo, 1)`: rastros de marcador APP0/JFIF/JFXX e validações de tamanho.

## Pseudocódigo limpo
```c
void process_app0_marker(j_common_ptr cinfo, JOCTET *data,
                        unsigned int partial_len, int extra_len)
{
    jpeg_error_mgr *err = cinfo->err;
    unsigned int total_len = partial_len + extra_len;

    if (total_len > 0x0D &&
        data[0] == 'J' && data[1] == 'F' && data[2] == 'I' &&
        data[3] == 'F' && data[4] == '\0') {

        cinfo->saw_jfif_marker = 1;          // inferência de campo
        cinfo->jfif_major = data[5];         // inferência
        cinfo->jfif_minor = data[6];         // inferência
        cinfo->density_unit = data[7];
        cinfo->X_density = (data[8] << 8) | data[9];
        cinfo->Y_density = (data[10] << 8) | data[11];

        if (cinfo->jfif_major != 1) {
            err->msg_code = 0x77;            // provável JWRN_JFIF_MAJOR
            err->msg_parm[0] = cinfo->jfif_major;
            err->msg_parm[1] = cinfo->jfif_minor;
            err->emit_message(cinfo, -1);
        }

        err->msg_code = 0x57;                // provável JTRC_JFIF
        err->msg_parm[0] = cinfo->jfif_major;
        err->msg_parm[1] = cinfo->jfif_minor;
        err->msg_parm[2] = cinfo->X_density;
        err->msg_parm[3] = cinfo->Y_density;
        err->msg_parm[4] = cinfo->density_unit;
        err->emit_message(cinfo, 1);

        if (data[12] != 0 || data[13] != 0) {
            err->msg_code = 0x5A;            // provável rastro de miniatura
            err->msg_parm[0] = data[12];
            err->msg_parm[1] = data[13];
            err->emit_message(cinfo, 1);
        }

        if (total_len - 14 != (unsigned)data[12] * (unsigned)data[13] * 3) {
            err->msg_code = 0x58;            // provável tamanho inconsistente
            err->msg_parm[0] = total_len - 14;
            err->emit_message(cinfo, 1);
        }
        return;
    }

    if (total_len >= 6 &&
        data[0] == 'J' && data[1] == 'F' && data[2] == 'X' &&
        data[3] == 'X' && data[4] == '\0') {

        unsigned char ext_type = data[5];

        if (ext_type == 0x10)
            err->msg_code = 0x6C;
        else if (ext_type == 0x11)
            err->msg_code = 0x6D;
        else if (ext_type == 0x13)
            err->msg_code = 0x6E;
        else {
            err->msg_code = 0x59;
            err->msg_parm[0] = ext_type;
            err->msg_parm[1] = total_len;
            err->emit_message(cinfo, 1);
            return;
        }

        err->msg_parm[0] = total_len;
        err->emit_message(cinfo, 1);
        return;
    }

    err->msg_code = 0x4D;                    // provável APP0 desconhecido
    err->msg_parm[0] = total_len;
    err->emit_message(cinfo, 1);
}
```