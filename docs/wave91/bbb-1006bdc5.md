# Relatório de função `FUN_1006bdc5`

## Nome provável
Construtor de objeto com inicialização de recurso/handle associado (inferência).

## Assinatura inferida
```c
void* __thiscall FUN_1006bdc5(void* this, int param1, unsigned char param2, int param3)
```
- `this`: ponteiro do objeto, obtido em `ECX` via `FUN_1007622c()` (inferência).
- `param1`: `int` em `[EBP+8]`.
- `param2`: `unsigned char` em `[EBP+0xC]`.
- `param3`: `int` em `[EBP+0x10]`.

## Passo a passo
1. Chama `FUN_1007622c()` e obtém `this` em `extraout_ECX`.
2. Salva `this` em variável local.
3. Atribui `this[1] = param3`.
4. Define estado de exceção local como `0`.
5. Define a vtable: `*this = &PTR_FUN_100d1f34`.
6. Chama `FUN_100694b4()` (inicialização auxiliar/base, inferência).
7. Define estado de exceção local como `1`.
8. Chama `uVar1 = FUN_1006a2be(&DAT_100e1ca4)`.
9. Define estado de exceção local como `2`.
10. Chama `FUN_10069fcf(uVar1)`.
11. Restaura estado de exceção local para `1`.
12. Chama `FUN_1006a377()`.
13. Se `this[5] != 0`, libera `this[4]` com `FUN_10079cd3(this[4])` e zera `this[5]`.
14. Se `param1 == 0`, define `this[4] = DAT_100fe5dc`.
15. Caso contrário, define `this[4] = param1` e `this[5] = param2`.
16. Restaura estado de exceção local para `0`.
17. Chama `FUN_10069550()`.
18. Restaura `ExceptionList`.
19. Retorna `this`.

## Globais e estrutura
Objeto tratado como array de `undefined4` (campos de 4 bytes):

- offset `0x00`: vtable `PTR_FUN_100d1f34`
- offset `0x04`: campo 1, recebe `param3`
- offset `0x10`: campo 4, recebe `param1` ou `DAT_100fe5dc`
- offset `0x14`: campo 5, recebe `param2` quando `param1 != 0`; usado como flag/contador

Globais/constantes:

- `DAT_100e1ca4`: argumento para `FUN_1006a2be` (inferência: string/recurso global)
- `DAT_100fe5dc`: valor padrão para o campo 4
- `ExceptionList`: lista de tratamento de exceções/SEH
- `PTR_FUN_100d1f34`: vtable associada ao objeto

## Chamadas importantes
- `FUN_1007622c()`: obtém/cria `this` (inferência)
- `FUN_100694b4()`: inicialização auxiliar (inferência)
- `FUN_1006a2be(&DAT_100e1ca4)`: resolve recurso/string global (inferência)
- `FUN_10069fcf(uVar1)`: usa o resultado anterior (inferência)
- `FUN_1006a377()`: atualização/refcount/estado (inferência)
- `FUN_10079cd3(ptr)`: liberação de recurso apontado por `this[4]` (inferência)
- `FUN_10069550()`: limpeza/epílogo (inferência)

## Pseudocódigo limpo
```c
void* FUN_1006bdc5(void* this, int param1, unsigned char param2, int param3) // inferência
{
    FUN_1007622c();                 // this = ECX (inferência)
    this->field_04 = param3;

    seh_state = 0;
    this->vtable = &PTR_FUN_100d1f34;

    FUN_100694b4();

    seh_state = 1;
    tmp = FUN_1006a2be(&DAT_100e1ca4);

    seh_state = 2;
    FUN_10069fcf(tmp);

    seh_state = 1;
    FUN_1006a377();

    if (this->field_14 != 0) {
        FUN_10079cd3(this->field_10);
        this->field_14 = 0;
    }

    if (param1 == 0) {
        this->field_10 = DAT_100fe5dc;
    } else {
        this->field_10 = param1;
        this->field_14 = param2;
    }

    seh_state = 0;
    FUN_10069550();

    ExceptionList = saved_exception_list;
    return this;
}
```