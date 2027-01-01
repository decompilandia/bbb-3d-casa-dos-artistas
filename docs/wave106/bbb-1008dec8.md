# Relatório de tradução

## Nome provável
`ComputeWrappedSegments` (inferência): calcula segmentos de um intervalo que pode ultrapassar o fim de um buffer circular/linear, retornando ponteiros/offsets e tamanhos dos pedaços.

## Parâmetros
- `param_1`: ponteiro para estrutura/objeto que contém tamanho base, flags e offset base.
- `param_2`: posição inicial do intervalo.
- `param_3`: quantidade/tamanho do intervalo.
- `param_4`: saída com offset/ponteiro do primeiro segmento.
- `param_5`: saída com offset/ponteiro do segundo segmento, ou `0` se não houver quebra.
- `param_6`: saída com tamanho do primeiro segmento.
- `param_7`: saída com tamanho do segundo segmento, ou `0` se não houver quebra.

## Passo a passo
1. Lê o tamanho base em `param_1 + 0x10c`.
2. Se a flag `0x10` estiver ativa em `param_1 + 0x13c`, dobra o tamanho.
3. Se a flag `0x40` estiver ativa em `param_1 + 0x13c`, dobra novamente o tamanho.
4. Reduz `param_2` módulo esse tamanho final.
5. Se `param_2 + param_3` ultrapassar o tamanho:
   - primeiro segmento começa em `param_1 + 0x161 + param_2`;
   - segundo segmento começa em `param_1 + 0x161`;
   - primeiro tamanho é `tamanho - param_2`;
   - segundo tamanho é `param_2 - tamanho + param_3`.
6. Caso contrário:
   - único segmento começa em `param_1 + 0x161 + param_2`;
   - segundo offset é `0`;
   - tamanho é `param_3`;
   - segundo tamanho é `0`.
7. Retorna `1`.

## Globais/estruturas (offsets)
- `+0x10c`: tamanho base do buffer/área (inferência).
- `+0x13c`: campo de flags; bits `0x10` e `0x40` dobram o tamanho efetivo (inferência).
- `+0x161`: offset/ponteiro base usado para calcular os segmentos (inferência).

## Chamadas importantes
- Nenhuma chamada externa relevante; apenas aritmética e acesso a campos da estrutura.

## Pseudocódigo limpo

```c
int ComputeWrappedSegments(
    void *obj,
    int start,
    int count,
    int *outFirstOffset,
    int *outSecondOffset,
    int *outFirstCount,
    int *outSecondCount
) {
    int size = obj->field_10c;

    if (obj->flags & 0x10) {
        size <<= 1;
    }
    if (obj->flags & 0x40) {
        size <<= 1;
    }

    start %= size;

    if (size < start + count) {
        *outFirstOffset  = obj->field_161 + start;
        *outSecondOffset = obj->field_161;
        *outFirstCount   = size - start;
        *outSecondCount  = start - size + count;
    } else {
        *outFirstOffset  = obj->field_161 + start;
        *outSecondOffset = 0;
        *outFirstCount   = count;
        *outSecondCount  = 0;
    }

    return 1;
}
```