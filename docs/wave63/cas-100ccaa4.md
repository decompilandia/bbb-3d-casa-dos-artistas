# Relatório de função `FUN_100ccaa4`

## Nome provável (inferência)
`ApplyTextureOrSurfaceOperation` / operação de aplicação/atualização em objeto associado à entidade. O nome exato não é recuperável do decompilado.

## Assinatura observada
```c
undefined4 FUN_100ccaa4(
    int param_1,
    undefined4 param_2,
    undefined4 param_3,
    undefined4 param_4,
    undefined4 param_5,
    undefined4 param_6,
    undefined4 param_7
);
```

## Parâmetros
- `param_1`: ponteiro para estrutura/entidade principal (inferência). Contém flags em `+0x124` e ponteiro para objeto associado em `+0x168`.
- `param_2`, `param_3`, `param_4`, `param_5`, `param_6`, `param_7`: argumentos repassados à chamada virtual em `+0x2c`. Observação: na chamada interna a ordem é `param_2, param_3, param_4, param_6, param_5, param_7, 0`, ou seja, `param_5` e `param_6` aparecem trocados em relação à assinatura (inferência de convenção interna).

## Retorno
- `1`: operação concluída com sucesso ou caminho normal.
- `0`: objeto associado ausente ou chamada virtual retornou valor diferente de `0`/`2`.

## Passo a passo
1. Lê o ponteiro do objeto associado em `param_1 + 0x168`.
2. Se esse ponteiro for nulo:
   - define `DAT_101337d8 = 0xc`;
   - retorna `0`.
3. Chama o método virtual no offset `+0x2c` do objeto associado, passando `param_2, param_3, param_4, param_6, param_5, param_7, 0`.
4. Se o retorno for `2`:
   - inicializa `bVar4 = 0`;
   - se `DAT_1011d6cc > 6` e o bit `0x4000` de `param_1 + 0x124` estiver limpo:
     - se o bit `0x80000` de `param_1 + 0x124` estiver limpo:
       - `bVar4 = 2` se `DAT_10138b94 == 0`;
       - `bVar4 = 4` se `DAT_10138b94 != 0`;
     - caso contrário:
       - `bVar4 = 4`;
   - chama o método virtual no offset `+0x50` do objeto associado, sem argumentos adicionais;
   - chama o método virtual no offset `+0x30` do objeto associado com argumentos `0, 0, bVar4 | 1`.
5. Se o retorno da chamada `+0x2c` for diferente de `0` e diferente de `2`:
   - retorna `0`.
6. Caso contrário:
   - retorna `1`.

## Globais e estruturas

### Globais
- `DAT_101337d8`: código/estado de erro definido como `0xc` quando o objeto associado em `+0x168` é nulo (inferência).
- `DAT_1011d6cc`: valor comparado com `6`; influencia o cálculo de flags quando maior que `6` (inferência: contador, limite ou capacidade).
- `DAT_10138b94`: valor booleano/numérico que altera o resultado de `bVar4` entre `2` e `4` (inferência).

### Estrutura de `param_1`
- `param_1 + 0x124`: `uint` de flags.
  - bit `0x4000`: quando setado, desabilita o bloco de cálculo de `bVar4` (inferência).
  - bit `0x80000`: quando setado, força `bVar4 = 4` (inferência).
- `param_1 + 0x168`: ponteiro para objeto associado com vtable.

### Vtable do objeto associado
- offset `+0x2c`: método principal; retorna status (`0`, `2` ou outro).
- offset `+0x50`: método chamado sem argumentos adicionais após retorno `2`.
- offset `+0x30`: método chamado com `(0, 0, flags)` após retorno `2`.

## Chamadas importantes
- Chamada virtual `(*piVar1->vtable[0x2c])` com argumentos reordenados.
- Chamada virtual `(*obj->vtable[0x50])`.
- Chamada virtual `(*obj->vtable[0x30])`.

## Pseudocódigo limpo
```c
uint FUN_100ccaa4(
    void *entity,
    uint a2, uint a3, uint a4,
    uint a5, uint a6, uint a7)
{
    void **obj = *(void ***)(entity + 0x168);

    if (obj == NULL) {
        DAT_101337d8 = 0xc;
        return 0;
    }

    int status = obj_vcall_2c(obj, a2, a3, a4, a6, a5, a7, 0);

    if (status == 2) {
        unsigned char bVar4 = 0;

        if (DAT_1011d6cc > 6 &&
            (((uint *)entity)[0x124 / 4] & 0x4000) == 0) {

            if ((((uint *)entity)[0x124 / 4] & 0x80000) == 0) {
                bVar4 = (DAT_10138b94 != 0) ? 4 : 2;
            } else {
                bVar4 = 4;
            }
        }

        obj_vcall_50(obj);
        obj_vcall_30(obj, 0, 0, bVar4 | 1);
    } else if (status != 0) {
        return 0;
    }

    return 1;
}
```