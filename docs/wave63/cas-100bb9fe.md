# Função provável: `alloc_sarray` (gerenciador de memória JPEG/libjpeg)

## Assinatura inferida

```c
JSAMPARRAY alloc_sarray(j_common_ptr cinfo,
                        int pool_id,
                        JDIMENSION samplesperrow,
                        JDIMENSION numrows);
```

Retorno: array de `numrows` ponteiros para linhas, cada linha com `samplesperrow` bytes.

## Parâmetros

- `param_1` (`cinfo`): ponteiro comum JPEG; `param_1[0]` é o gerenciador de erros e `param_1[1]` é o gerenciador de memória.
- `param_2` (`pool_id`): identificador do pool de memória.
- `param_3` (`samplesperrow`): quantidade de bytes/amostras por linha.
- `param_4` (`numrows`): número de linhas a alocar.

## Comportamento passo a passo

1. Calcula `uVar1 = 0x3B9AC9F0 / param_3`, ou seja, o máximo de linhas por bloco de alocação, limitando cada bloco a cerca de 1 GB.
2. Se `uVar1 == 0`, a linha é grande demais: define código de erro `0x46` em `cinfo->err->msg_code` e chama `cinfo->err->error_exit(cinfo)`.
3. Se `param_4 <= uVar1`, limita `uVar1` a `param_4`.
4. Armazena `uVar1` em `param_1[1] + 0x50`, campo interno do gerenciador de memória (inferência).
5. Aloca o array de ponteiros de linhas com `FUN_100bb853(param_1, param_2, param_4 << 2)`, isto é, `numrows * sizeof(ponteiro)`.
6. Percorre as linhas em blocos:
   - calcula quantas linhas restam;
   - se as linhas restantes couberem no bloco atual, usa esse valor;
   - aloca um bloco contíguo com `FUN_100bb96d(param_1, param_2, linhas_do_bloco * param_3)`;
   - preenche as entradas do array de linhas com ponteiros para cada linha do bloco, avançando `param_3` bytes por linha.
7. Retorna o array de ponteiros de linhas.

## Globais/estruturas e offsets

- `param_1[0]`: gerenciador de erros JPEG.
  - offset `0x14`: `msg_code`.
  - offset `0x00`: ponteiro para `error_exit`, chamado como `(**(code **)*param_1)(param_1)`.
- `param_1[1]`: gerenciador de memória JPEG.
  - offset `+0x50`: campo interno onde é armazenado o número de linhas por bloco (inferência; nome exato não identificado).
- `FUN_100bb853`: provável `alloc_small` interno (inferência).
- `FUN_100bb96d`: provável `alloc_large` interno (inferência).
- Constante `0x3B9AC9F0`: `999.999.984`, limite aproximado de 1 GB por bloco (inferência: `MAX_ALLOC_CHUNK` ajustado).

## Chamadas importantes

- `FUN_100bb853(param_1, param_2, param_4 << 2)`: aloca o vetor de ponteiros de linhas.
- `FUN_100bb96d(param_1, param_2, uVar1 * param_3)`: aloca cada bloco contíguo de linhas.
- `(**(code **)*param_1)(param_1)`: rotina de erro fatal do JPEG, após definir `msg_code = 0x46`.

## Pseudocódigo limpo

```c
JSAMPARRAY alloc_sarray(j_common_ptr cinfo,
                        int pool_id,
                        JDIMENSION samplesperrow,
                        JDIMENSION numrows)
{
    uint rows_per_chunk = 0x3B9AC9F0 / samplesperrow;
    jpeg_memory_mgr *mem = cinfo->mem;

    if (rows_per_chunk == 0) {
        cinfo->err->msg_code = 0x46; /* JERR_WIDTH_OVERFLOW (inferência) */
        cinfo->err->error_exit(cinfo);
    }

    if (numrows <= rows_per_chunk) {
        rows_per_chunk = numrows;
    }

    /* campo interno do gerenciador de memória, offset +0x50 */
    *(uint *)((char *)mem + 0x50) = rows_per_chunk;

    JSAMPARRAY rows = alloc_small(cinfo, pool_id, numrows * sizeof(JSAMPROW));

    uint done = 0;
    if (numrows != 0) {
        do {
            uint chunk_rows = rows_per_chunk;
            uint remaining = numrows - done;

            if (remaining <= chunk_rows) {
                chunk_rows = remaining;
            }

            JSAMPROW chunk = alloc_large(cinfo, pool_id,
                                         chunk_rows * samplesperrow);

            if (chunk_rows != 0) {
                JSAMPROW *p = &rows[done];
                done += chunk_rows;

                uint n = chunk_rows;
                do {
                    *p = chunk;
                    chunk += samplesperrow;
                    p++;
                    n--;
                } while (n != 0);
            }
        } while (done < numrows);
    }

    return rows;
}
```