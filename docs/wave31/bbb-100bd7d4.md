# Relatório de tradução — `examine_app0` (inferência)

## Nome provável
`examine_app0` — rotina de análise do marcador APP0 (JFIF/JFXX) em decodificador JPEG estilo libjpeg (inferência).

## Assinatura observada
```c
void FUN_100bd7d4(int *param_1, char *param_2, uint param_3, int param_4)
```

Interpretação provável (inferência):
```c
void examine_app0(j_decompress_ptr cinfo,
                  JOCTET *data,
                  unsigned int datalen,
                  INT32 remaining)
```

## Parâmetros
- `param_1` / `cinfo`: ponteiro para a estrutura de descompressão JPEG. O primeiro campo aponta para o gerenciador de erros (`jpeg_error_mgr *`).
- `param_2` / `data`: bytes do payload do marcador APP0.
- `param_3` / `datalen`: quantidade de bytes disponíveis no buffer atual.
- `param_4` / `remaining`: bytes restantes do marcador ainda não lidos. A função calcula `total = datalen + remaining`.

## Estruturas e offsets observados
### Estrutura de descompressão (`cinfo`)
- `cinfo + 0x100` (`param_1 + 0x40`, byte): flag provável `saw_JFIF_marker` = 1 (inferência).
- `cinfo + 0x101`: versão maior JFIF (`JFIF_major_version`).
- `cinfo + 0x102`: versão menor JFIF (`JFIF_minor_version`).
- `cinfo + 0x103`: unidade de densidade (`density_unit`).
- `cinfo + 0x104` (`param_1 + 0x41`, ushort): densidade horizontal (`X_density`), lida em big-endian.
- `cinfo + 0x106` (ushort): densidade vertical (`Y_density`), lida em big-endian.

### Gerenciador de erros (`*cinfo`, em `err`)
- `err + 0x00`: ponteiro de função `error_exit` (não chamado diretamente aqui).
- `err + 0x04`: ponteiro de função `emit_message`, chamado como `emit_message(cinfo, nível)`.
- `err + 0x14`: `msg_code`.
- `err + 0x18` a `err + 0x28`: parâmetros de mensagem (`msg_parm`), usados conforme o caso:
  - JFIF: `+0x18` = versão maior, `+0x1c` = versão menor, `+0x20` = `X_density`, `+0x24` = `Y_density`, `+0x28` = `density_unit`.
  - Miniatura JFIF: `+0x18` = largura, `+0x1c` = altura.
  - Código JFXX desconhecido: `+0x18` = código, `+0x1c` = tamanho total.
  - Casos restantes: `+0x18` = tamanho total.

## Chamadas importantes
- `emit_message` via `(**(code **)(*param_1 + 4))(param_1, nível)`:
  - nível `-1` (`0xffffffff`): aviso sempre emitido.
  - nível `1`: mensagem de rastreamento, emitida conforme `trace_level`.

## Passo a passo
1. Calcula `total = param_3 + param_4`.
2. Se `param_3 > 13` e `param_2` começa com `"JFIF\0"`:
   - Define `saw_JFIF_marker` em `cinfo + 0x100` como 1.
   - Copia bytes 5, 6 e 7 para versão maior, versão menor e unidade de densidade.
   - Lê bytes 8/9 e 10/11 como `X_density` e `Y_density` em big-endian.
   - Se a versão maior for diferente de 1:
     - Define `msg_code = 0x77` (aviso de versão JFIF desconhecida, inferência).
     - Preenche parâmetros de mensagem com versão maior, versão menor, densidades e unidade.
     - Chama `emit_message(cinfo, -1)`.
   - Define `msg_code = 0x57` (informação do marcador JFIF, inferência).
   - Preenche os mesmos parâmetros.
   - Chama `emit_message(cinfo, 1)`.
   - Se os bytes 12 e 13 da miniatura não forem ambos zero:
     - Define `msg_code = 0x5a` (miniatura JFIF, inferência).
     - Preenche largura e altura.
     - Chama `emit_message(cinfo, 1)`.
   - Valida o tamanho: se `total - 14 != largura_miniatura * altura_miniatura * 3`:
     - Define `msg_code = 0x58` (tamanho de miniatura inconsistente, inferência).
     - Preenche `total - 14`.
     - Chama `emit_message(cinfo, 1)`.
   - Retorna.
