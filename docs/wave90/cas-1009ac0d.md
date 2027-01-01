# Relatório de tradução — FUN_1009ac0d

## Nome provável
`rint` (arredondamento para inteiro em ponto flutuante conforme o modo de arredondamento atual) — inferência. Pode ser variante interna/long double (`_rint`/`rintl`) — inferência.

## Assinatura inferida
`float10 FUN_1009ac0d(double param_1)`; retorno estendido é artefato x87, semanticamente equivalente a `double` — inferência.

## Parâmetros
- `param_1` / `x`: valor `double` de entrada.

## Passo a passo
1. Salva a control word anterior em `uVar2`, aplicando `DAT_10113f4c` (inferência: control word atual).
2. Se o expoente for todo 1 (NaN/Inf):
   - classifica o valor via `FUN_100a3729`.
   - se o tipo for 1 ou 2 (inferência: infinitos), restaura a control word e retorna `x`.
   - se o tipo for 3 (inferência: NaN), retorna o resultado de `FUN_100a2f31`.
   - caso contrário (inferência: SNaN/outro caso especial), calcula `dVar1 = x + _DAT_10101458` e usa código de exceção `8`.
3. Caso normal:
   - calcula `dVar1 = __frnd(x)` (arredonda conforme modo atual).
   - se `dVar1 == x` ou a exceção de precisão estiver mascarada (`uVar2 & 0x20`), restaura a control word e retorna `dVar1`.
   - caso contrário, usa código de exceção `0x10`.
4. Chama `FUN_100a2fe5(código, 0xb, x, dVar1, uVar2)` para tratamento de exceções de ponto flutuante (inferência) e retorna seu resultado.
5. Os caminhos de retorno antecipado restauram a control word anterior.

## Globais/estruturas (offsets)
- `DAT_10113f4c` (`uint` global): provável control word atual (`_FpControl`) — inferência.
- `_DAT_10101458` (`double` global): constante usada no caso especial (inferência: disparo/conversão de NaN sinalizado).
- `param_1._6_2_`: acesso decompilado à parte alta do `double` para testar o expoente (`& 0x7ff0 == 0x7ff0`).
- Bit `0x20` na control word: provável máscara da exceção de precisão — inferência.

## Chamadas importantes
- `FUN_100a3861`: provável `_control87`/`_controlfp` (troca/restaura control word).
- `FUN_100a3729`: provável classificador de ponto flutuante (`_sptype`/`_fpclass`) — inferência.
- `__frnd`: arredondamento x87 para inteiro.
- `FUN_100a2f31`: tratamento/geração de NaN (inferência).
- `FUN_100a2fe5`: tratador de exceções de ponto flutuante (inferência), com id de função `0xb`.

## Pseudocódigo limpo
```c
float10 rint_like(double x)
{
    uint old_cw = controlfp(DAT_10113f4c, 0xffff);
    double rounded;
    uint exc_code;

    if (is_nan_or_inf(x)) {          // expoente todo 1
        int type = classify(x);      // inferência
        if (type == 1 || type == 2) { // inferência: infinitos
            controlfp(old_cw, 0xffff);
            return x;
        }
        if (type == 3) {             // inferência: NaN
            return handle_nan();     // FUN_100a2f31
        }
        rounded = x + _DAT_10101458;
        exc_code = 8;
    } else {
        rounded = __frnd(x);
        if (rounded == x || (old_cw & 0x20)) {
            controlfp(old_cw, 0xffff);
            return rounded;
        }
        exc_code = 0x10;
    }

    return handle_fp_exception(exc_code, 0xb, x, rounded, old_cw);
}
```