# Relatório de função decompilada

## Nome provável
Rotina interna de conversão de string para inteiro, estilo `strtoul`/`strtol` (possivelmente `_strtox`/`_strtol_l` da CRT), com suporte a base automática, sinal, locale e detecção de overflow.

## Assinatura observada
```c
uint FUN_1009da8e(byte *param_1, int *param_2, uint param_3, uint param_4)
```

## Parâmetros (inferência)
- `param_1`: ponteiro para a string de entrada (`byte *`, tratada como `char *`).
- `param_2`: ponteiro de saída para `endptr` (`char **` representado como `int *`); pode ser `NULL`.
- `param_3`: base de conversão (`0` = detecção automática; valores válidos: `2..36`; inválidos: `<0` como signed, `1`, `>36`).
- `param_4`: flags de controle/estado. Bit 0 (valor 1) provavelmente indica modo sem sinal (inferência); bit 1 (valor 2) indica sinal negativo; bit 3 (valor 8) indica que ao menos um dígito válido foi lido; bit 2 (valor 4) indica overflow.

## Retorno
- Valor convertido como `uint`.
- Se o flag de sinal (bit 1, valor 2) estiver ativo, retorna `-local_c` (negado em complemento de dois).
- Em caso de overflow, pode retornar valor saturado/clampado e `errno` é definido como `0x22` (`ERANGE`).
- Se não houver dígitos válidos, retorna `0`.

## Globais / estruturas observadas
- `DAT_10114660`: global inteiro usado como seletor de modo de classificação de caracteres. Se `< 2`, usa tabela estática; caso contrário, usa funções locale-aware.
- `PTR_DAT_1011466c`: ponteiro global para tabela de classificação de caracteres (ctype). Cada entrada parece ter 2 bytes, indexada por `caractere * 2`.
  - Máscara `8`: caractere de espaço/whitespace (inferência: `_SPACE`).
  - Máscara `4`: dígito (inferência: `_DIGIT`).
  - Máscara `0x103`: letra/alfa (inferência), usada para aceitar dígitos hexadecimais e bases até 36.
- `FUN_1009e11a(c, mask)`: classificação de caractere locale-aware, equivalente a testar máscara ctype.
- `FUN_1009b66a(c)`: conversão de caractere, provavelmente `tolower`/`toupper`, usada para converter letras em valores numéricos.
- `FUN_1009dd1d()`: retorna ponteiro para `errno` (ou armazenamento equivalente de erro), onde se escreve `0x22`.

## Passo a passo
1. Inicializa acumulador `local_c = 0`.
2. Lê o primeiro caractere em `bVar5` e posiciona `local_8 = param_1 + 1`.
3. Ignora espaços iniciais usando a tabela ctype ou `FUN_1009e11a(..., 8)`.
4. Trata sinal opcional:
   - Se `-`, ativa flag de negativo (`param_4 |= 2`) e consome o caractere.
   - Se `+`, apenas consome o caractere.
5. Valida a base:
   - Se `param_3` for inválida (`<0` como signed, `1` ou `>0x24`), define `*param_2 = param_1` quando `param_2 != NULL` e retorna `0`.
6. Se `param_3 == 0`, detecta automaticamente:
   - Se o caractere atual não for `'0'`, base = 10.
   - Se for `'0'` e o próximo não for `x`/`X`, base = 8.
   - Se for `'0'` e o próximo for `x`/`X`, base = 16.
7. Se base for 16 e houver prefixo `0x`/`0X`, consome os dois caracteres.
8. Calcula limite de overflow:
   - `uVar1 = 0xFFFFFFFF / param_3`
   - resto implícito = `0xFFFFFFFF % param_3`
9. Loop de dígitos:
   - Classifica o caractere como dígito (`mask 4`) ou letra (`mask 0x103`).
   - Se não for dígito/letra válida, encerra o loop.
   - Converte caractere para valor numérico:
     - dígito: `c - '0'`
     - letra: `tolower/toupper(c) - 'A' + 10` (via `FUN_1009b66a(c) - 0x37`)
   - Se o valor for `>= base`, encerra o loop.
   - Verifica overflow:
     - Se seguro, acumula `local_c = local_c * base + valor` e ativa flag de dígito lido (`param_4 |= 8`).
     - Se overflow, ativa `param_4 |= 0xC` (overflow + dígito lido).
   - Avança para o próximo caractere.
10. Ao encontrar caractere inválido:
    - Retrocede `local_8` em um caractere.
    - Se nenhum dígito foi lido:
      - Se `param_2 != NULL`, redefine `local_8 = param_1`.
      - `local_c = 0`.
    - Se houve overflow:
      - Define `errno = 0x22` via `FUN_1009dd1d()`.
      - Se flag bit 0 (valor 1) estiver ativo, satura em `0xFFFFFFFF`.
      - Caso contrário, satura em `0x7FFFFFFF` ou `0x80000000`, conforme sinal.
11. Se `param_2 != NULL`, escreve `*param_2 = (int)local_8`.
12. Se flag de negativo estiver ativo, retorna `-local_c`; caso contrário, retorna `local_c`.

## Chamadas importantes
- `FUN_1009e11a`: classificação locale-aware de caracteres.
- `FUN_1009b66a`: conversão de letra para valor numérico (inferência: tolower/toupper).
- `FUN_1009dd1d`: acesso a `errno` para registrar `ERANGE` (`0x22`).

## Pseudocódigo limpo
```c
uint parse_integer(byte *s, int **endptr, uint base, uint flags)
{
    uint value = 0;
    byte *p = s + 1;
    byte c = *s;

    /* ignora espaços iniciais */
    while (is_space(c)) {
        c = *p++;
    }

    /* sinal */
    if (c == '-') {
        flags |= 2;
        c = *p++;
    } else if (c == '+') {
        c = *p++;
    }

    /* base inválida */
    if ((int)base < 0 || base == 1 || base > 0x24) {
        if (endptr) *endptr = (int *)s;
        return 0;
    }

    /* base automática */
    if (base == 0) {
        if (c != '0') {
            base = 10;
        } else if (p[0] != 'x' && p[0] != 'X') {
            base = 8;
        } else {
            base = 16;
        }
    }

    /* consome 0x / 0X em hexadecimal */
    if (base == 16 && c == '0' && (p[0] == 'x' || p[0] == 'X')) {
        c = p[1];
        p += 2;
    }

    uint limit = 0xFFFFFFFFu / base;

    for (;;) {
        uint digit;

        if (is_digit(c)) {
            digit = c - '0';
        } else if (is_alpha(c)) { /* máscara 0x103, inferência */
            digit = to_upper_or_lower(c) - 'A' + 10; /* via FUN_1009b66a */
        } else {
            break;
        }

        if (digit >= base) break;

        if (value < limit || (value == limit && digit <= (0xFFFFFFFFu % base))) {
            value = value * base + digit;
            flags |= 8; /* dígito lido */
        } else {
            flags |= 0xC; /* overflow + dígito lido */
        }

        c = *p++;
    }

    p--; /* volta um caractere */

    if (!(flags & 8)) {
        /* nenhum dígito válido */
        if (endptr) p = s;
        value = 0;
    } else if (flags & 4) {
        /* overflow */
        int *errno_ptr = get_errno_ptr(); /* FUN_1009dd1d */
        *errno_ptr = 0x22; /* ERANGE */

        if (flags & 1) {
            value = 0xFFFFFFFFu;
        } else if (flags & 2) {
            value = 0x80000000u;
        } else {
            value = 0x7FFFFFFFu;
        }
    }

    if (endptr) *endptr = (int *)p;

    if (flags & 2) return -value;
    return value;
}
```