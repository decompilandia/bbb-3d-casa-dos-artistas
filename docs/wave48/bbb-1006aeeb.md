# Relatório de tradução — `FUN_1006aeeb`

## Nome provável (inferência)
Função auxiliar de formatação de valor inteiro em um stream de saída, com preenchimento (`fill`) e alinhamento conforme flags de formatação. Provável helper de `std::num_put`/`ostream` ou equivalente da biblioteca padrão C++.

## Parâmetros
- `param_1`: ponteiro para estrutura/iterador de saída de 2 palavras (`undefined4[2]`), onde o iterador resultante é gravado.
- `param_2`, `param_3`: estado inicial do `std::ostreambuf_iterator<char>` (inferência: ponteiro para streambuf + estado de falha/controle).
- `param_4`: ponteiro para objeto de estado de formatação (inferência: `ios_base` ou estrutura equivalente).
- `param_5`: caractere de preenchimento (`fill`).
- `param_6`: valor a ser formatado (inferência: inteiro).

## Passo a passo
1. Formata `param_6` em `local_50` usando a string de formato em `DAT_100d1f48`; `iVar1` recebe o tamanho retornado.
2. Lê a largura em `param_4 + 0x14`.
3. Se a largura for menor que 1 ou não maior que o tamanho formatado, zera a largura; caso contrário, subtrai o tamanho formatado.
4. Copia o estado do iterador para `local_c`/`local_8`.
5. Se `(flags & 0x1c0) != 0x40` (inferência: alinhamento não é `left`), emite o caractere de preenchimento `iVar2` vezes antes do valor, zera `iVar2` e atualiza o estado do iterador.
6. Emite os caracteres formatados de `local_50`.
7. Zera a largura em `param_4 + 0x14`.
8. Emite o caractere de preenchimento `iVar2` vezes após o valor (relevante no caso de alinhamento à esquerda, onde `iVar2` não foi zerado antes).
9. Grava o estado final do iterador em `param_1[0]` e `param_1[1]`.

## Globais / estruturas / offsets
- `DAT_100d1f48`: string de formato usada por `FUN_1007ab53` (inferência: provavelmente `"%d"` ou equivalente).
- `param_4 + 0x0c`: flags de formatação (`uint`), máscara `0x1c0` usada para `adjustfield`; valor `0x40` interpretado como alinhamento à esquerda (inferência).
- `param_4 + 0x14`: largura de campo (`int`), zerada ao final.
- `local_50[68]`: buffer temporário para o valor formatado.
- `local_c`, `local_8`: cópia temporária do estado do iterador de saída.

## Chamadas importantes
- `FUN_1007ab53`: formatação do valor em buffer (inferência: equivalente a `sprintf`/`snprintf`).
- `std::ostreambuf_iterator<char,...>::operator=`: grava um caractere no streambuf e avança o iterador.

## Pseudocódigo limpo
```cpp
void format_integer_to_stream(
    undefined4 *out_iter,
    undefined4 iter_a,
    undefined4 iter_b,
    int fmt_state,
    char fill,
    int value)
{
    char buf[68];
    int len = format_value(buf, FMT_STRING, value); // FUN_1007ab53

    int width = *(int *)(fmt_state + 0x14);
    if (width < 1 || width <= len) {
        width = 0;
    } else {
        width -= len;
    }

    undefined4 cur_a = iter_a;
    undefined4 cur_b = iter_b;

    // Se não for alinhamento à esquerda, preenche antes do valor.
    if ((*(uint *)(fmt_state + 0x0c) & 0x1c0) != 0x40) {
        for (int i = 0; i < width; ++i) {
            ostreambuf_iterator_assign(&cur_a, fill); // operator=
        }
        width = 0;
        iter_a = cur_a;
        iter_b = cur_b;
    }

    cur_a = iter_a;
    cur_b = iter_b;

    // Emite o valor formatado.
    for (int i = 0; i < len; ++i) {
        ostreambuf_iterator_assign(&cur_a, buf[i]); // operator=
    }

    *(int *)(fmt_state + 0x14) = 0;

    iter_a = cur_a;
    iter_b = cur_b;

    // Preenchimento final, usado principalmente no alinhamento à esquerda.
    for (int i = 0; i < width; ++i) {
        ostreambuf_iterator_assign(&iter_a, fill); // operator=
    }

    out_iter[0] = iter_a;
    out_iter[1] = iter_b;
}
```