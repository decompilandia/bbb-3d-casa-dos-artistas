# Relatório de tradução — `FUN_100ae7cf`

## Nome provável
`OggVorbis_FreeEstrutura` / rotina de liberação de estrutura Ogg Vorbis do FMOD 3.60 (inferência), com base na string de arquivo `C:\dev\fmod360src\ogg_vorbis\...` e no padrão de desalocação.

## Parâmetros
- `param_1`: ponteiro para estrutura de 0x30 bytes (48 bytes) (inferência), possivelmente contexto/estado de decodificação Ogg Vorbis.

## Passo a passo
1. Se `param_1` for nulo, retorna sem fazer nada.
2. Libera o ponteiro simples em `param_1 + 0x10`, se não nulo.
3. Libera o ponteiro simples em `param_1 + 0x14`, se não nulo.
4. Libera o ponteiro simples em `param_1 + 0x18`, se não nulo.
5. Se `param_1 + 0x08` for não nulo:
   - Trata esse campo como tabela de 17 ponteiros (inferência: índices `0..0x40`, passo 4).
   - Para cada entrada da tabela:
     - Libera 8 ponteiros/inteiros contidos no bloco apontado (inferência: 8 × 4 bytes = 0x20 bytes).
     - Libera o próprio bloco da entrada.
   - Libera a tabela em `param_1 + 0x08`.
6. Se `param_1 + 0x0c` for não nulo:
   - Trata esse campo como tabela de 3 ponteiros/inteiros (inferência: índices `0,4,8`).
   - Libera cada um dos 3 elementos.
   - Libera a própria tabela.
7. Zera toda a estrutura com `_memset(param_1, 0, 0x30)`.

## Globais / estruturas (offsets)
- `param_1 + 0x00` a `param_1 + 0x07`: não usados nesta função (inferência).
- `param_1 + 0x08`: ponteiro para tabela de 17 ponteiros; cada entrada aponta para bloco de 8 ponteiros/inteiros.
- `param_1 + 0x0c`: ponteiro para tabela de 3 ponteiros/inteiros.
- `param_1 + 0x10`: ponteiro simples.
- `param_1 + 0x14`: ponteiro simples.
- `param_1 + 0x18`: ponteiro simples.
- `param_1 + 0x1c` a `param_1 + 0x2f`: não usados nesta função (inferência).
- Tamanho total da estrutura: `0x30` bytes.

## Chamadas importantes
- `FUN_10091bd9(0, ptr, arquivo, linha)`: provável rotina de liberação de memória do FMOD/heap, com rastreamento de arquivo e linha (inferência).
- `_memset(param_1, 0, 0x30)`: zera a estrutura após liberação.

## Pseudocódigo limpo

```c
void OggVorbis_FreeEstrutura(void *ctx)
{
    int i;
    int j;

    if (ctx == NULL)
        return;

    if (*(void **)((char *)ctx + 0x10) != NULL)
        FUN_10091bd9(0, *(void **)((char *)ctx + 0x10),
                     "C:\\dev\\fmod360src\\ogg_vorbis\\...", 0x161);

    if (*(void **)((char *)ctx + 0x14) != NULL)
        FUN_10091bd9(0, *(void **)((char *)ctx + 0x14),
                     "C:\\dev\\fmod360src\\ogg_vorbis\\...", 0x162);

    if (*(void **)((char *)ctx + 0x18) != NULL)
        FUN_10091bd9(0, *(void **)((char *)ctx + 0x18),
                     "C:\\dev\\fmod360src\\ogg_vorbis\\...", 0x163);

    if (*(void **)((char *)ctx + 0x08) != NULL) {
        void **tabela17 = *(void ***)((char *)ctx + 0x08);

        for (i = 0; i <= 0x40; i += 4) {
            void **bloco8 = (void **)tabela17[i / 4]; // inferência de indexação

            for (j = 0; j < 0x20; j += 4)
                FUN_10091bd9(0, bloco8[j / 4],
                             "C:\\dev\\fmod360src\\ogg_vorbis\\...", 0x167);

            FUN_10091bd9(0, bloco8,
                         "C:\\dev\\fmod360src\\ogg_vorbis\\...", 0x169);
        }

        FUN_10091bd9(0, tabela17,
                     "C:\\dev\\fmod360src\\ogg_vorbis\\...", 0x16b);
    }

    if (*(void **)((char *)ctx + 0x0c) != NULL) {
        void **tabela3 = *(void ***)((char *)ctx + 0x0c);

        for (i = 0; i < 0x0c; i += 4)
            FUN_10091bd9(0, tabela3[i / 4],
                         "C:\\dev\\fmod360src\\ogg_vorbis\\...", 0x16f);

        FUN_10091bd9(0, tabela3,
                     "C:\\dev\\fmod360src\\ogg_vorbis\\...", 0x171);
    }

    memset(ctx, 0, 0x30);
}
```