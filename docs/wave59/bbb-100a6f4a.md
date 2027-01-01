# Relatório de decompilação — `FUN_100a6f4a`

## Nome provável
`Texture_UpdateOrSelectFrame` / atualização de estado de textura (inferência).

## Assinatura
```c
uint FUN_100a6f4a(void *param_1, byte param_2);
```

## Parâmetros
- `param_1`: ponteiro para estrutura/objeto principal (inferência: textura ou recurso associado).
- `param_2`: byte de controle/modo (inferência: índice de frame, modo de bloqueio ou flag de operação).

## Retorno
- `0`: falha; erro global definido como `0xe`.
- `1`: operação concluída com sucesso.

## Passo a passo
1. Obtém `piVar1 = *(int **)(param_1 + 0xa8)`.
2. Se `piVar1 == NULL` ou `*(int *)(param_1 + 0x54) == 0`, define `DAT_100feaf4 = 0xe` e retorna `0`.
3. Se `param_2 == 0`:
   - Se `*(byte *)(param_1 + 0x34) & 0x10` for diferente de zero:
     - Inicializa `bVar4 = 0`.
     - Se `DAT_100eef54 > 6` e `*(byte *)(*(int *)(param_1 + 0x54) + 0x13d) & 0x10` for diferente de zero, define `bVar4 = 2`.
     - Chama método de vtable em `*piVar1 + 0x30` com argumentos `(piVar1, 0, 0, ((*(uint *)(param_1 + 0x38) & 6) != 0) | bVar4)`.
   - Limpa o bit 0 de `*(byte *)(param_1 + 0x35)` (`&= 0xfe`).
4. Se `param_2 != 0`:
   - Chama método de vtable em `*piVar1 + 0x24` com argumentos `(piVar1, &param_2)`, armazenando retorno em `iVar2`.
   - Se `iVar2 == 0` e `param_2 & 1` for diferente de zero, define o bit 0 de `*(byte *)(param_1 + 0x35)` (`|= 1`).
   - Chama método de vtable em `**(int **)(param_1 + 0xa8) + 0x48` com argumento `*(int **)(param_1 + 0xa8)`.
5. Chama `FUN_100a7098(param_1)`.
6. Retorna `1`.

## Globais e estruturas (offsets)
- `DAT_100feaf4`: código de erro global; recebe `0xe` em caso de falha.
- `DAT_100eef54`: valor global comparado com `6` (inferência: nível/qualidade/configuração).
- `param_1 + 0x34`: byte de flags; bit `0x10` controla execução do bloco.
- `param_1 + 0x35`: byte de status/flags; bit `0` é limpo ou definido.
- `param_1 + 0x38`: `uint` de flags; bits `1` e `2` (`& 6`) são usados.
- `param_1 + 0x54`: ponteiro para estrutura dependente; se nulo, falha.
- `param_1 + 0xa8`: ponteiro para objeto com vtable (`piVar1`).
- Estrutura dependente em `param_1 + 0x54`:
  - `+ 0x13d`: byte de flags; bit `0x10` é verificado.

## Chamadas importantes
- Método de vtable em `*piVar1 + 0x24`: chamado com `(piVar1, &param_2)`; retorno usado para decidir atualização do bit 0 de `+0x35`.
- Método de vtable em `*piVar1 + 0x30`: chamado com `(piVar1, 0, 0, flags_combinadas)`.
- Método de vtable em `**(int **)(param_1 + 0xa8) + 0x48`: chamado com `*(int **)(param_1 + 0xa8)`.
- `FUN_100a7098(param_1)`: helper chamado ao final do caminho de sucesso.

## Pseudocódigo limpo
```c
uint Texture_UpdateOrSelectFrame(void *obj, byte mode)
{
    int *d3dOrWrapper = *(int **)(obj + 0xa8);

    if (d3dOrWrapper == NULL || *(int *)(obj + 0x54) == 0) {
        DAT_100feaf4 = 0x0e;
        return 0;
    }

    if (mode == 0) {
        if ((*(unsigned char *)(obj + 0x34) & 0x10) != 0) {
            unsigned char extra = 0;

            if (DAT_100eef54 > 6 &&
                (*(unsigned char *)(*(int *)(obj + 0x54) + 0x13d) & 0x10) != 0) {
                extra = 2;
            }

            ((void (*)(int *, int, int, int))(*(void **)(*d3dOrWrapper + 0x30)))(
                d3dOrWrapper,
                0,
                0,
                (((*(unsigned int *)(obj + 0x38) & 6) != 0) ? 1 : 0) | extra
            );
        }

        *(unsigned char *)(obj + 0x35) &= 0xfe;
    } else {
        int result = ((int (*)(int *, byte *))(*(void **)(*d3dOrWrapper + 0x24)))(
            d3dOrWrapper,
            &mode
        );

        if (result == 0 && (mode & 1) != 0) {
            *(unsigned char *)(obj + 0x35) |= 1;
        }

        ((void (*)(int *))(**(void ***)(obj + 0xa8) + 0x48))(*(int **)(obj + 0xa8));
    }

    FUN_100a7098(obj);
    return 1;
}
```