3. Senão, se `param_3 >= 6` e `param_2` começa com `"JFXX\0"`:
   - Lê o código em `param_2[5]`:
     - `0x10`: `msg_code = 0x6c` (miniatura JPEG, inferência).
     - `0x11`: `msg_code = 0x6d` (miniatura com paleta, inferência).
     - `0x13`: `msg_code = 0x6e` (miniatura RGB, inferência).
     - outro valor:
       - `msg_code = 0x59` (código JFXX desconhecido, inferência).
       - Preenche código e tamanho total.
       - Chama `emit_message(cinfo, 1)`.
       - Retorna.
   - Para os códigos conhecidos:
     - Preenche `msg_parm[0] = total`.
     - Chama `emit_message(cinfo, 1)`.
   - Retorna.
4. Senão:
   - Define `msg_code = 0x4d` (marcador APP0 desconhecido/não JFIF, inferência).
   - Preenche `msg_parm[0] = total`.
   - Chama `emit_message(cinfo, 1)`.
   - Retorna.

## Pseudocódigo limpo
```c
void examine_app0(cinfo, data, datalen, remaining)
{
    int total = datalen + remaining;

    if (datalen > 13 && memcmp(data, "JFIF\0", 5) == 0) {
        cinfo->saw_JFIF_marker = 1;          // inferência
        cinfo->JFIF_major_version = data[5];
        cinfo->JFIF_minor_version = data[6];
        cinfo->density_unit = data[7];
        cinfo->X_density = (data[8] << 8) | data[9];
        cinfo->Y_density = (data[10] << 8) | data[11];

        if (cinfo->JFIF_major_version != 1) {
            err->msg_code = 0x77;
            err->msg_parm[0] = cinfo->JFIF_major_version;
            err->msg_parm[1] = cinfo->JFIF_minor_version;
            err->msg_parm[2] = cinfo->X_density;
            err->msg_parm[3] = cinfo->Y_density;
            err->msg_parm[4] = cinfo->density_unit;
            emit_message(cinfo, -1);
        }

        err->msg_code = 0x57;
        err->msg_parm[0] = cinfo->JFIF_major_version;
        err->msg_parm[1] = cinfo->JFIF_minor_version;
        err->msg_parm[2] = cinfo->X_density;
        err->msg_parm[3] = cinfo->Y_density;
        err->msg_parm[4] = cinfo->density_unit;
        emit_message(cinfo, 1);

        if (data[12] != 0 || data[13] != 0) {
            err->msg_code = 0x5a;
            err->msg_parm[0] = data[12];
            err->msg_parm[1] = data[13];
            emit_message(cinfo, 1);
        }

        if (total - 14 != (unsigned)data[12] * (unsigned)data[13] * 3) {
            err->msg_code = 0x58;
            err->msg_parm[0] = total - 14;
            emit_message(cinfo, 1);
        }
        return;
    }

    if (datalen >= 6 && memcmp(data, "JFXX\0", 5) == 0) {
        switch (data[5]) {
            case 0x10: err->msg_code = 0x6c; break;
            case 0x11: err->msg_code = 0x6d; break;
            case 0x13: err->msg_code = 0x6e; break;
            default:
                err->msg_code = 0x59;
                err->msg_parm[0] = data[5];
                err->msg_parm[1] = total;
                emit_message(cinfo, 1);
                return;
        }
        err->msg_parm[0] = total;
        emit_message(cinfo, 1);
        return;
    }

    err->msg_code = 0x4d;
    err->msg_parm[0] = total;
    emit_message(cinfo, 1);
}
```