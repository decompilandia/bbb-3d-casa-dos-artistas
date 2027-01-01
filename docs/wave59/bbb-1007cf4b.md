# Relatório de tradução

## Nome provável
Formatação de número em notação científica (inferência), possivelmente rotina auxiliar de conversão float→string.

## Assinatura
```c
char *FUN_1007cf4b(char *param_1, int param_2, int param_3, int *param_4, char param_5)
```

## Parâmetros (inferência)
- `param_1`: buffer de saída.
- `param_2`: quantidade de dígitos fracionários/precisão usada no posicionamento do expoente.
- `param_3`: se diferente de zero, usa `E` maiúsculo no expoente.
- `param_4`: ponteiro para estrutura/array de informações do número.
- `param_5`: flag de ajuste/arredondamento ou de layout alternativo.

## Estrutura acessada via `param_4`
- `param_4[0]` (offset 0): indicador de sinal; comparado com `0x2d` (`'-'`).
- `param_4[1]` (offset 4): valor inteiro do expoente.
- `param_4[3]` (offset 12): ponteiro para `char`; testa se o primeiro caractere é diferente de `'0'`.

## Globais/constantes
- `DAT_100e5494`: caractere global usado como ponto decimal (inferência: provavelmente `'.'`).
- `s_e_000_100d2a40`: string/modelo de expoente copiada por `FUN_10076d50` (conteúdo exato não fornecido; inferência: modelo como `e+000`).

## Chamadas importantes
- `FUN_1007d1ed`: ajuste/arredondamento no buffer quando `param_5 != 0`.
- `FUN_10076d50`: copia o modelo de expoente para o buffer e retorna ponteiro para a área dos dígitos do expoente.

## Passo a passo
1. Se `param_5 != 0`, chama `FUN_1007d1ed` a partir de `param_1 + (param_4[0] == '-')`, com flag `param_2 > 0`.
2. Se `param_4[0] == 0x2d`, escreve `'-'` em `param_1` e avança o ponteiro.
3. Se `param_2 > 0`, desloca o primeiro dígito e insere o caractere global de ponto decimal na segunda posição.
4. Chama `FUN_10076d50` para escrever o modelo de expoente em `puVar1 + param_2 + (param_5 == 0)`.
5. Se `param_3 != 0`, substitui o primeiro caractere do expoente por `'E'`.
6. Se o caractere apontado por `param_4[3]` for diferente de `'0'`, calcula o expoente como `param_4[1] - 1`, trata sinal negativo e preenche até 3 dígitos.
7. Retorna `param_1`.

## Pseudocódigo limpo
```c
char *format_scientific(char *out, int fracDigits, int upperE, int *info, char flag)
{
    if (flag != 0) {
        adjust_or_round(out + (info[0] == '-'), fracDigits > 0);
    }

    char *p = out;
    if (info[0] == '-') {
        *out = '-';
        p = out + 1;
    }

    char *q = p;
    if (fracDigits > 0) {
        q = p + 1;
        *p = p[1];
        *q = decimal_point; // DAT_100e5494
    }

    char *e = copy_exponent_template(q + fracDigits + (flag == 0), "e+000...");

    if (upperE != 0) {
        *e = 'E';
    }

    if (*(char *)info[3] != '0') {
        int exp = info[1] - 1;

        if (exp < 0) {
            exp = -exp;
            e[1] = '-';
        }

        if (exp > 99) {
            e[2] += (char)(exp / 100);
            exp %= 100;
        }

        if (exp > 9) {
            e[3] += (char)(exp / 10);
            exp %= 10;
        }

        e[4] += (char)exp;
    }

    return out;
}
```