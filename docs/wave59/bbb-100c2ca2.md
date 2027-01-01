# Relatório de função (Ghidra) — `FUN_100c2ca2`

## Nome provável (inferência)
`AllocateBlockPointerArray` / alocação de array de ponteiros para blocos de buffer de stream (áudio/vídeo), com agrupamento em chunks contíguos.

## Assinatura
```c
int FUN_100c2ca2(int *ctx, undefined4 arg2, int blockSizeUnits, uint blockCount)
```

## Parâmetros
- `ctx` (`param_1`): ponteiro para estrutura de contexto/objeto; `ctx[0]` aponta para tabela de callbacks/vtable e `ctx[1]` para estado interno.
- `arg2` (`param_2`): parâmetro repassado às rotinas de alocação (inferência: flags/tipo de recurso).
- `blockSizeUnits` (`param_3`): tamanho de unidade usado no cálculo do bloco; o tamanho real do bloco é `param_3 * 0x80` (128) bytes (inferência).
- `blockCount` (`param_4`): número total de blocos a alocar.

## Retorno
Ponteiro para array de `blockCount` ponteiros (`int *`), onde cada entrada aponta para um sub-bloco de tamanho `param_3 * 0x80` bytes.

## Passo a passo
1. Calcula `maxBlocksPerChunk = 0x3b9ac9f0 / (blockSizeUnits * 0x80)`.
2. Obtém estado interno em `state = ctx[1]`.
3. Se `maxBlocksPerChunk == 0`, define código de erro `*(ctx[0] + 0x14) = 0x46` (70) e invoca callback `ctx[0][0](ctx)`; (inferência: notificação de erro por tamanho inválido).
4. Limita `maxBlocksPerChunk` a `blockCount` se `blockCount <= maxBlocksPerChunk`.
5. Armazena `state[0x50] = maxBlocksPerChunk` (offset `0x50` do estado).
6. Aloca array de ponteiros: `ptrArray = FUN_100c2a5f(ctx, arg2, blockCount << 2)` (tamanho `blockCount * 4` bytes).
7. Inicializa `allocated = 0`.
8. Enquanto `allocated < blockCount`:
   - Se `blockCount - allocated <= maxBlocksPerChunk`, ajusta `maxBlocksPerChunk = blockCount - allocated`.
   - Aloca buffer contíguo: `chunk = FUN_100c2b79(ctx, arg2, maxBlocksPerChunk * blockSizeUnits * 0x80)`.
   - Se `maxBlocksPerChunk != 0`, preenche `maxBlocksPerChunk` entradas consecutivas do array com ponteiros para sub-blocos espaçados de `blockSizeUnits * 0x80` bytes dentro de `chunk`; avança `allocated`.
9. Retorna `ptrArray`.

## Globais / estruturas (offsets)
- `ctx + 0x00` (`ctx[0]`): ponteiro para vtable/callbacks.
- `ctx[0] + 0x14`: campo de código de erro (setado para `0x46`).
- `ctx + 0x04` (`ctx[1]`): ponteiro para estado interno.
- `state + 0x50`: campo que armazena `maxBlocksPerChunk` (inferência).
- Constante `0x3b9ac9f0`: limite usado no cálculo de `maxBlocksPerChunk` (inferência: ~1 GB / tamanho de bloco).
- `0x80` (128): fator de tamanho de bloco.

## Chamadas importantes
- `FUN_100c2a5f(ctx, arg2, size)`: aloca array de ponteiros.
- `FUN_100c2b79(ctx, arg2, size)`: aloca buffer contíguo para chunk.
- Callback em `ctx[0][0]`: notificação de erro quando `maxBlocksPerChunk == 0`.

## Pseudocódigo limpo
```c
int *AllocateBlockPointerArray(void *ctx, void *arg2, int blockSizeUnits, uint blockCount)
{
    uint maxBlocksPerChunk = 0x3b9ac9f0u / (uint)(blockSizeUnits * 0x80);
    void *state = ((void **)ctx)[1];

    if (maxBlocksPerChunk == 0) {
        *(uint *)(((void **)ctx)[0] + 0x14) = 0x46;
        ((void (*)(void *))(((void **)ctx)[0]))(ctx);
    }

    if ((int)blockCount <= (int)maxBlocksPerChunk)
        maxBlocksPerChunk = blockCount;

    *(uint *)((char *)state + 0x50) = maxBlocksPerChunk;

    int **ptrArray = (int **)FUN_100c2a5f(ctx, arg2, blockCount << 2);

    uint allocated = 0;
    while (allocated < blockCount) {
        if (blockCount - allocated <= maxBlocksPerChunk)
            maxBlocksPerChunk = blockCount - allocated;

        char *chunk = (char *)FUN_100c2b79(ctx, arg2, maxBlocksPerChunk * blockSizeUnits * 0x80);

        if (maxBlocksPerChunk != 0) {
            int **p = ptrArray + allocated;
            allocated += maxBlocksPerChunk;
            uint n = maxBlocksPerChunk;
            do {
                *p = (int *)chunk;
                chunk += blockSizeUnits * 0x80;
                p++;
                n--;
            } while (n != 0);
        }
    }

    return (int)ptrArray;
}
```