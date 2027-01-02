# Relatório de função decompilada

## Nome provável
`FUN_100a7cff` — provável acessor/leitor de campo em offset `0x0E` de uma estrutura interna (inferência).

## Parâmetros
- `param_1`: `int *` — ponteiro para uma estrutura/wrapper cujo primeiro campo (offset `0x00`) contém um ponteiro para outra estrutura interna (inferência).

## Passo a passo
1. Lê o valor apontado por `param_1`, interpretando-o como ponteiro para uma estrutura interna.
2. Soma `0x0E` (14 decimal) a esse ponteiro.
3. Lê 4 bytes (`undefined4`) no endereço resultante.
4. Retorna esse valor.

## Globais / estruturas (offsets)
- Offset `0x00` em `*param_1`: ponteiro para estrutura interna (inferência).
- Offset `0x0E` na estrutura interna: campo de 4 bytes lido e retornado (inferência).
- O offset `0x0E` não é múltiplo de 4; pode indicar estrutura empacotada, campo não alinhado ou leitura em buffer (inferência).

## Chamadas importantes
- Nenhuma chamada de função identificada.

## Pseudocódigo limpo
```c
uint32_t FUN_100a7cff(int *param_1)
{
    void *inner = (void *)*param_1;
    return *(uint32_t *)((char *)inner + 0x0E);
}
```