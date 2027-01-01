# Relatório de função decompilada

## Nome provável
`AppendRepeatedWideChar` / preenchimento de buffer com caractere repetido (inferência).

## Assinatura
```c
int __thiscall FUN_10093fdf(void *this, uint count, unsigned short value);
```

- `this` (`param_1`): objeto/buffer gerenciado.
- `count` (`param_2`): quantidade de unidades de 16 bits a preencher.
- `value` (`param_3`): valor de 16 bits a repetir.

## Estrutura inferida do objeto (`this`)
- `this + 4`: ponteiro para buffer de unidades de 16 bits (`unsigned short *`).
- `this + 8`: comprimento/posição atual no buffer (`int`).

## Global/constante observada
- `DAT_10101168`: limite/capacidade global usada para verificar espaço restante (inferência: capacidade máxima ou limite de alocação).

## Passo a passo
1. Calcula o espaço restante como `DAT_10101168 - this->length`.
2. Se o espaço restante for menor ou igual a `count`, chama `FUN_1008cc67()` (inferência: garante/expandir capacidade).
3. Se `count != 0`:
   1. Calcula o novo comprimento: `newLength = count + this->length`.
   2. Chama `FUN_1009465a(newLength, 0)`; se retornar falso/zero, não altera o buffer.
   3. Se retornar verdadeiro:
      - Obtém ponteiro de escrita em `buffer + this->length * 2` bytes.
      - Preenche `count / 2` pares de unidades com `value` usando escrita de 32 bits (`value | (value << 16)`).
      - Se `count` for ímpar, escreve uma unidade final de 16 bits.
      - Atualiza `this->length = newLength`.
      - Escreve terminador nulo de 16 bits em `buffer[newLength]`.
4. Retorna `this`.

## Chamadas importantes
- `FUN_1008cc67()`: provavelmente garante capacidade suficiente antes da escrita (inferência).
- `FUN_1009465a(newLength, 0)`: provavelmente valida/aloca/redimensiona para o novo comprimento; retorno indica sucesso (inferência).

## Pseudocódigo limpo
```c
int AppendRepeatedWideChar(void *self, uint count, unsigned short value)
{
    if ((uint)(GLOBAL_LIMIT - self->length) <= count) {
        EnsureCapacity(); // inferência
    }

    if (count != 0) {
        int newLength = count + self->length;

        if (ResizeOrValidate(newLength, 0)) { // inferência
            unsigned short *dst = (unsigned short *)((char *)self->buffer + self->length * 2);

            for (uint pairs = count >> 1; pairs != 0; pairs--) {
                *(uint *)dst = ((uint)value << 16) | value;
                dst += 2;
            }

            for (uint remainder = count & 1; remainder != 0; remainder--) {
                *dst = value;
                dst = (unsigned short *)((char *)dst + 2);
            }

            self->length = newLength;
            self->buffer[newLength] = 0;
        }
    }

    return (int)self;
}
```