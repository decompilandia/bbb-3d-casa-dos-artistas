# Relatório de tradução — `FUN_100c2f8b`

## Nome provável
`access_virt_sarray` (ou `access_virt_barray`, conforme o tipo de array acessado) — **inferência** baseada no padrão de gerenciador de memória virtual do libjpeg.

## Assinatura
```c
JSAMPARRAY/JSBLOCKARRAY access_virt_array(
    j_common_ptr cinfo,          // param_1
    jvirt_array_ptr ptr,         // param_2
    JDIMENSION start_row,        // param_3
    JDIMENSION num_rows,         // param_4
    boolean writable             // param_5
);
```

## Parâmetros
- `param_1` (`cinfo`): ponteiro comum do JPEG; usado para reportar erros via `err->error_exit`.
- `param_2` (`ptr`): controle do array virtual.
- `param_3` (`start_row`): linha inicial solicitada.
- `param_4` (`num_rows`): quantidade de linhas solicitadas.
- `param_5` (`writable`): indica se a área será modificada.

## Passo a passo
1. Calcula `end_row = start_row + num_rows`.
2. Valida a requisição:
   - `end_row` não pode exceder `rows_in_array`;
   - `num_rows` não pode exceder `maxaccess`;
   - `mem_buffer` não pode ser nulo.
   - Em caso de falha, chama `error_exit` com código `0x16`.
3. Se a janela atual em memória não cobre `[start_row, end_row)`:
   - exige `b_s_open` verdadeiro, senão erro `0x45`;
   - se `dirty`, grava o buffer antigo via chamada auxiliar com flag `1` e limpa `dirty`;
   - calcula nova linha inicial do buffer:
     - se avançando, usa `start_row`;
     - se recuando, usa `end_row - rows_in_mem`, limitado a `0`;
   - lê o novo buffer via chamada auxiliar com flag `0`.
4. Obtém `first_undef_row` antigo.
5. Se `first_undef_row < end_row`:
   - se escrevendo e `first_undef_row < start_row`, erro `0x16`;
   - se escrevendo, atualiza `first_undef_row = end_row`;
   - se `pre_zero`, zera as linhas recém-expostas;
   - se não for escrita nem `pre_zero`, erro `0x16`.
6. Se for escrita, marca `dirty = 1`.
7. Retorna `mem_buffer + (start_row - cur_start_row)`.

## Estrutura de `param_2` (offsets inferidos)
| Offset / índice | Campo provável | Uso |
|---|---|---|
| `param_2[0]` | `mem_buffer` | ponteiro para array de ponteiros de linha |
| `param_2[1]` | `rows_in_array` | total de linhas do array virtual |
| `param_2[2]` | `samplesperrow` / `blocksperrow` | tamanho da linha, passado para a rotina de zeração |
| `param_2[3]` | `maxaccess` | máximo de linhas por acesso |
| `param_2[4]` | `rows_in_mem` | linhas mantidas em memória |
| `param_2[6]` | `cur_start_row` | primeira linha atualmente em buffer |
| `param_2[7]` | `first_undef_row` | primeira linha ainda não definida |
| `param_2[8]` | `pre_zero` | se linhas novas devem ser zeradas |
| `(int)param_2 + 0x21` | `dirty` | buffer modificado |
| `(int)param_2 + 0x22` | `b_s_open` | backing store aberto |

## Chamadas importantes
- `FUN_100c30ab(param_1, param_2, 1)` — **inferência**: gravação do buffer antigo no backing store.
- `FUN_100c30ab(param_1, param_2, 0)` — **inferência**: leitura do novo buffer do backing store.
- `FUN_100c2400(ptr_linha, tamanho)` — **inferência**: zeração de uma linha.
- `(**(code **)*param_1)(param_1)` — `error_exit` do gerenciador de erros JPEG.

## Pseudocódigo limpo
```c
JSAMPARRAY access_virt_array(j_common_ptr cinfo,
                             jvirt_array_ptr ptr,
                             JDIMENSION start_row,
                             JDIMENSION num_rows,
                             boolean writable)
{
    JDIMENSION end_row = start_row + num_rows;
    JDIMENSION old_first_undef;
    JDIMENSION new_start;
    JDIMENSION i;

    if (end_row > ptr->rows_in_array ||
        num_rows > ptr->maxaccess ||
        ptr->mem_buffer == NULL) {
        cinfo->err->msg_code = 0x16;
        cinfo->err->error_exit(cinfo);
    }

    if (start_row < ptr->cur_start_row ||
        ptr->cur_start_row + ptr->rows_in_mem < end_row) {
        if (!ptr->b_s_open) {
            cinfo->err->msg_code = 0x45;
            cinfo->err->error_exit(cinfo);
        }

        if (ptr->dirty) {
            do_array_io(cinfo, ptr, TRUE);
            ptr->dirty = FALSE;
        }

        new_start = start_row;
        if (start_row <= ptr->cur_start_row) {
            new_start = end_row - ptr->rows_in_mem;
            if ((int)new_start < 0)
                new_start = 0;
        }
        ptr->cur_start_row = new_start;

        do_array_io(cinfo, ptr, FALSE);
    }

    old_first_undef = ptr->first_undef_row;
    if (old_first_undef < end_row) {
        if (old_first_undef < start_row && writable) {
            cinfo->err->msg_code = 0x16;
            cinfo->err->error_exit(cinfo);
        }

        if (writable)
            ptr->first_undef_row = end_row;

        if (ptr->pre_zero) {
            for (i = old_first_undef - ptr->cur_start_row;
                 i < end_row - ptr->cur_start_row;
                 i++) {
                zero_row(ptr->mem_buffer[i], ptr->samplesperrow);
            }
            goto done;
        }

        if (!writable) {
            cinfo->err->msg_code = 0x16;
            cinfo->err->error_exit(cinfo);
        }
    }

done:
    if (writable)
        ptr->dirty = TRUE;

    return ptr->mem_buffer + (start_row - ptr->cur_start_row);
}
```