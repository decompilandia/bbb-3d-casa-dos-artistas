# Relatório de função decompilada

## Nome provável
`alloc_barray` (gerenciador de memória do libjpeg), usada para alocar um array 2D de blocos DCT (`JBLOCKARRAY`).

## Assinatura provável
```c
JBLOCKARRAY alloc_barray(j_common_ptr cinfo, int pool_id,
                        JDIMENSION blocksperrow, JDIMENSION numrows);
```

- `param_1`: `cinfo` (`j_common_ptr`), contexto JPEG.
- `param_2`: `pool_id`, identificador do pool de memória.
- `param_3`: `blocksperrow`, número de blocos por linha.
- `param_4`: `numrows`, número de linhas/blocos a alocar.
- Retorno: `iVar2`, ponteiro para array de ponteiros de linha (`JBLOCKARRAY`).

## Passo a passo
1. Calcula o tamanho de uma linha em bytes: `param_3 * 0x80` (`0x80 = 128`, tamanho de um `JBLOCK`).
2. Calcula quantas linhas podem ser alocadas em um único bloco grande: `0x3B9AC9F0 / (param_3 * 0x80)`. A constante é aproximadamente 1 GB (inferência: limite máximo de alocação contígua).
3. Se o resultado for `0`, dispara erro JPEG com código `0x46` (70) via `cinfo->err->error_exit`.
4. Limita o número de linhas por chunk ao total solicitado: se `param_4 <= uVar1`, usa `param_4`.
5. Armazena esse valor em `mem->last_rowsperchunk` (offset `0x50` da estrutura privada do gerenciador de memória).
6. Aloca o array de ponteiros de linha com `alloc_small`: `param_4 * sizeof(pointer)`.
7. Processa as linhas em chunks:
   - Se restarem menos linhas que o tamanho do chunk, ajusta o chunk.
   - Aloca um bloco grande para `chunk_rows * param_3 * 0x80` bytes.
   - Preenche as entradas do array de resultado com ponteiros para cada linha dentro do bloco alocado.
8. Retorna o array de ponteiros de linha.

## Globais / estruturas e offsets
- `param_1` (`j_common_ptr`):
  - `*param_1` (offset `0x00`): ponteiro para `jpeg_error_mgr`.
  - `*param_1 + 0x14`: `msg_code` do gerenciador de erro.
  - `(**(code **)*param_1)`: chamada de `error_exit`.
- `param_1[1]` (offset `0x04` do `cinfo`): ponteiro para o gerenciador de memória (`jpeg_memory_mgr` / estrutura privada `my_memory_mgr`).
  - offset `0x50`: `last_rowsperchunk` (inferência, com base no layout do libjpeg).
- Constante `0x3B9AC9F0`: limite aproximado de 1 GB para alocação contígua (inferência).
- `0x80` (`128`): tamanho em bytes de um `JBLOCK` (`64 * sizeof(short)`).

## Chamadas importantes
- `FUN_100bb853`: provável `alloc_small(cinfo, pool_id, size)`.
- `FUN_100bb96d`: provável `alloc_large(cinfo, pool_id, size)`.
- `cinfo->err->error_exit`: tratamento de erro JPEG.

## Pseudocódigo limpo
```c
JBLOCKARRAY alloc_barray(j_common_ptr cinfo, int pool_id,
                        JDIMENSION blocksperrow, JDIMENSION numrows)
{
    size_t row_size = blocksperrow * 128;
    JDIMENSION rows_per_chunk = 0x3B9AC9F0 / row_size;

    if (rows_per_chunk == 0) {
        cinfo->err->msg_code = 0x46;
        cinfo->err->error_exit(cinfo);
    }

    if (numrows < rows_per_chunk)
        rows_per_chunk = numrows;

    ((my_mem_ptr)cinfo->mem)->last_rowsperchunk = rows_per_chunk;

    JBLOCKARRAY result = (JBLOCKARRAY)alloc_small(
        cinfo, pool_id, numrows * sizeof(JBLOCKROW));

    JDIMENSION processed = 0;
    while (processed < numrows) {
        JDIMENSION rows_this_chunk = numrows - processed;
        if (rows_this_chunk > rows_per_chunk)
            rows_this_chunk = rows_per_chunk;

        JBLOCKROW chunk = (JBLOCKROW)alloc_large(
            cinfo, pool_id, rows_this_chunk * row_size);

        for (JDIMENSION k = 0; k < rows_this_chunk; k++)
            result[processed + k] = chunk + k * row_size;

        processed += rows_this_chunk;
    }

    return result;
}
```