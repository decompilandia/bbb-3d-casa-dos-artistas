# Relatório de tradução — `FUN_100bbb3a`

## Nome provável

`request_virt_sarray` (gerenciador de memória JPEG/libjpeg), **inferência** baseada no padrão de erro `JERR_BAD_POOL_ID`, no tamanho `0x78`, nos campos inicializados e na lista `virt_sarray_list` em `mem + 0x44`.

## Parâmetros

| Parâmetro | Tipo provável | Significado provável |
|---|---|---|
| `param_1` | `j_common_ptr` / `int *` | Ponteiro para estrutura comum JPEG (`cinfo`) |
| `param_2` | `int` | `pool_id`; deve ser `1` (`JPOOL_IMAGE`), **inferência** |
| `param_3` | `undefined1` / `boolean` | `pre_zero` |
| `param_4` | `undefined4` / `JDIMENSION` | `samplesperrow` |
| `param_5` | `undefined4` / `JDIMENSION` | `numrows` / `rows_in_array` |
| `param_6` | `undefined4` / `JDIMENSION` | `maxaccess` |

## Passo a passo

1. `iVar1 = param_1[1]`, ou seja, obtém o gerenciador de memória (`cinfo->mem`).
2. Se `param_2 != 1`, configura erro:
   - `cinfo->err->msg_code = 0x0E` (14), **inferência** `JERR_BAD_POOL_ID`;
   - `cinfo->err->msg_parm.i[0] = param_2`;
   - chama `cinfo->err->error_exit(cinfo)`.
3. Aloca um bloco de `0x78` bytes via `FUN_100bb853(param_1, param_2, 0x78)`.
4. Inicializa `mem_buffer` (offset `0`) com `0`.
5. Inicializa `rows_in_array` (offset `4`) com `param_5`.
6. Inicializa `samplesperrow` (offset `8`) com `param_4`.
7. Inicializa `maxaccess` (offset `12`) com `param_6`.
8. Define byte no offset `0x22` (34) como `0`.
9. Define byte no offset `32` (`puVar2 + 8`) como `param_3` (`pre_zero`).
10. Liga o novo bloco à lista existente: `next` (offset `36`) recebe o valor antigo de `mem + 0x44`.
11. Atualiza a cabeça da lista: `mem + 0x44 = novo_bloco`.
12. A função está declarada como `void`, mas provavelmente retorna o ponteiro alocado em `EAX` implicitamente, **inferência**.

## Globais / estruturas e offsets

### Estrutura comum JPEG (`param_1`)

| Offset | Campo provável |
|---|---|
| `param_1 + 0` | `err` — ponteiro para `jpeg_error_mgr` |
| `param_1 + 4` | `mem` — ponteiro para `jpeg_memory_mgr` |

### Estrutura de erro (`*param_1`)

| Offset | Campo provável |
|---|---|
| `+0x00` | `error_exit` — primeiro método chamado indiretamente |
| `+0x14` | `msg_code` |
| `+0x18` | `msg_parm.i[0]` |

### Gerenciador de memória (`iVar1 = param_1[1]`)

| Offset | Campo provável |
|---|---|
| `+0x44` | `virt_sarray_list` — cabeça da lista de `jvirt_sarray_control` |

### Bloco alocado (`puVar2`, tamanho `0x78`)

| Offset | Campo provável |
|---|---|
| `0` | `mem_buffer` |
| `4` | `rows_in_array` |
| `8` | `samplesperrow` |
| `12` | `maxaccess` |
| `32` | `pre_zero` |
| `34` (`0x22`) | booleano definido como `0` (provável `b_s_open` ou campo adjacente, **inferência**) |
| `36` | `next` — próximo item da lista |

## Chamadas importantes

- `FUN_100bb853(param_1, param_2, 0x78)` — rotina de alocação de memória, provável `alloc_small`, **inferência**.
- `(**(code **)*param_1)(param_1)` — chamada indireta a `error_exit` do gerenciador de erros.

## Pseudocódigo limpo

```c
/* inferência: assinatura provável de request_virt_sarray */
jvirt_sarray_ptr request_virt_sarray(
    j_common_ptr cinfo,
    int pool_id,
    boolean pre_zero,
    JDIMENSION samplesperrow,
    JDIMENSION numrows,
    JDIMENSION maxaccess)
{
    jpeg_memory_mgr *mem = cinfo->mem;

    if (pool_id != 1) { /* JPOOL_IMAGE, inferência */
        cinfo->err->msg_code = 0x0E; /* JERR_BAD_POOL_ID, inferência */
        cinfo->err->msg_parm.i[0] = pool_id;
        cinfo->err->error_exit(cinfo);
    }

    jvirt_sarray_control *ptr =
        (jvirt_sarray_control *)alloc_small(cinfo, pool_id, 0x78); /* FUN_100bb853 */

    ptr->mem_buffer = NULL;
    ptr->rows_in_array = numrows;
    ptr->samplesperrow = samplesperrow;
    ptr->maxaccess = maxaccess;

    /* campos não explicitamente inicializados dependem da rotina de alocação */
    ptr->pre_zero = pre_zero;
    *((unsigned char *)ptr + 0x22) = 0;

    ptr->next = mem->virt_sarray_list;
    mem->virt_sarray_list = ptr;

    return ptr; /* retorno implícito, inferência */
}
```