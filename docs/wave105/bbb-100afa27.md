# Relatório de tradução — `FUN_100afa27`

## Nome provável (inferência)
`copiar_bloco_indexado_ate_total` — copia blocos de `param_1[0]` elementos `undefined4` para `param_2`, obtendo o índice de cada bloco via `FUN_100af6cb`, até acumular `param_4` elementos.

## Parâmetros
- `param_1`: ponteiro para estrutura/array de controle (`int *`).
- `param_2`: ponteiro de destino para array de `undefined4`.
- `param_3`: valor/chave opaco repassado a `FUN_100af6cb`.
- `param_4`: quantidade total de elementos `undefined4` a copiar.

## Passo a passo
1. Inicializa `copiados = 0`.
2. Se `param_4 > 0`, entra em laço externo.
3. Chama `FUN_100af6cb(param_1, param_3)` para obter um índice de bloco.
4. Se o índice for `-1`, retorna `-1` (`0xffffffff`).
5. Calcula a origem do bloco como `param_1[4] + param_1[0] * indice * 4`.
6. Se `param_1[0] > 0`, copia `param_1[0]` elementos da origem para `param_2`, avançando o ponteiro de destino e incrementando `copiados` a cada elemento.
7. Repete enquanto `copiados < param_4`.
8. Retorna `0` ao concluir.

## Globais / estruturas (offsets observados)
- Nenhuma variável global visível na função.
- `param_1[0]` (offset `0x00`): quantidade de elementos por bloco.
- `param_1[4]` (offset `0x10`): base de dados dos blocos.
- `param_2`: array de saída de `undefined4`.
- `param_3`: parâmetro opaco para o helper de índice.

## Chamadas importantes
- `FUN_100af6cb(param_1, param_3)`: retorna índice de bloco ou `-1` em caso de falha.

## Observação (inferência)
O laço interno sempre copia `param_1[0]` elementos por chamada ao helper. Se `param_4` não for múltiplo de `param_1[0]`, a última iteração pode copiar além da quantidade logicamente solicitada.

## Pseudocódigo limpo
```c
undefined4 copiar_bloco_indexado_ate_total(int *ctx, undefined4 *saida,
                                           undefined4 chave, int total)
{
    int copiados = 0;

    if (total > 0) {
        do {
            int indice = FUN_100af6cb(ctx, chave);
            if (indice == -1) {
                return 0xffffffff;
            }

            undefined4 *origem =
                (undefined4 *)(ctx[4] + ctx[0] * indice * 4);

            int j = 0;
            if (ctx[0] > 0) {
                undefined4 *dest = (undefined4 *)((char *)saida + copiados * 4);
                do {
                    copiados++;
                    *dest++ = *origem++;
                    j++;
                } while (j < ctx[0]);
            }
        } while (copiados < total);
    }

    return 0;
}
```