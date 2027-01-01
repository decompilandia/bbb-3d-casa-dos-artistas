# Relatório de decompilação — `FUN_1006ae6d`

## Nome provável
`FUN_1006ae6d` — provável rotina auxiliar de preparação/cálculo de métricas ou posicionamento associada a texto/fonte (inferência). O nome exato não pode ser determinado apenas pelo trecho fornecido.

## Assinatura observada
```c
void FUN_1006ae6d(undefined4 *param_1, undefined4 param_2, undefined4 param_3,
                   int param_4, undefined4 param_5, undefined8 param_6)
```

## Parâmetros (inferência)
- `param_1`: ponteiro de saída para dois valores `undefined4` (`param_1[0]`, `param_1[1]`).
- `param_2`, `param_3`: parâmetros de entrada não identificados (inferência: coordenadas ou índices).
- `param_4`: ponteiro para estrutura/objeto com campos em `+0x0c`, `+0x0d` e `+0x10`.
- `param_5`: parâmetro adicional não identificado (inferência).
- `param_6`: valor `undefined8`, possivelmente `double`, passado tanto por valor quanto por endereço.

## Passo a passo
1. Lê `iVar4 = *(int *)(param_4 + 0x10)`.
2. Se `iVar4 < 1` e o bit `0x20` do byte em `param_4 + 0x0d` estiver desligado, define `iVar4 = 6`.
3. Define `iVar3 = 0x24` (36); se `iVar4 < 0x25`, define `iVar3 = iVar4`. Assim, `iVar3` é `iVar4` limitado superiormente a 36.
4. Chama `FUN_1006f299(&param_6, 0x4c, *(undefined4 *)(param_4 + 0x0c), iVar3, param_6)` e armazena o resultado em `uVar1`.
5. Chama `FUN_1007ab53(local_58, uVar1)` e armazena o novo resultado em `uVar1`; `local_58` tem 76 bytes (`0x4c`).
6. Chama `FUN_1006b682(local_c, param_2, param_3, param_4, param_5, local_58, iVar4 - iVar3, uVar1)`, retornando `puVar2`.
7. Copia `*puVar2` para `*param_1` e `puVar2[1]` para `param_1[1]`.

## Globais / estruturas (offsets observados)
- `param_4 + 0x0c`: campo `undefined4` usado como argumento para `FUN_1006f299`.
- `param_4 + 0x0d`: byte de flags; bit `0x20` é testado.
- `param_4 + 0x10`: campo `int` usado como contador/tamanho/quantidade; recebe default `6` e clamp superior `36`.
- `local_58`: buffer local de 76 bytes (`0x4c`).
- `local_c`: buffer local de 8 bytes.
- `param_1`: saída com dois valores `undefined4`.

Nenhuma variável global nomeada foi identificada no trecho fornecido.

## Chamadas importantes
- `FUN_1006f299`
- `FUN_1007ab53`
- `FUN_1006b682`

## Pseudocódigo limpo
```c
void FUN_1006ae6d(undefined4 *out, undefined4 p2, undefined4 p3,
                   int obj, undefined4 p5, double p6)
{
    int n = *(int *)(obj + 0x10);

    if (n < 1 && !(*(unsigned char *)(obj + 0x0d) & 0x20)) {
        n = 6;
    }

    int m = (n < 0x25) ? n : 0x24; /* clamp superior a 36 */

    undefined4 r = FUN_1006f299(&p6, 0x4c, *(undefined4 *)(obj + 0x0c), m, p6);
    r = FUN_1007ab53(buf_76, r);

    undefined4 *res = FUN_1006b682(buf_8, p2, p3, obj, p5, buf_76, n - m, r);

    out[0] = res[0];
    out[1] = res[1];
}
```