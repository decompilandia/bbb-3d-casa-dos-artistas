# Relatório de tradução — `FUN_100a9aea`

## Nome provável
`FUN_100a9aea` — provável rotina de **consulta/lookup em estrutura indexada** associada a `param_1` (inferência). O nome exato da API do jogo não pode ser determinado apenas pelo decompilado.

## Assinatura observada
```c
undefined4 FUN_100a9aea(int param_1, undefined4 *param_2)
```

## Parâmetros
- `param_1`: ponteiro/identificador de um objeto ou contexto; em `param_1 + 0x1c` obtém-se um ponteiro para uma estrutura interna (`iVar1`).
- `param_2`: ponteiro para pelo menos dois valores `undefined4`, usados como entrada para inicializar um buffer local (`*param_2`, `param_2[1]`).

## Passo a passo
1. Obtém `iVar1 = *(int *)(param_1 + 0x1c)`.
2. Inicializa `local_18[20]` com `FUN_100af2c2(local_18, *param_2, param_2[1])`.
3. Chama `FUN_100af39e(local_18, 1)`.
4. Se o resultado for diferente de `0`, retorna `0xffffff79` (inferência: código de erro/estado).
5. Caso contrário:
   - Calcula `iVar4` a partir de `*(int *)(iVar1 + 8)`, contando quantas vezes esse valor pode ser dividido por 2 enquanto for maior que 1.
   - Chama novamente `FUN_100af39e(local_18, iVar4)`.
   - Se o resultado for `-1`, retorna `0xffffff78` (inferência: outro código de erro/ausência).
   - Caso contrário, acessa uma estrutura encadeada e retorna um valor `undefined4` de um array baseado em `iVar1`.

## Globais / estruturas e offsets
- `param_1 + 0x1c`: ponteiro para estrutura interna (`iVar1`).
- `iVar1 + 0x8`: inteiro usado para calcular número de níveis/iterações (`iVar4`).
- `iVar1 + 0x20 + iVar2 * 4`: posição de um ponteiro `int *` dentro de um array de ponteiros.
- `*(int **)(iVar1 + 0x20 + iVar2 * 4)`: ponteiro para um inteiro; esse inteiro é usado como índice.
- `iVar1 + índice * 4`: posição final de leitura do valor retornado.
- `local_18[20]`: buffer local de 20 bytes usado pelas chamadas auxiliares.

## Chamadas importantes
- `FUN_100af2c2(local_18, *param_2, param_2[1])`: inicializa/prepara o buffer local a partir de dois valores de `param_2`.
- `FUN_100af39e(local_18, 1)`: primeira consulta/validação usando o buffer local.
- `FUN_100af39e(local_18, iVar4)`: segunda consulta, usando o número de níveis calculado.

## Pseudocódigo limpo
```c
undefined4 FUN_100a9aea(int param_1, undefined4 *param_2)
{
    int *estrutura = *(int **)(param_1 + 0x1c);
    unsigned char local[20];

    FUN_100af2c2(local, param_2[0], param_2[1]);

    int resultado1 = FUN_100af39e(local, 1);
    if (resultado1 != 0) {
        return 0xffffff79; // inferência: erro/estado
    }

    int niveis = 0;
    int contador = *(int *)(estrutura + 8); // offset 0x8
    while (contador > 1) {
        niveis++;
        contador >>= 1;
    }

    int indice = FUN_100af39e(local, niveis);
    if (indice == -1) {
        return 0xffffff78; // inferência: ausência/erro
    }

    int *ponteiro_interno = *(int **)(estrutura + 0x20 + indice * 4); // offset 0x20
    int indice_final = *ponteiro_interno;

    return *(undefined4 *)(estrutura + indice_final * 4);
}
```