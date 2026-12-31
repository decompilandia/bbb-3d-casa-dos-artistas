# Relatório de tradução — `FUN_1006eb7f`

## Nome provável
`ParseNumber` / `LeNumeroLiteral` (**inferência**): lê um literal numérico de um fluxo/lexer, normaliza sinal/base/dígitos em um buffer de saída e retorna a base efetiva.

## Parâmetros inferidos (pilha, via `unaff_EBP`)
| Posição | Tipo provável | Papel |
|---|---|---|
| `EBP+0x08` | `char *dest` | Buffer de saída para os caracteres do número |
| `EBP+0x0C` | `struct Lexer *lex` | Estado do lexer/token atual |
| `EBP+0x10` | `void *ctx` / stream auxiliar | Usado em `FUN_10071fb3` para teste de fim/estado |
| `EBP+0x14` | `uint flagsBase` | Flags de base (`0x400`, `0x800`, `0xe00`) e base resultante |
| `EBP+0x18` | `void **fonte` / handle | Passado a `FUN_1007149a(..., 0, 1)` para obter o fluxo |

Retorno: `undefined4`, observado como base efetiva (`8`, `10` ou `16`) em `EBP+0x14`.

## Estruturas e offsets observados

### Lexer/token (`iVar1 = *(EBP+0x0C)`)
- `+0x04`: `char` — flag “precisa Peek” (se `0`, chama `Peek()`)
- `+0x06`: `short` — caractere/token atual

### Locais importantes
- `EBP-0x38`: estrutura local inicializada por `FUN_10070b60`
- `EBP-0x34`: ponteiro para array auxiliar de contagem/estado; se `NULL`, usa `DAT_100d1424`
- `EBP-0x28`: cópia de byte de `EBP+0x13` (**inferência**: configuração de dígito/separador)
- `EBP-0x24`, `EBP-0x20`: ponteiro e limite/tamanho do array auxiliar de contagem
- `EBP-0x18`: valor retornado por método de vtable `+8` do fluxo; usado como separador esperado
- `EBP-0x14`: quantidade de dígitos válidos para `memchr` (`8`, `10` ou `22`)
- `EBP-0x10`: ponteiro atual de escrita em `dest`
- `EBP-0x0F`: flag “já escreveu dígito não-zero” (**inferência**)
- `EBP-0x1B`: flag “houve dígito válido / número presente”
- `EBP-0x04`: estado/flag local

### Constantes
- `FUN_1006c9bd(0x30)`: código associado a `'0'`
- `FUN_1006c9bd(0x2b)`: código associado a `'+'`
- `FUN_1006c9bd(0x2d)`: código associado a `'-'`
- `FUN_1006c9bd(0x78)` / `0x58`: códigos associados a `'x'` / `'X'`
- String `s_0123456789abcdefABCDEF` em `0x100d1f4c`: alfabeto de dígitos, usada com `memchr`
- `DAT_100d1424`: fallback de string vazia/zero (**inferência**)

## Passo a passo

1. Inicializa contexto com `FUN_1007622c`.
2. Obtém código de `'0'` em `sVar4`.
3. Abre/obtém fluxo via `FUN_1007149a(*(EBP+0x18), 0, 1)`.
4. Inicializa estrutura local em `EBP-0x38`.
5. Chama método de vtable `+8` do fluxo e guarda resultado em `EBP-0x18`.
6. Define `dest` inicial e ponteiro de escrita.
7. Se não for fim (`FUN_10071fb3(ctx) == 0`), tenta sinal opcional:
   - `'+'` ou `'-'` no início, escrevendo o sinal em `dest`.
8. Converte flags de base:
   - `0x400` → base `8`
   - `0x800` → base `16`
   - caso contrário → `10` se houver bits relevantes, senão `0` (**inferência**: `0` = auto)
9. Se não for fim, trata prefixo `0`:
   - Se próximo token for `'0'`, marca prefixo hexadecimal/octal.
   - Se seguir `x`/`X`, força base `16`, desde que base seja `0` ou `16`.
   - Caso contrário, se base for `0`, usa base `10`.
10. Define `_MaxCount`:
    - base `8` → `8`
    - base `10` → `10`
    - base `16` → `22` (tamanho do alfabeto `0-9a-fA-F`)
11. Entra em loop de leitura de dígitos:
    - Converte token atual com `FUN_1006c74f`.
    - Escreve o caractere convertido no buffer.
    - Valida com `memchr` no alfabeto de dígitos.
    - Se inválido:
      - Verifica contagem auxiliar; se permitido, consome separador esperado (`EBP-0x18`) e incrementa `uVar8`.
      - Caso contrário, encerra.
    - Se válido:
      - Avança ponteiro de saída, salvo limite `dest+31` (**inferência**).
      - Marca que houve dígito.
      - Atualiza contagem auxiliar, com saturação em `0x7f`.
12. Após o loop, ajusta contagem final:
    - Se houve dígitos, verifica se a contagem no nível atual é `< 1`; se sim, desmarca número; senão incrementa `uVar8`.
