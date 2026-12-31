# Relatório de função decompilada

## Nome provável
`get_dri` — leitura do marcador/segmento DRI (*Define Restart Interval*) em descompressão JPEG (inferência).

## Parâmetros
- `param_1` (`int *`): ponteiro para a estrutura de descompressão JPEG (`j_decompress_ptr` / `cinfo`), usada como `j_common_ptr` nas chamadas de erro/mensagem.

## Passo a passo
1. Obtém o gerenciador de entrada: `puVar3 = (undefined4 *)param_1[6]`, ou seja, `cinfo->src`.
2. Lê o primeiro byte do segmento; se o buffer estiver vazio, chama `fill_input_buffer` (`puVar3[3]`).
3. Decrementa o contador de bytes e lê o segundo byte.
4. Combina os dois primeiros bytes em big-endian e exige valor `4` (tamanho esperado do segmento DRI).
   - Se for diferente, define `msg_code = 0xb` em `*param_1 + 0x14` e chama `error_exit` (`**param_1`).
5. Lê o terceiro byte, recarregando o buffer se necessário.
6. Lê o quarto byte e calcula `iVar1 = (terceiro_byte << 8) | quarto_byte` (intervalo de restart).
7. Define `msg_code = 0x52` (82, provavelmente `JTRC_DRI`) em `*param_1 + 0x14`.
8. Define o parâmetro da mensagem em `*param_1 + 0x18` como `iVar1`.
9. Chama `emit_message` (`(*param_1 + 4)`) com nível `1`.
10. Armazena `iVar1` em `param_1[0x3f]` (offset `0xfc`), provável campo de intervalo de restart (inferência).
11. Atualiza o gerenciador de entrada:
    - `*puVar3 = pbVar7 + 1`
    - `puVar3[1] = iVar5 - 1`
12. Retorna `1` em sucesso; retorna `0` se alguma recarga de buffer falhar.

## Globais / estruturas e offsets
- `param_1[0]` (`*param_1`): ponteiro para `jpeg_error_mgr`.
  - `+0x00`: `error_exit`
  - `+0x04`: `emit_message`
  - `+0x14`: `msg_code`
  - `+0x18`: primeiro parâmetro de mensagem (`msg_parm[0]`, inferência)
- `param_1[6]` (offset `0x18`): ponteiro para `jpeg_source_mgr` (`src`).
- Gerenciador de entrada (`puVar3`):
  - `+0x00` (`puVar3[0]`): `next_input_byte`
  - `+0x04` (`puVar3[1]`): `bytes_in_buffer`
  - `+0x0c` (`puVar3[3]`): `fill_input_buffer`
- `param_1[0x3f]` (offset `0xfc`): campo gravado com o intervalo de restart (inferência; nome exato depende da versão/struct usada).
- Constantes observadas:
  - `4`: tamanho esperado do segmento DRI
  - `0xb` (11): código de erro usado quando o tamanho não é 4
  - `0x52` (82): código de trace usado para DRI
  - nível de mensagem `1`

## Chamadas importantes
- `fill_input_buffer` via `puVar3[3]`
- `error_exit` via `**param_1`
- `emit_message` via `*(*param_1 + 4)`

## Pseudocódigo limpo
```c
boolean get_dri(j_decompress_ptr cinfo)
{
    jpeg_source_mgr *src = cinfo->src;
    const JOCTET *p = src->next_input_byte;
    size_t n = src->bytes_in_buffer;

    /* lê 1º byte */
    if (n == 0) {
        if (!src->fill_input_buffer(cinfo))
            return FALSE;
        p = src->next_input_byte;
        n = src->bytes_in_buffer;
    }
    n--;
    byte b0 = *p++;

    /* lê 2º byte */
    if (n == 0) {
        if (!src->fill_input_buffer(cinfo))
            return FALSE;
        p = src->next_input_byte;
        n = src->bytes_in_buffer;
    }
    n--;
    byte b1 = *p++;

    /* tamanho do segmento DRI deve ser 4 */
    if (((uint)b0 << 8) | b1 != 4) {
        cinfo->err->msg_code = 0x0b;
        cinfo->err->error_exit(cinfo);
    }

    /* lê 3º byte */
    if (n == 0) {
        if (!src->fill_input_buffer(cinfo))
            return FALSE;
        p = src->next_input_byte;
        n = src->bytes_in_buffer;
    }
    n--;
    byte b2 = *p++;

    /* lê 4º byte */
    if (n == 0) {
        if (!src->fill_input_buffer(cinfo))
            return FALSE;
        p = src->next_input_byte;
        n = src->bytes_in_buffer;
    }
    n--;
    byte b3 = *p++;

    int restart_interval = ((uint)b2 << 8) | b3;

    cinfo->err->msg_code = 0x52;
    cinfo->err->msg_parm[0] = restart_interval; /* inferência */
    cinfo->err->emit_message(cinfo, 1);

    cinfo->restart_interval_or_field_at_0xfc = restart_interval; /* inferência */

    src->next_input_byte = p;
    src->bytes_in_buffer = n;

    return TRUE;
}
```