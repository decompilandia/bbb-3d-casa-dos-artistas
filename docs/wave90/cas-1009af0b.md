# Relatório de tradução — `FUN_1009af0b`

## Nome provável
`rint` — arredondamento para valor inteiro em ponto flutuante, respeitando o modo de arredondamento atual da FPU e propagando/tratando exceções de inexatidão/invalidade. (inferência)

## Assinatura provável
```c
long double rint(double x);
```

- **Parâmetro:** `x` (`double`) — valor de entrada.
- **Retorno:** `float10`/`long double` (80 bits, conforme Ghidra) — valor arredondado.

## Visão geral
A função salva/restaura o controle da FPU, detecta valores especiais (`Inf`/`NaN`) pelo expoente todo em `1`, arredonda valores normais com `__frnd`, e delega casos inexatos ou especiais a uma rotina auxiliar. O padrão é compatível com `rint`, não com `round`/`nearbyint`, porque depende do modo atual e trata inexatidão. (inferência)

## Passo a passo
1. Salva o estado/controle atual da FPU em `uVar2` usando `FUN_100a3861(DAT_10113f58, 0xffff)`.
2. Testa se o expoente de `param_1` é todo `1` (`(param_1._6_2_ & 0x7ff0) == 0x7ff0`), ou seja, `Inf` ou `NaN`.
3. **Caso especial (`Inf`/`NaN`):**
   - Chama `FUN_100a3729()` e obtém `iVar3`.
   - Se `iVar3` for `1` ou `2` (inferência: `+Inf`/`-Inf`), restaura o controle da FPU e retorna `param_1` sem alteração.
   - Se `iVar3 == 3` (inferência: `NaN`), retorna o resultado de `FUN_100a2f31()`.
   - Caso contrário, calcula `dVar1 = param_1 + _DAT_10101458` e define código `uVar5 = 8`.
4. **Caso normal:**
   - Calcula `fVar4 = __frnd(param_1)` (arredondamento segundo o modo atual da FPU).
   - Converte para `double`: `dVar1`.
   - Se `dVar1 == param_1` (já era inteiro) ou se `(uVar2 & 0x20) != 0` (inferência: exceção de precisão/inexatidão mascarada), restaura o controle da FPU e retorna `dVar1`.
   - Caso contrário, define código `uVar5 = 0x10`.
5. Chama `FUN_100a2fe5(uVar5, 0xc, param_1, dVar1, uVar2)` para tratar o caso inexato/especial e retorna seu resultado.

## Globais, constantes e offsets
- `DAT_10113f58` — global usada como estado/controle da FPU passado a `FUN_100a3861`; nome e tipo exatos não determináveis pelo trecho. (inferência)
- `_DAT_10101458` — constante `double` usada em `param_1 + _DAT_10101458` no caminho especial; valor não determinado pelo trecho.
- `0xffff` — máscara usada nas chamadas de salvamento/restauração do controle da FPU.
- `0x7ff0` — máscara para testar expoente todo em `1` de um `double`.
- `0x20` — bit de máscara de exceção de precisão/inexatidão no controle salvo. (inferência)
- `0x8` e `0x10` — códigos passados à rotina auxiliar; provavelmente identificam invalidade e inexatidão, respectivamente. (inferência)
- `0xc` — parâmetro fixo passado à rotina auxiliar; significado não determinado pelo trecho.

## Chamadas importantes
- `FUN_100a3861(...)` — provável salvamento/restauração/consulta do controle da FPU.
- `FUN_100a3729()` — provável classificação do valor especial ou leitura de estado da FPU.
- `FUN_100a2f31()` — provável tratamento de `NaN`/invalidade.
- `__frnd(...)` — arredondamento do `double` para inteiro segundo o modo atual da FPU.
- `FUN_100a2fe5(...)` — rotina auxiliar para casos inexatos ou especiais, possivelmente responsável por levantar/tratar exceções de ponto flutuante.

## Pseudocódigo limpo
```c
long double rint(double x)
{
    uint saved_fpu_ctrl = FPU_ControlSaveOrGet(DAT_10113f58, 0xffff);

    /* Inf ou NaN: expoente todo em 1 */
    if ((as_uint16_high(x) & 0x7ff0) == 0x7ff0) {
        int special_class = FUN_100a3729();

        if (special_class == 1 || special_class == 2) { /* inferência: ±Inf */
            FPU_ControlRestore(saved_fpu_ctrl, 0xffff);
            return (long double)x;
        }

        if (special_class == 3) { /* inferência: NaN */
            return FUN_100a2f31();
        }

        double adjusted = x + _DAT_10101458;
        uint exception_code = 8;
        return FUN_100a2fe5(exception_code, 0xc, x, adjusted, saved_fpu_ctrl);
    }

    /* Caso normal */
    long double rounded_ld = __frnd(x);
    double rounded = (double)rounded_ld;

    if (rounded == x || (saved_fpu_ctrl & 0x20) != 0) {
        FPU_ControlRestore(saved_fpu_ctrl, 0xffff);
        return (long double)rounded;
    }

    uint exception_code = 0x10;
    return FUN_100a2fe5(exception_code, 0xc, x, rounded, saved_fpu_ctrl);
}
```