13. Se número marcado, executa rotina de normalização/rounding usando array auxiliar:
    - Percorre posições de contagem.
    - Pode desmarcar número se inconsistência for detectada.
    - Se permanecer marcado, garante pelo menos um `'0'` no buffer quando nenhum dígito foi escrito.
14. Finaliza string com `'\0'`.
15. Restaura estado com `FUN_10001fd7(1)` duas vezes.
16. Retorna base efetiva em `EBP+0x14`.

## Chamadas importantes
- `FUN_1007622c` — prólogo/setup (**inferência**)
- `FUN_1006c9bd` — mapeamento de códigos de caracteres
- `FUN_1007149a` — obtenção do fluxo
- `FUN_10070b60` — inicialização de estrutura local
- método de vtable `+8` — leitura/peek inicial do fluxo
- `FUN_10071fb3` — teste de fim/estado do contexto
- `Peek` — recarrega token quando necessário
- `FUN_10070ad3` — avança lexer
- `FUN_1006c74f` — conversão de token para dígito
- `memchr` — validação de dígito na base
- `FUN_10001fab`, `FUN_10001e02`, `FUN_10001fd7`, `FUN_1000644c` — manipulação de estado/contadores/flags

## Pseudocódigo limpo

```c
int ParseNumber(char *dest, Lexer *lex,void *ctx,uint flagsBase,void **src)
{
    int base;
    char *out = dest;
    int *streamObj = FUN_1007149a(*src, 0, 1);
    int *vtable = *streamObj;
    void *initial = ((void *(*)())vtable[2])();   /* método +8 */
    int separator = (int)initial;                 /* inferência */

    FUN_10070b60(&localState);

    if (!FUN_10071fb3(ctx)) {
        if (lex->needPeek == 0) Peek();
        if (lex->current == code('+')) {
            *out++ = '+';
        } else if (lex->current == code('-')) {
            *out++ = '-';
        }
        /* avança lexer */
    }

    /* flags -> base */
    uint bits = flagsBase & 0xE00;
    if (bits == 0x400) base = 8;
    else if (bits == 0x800) base = 16;
    else base = (bits != 0) ? 10 : 0;

    hasDigit = 0;
    prefixZero = 0;

    if (!FUN_10071fb3(ctx)) {
        if (lex->needPeek == 0) Peek();
        if (lex->current == code('0')) {
            prefixZero = 1;
            advance();
            if (!FUN_10071fb3(ctx)) {
                if (lex->needPeek == 0) Peek();
                if (lex->current == code('x') || lex->current == code('X')) {
                    if (base == 0 || base == 16) {
                        prefixZero = 0;
                        base = 16;
                        advance();
                    }
                }
            }
            if (base == 0) base = 10;
        }
    }

    int maxDigits = (base == 8) ? 8 :
                    (base == 10) ? 10 : 22;

    uint count = 0;
    int wroteNonZero = 0;

    FUN_10001fd7(0);
    FUN_1000644c(1, prefixZero != 0);

    if (!FUN_10071fb3(ctx)) {
        do {
            if (lex->needPeek == 0) Peek();
            char digit = FUN_1006c74f(lex->current);
            *out = digit;

            if (memchr("0123456789abcdefABCDEF", digit, maxDigits) == NULL) {
                /* dígito inválido: pode ser separador */
                char *aux = getAuxPtr(count); /* inferência */
                if (*aux == 0 || separator == 0) break;
                if (lex->needPeek == 0) Peek();
                if (lex->current != separator) break;
                FUN_10001e02(1, 0);
                count++;
            } else {
                if (wroteNonZero || *out != '0') {
                    if ((uint)out < (uint)dest + 0x1F) {
                        out++;
                        wroteNonZero = 1;
                    }
                }
                hasDigit = 1;
                char *aux = getAuxPtr(count); /* inferência */
                if (*aux != 0x7F) (*aux)++;
            }

            advance();
        } while (!FUN_10071fb3(ctx));

        if (count != 0) {
            char *aux = getAuxPtr(count); /* inferência */
            if (*aux < 1) hasDigit = 0;
            else count++;
        }
    }

    char *auxBase = (auxArray == NULL) ? DAT_100d1424 : auxArray; /* inferência */

    if (hasDigit) {
        /* normalização/rounding com contagens auxiliares */
        while (count != 0 && *auxBase != 0x7F) {
            uint pos = count - 1;
            if (pos == 0) {
                /* compara contagens */
                if (auxBase[0] < auxArray[0]) { /* inferência */
                    hasDigit = 0;
                    break;
                }
                if (auxBase[1] > 0) auxBase++;
            } else {
                char *auxPos = getAuxPtr(pos); /* inferência */
                if (*auxBase == *auxPos) {
                    /* repete comparação */
                } else {
                    hasDigit = 0;
                    break;
                }
            }
            count -= 2;
        }

        if (hasDigit) {
            if (!wroteNonZero) {
                *out = '0';
                out++;
            }
        }
    }

    if (!hasDigit) out = dest;

    *out = '\0';

    FUN_10001fd7(1);
    FUN_10001fd7(1);

    return base; /* EBP+0x14 */
}
```

> Observação: partes do pseudocódigo marcadas como **inferência** representam interpretação do fluxo decompilado; offsets e nomes de campos não foram confirmados por símbolos originais.