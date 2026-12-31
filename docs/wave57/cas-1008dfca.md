# Relatório de `FUN_1008dfca`

## Nome provável
Não determinável com segurança a partir do trecho. Trata-se de uma rotina que usa um objeto/buffer local, calcula um valor `float` e atualiza flags/saídas. Pode ser uma operação de pick/colisão/interseção em contexto 3D (inferência).

## Assinatura inferida
```c
void FUN_1008dfca(
    undefined4 **out_vec2,   // EBP+0x08
    undefined4  arg2,        // EBP+0x0C
    undefined4  arg3,        // EBP+0x10
    undefined4  arg4,        // EBP+0x14
    /* arg5 não referenciado */ // EBP+0x18
    undefined4  arg6,        // EBP+0x1C
    uint       *flags,       // EBP+0x20
    undefined4 **out_scalar  // EBP+0x24, usado como **float
);
```

## Variáveis locais e offsets
- `EBP-0x60`: buffer/objeto local passado por endereço.
- `EBP-0x14`: `float` resultado intermediário.
- `EBP-0x10`: `int`/ponteiro auxiliar.
- `EBP-0x04`: nível de `try`/estado SEH.
- `EBP-0x0C`: `ExceptionList` salvo.

## Parâmetros e offsets
- `EBP+0x08`: saída `undefined4 **`, recebe `arg2` e `arg3`.
- `EBP+0x0C`: `arg2`, copiado para `*out_vec2`.
- `EBP+0x10`: `arg3`, copiado para `out_vec2[1]`.
- `EBP+0x14`: `arg4`, usado em `FUN_1008eb2d` e `FUN_1008fb2e`.
- `EBP+0x18`: não referenciado no trecho.
- `EBP+0x1C`: `arg6`, transformado por `FUN_1008dcbd`.
- `EBP+0x20`: `uint *flags`.
- `EBP+0x24`: `undefined4 **`, usado para escrever `**out_scalar = resultado`.

## Passo a passo
1. Chama `FUN_10099a6c()`.
2. Obtém ponteiro de estado global via `FUN_1009dd1d()` e zera `*estado`.
3. Transforma `arg6` com `FUN_1008dcbd(arg6)`.
4. Define nível de `try` como `0`.
5. Chama `FUN_1008eb2d(&buffer_local, arg2, arg4, valor_transformado)`.
6. Chama `FUN_1009934d(&buffer_local, &aux, valor_retornado)`, convertendo o retorno para `float` e salvando em `resultado`.
7. Define nível de `try` como `-1`.
8. Chama `FUN_10025aa0()`, provável destrutor/cleanup do objeto local (inferência).
9. Se `FUN_1008fb2e(arg4)` for verdadeiro, seta bit `1` em `*flags`.
10. Se `aux != &buffer_local`:
    - reobtém estado global;
    - se `*estado == 0`, escreve `resultado` em `**out_scalar` e segue para finalização.
11. Caso contrário, seta bit `2` em `*flags`.
12. Finaliza copiando `arg2` e `arg3` para `*out_vec2` e `out_vec2[1]`.
13. Restaura `ExceptionList`.

## Chamadas importantes
- `FUN_10099a6c`: inicialização/entrada de bloco protegido (inferência).
- `FUN_1009dd1d`: obtém ponteiro para estado global/erro.
- `FUN_1008dcbd`: transforma `arg6`.
- `FUN_1008eb2d`: constrói/prepara objeto local a partir de `arg2`, `arg4` e valor transformado.
- `FUN_1009934d`: calcula resultado `float` e preenche `aux`.
- `FUN_10025aa0`: cleanup/destrutor do objeto local (inferência).
- `FUN_1008fb2e`: teste booleano sobre `arg4`.

## Pseudocódigo limpo
```c
void FUN_1008dfca(
    undefined4 **out_vec2,
    undefined4 arg2,
    undefined4 arg3,
    undefined4 arg4,
    /* arg5 não usado */,
    undefined4 arg6,
    uint *flags,
    undefined4 **out_scalar
) {
    FUN_10099a6c();

    int *estado = FUN_1009dd1d();
    *estado = 0;

    undefined4 t = FUN_1008dcbd(arg6);

    int try_level = 0;
    undefined4 u = FUN_1008eb2d(&buffer_local, arg2, arg4, t);

    float resultado = (float)FUN_1009934d(&buffer_local, &aux, u);

    try_level = -1;
    FUN_10025aa0(); // cleanup do objeto local (inferência)

    if (FUN_1008fb2e(arg4)) {
        *flags |= 1;
    }

    if (aux != &buffer_local) {
        estado = FUN_1009dd1d();
        if (*estado == 0) {
            **out_scalar = resultado;
            goto finalizar;
        }
    }

    *flags |= 2;

finalizar:
    *out_vec2 = arg2;
    out_vec2[1] = arg3;

    // restauração de ExceptionList
}
```