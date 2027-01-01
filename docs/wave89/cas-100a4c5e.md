# Relatório de função `FUN_100a4c5e`

## Nome provável
Rotina de **arredondamento e normalização de dígitos decimais** de uma representação numérica (inferência).

## Assinatura observada
```c
void FUN_100a4c5e(char *param_1, int param_2, int param_3)
```

Interpretação provável:
- `param_1`: buffer de saída para os dígitos.
- `param_2`: quantidade de dígitos a copiar da fonte.
- `param_3`: ponteiro para uma estrutura/estado numérico.

## Estrutura acessada em `param_3`
Offsets observados no código:

| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x04` | `int` | expoente; incrementado quando ocorre carry para o dígito líder |
| `+0x0c` | `char *` | ponteiro para a string de dígitos fonte |

## Passo a passo
1. Salva `param_1` em `pcVar1`.
2. Obtém a fonte de dígitos em `pcVar4 = *(char **)(param_3 + 0x0c)`.
3. Define `_Str = param_1 + 1`.
4. Escreve `'0'` em `*param_1`.
5. Se `param_2 > 0`:
   - copia `param_2` caracteres da fonte para `param_1 + 1`;
   - se a fonte terminar (`'\0'`), usa `'0'`;
   - caso contrário, avança o ponteiro da fonte;
   - zera `param_2` localmente.
6. Termina a string resultante com `'\0'`.
7. Se `param_2 >= 0` após o processamento acima e o próximo caractere da fonte for maior que `'4'`:
   - arredonda para cima;
   - percorre os dígitos de trás para frente;
   - troca `'9'` por `'0'` com carry;
   - incrementa o primeiro dígito não-`'9'`.
8. Se o primeiro caractere do buffer for `'1'`:
   - incrementa `*(int *)(param_3 + 0x04)`.
9. Caso contrário:
   - calcula `strlen(param_1 + 1)`;
   - chama `FUN_1009a1d0(param_1, param_1 + 1, tamanho + 1)`, provavelmente para remover o zero líder deslocando a string (inferência).

## Chamadas importantes
- `_strlen`: mede os dígitos após o zero líder.
- `FUN_1009a1d0`: função auxiliar de cópia/deslocamento de memória ou string (inferência), usada para remover o zero inicial quando não houve carry.

## Observações
- A função parece produzir um mantissa normalizada: se houver carry, o líder vira `'1'` e o expoente é incrementado; caso contrário, o zero líder é removido.
- O parâmetro `param_2` é sobrescrito durante a cópia; a condição de arredondamento depende do valor resultante, portanto arredondamento ocorre quando o valor original era não negativo (inferência).
- Não há globais adicionais identificadas além das chamadas auxiliares.

## Pseudocódigo limpo
```c
void RoundNormalizeDigits(char *out, int count, NumericState *ctx)
{
    char *src = ctx->digits;          // offset +0x0c
    char *p = out + 1;

    *out = '0';

    if (count > 0) {
        int remaining = count;
        do {
            char c = *src;
            if (c == '\0') {
                c = '0';
            } else {
                src++;
            }
            *p++ = c;
            remaining--;
        } while (remaining != 0);
    }

    *p = '\0';

    /* count foi zerado se era > 0; original negativo impede arredondamento */
    if (count >= 0 && *src > '4') {
        do {
            p--;
            if (*p != '9') {
                break;
            }
            *p = '0';
        } while (1);

        *p += 1;
    }

    if (*out == '1') {
        ctx->exponent++;              // offset +0x04
    } else {
        size_t n = strlen(out + 1);
        FUN_1009a1d0(out, out + 1, n + 1); // provável memmove/strcpy
    }
}
```