# Relatório de função decompilada

## Nome provável
`ParseNumeroLiteral` / `LerNumero` (inferência): lê um literal numérico da entrada e o normaliza em um buffer de saída.

## Assinatura provável
```c
int ParseNumeroLiteral(char *destino, Scanner *scanner, void *fonte_ou_limite, void *formato_ou_base);
```

- `destino` (`param_1`): buffer de saída para a string numérica normalizada.
- `scanner` (`param_2`): estado do leitor; `+4` indica se há caractere atual válido, `+5` é o caractere atual.
- `fonte_ou_limite` (`param_3`): usado por `FUN_1008fb2e` para testar fim de entrada (inferência).
- `formato_ou_base` (`param_4`): controla dígitos válidos e separador decimal (inferência).

## Retorno
`local_8`: ajuste de expoente / quantidade de dígitos descartados ou compensados (pode ser negativo).

## Passo a passo
1. Obtém um objeto auxiliar via `FUN_1008f7a3(param_4, 0, 1)`; seu método na vtable `+4` retorna o separador decimal esperado.
2. Se não estiver no fim da entrada, consome sinal inicial `+` ou `-`, se houver.
3. Consome zeros à esquerda, comprimindo-os em um único `0` quando existirem.
4. Lê até 36 dígitos da parte inteira; dígitos excedentes incrementam `local_8`.
5. Se encontrar o separador decimal, escreve o ponto decimal normalizado obtido via `FUN_1009dd81`.
6. Se não houve dígitos antes do separador, consome zeros após o separador, decrementando `local_8`; garante ao menos um `0` se necessário.
7. Lê dígitos da parte fracionária, também limitando a 36 dígitos significativos.
8. Se houve dígitos, tenta ler expoente `e`/`E`, com sinal opcional, zeros à esquerda e até 8 dígitos.
9. Finaliza a string com `'\0'` e retorna `local_8`.

## Globais / estruturas (offsets)
- `scanner + 4`: flag de caractere atual disponível; `0` exige `Peek()`.
- `scanner + 5`: caractere atual.
- `piVar4 + 0`: ponteiro para vtable do objeto auxiliar.
- `vtable + 4`: método que retorna o separador decimal.
- `FUN_1009dd81()` retorna ponteiro para ponteiro; `*retorno` aponta para string cujo primeiro caractere é usado como ponto decimal normalizado.
- `local_c`: quantidade de dígitos significativos retidos, máximo `0x24` (36).
- `iVar6`: quantidade de dígitos do expoente retidos, máximo `8`.
- `bVar2`: indica se algum dígito válido foi lido.

## Chamadas importantes
- `FUN_1008f7a3(param_4, 0, 1)`: obtém objeto auxiliar de formato/separador.
- `FUN_1008fb2e(param_3)`: testa fim de entrada.
- `Peek()`: carrega próximo caractere no scanner.
- `FUN_1008f3aa()`: avança/consume o caractere atual.
- `FUN_1008fae4(char, param_4)`: valida se o caractere é dígito aceito.
- `FUN_1009dd81()`: obtém representação normalizada do ponto decimal.

## Pseudocódigo limpo
```c
int ParseNumeroLiteral(char *out, Scanner *sc, void *src, void *fmt)
{
    void **aux = FUN_1008f7a3(fmt, 0, 1);
    char (*getSep)(void) = (char (*)(void))aux[1]; // vtable + 4, inferência

    char *p = out;

    if (!FimEntrada(src)) {
        if (!sc->temChar) Peek();
        if (sc->ch == '+') {
            *p++ = '+';
            Avancar();
        } else {
            if (!sc->temChar) Peek();
            if (sc->ch == '-') {
                *p++ = '-';
                Avancar();
            }
        }
    }

    int temDigito = 0;
    if (!FimEntrada(src)) {
        while (1) {
            if (!sc->temChar) Peek();
            if (sc->ch != '0') break;
            temDigito = 1;
            Avancar();
        }
        if (temDigito) {
            *p++ = '0';
        }
    }

    int mantissa = 0;
    int ajuste = 0;

    while (1) {
        if (FimEntrada(src)) break;
        if (!sc->temChar) Peek();
        char c = sc->ch;
        *p = c;
        if (!DigitoValido(c, fmt)) break;
        if (mantissa < 36) {
            p++;
            mantissa++;
        } else {
            ajuste++;
        }
        temDigito = 1;
        Avancar();
    }

    if (!FimEntrada(src)) {
        if (!sc->temChar) Peek();
        if (sc->ch == getSep()) {
            void **dec = FUN_1009dd81();
            *p++ = *(char *)*dec;
            Avancar();
        }
    }

    if (mantissa == 0) {
        while (1) {
            if (FimEntrada(src)) break;
            if (!sc->temChar) Peek();
            if (sc->ch != '0') break;
            ajuste--;
            temDigito = 1;
            Avancar();
        }
        if (ajuste < 0) {
            *p++ = '0';
            ajuste++;
        }
    }

    while (1) {
        if (FimEntrada(src)) break;
        if (!sc->temChar) Peek();
        char c = sc->ch;
        *p = c;
        if (!DigitoValido(c, fmt)) break;
        if (mantissa < 36) {
            p++;
            mantissa++;
        }
        temDigito = 1;
        Avancar();
    }

    char *fim = p;

    if (temDigito) {
        if (!FimEntrada(src)) {
            if (!sc->temChar) Peek();
            if (sc->ch == 'e' || sc->ch == 'E') {
                *p++ = 'e';
                fim = p;
                Avancar();
                temDigito = 0;
                int exp = 0;

                if (!FimEntrada(src)) {
                    if (!sc->temChar) Peek();
                    if (sc->ch == '+') {
                        *fim = '+';
                    } else {
                        if (!sc->temChar) Peek();
                        if (sc->ch == '-') *fim = '-';
                    }
                    if (sc->ch == '+' || sc->ch == '-') {
                        fim = p + 1; // p já avançado? mantido conforme fluxo original
                        Avancar();
                    }
                }

                if (!FimEntrada(src)) {
                    while (1) {
                        if (!sc->temChar) Peek();
                        if (sc->ch != '0') break;
                        temDigito = 1;
                        Avancar();
                    }
                    if (temDigito) {
                        *fim++ = '0';
                    }
                }

                while (1) {
                    if (FimEntrada(src)) break;
                    if (!sc->temChar) Peek();
                    char c = sc->ch;
                    *fim = c;
                    if (!DigitoValido(c, fmt)) break;
                    if (exp < 8) {
                        fim++;
                        exp++;
                    }
                    temDigito = 1;
                    Avancar();
                }
            }
        }

        if (temDigito) {
            goto terminar;
        }
    }

    fim = out;

terminar:
    *fim = '\0';
    return ajuste;
}
```