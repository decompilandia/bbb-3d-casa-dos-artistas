# FUN_100cb19f — provável engine de entrada formatada (`_input` / scanf)

## Metadados
- Endereço: `0x100cb19f`
- Assinatura decompilada: `int FUN_100cb19f(undefined4 param_1, byte *param_2, undefined4 *param_3)`
- Tipo provável: leitor formatado de fluxo (estilo MSVC `_input`), usado por `scanf`/`fscanf`/`sscanf`.

## Assinatura provável
```c
int _input(void *stream, const unsigned char *format, va_list *args);
```

- `param_1`: fluxo de entrada / handle de arquivo (opaco para esta função).
- `param_2`: string de formato (`byte *`).
- `param_3`: ponteiro para lista de argumentos variádicos (`va_list`/`undefined4 *`).
- Retorno: número de atribuições realizadas; `-1` se EOF/impossibilidade imediata de leitura (inferido).

## Comportamento geral
A função percorre a string de formato e consome caracteres do fluxo de entrada:
1. Espaços no formato fazem pular espaços no fluxo.
2. Caracteres literais no formato devem casar exatamente com o próximo caractere de entrada.
3. Sequências `%...` disparam conversões:
   - parse de flags/modificadores (`*`, largura, `h`, `l`, `L`, `w`, `I64`);
   - leitura do valor conforme o especificador;
   - armazenamento no argumento correspondente, salvo `*` (supressão);
   - incremento do contador de atribuições.
4. `%n` armazena a quantidade de caracteres já consumidos.

## Passo a passo (alto nível)
1. Inicializa `local_38 = 0` (atribuições), `local_8 = 0` (caracteres consumidos), `local_19 = 0`.
2. Lê `bVar1 = *param_2`.
3. Loop principal enquanto `bVar1 != 0`:
   - Se `bVar1` for espaço:
     - decrementa `local_8` como compensação;
     - chama `FUN_100cbc2c(&local_8, param_1, ...)` para saltar espaços da entrada;
     - devolve o caractere lido com `FUN_100cbc15`;
     - avança `param_2` pelos espaços consecutivos do formato.
   - Se `*param_2 == '%'`:
     - zera estado da conversão (`local_39`, `local_1c`, largura, flags, etc.);
     - parseia modificadores até encontrar o especificador;
     - se não houver `*`, obtém destino: `local_30 = *param_3; param_3++`;
     - lê o próximo dado conforme o especificador;
     - em caso de falha/vazio, devolve caractere e encerra.
   - Caso contrário:
     - lê um caractere da entrada;
     - se não casar com o literal do formato, devolve e encerra;
     - avança formato.
4. Ao EOF (`local_18 == 0xffffffff`) sem atribuições e sem leitura prévia, retorna `-1`.
5. Retorna `local_38`.

## Conversões observadas (inferidas)
- Inteiros: `d`, `i`, `o`, `u`, `x`/`X` — com sinal opcional, largura, base.
- Ponto flutuante: `e`, `f`, `g`, `a` — acumula string temporária em `local_1c8`/`local_1c7` e converte via ponteiro em `PTR___fptrap_100e5788`.
- Caractere: `c`, `C`.
- String: `s`, `S`.
- Scanset: `[...]` (normalizado internamente como `0x7b` após `| 0x20`).
- Contador: `n`.
- Literal `%`: tratado por comparação direta quando aparece como `%%`.

## Globais e estruturas relevantes
- `DAT_100e5490`: modo de classificação de caracteres; se `< 2`, usa tabela estática; caso contrário usa `FUN_1007af3a`.
- `PTR_DAT_100e549c`: tabela ctype; acesso `(byte)PTR_DAT_100e549c[ch * 2]`; bits observados:
  - `& 8`: espaço;
  - `& 4`: dígito.
- `DAT_100e5494`: caractere de ponto decimal/radix usado na leitura de floats.
- `PTR___fptrap_100e5788`: ponteiro de função usado para converter a string numérica em ponto flutuante.
- `DAT_100fa678`: tabela/conjunto padrão usado em conversões de string/scanset (inferido).
- `local_68[32]`: bitmask de 256 bits para scanset.
- `local_8`: contador de caracteres consumidos; base para `%n`.
- `local_10`: largura máxima da conversão.
- `local_18`: caractere atual da entrada.
- `local_20`: quantidade de caracteres acumulados no token.
- `local_24`: flag indicando largura explícita.
- `local_30`: ponteiro de destino obtido de `*param_3`.
- `local_34`: ponteiro auxiliar em casos de `I64` (inferido).
- `local_38`: número de atribuições.
- `local_39`: flag de inversão do scanset (`^`).
- `local_40`: especificador normalizado (`tolower` via `| 0x20`).
- `local_48`: ponteiro salvo para manipulação de argumentos.
- `local_1c8` / `local_1c7[351]`: buffer temporário para número em ponto flutuante.

