# Relatório de tradução — `FUN_100bbb9b`

## Nome provável (inferência)
`jpeg_alloc_and_link_pool_object` / rotina auxiliar de alocação e encadeamento de bloco de `0x78` bytes em lista ligada associada ao segundo campo de `param_1`.

## Parâmetros
- `param_1`: ponteiro para estrutura comum do tipo JPEG (`j_common_ptr`-like), inferência; `param_1[0]` é o gerenciador de erros e `param_1[1]` é uma estrutura associada.
- `param_2`: identificador de pool (`pool_id`), inferência; a função exige valor `1`, caso contrário dispara erro fatal.
- `param_3`: byte armazenado em `bloco + 0x20`; provável flag/tipo (inferência).
- `param_4`: valor armazenado em `bloco + 0x08`.
- `param_5`: valor armazenado em `bloco + 0x04`.
- `param_6`: valor armazenado em `bloco + 0x0C`.

## Passo a passo
1. Obtém `iVar1 = param_1[1]`, ou seja, a estrutura associada ao segundo campo.
2. Se `param_2 != 1`, configura erro fatal:
   - `msg_code = 0xE` em `*param_1 + 0x14`;
   - `msg_parm[0] = param_2` em `*param_1 + 0x18`;
   - chama a rotina de erro `(**(code **)*param_1)(param_1)`, inferência: `error_exit`.
3. Aloca um bloco de `0x78` bytes com `FUN_100bb853(param_1, param_2, 0x78)`, inferência: alocador de pool.
4. Inicializa o bloco:
   - `bloco + 0x00 = 0`;
   - `bloco + 0x04 = param_5`;
   - `bloco + 0x08 = param_4`;
   - `bloco + 0x0C = param_6`;
   - `bloco + 0x22 = 0`;
   - `bloco + 0x20 = param_3`.
5. Encadeia o bloco na lista em `iVar1 + 0x48`:
   - `bloco + 0x24 = valor anterior da cabeça`;
   - `iVar1 + 0x48 = bloco`.
6. Retorna sem valor explícito.

## Globais / estruturas e offsets
- `param_1 + 0x00`: ponteiro para gerenciador de erros.
  - `*param_1 + 0x14`: código de mensagem de erro (`msg_code`), definido como `0xE`.
  - `*param_1 + 0x18`: parâmetro da mensagem (`msg_parm[0]`), definido como `param_2`.
  - `*param_1 + 0x00`: ponteiro de função de erro fatal, chamado com `param_1`.
- `param_1 + 0x04`: ponteiro para estrutura associada (`iVar1`).
  - `iVar1 + 0x48`: cabeça da lista ligada de blocos alocados.
- Bloco alocado, tamanho `0x78`:
  - `+0x00`: `dword`, zerado.
  - `+0x04`: `param_5`.
  - `+0x08`: `param_4`.
  - `+0x0C`: `param_6`.
  - `+0x20`: byte `param_3`.
  - `+0x22`: byte zerado.
  - `+0x24`: ponteiro `next` para o bloco anterior da lista.

## Chamadas importantes
- `FUN_100bb853(param_1, param_2, 0x78)`: inferência de alocador de memória de pool.
- `(**(code **)*param_1)(param_1)`: inferência de chamada de erro fatal (`error_exit`) do gerenciador de erros JPEG.

## Pseudocódigo limpo
```c
void FUN_100bbb9b(void *param_1, int param_2, unsigned char param_3,
                   unsigned int param_4, unsigned int param_5, unsigned int param_6)
{
    void *associated = ((void **)param_1)[1];

    if (param_2 != 1) {
        ((int *)*((void **)param_1))[0x14 / 4] = 0xE;   /* msg_code */
        ((int *)*((void **)param_1))[0x18 / 4] = param_2; /* msg_parm[0] */
        ((void (*)(void *))(**(void ***)param_1))(param_1); /* error_exit */
    }

    void *block = FUN_100bb853(param_1, param_2, 0x78);

    ((unsigned int *)block)[0] = 0;
    ((unsigned int *)block)[1] = param_5;
    ((unsigned int *)block)[2] = param_4;
    ((unsigned int *)block)[3] = param_6;

    ((unsigned char *)block)[0x22] = 0;
    ((unsigned char *)block)[0x20] = param_3;

    ((void **)block)[9] = *(void **)((char *)associated + 0x48); /* next */
    *(void **)((char *)associated + 0x48) = block;              /* head */
}
```