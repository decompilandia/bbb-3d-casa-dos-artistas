# Relatório de decompilação — `FUN_100d8ebc`

## Nome provável

Liberador/destrutor de objeto de formato/áudio da FMOD 3.72 (inferência). O caminho de fonte embutido (`F:\dev\fmodsrc372win\src\format\...`) sugere código interno de formato, mas o símbolo original não está disponível.

## Parâmetros

- `param_1`: ponteiro para a estrutura/objeto a ser liberado. Se for `NULL`, a função retorna `0` sem fazer nada.

## Passo a passo

1. Verifica se `param_1 == 0`; nesse caso retorna `0`.
2. Se o campo em `param_1 + 0x20` for não nulo, libera esse ponteiro.
3. Se o campo em `param_1 + 0x18` for não nulo, libera esse ponteiro.
4. Se o campo em `param_1 + 0x1c` for não nulo, libera esse ponteiro.
5. Se o campo em `param_1 + 0x24` for não nulo, libera esse ponteiro.
6. Se o campo em `param_1 + 0x30` for não nulo, libera esse ponteiro.
7. Se o campo em `param_1 + 0x2c` for não nulo, libera esse ponteiro.
8. Libera o próprio `param_1`.
9. Retorna `1`.

## Globais / estruturas

- String de origem usada para rastreamento de memória: `s_F__dev_fmodsrc372win_src_format__1011f47c`, associada ao caminho de fonte FMOD `F:\dev\fmodsrc372win\src\format\...` (inferência).
- Estrutura apontada por `param_1` possui campos ponteiro nos offsets:
  - `+0x18`
  - `+0x1c`
  - `+0x20`
  - `+0x24`
  - `+0x2c`
  - `+0x30`
- Os campos em `+0x28` não são tratados por esta função (inferência: pode não ser ponteiro gerenciado ou pode ser valor escalar).

## Chamadas importantes

- `FUN_100d2588(0, ptr, arquivo, linha)`: provável rotina interna de liberação de memória com rastreamento de arquivo/linha (inferência). É chamada para cada subponteiro não nulo e finalmente para o objeto principal.

## Pseudocódigo limpo

```c
int free_format_object(void *obj)
{
    if (obj == NULL) {
        return 0;
    }

    if (*(void **)((char *)obj + 0x20) != NULL) {
        mem_free_tracked(0, *(void **)((char *)obj + 0x20),
                         SRC_FORMAT_FILE, 0x1e4);
    }

    if (*(void **)((char *)obj + 0x18) != NULL) {
        mem_free_tracked(0, *(void **)((char *)obj + 0x18),
                         SRC_FORMAT_FILE, 0x1e8);
    }

    if (*(void **)((char *)obj + 0x1c) != NULL) {
        mem_free_tracked(0, *(void **)((char *)obj + 0x1c),
                         SRC_FORMAT_FILE, 0x1ec);
    }

    if (*(void **)((char *)obj + 0x24) != NULL) {
        mem_free_tracked(0, *(void **)((char *)obj + 0x24),
                         SRC_FORMAT_FILE, 0x1f0);
    }

    if (*(void **)((char *)obj + 0x30) != NULL) {
        mem_free_tracked(0, *(void **)((char *)obj + 0x30),
                         SRC_FORMAT_FILE, 0x1f5);
    }

    if (*(void **)((char *)obj + 0x2c) != NULL) {
        mem_free_tracked(0, *(void **)((char *)obj + 0x2c),
                         SRC_FORMAT_FILE, 0x1fa);
    }

    mem_free_tracked(0, obj, SRC_FORMAT_FILE, 0x1ff);

    return 1;
}
```