## Chamadas importantes
- `FUN_100cbbfb(param_1)`: lê próximo caractere do fluxo; o código ajusta manualmente `local_8`.
- `FUN_100cbc15(ch, param_1)` / `FUN_100cbc15(valor)`: devolve caractere ao fluxo (`ungetc`).
- `FUN_100cbc2c(&local_8, param_1, ...)`: lê/salta espaços e retorna o próximo caractere relevante; atualiza o contador via ponteiro.
- `FUN_10076743(ch)`: provável teste de espaço (`isspace`).
- `FUN_1007af3a(ch, mask)`: classificação de caractere via CRT quando `DAT_100e5490 >= 2`.
- `FUN_100cbbfb` + loops: leitura manual de dígitos, sinais e expoentes.
- `(*(code *)PTR___fptrap_100e5788)(...)`: conversão final de string para float.

## Pseudocódigo limpo
```c
int input_engine(stream, format, args)
{
    int assigned = 0;
    int consumed = 0;
    int ch = 0;
    const unsigned char *fmt = format;

    while (*fmt != 0) {
        if (is_space(*fmt)) {
            while (is_space(*fmt)) fmt++;
            consumed--;                      // compensação do helper
            ch = read_nonspace(&consumed, stream);
            ungetc(ch, stream);
        }
        else if (*fmt != '%') {
            ch = getc(stream);
            consumed++;
            if (ch != *fmt) {
                ungetc(ch, stream);
                consumed--;
                break;
            }
            fmt++;
        }
        else {
            fmt++;                           // '%'
            int suppress = 0;
            int width = 0;
            int width_given = 0;
            int length = 0;                  // h/l/L/w/I64
            int scanset_invert = 0;
            unsigned char spec;

            /* parse de flags/modificadores */
            if (*fmt == '*') { suppress = 1; fmt++; }
            while (isdigit(*fmt)) { width = width*10 + (*fmt-'0'); width_given = 1; fmt++; }
            /* h, l, L, w, I64 ... */
            spec = *fmt | 0x20;
            fmt++;

            if (spec != 'n' && !suppress)
                dest = *args++;

            if (spec == 'n') {
                if (!suppress) *dest = consumed;
                continue;
            }

            if (spec == 'c' || spec == 's' || spec == '[') {
                /* leitura direta, sem saltar espaços para %c; %s/%[ pulam espaços */
            } else {
                ch = read_nonspace(&consumed, stream);
            }

            if (width_given && width == 0) {
                ungetc(ch, stream);
                consumed--;
                break;
            }

            switch (spec) {
                case 'd': case 'i': case 'o': case 'u':
                case 'x': /* 'x'/'X' */
                    /* parseia sinal, dígitos e base; armazena se válido */
                    if (parsed) assigned++;
                    break;

                case 'e': case 'f': case 'g': case 'a':
                    /* acumula token em buffer temporário */
                    /* converte via PTR___fptrap_... */
                    if (parsed) assigned++;
                    break;

                case 'c':
                    /* lê width caracteres (default 1) */
                    assigned += (suppress ? 0 : 1);
                    break;

                case 's':
                    /* lê até espaço ou largura */
                    if (any_char) assigned += (suppress ? 0 : 1);
                    break;

                case '[': /* scanset */
                    /* monta bitmask local_68[32] */
                    /* lê caracteres pertencentes/ausentes do conjunto */
                    if (any_char) assigned += (suppress ? 0 : 1);
                    break;

                default:
                    /* literal, ex.: %% */
                    if (ch != spec) { ungetc(ch, stream); break_outer = 1; }
                    break;
            }

            if (conversion_failed) {
                ungetc(ch, stream);
                consumed--;
                break;
            }
        }
    }

    if (ch == EOF && assigned == 0)
        assigned = -1;

    return assigned;
}
```

## Inferências e limitações
- Os nomes `stream`, `_input`, `read_nonspace`, `is_space` são inferidos; o decompilado não fornece símbolos.
- A função está truncada no trecho final; a reconstrução da cauda assume o comportamento padrão da rotina.
- `param_1` é tratado como fluxo opaco; não foi possível identificar a estrutura `FILE` usada.
- Alguns ramos de modificadores (`I64`, `w`, `L`) foram resumidos porque o trecho completo não está disponível.