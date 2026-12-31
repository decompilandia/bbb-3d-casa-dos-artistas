# Relatório de tradução — `FUN_100d3c2c`

## Nome provável
**Função de atualização/cálculo de progresso ou tempo restante de um canal/objeto de áudio** (inferência). O nome exato não pode ser determinado a partir do decompilado.

## Assinatura observada
```c
undefined4 __thiscall FUN_100d3c2c(uint param_1, int param_2)
```

- `param_1`: valor numérico de 32 bits usado para inicializar `local_c`; pode ser `this`/handle/ID dependendo da convenção (inferência).
- `param_2`: ponteiro para uma estrutura/objeto principal.

## Comportamento passo a passo
1. Guarda `param_2` em `iVar1`.
2. Inicializa a variável local de 64 bits `local_c` com `param_1` nas duas metades.
3. Lê `iVar3 = *(int *)(param_2 + 0xa24)`.
4. Se `DAT_1013a9d4 == 0`:
   - define `DAT_101337d8 = 2`;
   - retorna `-1`.
5. Caso contrário, se `iVar3 == 0`:
   - define `DAT_101337d8 = 0xb`;
   - retorna `-1`.
6. Se `*(char *)(param_2 + 0x5ca) == '\0'`:
   - reafirma `local_c` com `param_1` nas duas metades;
   - chama `FUN_100d3d4f(param_2)`;
   - se o retorno for não nulo:
     - chama a função virtual em `*DAT_1013a9d0 + 0x3c`, passando `DAT_1013a9d0`, `&local_c` e `&param_2`;
     - calcula uma diferença de 64 bits entre campos de `iVar3` e `local_c`;
     - se o resultado for negativo, zera `iVar6` e `iVar3`;
     - divide o valor de 64 bits por `10000` usando `__alldiv`;
     - armazena o resultado como `float` em `*(float *)(param_2 + 0x5f4)`.
7. Chama `__ftol()` e retorna seu resultado.

## Globais e estruturas

### Globais
- `DAT_1013a9d4`: flag de disponibilidade/inicialização (inferência).
- `DAT_1013a9d0`: ponteiro para objeto/interface com vtable; método em offset `+0x3c` (inferência).
- `DAT_101337d8`: código de estado/erro (inferência).

### Estrutura apontada por `param_2`
- `+0x5ca`: `char` de controle/flag (inferência).
- `+0x5f4`: `float` resultado calculado.
- `+0xa24`: ponteiro para estrutura auxiliar `iVar3`.

### Estrutura apontada por `iVar3`
- `+0x10`, `+0x14`: metades baixa/alta de um valor de 64 bits (inferência).
- `+0x18`, `+0x1c`: metades baixa/alta de outro valor de 64 bits (inferência).

## Chamadas importantes
- `FUN_100d3d4f(param_2)`: verificação auxiliar (inferência).
- Chamada virtual: `(**(code **)(*DAT_1013a9d0 + 0x3c))(DAT_1013a9d0, &local_c, &param_2)`.
- `__alldiv(iVar6, iVar3, 10000, 0)`: divisão de 64 bits.
- `__ftol()`: conversão de ponto flutuante para inteiro (inferência).

## Pseudocódigo limpo
```c
int FUN_100d3c2c(uint param_1, int param_2)
{
    int obj = param_2;
    long long local_c = ((long long)param_1 << 32) | param_1;

    int aux = *(int *)(param_2 + 0xa24);

    if (DAT_1013a9d4 == 0) {
        DAT_101337d8 = 2;
        return -1;
    }

    if (aux == 0) {
        DAT_101337d8 = 0xb;
        return -1;
    }

    if (*(char *)(param_2 + 0x5ca) == 0) {
        local_c = ((long long)param_1 << 32) | param_1;

        if (FUN_100d3d4f(param_2) != 0) {
            (*(void (**)(void *, long long *, int *))
                (*DAT_1013a9d0 + 0x3c))(DAT_1013a9d0, &local_c, &param_2);

            unsigned int low_diff = *(unsigned int *)(aux + 0x18)
                                  - *(unsigned int *)(aux + 0x10);

            int high_result = (*(int *)(aux + 0x1c) - *(int *)(aux + 0x14))
                            - (unsigned int)(*(unsigned int *)(aux + 0x18) < *(unsigned int *)(aux + 0x10))
                            + (int)(local_c >> 32)
                            + (unsigned int)CARRY4(low_diff, (unsigned int)local_c);

            int low_result = low_diff + (unsigned int)local_c;

            if (high_result < 0) {
                low_result = 0;
                high_result = 0;
            }

            local_c = __alldiv(low_result, high_result, 10000, 0);
            *(float *)(obj + 0x5f4) = (float)local_c;
        }
    }

    return __ftol();
}
```