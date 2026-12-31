# Relatório de tradução — `FUN_1006cfdb`

## Nome provável (inferência)
`EncodeWordRangeToBuffer` / rotina de codificação de faixa de palavras de 16 bits para buffer de saída.

## Parâmetros
- `param_1` (`this`): objeto/contexto; usa campo em `+8` (inferência: tabela/estado auxiliar).
- `param_2`: ponteiro para estado/cursor externo (`undefined4 *`), lido/gravado por `FUN_1006c629`.
- `param_3`: valor inicial do cursor de entrada, gravado em `*param_5`.
- `param_4`: ponteiro final/limite da entrada (`undefined2 *`).
- `param_5`: ponteiro para cursor de entrada (`int *`), entrada/saída.
- `param_6`: valor inicial do cursor/offset de saída, gravado em `*param_8`.
- `param_7`: limite final do buffer de saída.
- `param_8`: ponteiro para cursor/offset de saída (`int *`), entrada/saída.

Retorno: `undefined1` com semântica provável:
- `0`: concluiu/avançou normalmente ou entrada vazia;
- `1`: parou antes de processar qualquer palavra porque a saída já estava no limite (inferência);
- `2`: erro de codificação (`FUN_1006c629` retornou `< 1`).

## Passo a passo
1. Inicializa `*param_5 = param_3` e `*param_8 = param_6`.
2. Obtém `srcPtr = (undefined2 *)*param_5`.
3. Calcula `changed = (srcPtr != param_4)`.
4. Entra em loop:
   - Se `srcPtr == param_4`, retorna `changed`.
   - Se `*param_8 == param_7`, retorna `changed`.
   - Monta `value = (high16(srcPtr) << 16) | *srcPtr` (inferência: empacotamento observado no decompilado).
   - Se espaço restante na saída for menor que `DAT_100e5490`:
     - salva `*param_2`;
     - codifica em área temporária `(int)&param_5 + 2` via `FUN_1006c629`;
     - se retorno `< 1`, retorna `2`;
     - se não couber no restante, restaura `*param_2` e retorna `changed`;
     - copia `iVar4` bytes para a saída com `FUN_10076400`;
     - avança entrada em 2 bytes e saída em `iVar4`.
   - Caso contrário:
     - codifica diretamente no offset de saída via `FUN_1006c629`;
     - se retorno `< 1`, retorna `2`;
     - avança entrada em 2 bytes e saída em `iVar4`.
   - Marca `changed = false`.
   - Atualiza `srcPtr = (undefined2 *)*param_5`.

## Globais / estruturas / offsets
- `DAT_100e5490`: limiar global de espaço restante para usar buffer temporário (inferência).
- `param_1 + 8`: campo/estrutura auxiliar passado para `FUN_1006c629` (inferência).
- `(int)&param_5 + 2`: área temporária na pilha usada como destino intermediário (inferência de artefato do decompilador).
- `*param_5` e `*param_8`: cursores de entrada e saída, atualizados in-place.

## Chamadas importantes
- `FUN_1006c629`: codifica um valor de 32 bits; retorna quantidade de bytes escritos ou erro (`< 1`).
- `FUN_10076400`: copia bytes da área temporária para o buffer de saída (inferência de assinatura `dest, src, size`).

## Pseudocódigo limpo
```c
unsigned char EncodeWordRangeToBuffer(
    void *self,
    unsigned int *ctx,
    int srcInitial,
    unsigned short *srcEnd,
    int *srcCursor,
    int dstInitial,
    int dstLimit,
    int *dstCursor)
{
    *srcCursor = srcInitial;
    *dstCursor = dstInitial;

    unsigned short *srcPtr = (unsigned short *)*srcCursor;
    unsigned char changed = (srcPtr != srcEnd);

    for (;;) {
        if (srcPtr == srcEnd)
            return changed;

        if (*dstCursor == dstLimit)
            return changed;

        unsigned short word = *srcPtr;
        unsigned short high = (unsigned short)((uintptr_t)srcPtr >> 16); // inferência
        unsigned int value = ((unsigned int)high << 16) | word;

        if (dstLimit - *dstCursor < DAT_100e5490) {
            unsigned int savedCtx = *ctx;

            int n = FUN_1006c629(
                (void *)((char *)&srcCursor + 2), // inferência: área temporária
                value,
                ctx,
                (char *)self + 8);

            if (n < 1)
                return 2;

            if (dstLimit - *dstCursor < n) {
                *ctx = savedCtx;
                return changed;
            }

            FUN_10076400(*dstCursor, (int)&srcCursor + 2, n); // inferência

            *srcCursor += 2;
            *dstCursor += n;
        } else {
            int n = FUN_1006c629(
                *dstCursor,
                value,
                ctx,
                (char *)self + 8);

            if (n < 1)
                return 2;

            *srcCursor += 2;
            *dstCursor += n;
        }

        changed = 0;
        srcPtr = (unsigned short *)*srcCursor;
    }
}
```