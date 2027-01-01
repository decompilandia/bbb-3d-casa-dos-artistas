# Relatório de tradução — `FUN_1006adef`

## Nome provável
`FUN_1006adef` — helper interno de processamento/medição associado a `param_4` (estrutura não identificada; inferência: pode estar ligado a texto/fonte ou a um objeto com dimensão/tamanho).

## Assinatura observada
```c
void FUN_1006adef(undefined4 *param_1,
                  undefined4 param_2,
                  undefined4 param_3,
                  int param_4,
                  undefined4 param_5,
                  undefined8 param_6)
```

## Parâmetros
- `param_1`: ponteiro de saída para dois `undefined4` (`int[2]` inferido).
- `param_2`: valor opaco/numérico, repassado para `FUN_1006b682`.
- `param_3`: valor opaco/numérico, repassado para `FUN_1006b682`.
- `param_4`: ponteiro para estrutura com campos em offsets `+0x0c`, `+0x0d` e `+0x10`.
- `param_5`: valor opaco, repassado para `FUN_1006b682`.
- `param_6`: valor de 64 bits (`double`/`undefined8`), usado por endereço e por valor em `FUN_1006f299`.

## Passo a passo
1. Lê `iVar4 = *(int *)(param_4 + 0x10)`.
2. Se `iVar4 < 1` e o bit `0x20` de `*(byte *)(param_4 + 0x0d)` estiver desligado, define `iVar4 = 6`.
3. Define `iVar3 = 0x24` (36).
4. Se `iVar4 < 0x25` (37), define `iVar3 = iVar4`.
5. Chama `FUN_1006f299(&param_6, 0, *(undefined4 *)(param_4 + 0x0c), iVar3, param_6)` e armazena o retorno em `uVar1`.
6. Chama `FUN_1007ab53(local_58, uVar1)` e sobrescreve `uVar1` com o retorno.
7. Chama `FUN_1006b682(local_c, param_2, param_3, param_4, param_5, local_58, iVar4 - iVar3, uVar1)`, obtendo `puVar2`.
8. Copia os dois primeiros valores apontados por `puVar2` para `param_1[0]` e `param_1[1]`.
9. Retorna.

## Globais / estruturas (offsets)
- `param_4 + 0x0c`: `undefined4`, usado como argumento para `FUN_1006f299`.
- `param_4 + 0x0d`: `byte`, testado com máscara `0x20`.
- `param_4 + 0x10`: `int`, usado como tamanho/quantidade; se inválido e sem flag `0x20`, assume `6`.
- `local_58[76]`: buffer local de 76 bytes, passado para `FUN_1007ab53` e depois para `FUN_1006b682`.
- `local_c[8]`: buffer local de 8 bytes, passado para `FUN_1006b682`.

## Chamadas importantes
- `FUN_1006f299(&param_6, 0, *(param_4 + 0x0c), iVar3, param_6)`
- `FUN_1007ab53(local_58, uVar1)`
- `FUN_1006b682(local_c, param_2, param_3, param_4, param_5, local_58, iVar4 - iVar3, uVar1)`

## Pseudocódigo limpo
```c
void FUN_1006adef(int *out,
                  int a,
                  int b,
                  void *p4,
                  int c,
                  double d)
{
    int size = *(int *)((char *)p4 + 0x10);

    if (size < 1 && !(*(unsigned char *)((char *)p4 + 0x0d) & 0x20)) {
        size = 6;
    }

    int chunk = 0x24;
    if (size < 0x25) {
        chunk = size;
    }

    undefined4 uVar1 = FUN_1006f299(&d, 0, *(undefined4 *)((char *)p4 + 0x0c), chunk, d);
    uVar1 = FUN_1007ab53(local_58, uVar1);

    undefined4 *result = FUN_1006b682(local_c, a, b, p4, c, local_58, size - chunk, uVar1);

    out[0] = result[0];
    out[1] = result[1];
}
```