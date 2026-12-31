# Relatório de tradução — `FUN_100bd6a9`

## Nome provável (inferência)

`get_interesting_appn` / processador de marcador APP0/APP14 do decodificador JPEG (libjpeg), responsável por ler um segmento de marcador "interessante", despachar para o tratador específico e descartar o restante.

## Assinatura provável (inferência)

```c
int process_interesting_appn(j_decompress_ptr cinfo);  // param_1
```

- **Parâmetro:** `param_1` — ponteiro para a estrutura principal de descompressão JPEG (`cinfo`).
- **Retorno:** `0` em falha de leitura/reabastecimento do buffer; `1` em sucesso (inferência).

## Passo a passo

1. Obtém o gerenciador de entrada (`src`) em `param_1[6]`.
2. Lê o ponteiro/buffer atual e a quantidade de bytes restantes.
3. Se não houver bytes disponíveis, chama a função de reabastecimento `src->fill_input_buffer` (offset `+0x0C` dentro de `src`).
4. Lê os dois bytes do campo de comprimento do segmento JPEG (big-endian), subtraindo `2`, pois o comprimento inclui os próprios bytes de tamanho.
5. Copia até `14` bytes do início dos dados do segmento para o buffer temporário `local_20[16]`.
   - Se o comprimento for menor que `1`, copia `0` bytes.
   - Se for maior ou igual a `14`, copia `14` bytes.
6. Subtrai do comprimento restante a quantidade já copiada.
7. Despacha conforme o marcador atual em `param_1[0x5F]`:
   - `0xE0` (`APP0`): chama `FUN_100bd7d4(cinfo, local_20, bytes_copiados, comprimento_restante)`.
   - `0xEE` (`APP14`): chama `FUN_100bd9e2(cinfo, local_20, bytes_copiados, comprimento_restante)`.
   - outro valor: registra erro no gerenciador de erros e chama `error_exit`.
8. Atualiza `src->next_input_byte` e `src->bytes_in_buffer`.
9. Se ainda restarem bytes do segmento, chama `src->skip_input_data` para descartá-los.
10. Retorna `1`.

## Globais / estruturas e offsets observados

- `param_1[6]` (offset `+0x18` em `cinfo`, inferência): ponteiro para o gerenciador de fonte de entrada (`src`).
  - `src + 0x00`: ponteiro para o buffer atual (`next_input_byte`).
  - `src + 0x04`: bytes restantes no buffer (`bytes_in_buffer`).
  - `src + 0x0C`: função de reabastecimento (`fill_input_buffer`).
  - `src + 0x10`: função de descarte (`skip_input_data`).
- `param_1[0x5F]` (offset `+0x17C`, inferência): código do marcador atual (`0xE0` = APP0, `0xEE` = APP14).
- `*param_1` (offset `+0x00`, inferência): ponteiro para o gerenciador de erros (`err`).
  - `err + 0x14`: código de mensagem de erro (`msg_code`), definido como `0x44`.
  - `err + 0x18`: parâmetro adicional do erro, definido como o valor do marcador.
  - `err + 0x00`: função `error_exit`, chamada com `cinfo`.
- `local_20[16]`: buffer temporário para até 14 bytes do segmento.
- `local_8`: comprimento total do segmento após descontar os 2 bytes de tamanho.
- `local_c`: quantidade de bytes copiados para `local_20`.
- `local_10`: contador do laço de cópia.

## Chamadas importantes

- `(*(code *)puVar2[3])(param_1)` — reabastecimento do buffer de entrada.
- `FUN_100bd7d4(...)` — tratamento de APP0/JFIF (inferência).
- `FUN_100bd9e2(...)` — tratamento de APP14/Adobe (inferência).
- `(**(code **)*param_1)(param_1)` — saída por erro (`error_exit`).
- `(**(code **)(param_1[6] + 0x10))(param_1, local_8)` — descarte de bytes restantes (`skip_input_data`).

## Pseudocódigo limpo

```c
int process_interesting_appn(j_decompress_ptr cinfo)
{
    src = cinfo->src;

    bytes_left = src->bytes_in_buffer;
    buf = src->next_input_byte;

    if (bytes_left == 0) {
        if (!src->fill_input_buffer(cinfo))
            return 0;
        buf = src->next_input_byte;
        bytes_left = src->bytes_in_buffer;
    }

    bytes_left--;
    length = (*buf++ << 8);

    if (bytes_left == 0) {
        if (!src->fill_input_buffer(cinfo))
            return 0;
        buf = src->next_input_byte;
        bytes_left = src->bytes_in_buffer;
    }

    bytes_left--;
    length = (length + *buf) - 2;
    buf++;  /* pbVar7: início dos dados */

    copied = length;
    if (copied > 14)
        copied = 14;
    if (copied < 1)
        copied = 0;

    for (i = 0; i < copied; i++) {
        if (bytes_left == 0) {
            if (!src->fill_input_buffer(cinfo))
                return 0;
            buf = src->next_input_byte;
            bytes_left = src->bytes_in_buffer;
        }
        temp[i] = *buf;
        bytes_left--;
        buf++;
    }

    length -= copied;

    if (cinfo->marker == 0xE0) {
        examine_app0(cinfo, temp, copied, length);
    } else if (cinfo->marker == 0xEE) {
        examine_app14(cinfo, temp, copied, length);
    } else {
        cinfo->err->msg_code = 0x44;
        cinfo->err->msg_parm = cinfo->marker;  /* inferência */
        cinfo->err->error_exit(cinfo);
    }

    src->next_input_byte = buf;
    src->bytes_in_buffer = bytes_left;

    if (length > 0)
        src->skip_input_data(cinfo, length);

    return 1;
}
```