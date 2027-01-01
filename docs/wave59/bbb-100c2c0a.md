# Relatório de função decompilada

## Nome provável
`alloc_sarray` do gerenciador de memória JPEG/libjpeg (inferência), responsável por alocar um array de linhas de amostras (`JSAMPARRAY`).

## Assinatura provável
```c
JSAMPARRAY alloc_sarray(
    j_common_ptr cinfo,   // param_1
    int pool_id,          // param_2
    JDIMENSION samplesperrow, // param_3 (bytes por linha, inferência)
    JDIMENSION numrows     // param_4
);
```

## Parâmetros
- `param_1`: ponteiro para estrutura comum JPEG (`j_common_ptr`).
- `param_2`: identificador de pool de memória (`pool_id`).
- `param_3`: quantidade de bytes por linha (`samplesperrow`, assumindo `sizeof(JSAMPLE) == 1`).
- `param_4`: número de linhas a alocar (`numrows`).

## Retorno
- `iVar2`: ponteiro para array de ponteiros de linha (`JSAMPARRAY`), alocado para `param_4` linhas.

## Passo a passo
1. Calcula o número máximo de linhas que podem ser alocadas em um único bloco contíguo:
   - `uVar1 = 0x3b9ac9f0 / param_3`.
   - A constante `0x3b9ac9f0` é provavelmente `MAX_ALLOC_CHUNK` (inferência).
2. Obtém o gerenciador de memória a partir de `param_1[1]`.
3. Se `uVar1 == 0`, significa que `param_3` é maior que o limite de alocação:
   - define código de erro `0x46` em `err + 0x14`;
   - chama `error_exit(cinfo)` via `*param_1`.
4. Limita `uVar1` a `param_4` quando `param_4 <= uVar1`.
5. Armazena `uVar1` em `mem + 0x50` (inferência: limite de linhas por bloco).
6. Aloca o array de ponteiros de linha:
   - `iVar2 = FUN_100c2a5f(param_1, param_2, param_4 << 2)`;
   - tamanho equivalente a `numrows * sizeof(JSAMPROW)`.
7. Inicializa `uVar6 = 0` como contador de linhas já processadas.
8. Enquanto houver linhas restantes (`uVar6 < param_4`):
   - se as linhas restantes forem menores ou iguais a `uVar1`, ajusta `uVar1` para o restante;
   - aloca um bloco contíguo para `uVar1` linhas:
     - `iVar3 = FUN_100c2b79(param_1, param_2, uVar1 * param_3)`;
   - preenche `uVar1` entradas do array de linhas:
     - cada entrada recebe `iVar3`;
     - `iVar3` avança `param_3` bytes por linha;
     - o ponteiro de escrita avança uma posição de ponteiro por linha;
   - incrementa `uVar6` em `uVar1`.
9. Retorna `iVar2`, o array de ponteiros de linha.

## Globais / estruturas e offsets
- `param_1[0]`: ponteiro para `jpeg_error_mgr` (inferência).
  - `*param_1 + 0x14`: campo `msg_code` do gerenciador de erro.
  - `**param_1`: função `error_exit`.
- `param_1[1]`: ponteiro para `jpeg_memory_mgr` (inferência).
  - `iVar2 + 0x50`: campo provável de limite máximo de linhas por bloco (inferência).
- Constante `0x3b9ac9f0`: provável `MAX_ALLOC_CHUNK` (inferência).

## Chamadas importantes
- `FUN_100c2a5f(param_1, param_2, param_4 << 2)`: provável alocação do array de ponteiros de linha (inferência: `alloc_small` ou `alloc_large`).
- `FUN_100c2b79(param_1, param_2, uVar1 * param_3)`: provável alocação do bloco contíguo de amostras (inferência: `alloc_large`).
- `(**(code **)*param_1)(param_1)`: chamada de `error_exit` do gerenciador de erro JPEG.

## Pseudocódigo limpo
```c
JSAMPARRAY alloc_sarray(j_common_ptr cinfo, int pool_id,
                        JDIMENSION samplesperrow, JDIMENSION numrows)
{
    size_t max_rows_per_chunk = 0x3b9ac9f0 / samplesperrow;
    jpeg_memory_mgr *mem = cinfo->mem;

    if (max_rows_per_chunk == 0) {
        cinfo->err->msg_code = 0x46; // JERR_BAD_ALLOC (inferência)
        cinfo->err->error_exit(cinfo);
    }

    if ((int)numrows <= (int)max_rows_per_chunk) {
        max_rows_per_chunk = numrows;
    }

    mem->max_alloc_chunk_rows = max_rows_per_chunk; // offset +0x50, inferência

    JSAMPARRAY result = (JSAMPARRAY) alloc_array(cinfo, pool_id, numrows * sizeof(JSAMPROW));

    JDIMENSION done = 0;
    if (numrows != 0) {
        do {
            if (numrows - done <= max_rows_per_chunk) {
                max_rows_per_chunk = numrows - done;
            }

            JSAMPROW workspace = (JSAMPROW) alloc_block(
                cinfo, pool_id, max_rows_per_chunk * samplesperrow);

            if (max_rows_per_chunk != 0) {
                JSAMPROW *row_ptr = result + done;
                done += max_rows_per_chunk;

                JDIMENSION i = max_rows_per_chunk;
                do {
                    *row_ptr = workspace;
                    workspace += samplesperrow;
                    row_ptr++;
                    i--;
                } while (i != 0);
            }
        } while (done < numrows);
    }

    return result;
}
```