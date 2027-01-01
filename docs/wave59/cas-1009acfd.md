# Relatório de função decompilada

## Nome provável
- `acosl` / arco-cosseno em precisão estendida (`float10`), possivelmente `acos` da biblioteca matemática (inferência).

## Assinatura decompilada
```c
float10 FUN_1009acfd(int param_1, uint param_2)
```

## Parâmetros
- `param_1`: palavra baixa/auxiliar do argumento ou valor de entrada, conforme decompilação (inferência).
- `param_2`: palavra alta/auxiliar do argumento ou valor de entrada, conforme decompilação (inferência).
- O cálculo usa `in_ST0` como valor matemático de entrada (inferência), além de `in_EAX`, `in_ZF` e `in_FPUControlWord`.

## Passo a passo
1. Se `in_ZF` estiver ativo, trata caso especial/erro:
   - Se `(in_EAX & 0xfffff) != 0` ou `param_1 != 0`, chama `FUN_100a2c3c()`.
   - Se `DAT_10133308 == 0`, chama `__startOneArgErrorHandling()` e retorna.
2. Caso contrário, fluxo normal:
   - Se `in_FPUControlWord != 0x27f`, chama `FUN_100a2c25()` e atualiza `in_ST0`.
   - Se `in_EAX < 0x3ff00000` (inferência: `|x| < 1`), calcula:
     - `atan2(sqrt((1 - x) * (1 + x)), x)`.
   - Caso contrário (inferência: `|x| >= 1`):
     - Inicializa resultado com `_DAT_10116990`.
     - Se `in_EAX > 0x3ff00000` ou `(param_2 & 0xfffff) != 0` ou `param_1 != 0`, vai para tratamento de erro.
     - Se `(param_2 & 0x80000000) == 0`, retorna `0`.
     - Senão, retorna `3.141592653589793`.
   - Se `DAT_10133308 == 0`, chama `__math_exit()` e retorna.

## Globais / constantes relevantes
- `_DAT_10116990`: constante global usada como valor inicial/auxiliar (inferência).
- `DAT_10133308`: flag global de tratamento de erro matemático; se zero, chama rotinas de saída/erro.
- Constantes observadas: `0x3ff00000`, `0xfffff`, `0x80000000`, `0x27f`, `3.141592653589793`.

## Chamadas importantes
- `FUN_100a2c25()`: ajuste/restauração do controle da FPU (inferência).
- `FUN_100a2c3c()`: tratamento de caso especial/NaN (inferência).
- `SQRT(...)`: raiz quadrada.
- `fpatan(...)`: arco-tangente de dois argumentos.
- `__startOneArgErrorHandling()`: tratamento de erro de função matemática de um argumento.
- `__math_exit()`: finalização/tratamento matemático.

## Pseudocódigo limpo
```c
long double acos_like(long double x)
{
    // x presumivelmente entra em ST0; param_1/param_2 expõem bits/auxiliares (inferência)

    if (caso_especial_ou_nan) {
        if ((highBits & 0xfffff) != 0 || lowBits != 0) {
            resultado = FUN_100a2c3c();
        }
        if (DAT_10133308 == 0) {
            return __startOneArgErrorHandling();
        }
        return resultado;
    }

    if (FPUControlWord != 0x27f) {
        highBits = FUN_100a2c25();
        x = ST0;
    }

    if (highBits < 0x3ff00000) { // inferência: |x| < 1
        return atan2(sqrt((1.0 - x) * (1.0 + x)), x);
    }

    resultado = _DAT_10116990;

    if (highBits > 0x3ff00000 ||
        (param_2 & 0xfffff) != 0 ||
        param_1 != 0) {
        goto tratamento_erro;
    }

    if ((param_2 & 0x80000000) == 0) {
        return 0.0;
    } else {
        return 3.141592653589793;
    }

tratamento_erro:
    if (DAT_10133308 == 0) {
        return __math_exit();
    }
    return resultado;
}
```