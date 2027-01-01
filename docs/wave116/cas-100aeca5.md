# Relatório de função decompilada

## Nome provável
`FUN_100aeca5` — inicialização/criação de estrutura de stream/arquivo associada a um gerenciador (inferência).

## Assinatura observada
```c
void FUN_100aeca5(int param_1, undefined4 param_2, undefined4 param_3)
```

## Parâmetros
- `param_1`: ponteiro para objeto/gerenciador que contém vtable em `+0x04` e ponteiro para estrutura em `+0x18` (inferência).
- `param_2`: valor armazenado em `estrutura+0x1C` (inferência: handle/modo/origem).
- `param_3`: valor armazenado em `estrutura+0x20` (inferência: nome/caminho/contexto).

## Passo a passo
1. Verifica se `*(int *)(param_1 + 0x18)` é zero.
2. Se for zero:
   - Aloca bloco de `0x2C` bytes usando a primeira função da vtable em `*(param_1 + 0x04)`, com argumentos `(param_1, 0, 0x2C)`.
   - Armazena o ponteiro retornado em `*(param_1 + 0x18)`.
   - Aloca bloco de `0x1000` bytes usando a mesma função da vtable, com argumentos `(param_1, 0, 0x1000)`.
   - Armazena esse ponteiro em `estrutura + 0x24`.
3. Obtém `puVar1 = *(undefined4 **)(param_1 + 0x18)`.
4. Preenche campos da estrutura:
   - `puVar1[7] = param_2` → offset `0x1C`
   - `puVar1[1] = 0` → offset `0x04`
   - `*puVar1 = 0` → offset `0x00`
   - `puVar1[2] = &LAB_100aed10` → offset `0x08`
   - `puVar1[3] = FUN_100aed1c` → offset `0x0C`
   - `puVar1[4] = FUN_100aed87` → offset `0x10`
   - `puVar1[5] = &LAB_100b6267` → offset `0x14`
   - `puVar1[6] = &DAT_100ae0b0` → offset `0x18`
   - `puVar1[8] = param_3` → offset `0x20`
5. Retorna sem valor.

## Globais / estruturas / offsets
- `param_1 + 0x04`: ponteiro para vtable/estrutura de funções do gerenciador (inferência).
- `param_1 + 0x18`: ponteiro para estrutura alocada de tamanho `0x2C`.
- Estrutura alocada:
  - `+0x00`: `*puVar1` — campo inicializado com `0`.
  - `+0x04`: `puVar1[1]` — campo inicializado com `0`.
  - `+0x08`: `puVar1[2]` — ponteiro de função `&LAB_100aed10`.
  - `+0x0C`: `puVar1[3]` — ponteiro de função `FUN_100aed1c`.
  - `+0x10`: `puVar1[4]` — ponteiro de função `FUN_100aed87`.
  - `+0x14`: `puVar1[5]` — ponteiro de função `&LAB_100b6267`.
  - `+0x18`: `puVar1[6]` — ponteiro/dado `&DAT_100ae0b0`.
  - `+0x1C`: `puVar1[7]` — recebe `param_2`.
  - `+0x20`: `puVar1[8]` — recebe `param_3`.
  - `+0x24`: `puVar1[9]` — buffer alocado de `0x1000` bytes.

## Chamadas importantes
- Alocação via vtable: `(*(code *)**(undefined4 **)(param_1 + 4))(param_1, 0, 0x2C)`
- Alocação via vtable: `(*(code *)**(undefined4 **)(param_1 + 4))(param_1, 0, 0x1000)`
- Atribuições de callbacks/dados:
  - `&LAB_100aed10`
  - `FUN_100aed1c`
  - `FUN_100aed87`
  - `&LAB_100b6267`
  - `&DAT_100ae0b0`

## Pseudocódigo limpo
```c
void FUN_100aeca5(void *manager, undefined4 param_2, undefined4 param_3)
{
    StreamStruct *stream;

    if (manager->stream == NULL) {                 // offset 0x18
        stream = manager->allocator(manager, 0, 0x2C);
        manager->stream = stream;

        stream->buffer = manager->allocator(manager, 0, 0x1000); // offset 0x24
    }

    stream = manager->stream;

    stream->param_2 = param_2;                     // offset 0x1C
    stream->field_04 = 0;                          // offset 0x04
    stream->field_00 = 0;                          // offset 0x00
    stream->callback_08 = LAB_100aed10;            // offset 0x08
    stream->callback_0C = FUN_100aed1c;             // offset 0x0C
    stream->callback_10 = FUN_100aed87;            // offset 0x10
    stream->callback_14 = LAB_100b6267;            // offset 0x14
    stream->data_18 = &DAT_100ae0b0;               // offset 0x18
    stream->param_3 = param_3;                     // offset 0x20
}
```