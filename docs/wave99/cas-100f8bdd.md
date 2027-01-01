# Relatório de função decompilada

## Nome provável
`FUN_100f8bdd` — manipulador/validador de erro para função matemática de um argumento (inferência), provavelmente classifica um `double` (partes baixa/alta) e decide entre retorno normal e tratamento de erro.

## Assinatura inferida
```c
uint FUN_100f8bdd(int low32, uint high32);
```
- `param_1` (`low32`): parte baixa de 32 bits do valor double (inferência).
- `param_2` (`high32`): parte alta de 32 bits do valor double (inferência).

## Parâmetros e estado implícito
- `in_ZF`: flag de zero da FPU/CPU, artefato da descompilação; indica um estado prévio de comparação (inferência).
- `in_FPUControlWord`: palavra de controle da FPU; comparada com `0x27f`, valor padrão comum (inferência).

## Passo a passo
1. Se `in_ZF` for verdadeiro:
   1. Se a mantissa não for zero (`(param_2 & 0xfffff) != 0` ou `param_1 != 0`), chama `FUN_100a2c3c()` e segue para o caminho de erro.
   2. Caso contrário, mantém apenas o bit de sinal em `param_2` (`param_2 &= 0x80000000`).
   3. Se o resultado for zero, segue para o caminho de retorno normal (`LAB_100f8bfe`).
2. Se `in_ZF` for falso:
   1. Se a palavra de controle da FPU não for `0x27f`, recalcula/obtém `param_2` via `FUN_100a2c25()`.
   2. Se o valor for não-negativo (`(param_2 & 0x80000000) == 0`) ou for zero (`expoente == 0`, `mantissa == 0`, `low == 0`), segue para o caminho de retorno normal.
   3. Caso contrário, define `uVar1 = 1` e segue para o caminho de erro.
3. Caminho de retorno normal (`LAB_100f8bfe`):
   - Se `DAT_10133308 != 0`, retorna `param_2`.
   - Caso contrário, chama `__math_exit()` e retorna seu resultado.
4. Caminho de erro (`LAB_100f8c5b`):
   - Se `DAT_10133308 != 0`, retorna `uVar1` (normalmente `1`).
   - Caso contrário, chama `__startOneArgErrorHandling()` e retorna seu resultado.

## Globais e estruturas relevantes
- `DAT_10133308`: flag global que altera o comportamento de tratamento de erro matemático (inferência). Quando não zero, retorna diretamente; quando zero, invoca rotinas de erro/exit.
- Máscaras de bits do double (inferência):
  - `0x80000000`: bit de sinal.
  - `0x7ff00000`: campo de expoente.
  - `0xfffff`: parte baixa da mantissa na palavra alta.

## Chamadas importantes
- `FUN_100a2c3c()`: chamada no caminho de mantissa não zero quando `in_ZF` é verdadeiro (inferência: tratamento de NaN/valor especial).
- `FUN_100a2c25()`: chamada quando a palavra de controle da FPU difere de `0x27f` (inferência: obtenção/normalização do argumento).
- `__math_exit()`: rotina de saída/erro matemático quando `DAT_10133308 == 0`.
- `__startOneArgErrorHandling()`: rotina de tratamento de erro para função matemática de um argumento quando `DAT_10133308 == 0`.

## Pseudocódigo limpo
```c
uint FUN_100f8bdd(int low32, uint high32)
{
    uint result;
    bool zeroFlag;          // in_ZF, artefato da descompilação
    short fpuControl;       // in_FPUControlWord, artefato da descompilação

    if (zeroFlag) {
        if (((high32 & 0xfffff) != 0) || (low32 != 0)) {
            result = FUN_100a2c3c();
            goto error_path;
        }

        high32 &= 0x80000000; // mantém apenas o sinal

        if (high32 == 0) {
            goto normal_path;
        }
    } else {
        if (fpuControl != 0x27f) {
            high32 = FUN_100a2c25();
        }

        if (((high32 & 0x80000000) == 0) ||
            (((high32 & 0x7ff00000) == 0) &&
             ((high32 & 0xfffff) == 0) &&
             (low32 == 0))) {
            goto normal_path;
        }
    }

    result = 1;
    goto error_path;

normal_path:
    if (DAT_10133308 != 0) {
        return high32;
    }
    return __math_exit();

error_path:
    if (DAT_10133308 != 0) {
        return result;
    }
    return __startOneArgErrorHandling();
}
```