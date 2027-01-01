# Relatório de tradução — `FUN_100f4c2f`

## Nome provável (inferência)
`CalcIntegerNthRoot` / `CalcularRaizInteiraEnesima` — calcula um inteiro `r` tal que `r^n <= m < (r+1)^n`, onde `n = param_1[0]` e `m = param_1[1]`.

## Assinatura observada
```c
void FUN_100f4c2f(int *param_1)
```
Observação: embora a assinatura decompilada seja `void`, o valor calculado permanece em `iVar1` e não é armazenado nem retornado no código mostrado. Inferência: a função original provavelmente retorna `int`, ou o resultado é usado pelo chamador de outra forma não visível neste trecho.

## Parâmetros
- `param_1`: ponteiro para estrutura/array de dois `int`.
  - `param_1[0]` (`*param_1`, offset `+0`): expoente `n`.
  - `param_1[1]` (`param_1[1]`, offset `+4`): valor alvo `m`.

## Globais / constantes
- `_DAT_101004b8` (endereço `0x101004b8`): constante de ponto flutuante usada como numerador em `_DAT_101004b8 / (float)*param_1`. Inferência: provavelmente `1.0f`, formando o expoente `1.0f / n`.

## Chamadas importantes
- `FUN_1009aa09(double, double)`: chamada matemática, provavelmente `pow` ou equivalente, usada para obter uma aproximação inicial.
- `FUN_1009ac0d()`: chamada auxiliar próxima à conversão de ponto flutuante; função exata não determinada pelo trecho.
- `__ftol()`: converte o resultado de ponto flutuante para inteiro.

## Passo a passo
1. Lê `n = *param_1`.
2. Lê `m = param_1[1]`.
3. Calcula uma aproximação inicial:
   - `r = floor(pow(m, _DAT_101004b8 / (float)n))`.
4. Entra em laço de correção:
   - Calcula `a = r^n` por multiplicações sucessivas.
   - Calcula `b = (r + 1)^n` por multiplicações sucessivas.
   - Se `a > m`, decrementa `r` e repete.
   - Se `m < b`, retorna `r`, pois `a <= m < b`.
   - Se `m < a`, decrementa `r`.
   - Caso contrário, incrementa `r` e repete.

## Pseudocódigo limpo
```c
int CalcIntegerNthRoot(int *param_1)
{
    int n = param_1[0];   // expoente
    int m = param_1[1];   // valor alvo
    int r;

    // aproximação inicial: r = floor(m ^ (1 / n))
    r = (int)pow((double)m, (double)(_DAT_101004b8 / (float)n));

    for (;;) {
        int a = 1; // r^n
        int b = 1; // (r + 1)^n

        for (int i = 0; i < n; i++) {
            a *= r;
            b *= (r + 1);
        }

        while (a > m) {
            r--;
            // recomputa a e b para o novo r
            a = 1;
            b = 1;
            for (int i = 0; i < n; i++) {
                a *= r;
                b *= (r + 1);
            }
        }

        if (m < b) {
            return r; // r^n <= m < (r + 1)^n
        }

        if (m < a) {
            r--;
        } else {
            r++;
        }
    }
}
```