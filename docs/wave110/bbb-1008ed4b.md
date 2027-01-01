# Relatório de função decompilada

## Nome provável
`DividirIntervaloCiclico` / `SplitWrappedRange` (inferência): calcula um intervalo em um buffer cíclico e, se ele ultrapassar o fim do ciclo, divide-o em dois segmentos contíguos.

## Assinatura observada
```c
undefined4 FUN_1008ed4b(
    int param_1,
    int param_2,
    int param_3,
    int *param_4,
    int *param_5,
    int *param_6,
    int *param_7
);
```

## Parâmetros
- `param_1`: ponteiro para estrutura/objeto de contexto (inferência).
- `param_2`: posição inicial do intervalo no buffer cíclico.
- `param_3`: tamanho/quantidade do intervalo solicitado.
- `param_4`: saída para o endereço/início do primeiro segmento.
- `param_5`: saída para o endereço/início do segundo segmento; `0` quando não há quebra.
- `param_6`: saída para o tamanho do primeiro segmento.
- `param_7`: saída para o tamanho do segundo segmento; `0` quando não há quebra.

## Passo a passo
1. Lê `iVar2 = *(int *)(param_1 + 0x10c)`, interpretado como comprimento base do ciclo/buffer (inferência).
2. Lê `iVar1 = *(int *)(param_1 + 0x165)`, interpretado como base/endereço dos dados (inferência).
3. Se o bit `0x10` de `*(uint *)(param_1 + 0x13c)` estiver ativo, dobra `iVar2`.
4. Se o bit `0x40` do mesmo campo estiver ativo, dobra `iVar2` novamente.
5. Reduz `param_2` ao intervalo válido com `param_2 = param_2 % iVar2`.
6. Verifica se o intervalo ultrapassa o fim do ciclo: `iVar2 < param_2 + param_3`.
7. Se ultrapassar:
   - primeiro segmento começa em `iVar1 + param_2`;
   - segundo segmento começa em `iVar1`;
   - tamanho do primeiro segmento é `iVar2 - param_2`;
   - tamanho do segundo segmento é `(param_2 - iVar2) + param_3`, equivalente a `param_3 - (iVar2 - param_2)`.
8. Se não ultrapassar:
   - segmento único começa em `iVar1 + param_2`;
   - não há segundo segmento: `*param_5 = 0` e `*param_7 = 0`;
   - tamanho do segmento é `param_3`.
9. Retorna sempre `1`.

## Globais / estrutura (offsets)
- `param_1 + 0x10c`: `int`, comprimento base do ciclo/buffer (inferência).
- `param_1 + 0x13c`: `uint`, campo de flags; bits `0x10` e `0x40` indicam duplicação do comprimento (inferência).
- `param_1 + 0x165`: `int`, base/endereço dos dados associados (inferência).

## Chamadas importantes
- Nenhuma chamada de função observada; apenas aritmética, acesso a memória e retorno constante.

## Pseudocódigo limpo
```c
int SplitWrappedRange(
    void *obj,
    int start,
    int count,
    int *outStart1,
    int *outStart2,
    int *outCount1,
    int *outCount2
) {
    int cycleLen = *(int *)((char *)obj + 0x10c);
    int base = *(int *)((char *)obj + 0x165);
    unsigned int flags = *(unsigned int *)((char *)obj + 0x13c);

    if (flags & 0x10) cycleLen <<= 1;
    if (flags & 0x40) cycleLen <<= 1;

    start %= cycleLen;

    if (cycleLen < start + count) {
        *outStart1 = base + start;
        *outStart2 = base;
        *outCount1 = cycleLen - start;
        *outCount2 = (start - cycleLen) + count;
    } else {
        *outStart1 = base + start;
        *outStart2 = 0;
        *outCount1 = count;
        *outCount2 = 0;
    }

    return 1;
}
```