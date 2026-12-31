# Relatório de tradução da função `FUN_1006ef4e`

## Nome provável (inferência)

`ParseFloatLiteral` / `LerLiteralFloatNormalizado`: lê um literal numérico de ponto flutuante a partir de um fluxo/lexer, normaliza a mantissa em um buffer de saída e retorna um ajuste de expoente.

## Parâmetros (inferência)

| Parâmetro | Tipo | Papel provável |
|---|---|---|
| `param_1` | `undefined1 *` / `char *` | Buffer de saída para a string numérica normalizada. |
| `param_2` | `int` / ponteiro para estrutura de scanner | Estado do lexer; offset `+4` é flag de token carregado e offset `+6` é o token/código atual. |
| `param_3` | `undefined4` | Contexto usado por `FUN_10071fb3` para testar fim de entrada. |
| `param_4` | `undefined4` | Contexto de base/conjunto de dígitos válido, usado por `FUN_1006c299` e `FUN_1007149a`. |

Retorno: `int` = `local_8`, ajuste de expoente (inferência).

## Passo a passo

1. Obtém o código de token para `'0'` em `sVar3`.
2. Obtém um objeto provedor de separador decimal via `FUN_1007149a(param_4, 0, 1)`.
3. Se não estiver no fim da entrada, consome sinal opcional `+` ou `-` e escreve o sinal no buffer.
4. Remove zeros à esquerda, mas preserva um zero se houve ao menos um.
5. Lê dígitos da parte inteira, limitando a mantissa a 36 dígitos; dígitos excedentes incrementam o retorno `local_8`.
6. Se o token atual for o separador decimal, escreve o caractere decimal obtido via `FUN_1007aba5`.
7. Se não houve dígitos inteiros, consome zeros fracionários iniciais, decrementando `local_8`; se necessário, escreve um zero e corrige o expoente.
8. Lê dígitos da parte fracionária, também limitando a mantissa total a 36 dígitos.
9. Se houve dígitos, tenta ler expoente opcional `e`/`E`, com sinal opcional `+`/`-`.
10. No expoente, remove zeros à esquerda e lê até 8 dígitos.
11. Se a análise for válida, termina a string com `'\0'`; caso contrário, pode descartar o conteúdo gerado.
12. Retorna `local_8`, o ajuste de expoente.

## Globais / estruturas / offsets

- `param_2 + 4`: `char` usado como flag de token carregado; se zero, chama `Peek()`.
- `param_2 + 6`: `short` com o token/código atual.
- Objeto `piVar5`: método na vtable offset `+4` retorna o código de token do separador decimal.
- `FUN_1007aba5()`: retorna ponteiro para string/carácter global do separador decimal; usa `*puVar7` como primeiro byte.
- `sVar3`: código de token para `'0'` (`0x30`).
- Constantes de caracteres/tokens: `'+'` (`0x2b`), `'-'` (`0x2d`), `'e'` (`0x65`), `'E'` (`0x45`), `'0'` (`0x30`).
- Limites: `0x24` = 36 dígitos de mantissa; `8` dígitos de expoente.

## Chamadas importantes

- `FUN_1006c9bd(char)`: converte caractere literal em código de token.
- `FUN_1007149a(param_4, 0, 1)`: obtém provedor/objeto do separador decimal.
- `FUN_10071fb3(param_3)`: testa fim de entrada.
- `Peek()`: carrega o token atual no scanner.
- `FUN_10070ad3()`: consome o token atual e avança.
- `FUN_1006c74f(token)`: converte token em caractere de saída.
- `FUN_1006c299(char, param_4)`: valida se o caractere é dígito válido na base/contexto.
- `FUN_1007aba5()`: obtém separador decimal global.

## Pseudocódigo limpo

