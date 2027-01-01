# Relatório de função decompilada

## Nome provável
`get_app14` / tratador de marcador APP14 (Adobe) em decodificador JPEG (inferência).

## Assinatura observada
```c
void FUN_100bd9e2(int *param_1, char *param_2, uint param_3, int param_4)
```

Parâmetros (inferência):
- `param_1`: ponteiro para estrutura comum JPEG (`j_common_ptr`/`j_decompress_ptr`).
- `param_2`: buffer contendo os bytes do marcador APP14.
- `param_3`: tamanho/quantidade de bytes disponíveis no buffer (inferência).
- `param_4`: valor adicional usado no cálculo do tamanho total no caso não-Adobe (inferência).

## Comportamento passo a passo
1. Verifica se `param_3 > 0x0B` e se os 5 primeiros bytes do buffer são `"Adobe"`.
2. Se for marcador Adobe válido:
   - Lê 2 bytes em `param_2[5..6]` e armazena como inteiro em `(*param_1)+0x18`.
   - Lê 2 bytes em `param_2[7..8]` e armazena em `(*param_1)+0x1C`.
   - Lê 2 bytes em `param_2[9..10]` e armazena em `(*param_1)+0x20`.
   - Lê 1 byte em `param_2[11]` e armazena em `(*param_1)+0x24`.
   - Define código de mensagem `0x4C` em `(*param_1)+0x14`.
   - Chama a função apontada por `(*param_1)+0x04`, passando `param_1` e `1`.
   - Define byte em `param_1+0x42` (offset `0x108`) como `1`.
   - Define byte em `(int)param_1+0x109` com o valor de `param_2[11]`.
3. Caso contrário:
   - Define código de mensagem `0x4E` em `(*param_1)+0x14`.
   - Define valor em `(*param_1)+0x18` como `param_3 + param_4`.
   - Chama a função apontada por `(*param_1)+0x04`, passando `param_1` e `1`.

## Globais/estruturas e offsets observados
- `param_1` é tratado como ponteiro para estrutura cujo primeiro campo é outro ponteiro (`*param_1`), interpretado como gerenciador de erros JPEG (inferência).
- `*param_1 + 0x04`: ponteiro de função, provavelmente `emit_message` do `jpeg_error_mgr` (inferência).
- `*param_1 + 0x14`: código da última mensagem (`msg_code`), recebe `0x4C` ou `0x4E`.
- `*param_1 + 0x18`, `+0x1C`, `+0x20`, `+0x24`: parâmetros da mensagem (`msg_parm`), usados para version/flags/transform no caso Adobe.
- `param_1 + 0x42` (offset `0x108` bytes): byte definido como `1`, provavelmente `saw_Adobe_marker` (inferência).
- `(int)param_1 + 0x109`: byte definido com `param_2[11]`, provavelmente `Adobe_transform` (inferência).

## Chamadas importantes
- Chamada indireta via `(**(code **)(*param_1 + 4))(param_1, 1);`
  - Provável emissão de mensagem de rastreamento/aviso do gerenciador de erros JPEG (inferência).

## Pseudocódigo limpo
```c
void handle_app14_adobe(j_common_ptr cinfo, char *buf, uint len, int extra)
{
    jpeg_error_mgr *err = cinfo->err;

    if (len > 0x0B && buf[0] == 'A' && buf[1] == 'd' &&
        buf[2] == 'o' && buf[3] == 'b' && buf[4] == 'e') {

        err->msg_code = 0x4C;                 // JTRC_ADOBE (inferência)
        err->msg_parm[0] = (buf[5] << 8) | (unsigned char)buf[6];
        err->msg_parm[1] = (buf[7] << 8) | (unsigned char)buf[8];
        err->msg_parm[2] = (buf[9] << 8) | (unsigned char)buf[10];
        err->msg_parm[3] = (unsigned char)buf[11];

        err->emit_message(cinfo, 1);

        cinfo->saw_Adobe_marker = 1;          // offset 0x108 (inferência)
        cinfo->Adobe_transform = (unsigned char)buf[11]; // offset 0x109 (inferência)
    } else {
        err->msg_code = 0x4E;                 // JTRC_UNKNOWN (inferência)
        err->msg_parm[0] = len + extra;

        err->emit_message(cinfo, 1);
    }
}
```