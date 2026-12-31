# Relatório de `FUN_100bbf2f`

## Nome provável
`access_virt_barray` — acesso a um array virtual de blocos DCT (`jvirt_barray`), **inferência** baseada na assinatura, nos campos usados e no padrão de janela/backing store.

## Assinatura inferida
```c
JBLOCKARRAY FUN_100bbf2f(
    j_common_ptr cinfo,          // param_1
    jvirt_barray_ptr ptr,        // param_2
    JDIMENSION start_row,        // param_3
    JDIMENSION num_rows,         // param_4
    boolean writable             // param_5
);
```

## Parâmetros
- `param_1`: ponteiro para estrutura comum do codec; `*param_1` aponta para o gerenciador de erro. Usado para disparar erros via `(**(code **)*param_1)(param_1)`.
- `param_2`: ponteiro para a estrutura de controle do array virtual.
- `param_3`: linha inicial solicitada.
- `param_4`: quantidade de linhas solicitadas.
- `param_5`: flag de acesso gravável; quando não zero, a janela pode ser marcada como suja e linhas podem ser inicializadas.

## Passo a passo
1. Calcula `end_row = start_row + num_rows`.
2. Valida a requisição:
   - se `rows_in_array < end_row`;
   - ou `maxaccess < num_rows`;
   - ou `mem_buffer == NULL`;
   - então define erro `0x16` em `*param_1 + 0x14` e chama o handler de erro.
3. Verifica se o intervalo solicitado está fora da janela atual:
   - condição: `start_row < cur_start_row` ou `cur_start_row + numrows < end_row`.
4. Se estiver fora da janela:
   - se o byte em `param_2 + 0x22` for zero, define erro `0x45` e chama o handler;
   - se o byte em `param_2 + 0x21` for não zero, chama `FUN_100bc054(param_1, param_2, 1)` para descarregar a janela atual e zera esse byte;
   - recalcula `cur_start_row`:
     - se `cur_start_row < start_row`, usa `cur_start_row = start_row`;
     - senão usa `cur_start_row = max(0, end_row - numrows)`;
   - chama `FUN_100bc054(param_1, param_2, 0)` para carregar a nova janela.
5. Obtém `first_undef_row = param_2[7]`.
6. Se `first_undef_row < end_row`:
   - se `first_undef_row < start_row` e `param_5 != 0`, define erro `0x16` e chama o handler;
   - se `param_5 != 0`, atualiza `param_2[7] = end_row`;
   - se o byte em `param_2 + 0x20`? observado como `param_2[8]` for não zero, zera as linhas recém-expostas chamando `FUN_100bb1f4(linha, blocks_per_row << 7)` para cada linha do intervalo `[first_undef_row, end_row)` relativo à janela;
   - se esse byte for zero e `param_5 == 0`, define erro `0x16` e chama o handler.
7. Se `param_5 == 0`, pula a marcação de sujeira.
8. Caso contrário, define o byte em `param_2 + 0x21` como `1`, marcando a janela como suja.
9. Retorna `*param_2 + (start_row - cur_start_row) * 4`, ou seja, ponteiro para a primeira linha solicitada dentro da janela atual.

## Globais / estrutura observada (`param_2`)
Offsets em bytes, conforme decompilação:

| Offset | Campo observado | Uso inferido |
|---|---:|---|
| `+0x00` | `param_2[0]` | ponteiro base da janela de linhas (`mem_buffer`) |
| `+0x04` | `param_2[1]` | total de linhas do array (`rows_in_array`) |
| `+0x08` | `param_2[2]` | blocos por linha (`blocks_per_row`); tamanho da linha = `blocks_per_row << 7` |
| `+0x0C` | `param_2[3]` | máximo de linhas acessíveis de uma vez (`maxaccess`) |
| `+0x10` | `param_2[4]` | quantidade de linhas na janela atual (`numrows`) |
| `+0x14` | `param_2[5]` | não usado nesta função; papel não determinado |
| `+0x18` | `param_2[6]` | linha inicial da janela atual (`cur_start_row`) |
| `+0x1C` | `param_2[7]` | primeira linha ainda não definida (`first_undef_row`) |
| `+0x20` | `param_2[8]` | byte de controle; quando não zero, linhas recém-expostas são zeradas |
| `+0x21` | byte | flag de janela suja (`dirty`) |
| `+0x22` | byte | flag de backing store disponível/aberto (`b_s_open`) |

## Chamadas importantes
- `FUN_100bc054(param_1, param_2, 1)`: provável descarga da janela atual para o backing store, **inferência**.
- `FUN_100bc054(param_1, param_2, 0)`: provável carga da nova janela a partir do backing store, **inferência**.
- `FUN_100bb1f4(ptr_linha, blocks_per_row << 7)`: provável zeramento/inicialização de uma linha de blocos, **inferência**.
- `(**(code **)*param_1)(param_1)`: chamada do handler de erro da estrutura comum.

## Pseudocódigo limpo
```c
JBLOCKARRAY access_virt_barray(
    j_common_ptr cinfo,
    jvirt_barray_ptr ptr,
    JDIMENSION start_row,
    JDIMENSION num_rows,
    boolean writable)
{
    JDIMENSION end_row = start_row + num_rows;

    /* validação */
    if (ptr->rows_in_array < end_row ||
        ptr->maxaccess < num_rows ||
        ptr->mem_buffer == NULL) {
        cinfo->err->msg_code = 0x16;
        (*cinfo->err->error_exit)(cinfo);
    }

    /* troca de janela, se necessário */
    if (start_row < ptr->cur_start_row ||
        ptr->cur_start_row + ptr->numrows < end_row) {

        if (ptr->b_s_open == 0) {
            cinfo->err->msg_code = 0x45;
            (*cinfo->err->error_exit)(cinfo);
        }

        if (ptr->dirty != 0) {
            backing_store_write(cinfo, ptr);   /* inferência */
            ptr->dirty = 0;
        }

        if (ptr->cur_start_row < start_row) {
            ptr->cur_start_row = start_row;
        } else {
            JDIMENSION nova = end_row - ptr->numrows;
            if (nova < 0) nova = 0;
            ptr->cur_start_row = nova;
        }

        backing_store_read(cinfo, ptr);        /* inferência */
    }

    /* linhas ainda não definidas */
    if (ptr->first_undef_row < end_row) {
        if (ptr->first_undef_row < start_row && writable) {
            cinfo->err->msg_code = 0x16;
            (*cinfo->err->error_exit)(cinfo);
        }

        if (writable) {
            ptr->first_undef_row = end_row;
        }

        if (ptr->zero_fill_flag != 0) {       /* byte em +0x20, inferência */
            for (JDIMENSION i = ptr->first_undef_row - ptr->cur_start_row;
                 i < end_row - ptr->cur_start_row;
                 i++) {
                zero_block_row(ptr->mem_buffer[i], ptr->blocks_per_row << 7);
            }
        } else if (!writable) {
            cinfo->err->msg_code = 0x16;
            (*cinfo->err->error_exit)(cinfo);
        }
    }

    if (writable) {
        ptr->dirty = 1;
    }

    return ptr->mem_buffer + (start_row - ptr->cur_start_row);
}
```