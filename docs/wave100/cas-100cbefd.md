# Relatório de função decompilada

## Nome provável
`Buffer_ObterSegmentosCirculares` (inferência) — resolve um intervalo `[offset, offset+tamanho)` em um buffer circular e devolve até dois segmentos contíguos.

## Assinatura provável
```c
int Buffer_ObterSegmentosCirculares(
    int offset,          // param_1
    int tamanho,         // param_2
    int **saida_ptr1,    // param_3
    int **saida_ptr2,    // param_4
    int *saida_len1,     // param_5
    int *saida_len2      // param_6
);
```
Retorno: `1` se o intervalo for válido; `0` caso contrário.

## Parâmetros
- `param_1` (`offset`): posição inicial no buffer.
- `param_2` (`tamanho`): quantidade de bytes/elementos solicitada.
- `param_3`: ponteiro de saída para o início do primeiro segmento.
- `param_4`: ponteiro de saída para o início do segundo segmento, se houver quebra circular.
- `param_5`: ponteiro de saída para o tamanho do primeiro segmento.
- `param_6`: ponteiro de saída para o tamanho do segundo segmento.

## Globais usadas
- `DAT_10138974` (endereço `0x10138974`): inteiro usado como quantidade de blocos de 100 unidades; o tamanho total do buffer é `DAT_10138974 * 100` (inferência).
- `DAT_10138978` (endereço `0x10138978`): base do buffer, usada para calcular ponteiros de segmento (inferência).

## Passo a passo
1. Lê `iVar1 = DAT_10138974`.
2. Calcula `iVar3 = DAT_10138974 * 100`, o tamanho total do buffer.
3. Se `param_2` for maior que `iVar3`, limita `param_2` a `iVar3`.
4. Valida:
   - `param_1 < iVar3`;
   - `param_1 >= 0`;
   - `param_2 >= 0`.
5. Se inválido, zera todas as saídas e retorna `0`.
6. Se válido:
   - Se `param_1 + param_2` ultrapassa o fim do buffer:
     - primeiro segmento começa em `DAT_10138978 + param_1`;
     - tamanho do primeiro segmento é `iVar3 - param_1`;
     - segundo segmento começa em `DAT_10138978`;
     - tamanho do segundo segmento é `param_1 + param_2 - iVar3`.
   - Caso contrário:
     - único segmento começa em `DAT_10138978 + param_1`;
     - tamanho é `param_2`;
     - segundo segmento é nulo (`ptr2 = 0`, `len2 = 0`).
7. Retorna `1`.

## Chamadas importantes
Nenhuma chamada de função importante aparece no código; a rotina é aritmética/ponteiro apenas.

## Pseudocódigo limpo
```c
int Buffer_ObterSegmentosCirculares(
    int offset,
    int tamanho,
    void **ptr1,
    void **ptr2,
    int *len1,
    int *len2)
{
    int blocos = DAT_10138974;
    int total = blocos * 100;

    if (tamanho > total) {
        tamanho = total;
    }

    if (offset < 0 || offset >= total || tamanho < 0) {
        *ptr1 = NULL;
        *ptr2 = NULL;
        *len1 = 0;
        *len2 = 0;
        return 0;
    }

    if (offset + tamanho > total) {
        *ptr1 = (void *)(DAT_10138978 + offset);
        *len1 = total - offset;
        *ptr2 = (void *)DAT_10138978;
        *len2 = offset + tamanho - total;
    } else {
        *ptr1 = (void *)(DAT_10138978 + offset);
        *len1 = tamanho;
        *ptr2 = NULL;
        *len2 = 0;
    }

    return 1;
}
```