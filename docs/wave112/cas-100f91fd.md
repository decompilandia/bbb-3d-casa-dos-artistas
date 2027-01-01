# Relatório de função decompilada

## Nome provável
`atan` / rotina interna de arctangente da biblioteca matemática (inferência), possivelmente `__atan` ou equivalente no CRT usado pelo jogo.

## Assinatura observada / entradas reais
A assinatura decompilada é enganosa: além de `param_1`, a função usa entradas implícitas do compilador/runtime:

- `param_1`: provavelmente a parte baixa da mantissa do `double` de entrada (inferência).
- `in_EAX`: provavelmente a parte alta do `double` de entrada, contendo sinal, expoente e parte alta da mantissa (inferência).
- `in_ST0`: valor `x` no registrador x87, usado no cálculo do arctangente (inferência).
- `in_ZF`: flag de estado indicando caso especial de expoente, provavelmente infinito/NaN (inferência).

Retorno: `float10`.

## Passo a passo
1. Se `in_ZF` estiver ativo, trata caso especial de expoente:
   - Se a mantissa for não nula (`(in_EAX & 0xfffff) != 0` ou `param_1 != 0`), considera entrada NaN (inferência):
     - chama `FUN_100a2c3c()`;
     - se `DAT_10133308 != 0`, retorna o resultado;
     - caso contrário, chama `__startOneArgErrorHandling()` e retorna.
   - Se a mantissa for zero, considera entrada infinita (inferência):
     - define resultado como `_DAT_1011699a`, provavelmente `π/2` (inferência);
     - se o bit de sinal estiver ativo (`in_EAX & 0x80000000`), nega o resultado.
2. Caso contrário, calcula:
   - `fVar1 = fpatan(in_ST0, (float10)1)`.
3. Ao final:
   - se `DAT_10133308 != 0`, retorna `fVar1`;
   - caso contrário, chama `__math_exit()` e retorna seu resultado.

## Globais / estruturas / offsets
- `DAT_10133308` (`0x10133308`): flag/ponteiro de controle do tratamento de erro matemático; decide se retorna diretamente ou chama rotina de finalização/erro (inferência).
- `_DAT_1011699a` (`0x1011699a`): constante retornada para infinito, provavelmente `π/2` (inferência).
- `FUN_100a2c3c` (`0x100a2c3c`): rotina auxiliar de erro/validação para argumento inválido ou subnormal (inferência).
- `__startOneArgErrorHandling`: início do tratamento de erro para função matemática de um argumento.
- `__math_exit`: finalização padrão da biblioteca matemática antes do retorno.
- `fpatan`: instrução x87 usada no cálculo principal.

## Chamadas importantes
- `FUN_100a2c3c()`
- `__startOneArgErrorHandling()`
- `fpatan(in_ST0, (float10)1)`
- `__math_exit()`

## Pseudocódigo limpo
```c
float10 atan_impl(int lowMantissa /* entrada implícita: highBits em EAX, x em ST0 */)
{
    float10 result;

    if (specialExponent) { // inferência: infinito ou NaN
        if ((highBits & 0xfffff) != 0 || lowMantissa != 0) { // NaN (inferência)
            result = FUN_100a2c3c();
            if (DAT_10133308 != 0) {
                return result;
            }
            return __startOneArgErrorHandling();
        }

        // Infinito (inferência)
        result = _DAT_1011699a; // provavelmente PI/2
        if (highBits & 0x80000000) {
            result = -result;
        }
    } else {
        result = fpatan(in_ST0, (float10)1);
    }

    if (DAT_10133308 != 0) {
        return result;
    }

    return __math_exit();
}
```