```c
int ParseFloatLiteral(char *out, Scanner *sc, void *endCtx, void *baseCtx)
{
    short zeroTok = MapCharToToken('0');
    DecimalSeparatorProvider *sep = GetDecimalSeparatorProvider(baseCtx, 0, 1);

    char *p = out;
    bool any = false;
    int mantDigits = 0;
    int extra = 0; // ajuste de expoente retornado

    // Sinal opcional
    if (!IsEnd(endCtx)) {
        if (!sc->hasToken) Peek();
        short plusTok = MapCharToToken('+');
        if (sc->token == plusTok) {
            *p = '+';
            p = out + 1;
            Consume();
        } else {
            if (!sc->hasToken) Peek();
            short minusTok = MapCharToToken('-');
            if (sc->token == minusTok) {
                *p = '-';
                p = out + 1;
                Consume();
            }
        }
    }

    // Zeros à esquerda
    if (!IsEnd(endCtx)) {
        do {
            if (!sc->hasToken) Peek();
            if (sc->token != zeroTok) break;
            any = true;
            Consume();
        } while (!IsEnd(endCtx));
        if (any) {
            *p = '0';
            p++;
        }
    }

    // Dígitos da parte inteira
    while (true) {
        if (IsEnd(endCtx)) break;
        if (!sc->hasToken) Peek();
        char ch = TokenToChar(sc->token);
        *p = ch;
        if (!IsValidDigit(ch, baseCtx)) break;
        if (mantDigits < 36) {
            p++;
            mantDigits++;
        } else {
            extra++;
        }
        any = true;
        Consume();
    }

    // Separador decimal
    if (!IsEnd(endCtx)) {
        if (!sc->hasToken) Peek();
        short sepTok = sep->GetSeparatorToken(); // vtable +4
        if (sc->token == sepTok) {
            char *sepStr = GetGlobalDecimalSeparator();
            *p = *sepStr;
            p++;
            Consume();
        }
    }

    // Zeros fracionários iniciais, se não houve dígitos inteiros
    if (mantDigits == 0) {
        while (true) {
            if (IsEnd(endCtx)) break;
            if (!sc->hasToken) Peek();
            if (sc->token != zeroTok) break;
            extra--;
            any = true;
            Consume();
        }
        if (extra < 0) {
            *p = '0';
            p++;
            extra++;
        }
    }

    // Dígitos da parte fracionária
    while (true) {
        if (IsEnd(endCtx)) break;
        if (!sc->hasToken) Peek();
        char ch = TokenToChar(sc->token);
        *p = ch;
        if (!IsValidDigit(ch, baseCtx)) break;
        if (mantDigits < 36) {
            p++;
            mantDigits++;
        }
        any = true;
        Consume();
    }

    // Expoente opcional
    if (any) {
        char *q = p;
        if (!IsEnd(endCtx)) {
            if (!sc->hasToken) Peek();
            short eTok = MapCharToToken('e');
            if (sc->token != eTok) {
                if (!sc->hasToken) Peek();
                eTok = MapCharToToken('E');
                if (sc->token != eTok) goto finish;
            }

            *p = 'e';
            q = p + 1;
            Consume();
            any = false;
            int expDigits = 0;

            if (!IsEnd(endCtx)) {
                if (!sc->hasToken) Peek();
                short plusTok = MapCharToToken('+');
                if (sc->token == plusTok) {
                    *q = '+';
                } else {
                    if (!sc->hasToken) Peek();
                    short minusTok = MapCharToToken('-');
                    if (sc->token != minusTok) goto exponentDigits;
                    *q = '-';
                }
                q = p + 2;
                Consume();
            }

        exponentDigits:
            if (!IsEnd(endCtx)) {
                bool sawZero = false;
                do {
                    if (!sc->hasToken) Peek();
                    if (sc->token != zeroTok) break;
                    sawZero = true;
                    Consume();
                } while (!IsEnd(endCtx));
                if (sawZero) {
                    *q = '0';
                    q++;
                }
            }

            while (true) {
                if (IsEnd(endCtx)) break;
                if (!sc->hasToken) Peek();
                char ch = TokenToChar(sc->token);
                *q = ch;
                if (!IsValidDigit(ch, baseCtx)) break;
                if (expDigits < 8) {
                    q++;
                    expDigits++;
                }
                any = true;
                Consume();
            }
        }

        if (any) goto terminate;
    }

    q = out;

terminate:
    *q = '\0';
    return extra;
}
```