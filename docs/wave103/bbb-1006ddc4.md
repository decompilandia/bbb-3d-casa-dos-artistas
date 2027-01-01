# Relatório de decompilação — `FUN_1006ddc4`

## Nome provável
Função auxiliar de cálculo geométrico/interpolação (inferência), que produz um resultado de dois valores de 32 bits em `*param_1`, usando uma estrutura apontada por `param_4` e um valor `double` em `param_6`.

## Assinatura observada
```c
void FUN_1006ddc4(
    undefined4 *param_1,
    undefined4 param_2,
    undefined4 param_3,
    int param_4,
    undefined4 param_5,
    undefined8 param_6
);
```

## Parâmetros
- `param_1`: ponteiro de saída para dois `undefined4` (8 bytes), preenchido ao final.
- `param_2`: valor opaco/estrutura passado adiante para `FUN_1006f2f7`.
- `param_3`: valor opaco/estrutura passado adiante para `FUN_1006f2f7`.
- `param_4`: ponteiro para estrutura com campos usados em offsets `+0x0c`, `+0x0d` e `+0x10`.
- `param_5`: valor opaco passado adiante para `FUN_1006f2f7`.
- `param_6`: valor `double` usado como entrada/modificado por `FUN_1006f299`.

## Variáveis locais
- `iVar4`: inteiro derivado de `*(int *)(param_4 + 0x10)`, com ajuste padrão para `6`.
- `iVar3`: inteiro limitado a no máximo `0x24` (36), derivado de `iVar4`.
- `uVar1`: resultado intermediário de `FUN_1006f299`, reutilizado em `FUN_1007ab53` e `FUN_1006f2f7`.
- `local_58[76]`: buffer local de 76 bytes, preenchido por `FUN_1007ab53`.
- `local_c[8]`: buffer local de 8 bytes, usado como argumento de `FUN_1006f2f7`.

## Passo a passo
1. Lê `iVar4 = *(int *)(param_4 + 0x10)`.
2. Se `iVar4 < 1` e o bit `0x20` do byte em `param_4 + 0x0d` estiver desligado, define `iVar4 = 6`.
3. Inicializa `iVar3 = 0x24`.
4. Se `iVar4 < 0x25`, define `iVar3 = iVar4`; portanto `iVar3 = min(iVar4, 36)`.
5. Chama `FUN_1006f299(&param_6, 0, *(undefined4 *)(param_4 + 0x0c), iVar3, param_6)`, passando endereço de `param_6`, zero, campo `+0x0c`, `iVar3` e o valor atual de `param_6`.
6. Armazena o retorno em `uVar1`.
7. Chama `FUN_1007ab53(local_58, uVar1)`, preenchendo o buffer de 76 bytes.
8. Chama `FUN_1006f2f7(local_c, param_2, param_3, param_4, param_5, local_58, iVar4 - iVar3, uVar1)`.
9. Copia os dois primeiros `undefined4` do ponteiro retornado para `param_1[0]` e `param_1[1]`.
10. Retorna sem valor.

## Globais / estruturas (offsets observados)
Estrutura apontada por `param_4`:
- `+0x0c`: `undefined4`, usado como argumento para `FUN_1006f299`.
- `+0x0d`: `byte`, testado com máscara `0x20`.
- `+0x10`: `int`, usado como contador/quantidade, com fallback para `6`.

Buffers locais:
- `local_58`: 76 bytes.
- `local_c`: 8 bytes.

## Chamadas importantes
- `FUN_1006f299`: recebe `&param_6`, `0`, campo `+0x0c`, `iVar3` e `param_6`; retorna `uVar1`.
- `FUN_1007ab53`: preenche `local_58` a partir de `uVar1`.
- `FUN_1006f2f7`: recebe `local_c`, `param_2`, `param_3`, `param_4`, `param_5`, `local_58`, `iVar4 - iVar3` e `uVar1`; retorna ponteiro para dois `undefined4`.

## Pseudocódigo limpo
```c
void FUN_1006ddc4(
    undefined4 *out_result,
    undefined4 arg2,
    undefined4 arg3,
    SomeStruct *s,
    undefined4 arg5,
    double value6
) {
    int count = s->field_10;

    if (count < 1 && ((s->field_0d & 0x20) == 0)) {
        count = 6;
    }

    int capped = 0x24;
    if (count < 0x25) {
        capped = count;
    }

    undefined4 temp = FUN_1006f299(
        &value6,
        0,
        s->field_0c,
        capped,
        value6
    );

    undefined1 buffer_76[76];
    FUN_1007ab53(buffer_76, temp);

    undefined4 *result_ptr = FUN_1006f2f7(
        local_8_bytes,
        arg2,
        arg3,
        s,
        arg5,
        buffer_76,
        count - capped,
        temp
    );

    out_result[0] = result_ptr[0];
    out_result[1] = result_ptr[1];
}
```