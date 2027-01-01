# Relatório de função decompilada

## Nome provável (inferência)
`EmitirOpcode89` / rotina de escrita de sequência de 3 bytes em buffer de código, possivelmente emissão de instrução x86 `0x89` com byte ModR/M e byte adicional.

## Assinatura observada
```c
void __thiscall FUN_1002f2ce(int *param_1, int param_2, int param_3, byte param_4)
```

- `param_1`: ponteiro para estrutura/objeto de buffer de escrita.
- `param_2`: valor usado no campo baixo do byte ModR/M (inferência: r/m ou registrador destino).
- `param_3`: valor escrito como terceiro byte, exceto no caso especial em que é forçado a `0`.
- `param_4`: valor usado no campo de registrador do byte ModR/M.

## Comportamento passo a passo
1. Verifica se `param_3 == 0` e `param_2 != 5`.
2. Se verdadeiro:
   - Se o buffer base `*param_1` não for nulo, escreve `0x89` na posição atual.
   - Avança o cursor `param_1[1]`.
   - Se o buffer base não for nulo, escreve `(param_4 << 3) | param_2` como byte.
   - Avança o cursor.
   - Se o buffer base não for nulo, escreve `0`.
3. Caso contrário:
   - Se o buffer base não for nulo, escreve `0x89`.
   - Avança o cursor.
   - Se o buffer base não for nulo, escreve `((param_4 | 8) << 3) | param_2` como byte.
   - Avança o cursor.
   - Se o buffer base não for nulo, escreve `param_3` como caractere/byte.
4. Avança o cursor mais uma vez.
5. Retorna.

## Estrutura/objeto inferido
`param_1` aponta para estrutura com pelo menos dois campos inteiros:

- `param_1[0]` (`*param_1`): ponteiro base do buffer de destino. Se for `0`, as escritas são ignoradas, mas o cursor ainda avança.
- `param_1[1]`: cursor/offset atual de escrita no buffer.

Offsets observados:
- offset `0`: ponteiro base do buffer.
- offset `4` em bytes, equivalente a `param_1[1]`: cursor de escrita.

## Globais
Nenhuma global diretamente referenciada no código decompilado.

## Chamadas importantes
Nenhuma chamada de função observada.

## Pseudocódigo limpo
```c
void EmitirOpcode89(int *buffer, int param2, int param3, unsigned char param4)
{
    if (param3 == 0 && param2 != 5) {
        if (buffer->base != NULL) {
            buffer->base[buffer->cursor] = 0x89;
        }
        buffer->cursor++;

        if (buffer->base != NULL) {
            buffer->base[buffer->cursor] = (unsigned char)((param4 << 3) | param2);
        }
        buffer->cursor++;

        if (buffer->base != NULL) {
            buffer->base[buffer->cursor] = 0;
        }
    } else {
        if (buffer->base != NULL) {
            buffer->base[buffer->cursor] = 0x89;
        }
        buffer->cursor++;

        if (buffer->base != NULL) {
            buffer->base[buffer->cursor] = (unsigned char)(((param4 | 8) << 3) | param2);
        }
        buffer->cursor++;

        if (buffer->base != NULL) {
            buffer->base[buffer->cursor] = (char)param3;
        }
    }

    buffer->cursor++;
}
```

## Observações
- A função sempre avança o cursor em 3 posições, independentemente de o buffer base ser nulo.
- O valor `0x89` e a composição `(registrador << 3) | operando` sugerem codificação de byte ModR/M (inferência), mas o código não confirma explicitamente tratar-se de instrução x86.
- O caso especial `param_3 == 0 && param_2 != 5` força o terceiro byte a `0` e não aplica `param_4 | 8` (inferência: variação de modo de endereçamento ou registrador).