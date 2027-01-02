# Relatório de função decompilada

## Nome provável
`FUN_1005dfb0` — provável rotina de cópia/atribuição de campos de uma estrutura pequena (inferência), possivelmente construtor ou setter de objeto/struct.

## Assinatura observada
```c
void __thiscall FUN_1005dfb0(undefined4 *param_1, undefined4 *param_2, undefined1 *param_3)
```

## Parâmetros
- `param_1`: ponteiro para o objeto/estrutura de destino (`this` provável, inferência).
- `param_2`: ponteiro para fonte de um valor de 4 bytes.
- `param_3`: ponteiro para fonte de um valor de 1 byte.

## Passo a passo
1. Copia o valor de 4 bytes apontado por `param_2` para o offset `0` do objeto apontado por `param_1`.
2. Copia o byte apontado por `param_3` para o offset `4` do objeto apontado por `param_1`.
3. Retorna sem valor.

## Globais / estruturas (offsets observados)
- Offset `0` da estrutura de destino: campo de 4 bytes, tipo desconhecido (`undefined4`), possivelmente `int`, `float` ou ponteiro (inferência).
- Offset `4` da estrutura de destino: campo de 1 byte, tipo desconhecido (`undefined1`), possivelmente `bool`, `char` ou enum pequeno (inferência).
- Nenhuma global explícita é acessada na função.

## Chamadas importantes
- Nenhuma chamada de função é realizada.

## Pseudocódigo limpo
```c
void FUN_1005dfb0(void *dest, const void *src_dword, const unsigned char *src_byte)
{
    *(unsigned int *)dest = *(const unsigned int *)src_dword;
    *((unsigned char *)dest + 4) = *src_byte;
}
```