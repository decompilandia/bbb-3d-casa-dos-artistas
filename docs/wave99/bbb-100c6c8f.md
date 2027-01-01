# Relatório de função `FUN_100c6c8f`

## Nome provável
`InicializarEstruturaDeAceleração` (inferência) — função de inicialização/alocação de buffers associados a um objeto/estrutura passada em `param_1`.

## Parâmetros
- `param_1`: ponteiro para estrutura/objeto principal (inferência: contexto de mundo/cena/entidade).

## Passo a passo
1. Obtém um alocador através de `*(param_1 + 4)` e aloca um bloco de `0x40` bytes (`64` bytes).
2. Armazena o ponteiro desse bloco em `param_1 + 0x198`.
3. Define o primeiro campo do bloco (`offset 0x00`) como ponteiro para `FUN_100c6cf0` (inferência: callback de atualização/destruição).
4. Zera os campos nos offsets `0x2c`, `0x30`, `0x34` e `0x38` do bloco alocado.
5. Lê um contador em `param_1 + 0x24`.
6. Aloca um segundo bloco de tamanho `contador << 8`, ou seja, `contador * 256` bytes.
7. Armazena o ponteiro desse segundo bloco em `param_1 + 0x8c`.
8. Para cada entrada do contador, preenche `0x40` inteiros (`64` dwords, total `256` bytes) com `-1` (`0xffffffff`).
9. Avança para a próxima entrada de `256` bytes e repete até processar todas as entradas.

## Globais / estruturas (offsets)
Relativos a `param_1`:
- `param_1 + 0x04`: ponteiro para tabela/objeto usado como contexto de alocação (inferência).
- `param_1 + 0x24`: contador de entradas/buckets (inferência).
- `param_1 + 0x8c`: ponteiro para array de entradas de `256` bytes.
- `param_1 + 0x198`: ponteiro para bloco de controle de `64` bytes.

Bloco de controle (`0x40` bytes):
- offset `0x00`: ponteiro de função `FUN_100c6cf0`.
- offsets `0x2c`, `0x30`, `0x34`, `0x38`: campos zerados (`undefined4`).

Array secundário:
- cada entrada tem `0x100` bytes (`256` bytes / `64` inteiros).
- todos os inteiros de cada entrada são inicializados com `-1`.

## Chamadas importantes
- Alocador indireto via `**(param_1 + 4)`:
  - chamado com `(param_1, 1, 0x40)` para o bloco de controle.
  - chamado com `(param_1, 1, *(param_1 + 0x24) << 8)` para o array.
- `FUN_100c6cf0`: não é chamada aqui; apenas armazenada como ponteiro no bloco de controle (inferência: callback).

## Pseudocódigo limpo
```c
void FUN_100c6c8f(void *param_1)
{
    void *control_block;
    int *array;
    int count;
    int i;
    int *entry;
    int j;

    control_block = allocator(param_1, 1, 0x40);
    *(void **)(param_1 + 0x198) = control_block;

    *(void **)(control_block + 0x00) = FUN_100c6cf0;
    *(int *)(control_block + 0x2c) = 0;
    *(int *)(control_block + 0x30) = 0;
    *(int *)(control_block + 0x34) = 0;
    *(int *)(control_block + 0x38) = 0;

    count = *(int *)(param_1 + 0x24);
    array = allocator(param_1, 1, count << 8);
    *(int **)(param_1 + 0x8c) = array;

    for (i = 0; i < count; i++) {
        entry = array;
        for (j = 0x40; j != 0; j--) {
            *entry = -1;
            entry++;
        }
        array += 0x40;
    }
}
```