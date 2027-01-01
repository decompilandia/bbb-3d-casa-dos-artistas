# Relatório de função decompilada

## Nome provável
`AplicarExpoenteDecimal` / `EscalarFloatPorExpoente` (inferência). A função obtém um valor base via `FUN_1007afaf` e o multiplica por uma constante positiva/negativa conforme o expoente informado.

## Assinatura observada
```c
float10 FUN_10075adc(undefined4 param_1, undefined4 param_2, int param_3)
```

## Parâmetros
- `param_1`: `undefined4` — tipo/semântica não determinados pelo decompilado; repassado para `FUN_1007afaf` (inferência: ponteiro/identificador de entrada textual ou estrutura).
- `param_2`: `undefined4` — tipo/semântica não determinados pelo decompilado; repassado para `FUN_1007afaf` (inferência: complemento da entrada, posição/estado ou parâmetro auxiliar).
- `param_3`: `int` — expoente aplicado ao valor base. Positivo multiplica por `_DAT_100d23d8`; negativo multiplica por `_DAT_100d23d0` um número absoluto de vezes.

## Retorno
- `float10`: valor base escalado pelo expoente.

## Passo a passo
1. Chama `FUN_1007afaf(param_1, param_2)` e armazena o resultado em `fVar3`.
2. Guarda sinal de `param_3` em `bVar2` (`param_3 < 0`).
3. Copia `param_3` para `iVar1`.
4. Se `param_3 > 0`:
   - zera `iVar1`;
   - repete `param_3` vezes:
     - `fVar3 = fVar3 * _DAT_100d23d8`;
     - decrementa `param_3`;
   - define `bVar2 = false`.
5. Se `bVar2` ainda for verdadeiro, ou seja, `param_3` original era negativo:
   - `iVar1 = -iVar1`, tornando-o positivo;
   - repete `iVar1` vezes:
     - `fVar3 = fVar3 * _DAT_100d23d0`;
     - decrementa `iVar1`.
6. Retorna `fVar3`.
7. Se `param_3 == 0`, nenhum laço executa e retorna o valor base sem alteração.

## Globais / constantes
- `_DAT_100d23d8` em `0x100d23d8`: constante de multiplicação para expoente positivo. Valor exato não fornecido pelo decompilado; inferência: provavelmente `10.0`.
- `_DAT_100d23d0` em `0x100d23d0`: constante de multiplicação para expoente negativo. Valor exato não fornecido pelo decompilado; inferência: provavelmente `0.1`.
- Nenhuma estrutura com offsets de campos é evidente nesta função.

## Chamadas importantes
- `FUN_1007afaf(param_1, param_2)`: função auxiliar que produz o valor base `float10`. Semântica exata não determinada pelo trecho fornecido (inferência: conversão/obtenção de valor numérico a partir dos parâmetros de entrada).

## Pseudocódigo limpo
```c
float10 AplicarExpoenteDecimal(undefined4 param_1, undefined4 param_2, int expoente)
{
    float10 valor = FUN_1007afaf(param_1, param_2);

    if (expoente > 0) {
        for (int i = 0; i < expoente; i++) {
            valor *= CONST_100d23d8; // inferência: provavelmente 10.0
        }
    } else if (expoente < 0) {
        int n = -expoente;
        for (int i = 0; i < n; i++) {
            valor *= CONST_100d23d0; // inferência: provavelmente 0.1
        }
    }

    return valor;
}
```