# Relatório de tradução — `FUN_100bbd7f`

## Nome provável
`access_virt_sarray` (acesso a array virtual de amostras do subsistema de memória virtual do JPEG/libjpeg) — **inferência**.

## Assinatura provável
```c
JSAMPARRAY access_virt_sarray(
    j_common_ptr cinfo,          // param_1
    jpeg_virt_sarray_ptr ptr,    // param_2
    JDIMENSION start_row,        // param_3
    JDIMENSION num_rows,         // param_4
    boolean writable             // param_5
);
```

## Visão geral
A função valida e retorna um ponteiro para um bloco de linhas de um array virtual de amostras. Se as linhas pedidas não estiverem totalmente no buffer em memória, ela descarrega dados sujos para o backing store, recalcula a janela em memória, lê novas linhas do backing store e, quando necessário, zera linhas ainda não definidas. No fim retorna o endereço da primeira linha solicitada dentro do buffer em memória.

## Parâmetros
- `param_1`: objeto comum JPEG (`j_common_ptr`), usado para erros via `param_1->err`.
- `param_2`: controle do array virtual (`jpeg_virt_sarray_ptr`).
- `param_3`: linha inicial solicitada (`start_row`).
- `param_4`: quantidade de linhas solicitadas (`num_rows`).
- `param_5`: indica se o acesso é para escrita (`writable`).

## Passo a passo
1. Calcula `end_row = start_row + num_rows`.
2. Valida:
   - `end_row <= numrows` (campo `[1]`);
   - `num_rows <= maxaccess` (campo `[3]`);
   - buffer base não nulo (`*param_2 != 0`).
   - Se falhar, define erro `0x16` e chama o manipulador de erro.
3. Verifica se a janela atual em memória contém todas as linhas pedidas:
   - janela atual: `[cur_start_row, cur_start_row + rows_in_mem)`;
   - condição de troca: `start_row < cur_start_row` ou `cur_start_row + rows_in_mem < end_row`.
4. Se precisar trocar:
   - exige backing store aberto; senão erro `0x45`;
   - se a janela atual estiver suja (`dirty`, byte `+0x21`), descarrega com `FUN_100bbe9f(..., 1)` e limpa a flag;
   - calcula nova `cur_start_row`:
     - se `start_row > cur_start_row`: nova base = `start_row`;
     - caso contrário: nova base = `end_row - rows_in_mem`, com limite inferior `0`;
   - lê do backing store com `FUN_100bbe9f(..., 0)`.
5. Trata linhas ainda não definidas (`first_undef_row`, campo `[7]`):
   - se `first_undef_row < end_row`:
     - se `first_undef_row < start_row` e acesso for de escrita, erro `0x16`;
     - se escrita, atualiza `first_undef_row = end_row`;
     - se `pre_zero` (byte no campo `[8]`) estiver ativo, zera as linhas recém-expostas usando `FUN_100bb1f4(row_ptr, samples_per_row)`;
     - se não for escrita e não houver pré-zeração, erro `0x16`.
6. Se acesso for de escrita, marca a janela como suja (`dirty = 1`, byte `+0x21`).
7. Retorna `base_buffer + (start_row - cur_start_row) * 4`.

## Campos/estrutura observados em `param_2`
Offsets em bytes, assumindo elementos de 4 bytes quando indexados como `int`:

| Campo | Offset | Uso observado |
|---|---:|---|
| `mem_buffer` / base | `+0x00` (`[0]`) | ponteiro base para array de ponteiros de linha |
| `numrows` | `+0x04` (`[1]`) | altura total do array virtual |
| `samples_per_row` | `+0x08` (`[2]`) | largura usada para zerar linha |
| `maxaccess` | `+0x0C` (`[3]`) | máximo de linhas acessíveis de uma vez |
| `rows_in_mem` | `+0x10` (`[4]`) | tamanho da janela atual em memória |
| `cur_start_row` | `+0x18` (`[6]`) | primeira linha atualmente em memória |
| `first_undef_row` | `+0x1C` (`[7]`) | primeira linha ainda não definida |
| `pre_zero` | byte `+0x20` | parte do campo `[8]`; indica pré-zeração |
| `dirty` | byte `+0x21` | parte do campo `[8]`; janela modificada |
| `b_s_open` | byte `+0x22` | parte do campo `[8]`; backing store aberto |

Observação: a organização exata da estrutura real pode diferir; os offsets acima são inferidos do código decompilado.

## Chamadas importantes
- `FUN_100bbe9f(param_1, param_2, 1)`: descarrega/flush da janela suja para o backing store — **inferência**.
- `FUN_100bbe9f(param_1, param_2, 0)`: lê janela do backing store para a memória — **inferência**.
- `FUN_100bb1f4(row_ptr, width)`: zera uma linha do array — **inferência**.
- `(**(code **)*param_1)(param_1)`: chamada de erro fatal do gerenciador de erros JPEG.

## Pseudocódigo limpo
```c
JSAMPARRAY access_virt_sarray(
    j_common_ptr cinfo,
    jpeg_virt_sarray_ptr ptr,
    JDIMENSION start_row,
    JDIMENSION num_rows,
    boolean writable)
{
    JDIMENSION end_row = start_row + num_rows;

    /* Validação básica */
    if (end_row > ptr->numrows ||
        num_rows > ptr->maxaccess ||
        ptr->mem_buffer == NULL) {
        cinfo->err->msg_code = 0x16;
        cinfo->err->error_exit(cinfo);
    }

    /* Troca de janela se necessário */
    if (start_row < ptr->cur_start_row ||
        ptr->cur_start_row + ptr->rows_in_mem < end_row) {

        if (!ptr->b_s_open) {
            cinfo->err->msg_code = 0x45;
            cinfo->err->error_exit(cinfo);
        }

        if (ptr->dirty) {
            flush_backing_store(cinfo, ptr);   /* FUN_100bbe9f(..., 1) */
            ptr->dirty = 0;
        }

        if (start_row > ptr->cur_start_row) {
            ptr->cur_start_row = start_row;
        } else {
            JDIMENSION new_start = end_row - ptr->rows_in_mem;
            if ((int)new_start < 0)
                new_start = 0;
            ptr->cur_start_row = new_start;
        }

        read_backing_store(cinfo, ptr);        /* FUN_100bbe9f(..., 0) */
    }

    /* Tratamento de linhas ainda não definidas */
    if (ptr->first_undef_row < end_row) {
        if (ptr->first_undef_row < start_row && writable) {
            cinfo->err->msg_code = 0x16;
            cinfo->err->error_exit(cinfo);
        }

        if (writable) {
            ptr->first_undef_row = end_row;

            if (ptr->pre_zero) {
                for (JDIMENSION i = ptr->first_undef_row_old;
                     i < end_row - ptr->cur_start_row;
                     i++) {
                    zero_row(ptr->mem_buffer[i], ptr->samples_per_row);
                }
            } else if (!writable) {
                cinfo->err->msg_code = 0x16;
                cinfo->err->error_exit(cinfo);
            }
        }
    }

    if (writable)
        ptr->dirty = 1;

    return ptr->mem_buffer + (start_row - ptr->cur_start_row);
}
```