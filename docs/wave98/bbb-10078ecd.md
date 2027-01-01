# Relatório de função decompilada

## Nome provável
Rotina interna de tangente FPU/x87 (provável auxiliar de `tan`/`_tan` da CRT), não uma função de alto nível do jogo. *(inferência)*

## Assinatura observada
```c
ushort FUN_10078ecd(int param_1)
```
Entradas implícitas observadas no decompilado: `ST0` (ângulo na pilha FPU), `EAX`, flags `ZF` e a palavra de status FPU. *(inferência)*

## Parâmetros
- `param_1`: inteiro usado no caso especial de entrada zero/normalizada. *(inferência)*
- Entradas implícitas: `in_EAX`, `in_ZF`, `in_ST0`, `in_FPUStatusWord`.

## Passo a passo
1. Se `ZF` estiver ativo:
   - Se `(EAX & 0xfffff) == 0` e `param_1 == 0`, define status FPU como `1`.
   - Caso contrário, chama `FUN_1007e74c()` e usa seu retorno como status FPU.
   - Se `DAT_100fe748 == 0`, chama `__startOneArgErrorHandling()` e retorna seu resultado.
2. Caso contrário:
   - Executa `fptan(ST0)`.
   - Inicializa `fVar2 = 1.0`.
   - Se o bit `0x400` da palavra de status FPU estiver ativo:
     - Repete redução de argumento usando `_DAT_100d2a8a`.
     - Executa `fptan(fVar2)`.
   - Se `DAT_100fe748 == 0`, chama `__math_exit()` e retorna seu resultado.
3. Retorna a palavra de status FPU.

## Globais / offsets
- `_DAT_100d2a8a`: constante usada na redução de argumento. *(inferência: provável constante de redução, ex.: π/4 ou similar)*
- `DAT_100fe748`: flag global que controla se há tratamento de erro matemático ativo. *(inferência)*

## Chamadas importantes
- `FUN_1007e74c()`: provável validação/normalização da entrada. *(inferência)*
- `__startOneArgErrorHandling()`: tratamento de erro para função matemática de um argumento.
- `__math_exit()`: finalização/tratamento de erro matemático.
- Instrução `fptan`: cálculo da tangente na FPU x87.

## Pseudocódigo limpo
```c
ushort FUN_10078ecd(int param_1)
{
    // Entradas implícitas: ST0, EAX, ZF, status FPU
    if (ZF) {
        if (((EAX & 0xfffff) == 0) && (param_1 == 0)) {
            fpuStatus = 1;
        } else {
            fpuStatus = FUN_1007e74c();
        }

        if (DAT_100fe748 == 0) {
            return __startOneArgErrorHandling();
        }
    } else {
        fptan(ST0);
        fVar2 = 1.0;

        if ((fpuStatus & 0x400) != 0) {
            do {
                fVar2 = fVar2 - (fVar2 / _DAT_100d2a8a) * _DAT_100d2a8a;
            } while ((fpuStatus & 0x400) != 0);

            fptan(fVar2);
        }

        if (DAT_100fe748 == 0) {
            return __math_exit();
        }
    }

    return fpuStatus;
}
```

Observação: o decompilado parece conter artefatos de registradores/flags implícitos; a atualização real da palavra de status FPU pode ocorrer por efeito colateral de `fptan` ou da rotina auxiliar. *(inferência)*