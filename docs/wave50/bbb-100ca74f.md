# Relatório de função decompilada

## Nome provável
`_fabs` / `fabs` (valor absoluto de `double`) — **inferência**.

## Assinatura observada
```c
float10 FUN_100ca74f(undefined4 param_1, undefined4 param_2);
```

- `param_1`: metade baixa (32 bits) do `double` de entrada.
- `param_2`: metade alta (32 bits) do `double` de entrada.
- Retorno: valor em registrador x87 (`float10`), representando o resultado absoluto.

## Passo a passo
1. Salva/ajusta a palavra de controle da FPU chamando `FUN_1007f385(0x133f, 0xffff)`; o valor anterior fica em `uVar1`.
2. Reconstrói o `double` de entrada como `D = CONCAT44(param_2, param_1)`.
3. Testa se o campo de expoente está todo em 1: `(param_2._2_2_ & 0x7ff0) == 0x7ff0`.
   - Se sim, trata valor especial (infinito ou NaN):
     - Classifica com `FUN_1007f24d(param_1, high_word)`.
     - Se retorno `== 1`: restaura controle FPU e retorna `D` sem alteração.
     - Se retorno `== 2`: restaura controle FPU e retorna `-D`.
     - Se retorno `== 3`: retorna `FUN_1007ea41()` (provável NaN padrão — **inferência**).
     - Caso contrário: chama `FUN_1007eaf5(8, 0x15, D, D + _DAT_100d2408, uVar1)` (provável tratamento de erro/domínio — **inferência**).
   - Se não: restaura controle FPU e retorna `ABS(D)`.

## Globais / estruturas / offsets
- `param_2._2_2_`: acesso ao offset `+2` dentro de `param_2`, lendo 2 bytes; corresponde à parte alta da palavra alta do `double`.
- `_DAT_100d2408`: constante global `double` usada no ramo de erro; valor não determinado pelo trecho.
- Nenhuma estrutura nomeada identificável no trecho.

## Chamadas importantes
- `FUN_1007f385(0x133f, 0xffff)`: provável ajuste/restauração da palavra de controle da FPU.
- `FUN_1007f24d(...)`: provável classificador do `double` (infinito positivo/negativo, NaN etc.).
- `FUN_1007ea41()`: provável geração/retorno de NaN padrão.
- `FUN_1007eaf5(...)`: provável rotina de erro matemático/domínio.
- `ABS(...)`: valor absoluto.

## Pseudocódigo limpo
```c
long double fabs_like(uint32_t lo, uint32_t hi)
{
    uint32_t old_ctrl = set_fpu_control(0x133f, 0xffff);
    double x = make_double(hi, lo);

    if ((hi_high16 & 0x7ff0) == 0x7ff0) { // expoente todo em 1
        int cls = classify_double(lo, hi);

        if (cls == 1) {
            restore_fpu_control(old_ctrl);
            return x;
        }
        if (cls == 2) {
            restore_fpu_control(old_ctrl);
            return -x;
        }
        if (cls == 3) {
            return make_nan();
        }
        return math_error(8, 0x15, x, x + GLOBAL_D_100d2408, old_ctrl);
    }

    restore_fpu_control(old_ctrl);
    return fabs(x);
}
```