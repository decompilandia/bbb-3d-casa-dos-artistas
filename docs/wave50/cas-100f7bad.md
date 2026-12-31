# Relatório de tradução — `FUN_100f7bad`

## Nome provável (inferência)
`Renderizar/misturar segmentos de áudio para buffer de saída` — função que processa uma sequência de segmentos/índices e preenche `param_4` com floats, retornando `0` se não houver dados de entrada (`param_3 == NULL`) ou `1` caso contrário.

## Assinatura observada
```c
undefined4 FUN_100f7bad(int *param_1, int param_2, int *param_3, void *param_4)
```

## Parâmetros
- `param_1`: ponteiro para estrutura de canal/voz/controle (inferência). É usado para calcular o tamanho do buffer de saída; depois é reatribuído para `param_2 + 0x108`.
- `param_2`: ponteiro para estrutura de som/amostra/segmentação (inferência), contendo contagem, array de índices e ponteiro para estrutura auxiliar.
- `param_3`: ponteiro para tabela de ints usada como índices/posições. Se `NULL`, o buffer de saída é zerado.
- `param_4`: buffer de saída de `float`, com tamanho `iVar5` floats.

## Cálculo inicial do tamanho do buffer
```c
iVar5 = *(int *)(*(int *)(*(int *)(*(int *)((int)param_1 + 0x40) + 4) + 0x1c)
       + *(int *)((int)param_1 + 0x1c) * 4) / 2;
```
Ou seja, a partir de `param_1`:
- `+0x40`: ponteiro para estrutura A;
- A `+0x04`: ponteiro para estrutura B;
- B `+0x1c`: ponteiro para array de ints C;
- `param_1 + 0x1c`: índice D;
- `iVar5 = C[D] / 2`.

`iVar5` define a quantidade de floats do buffer de saída.

## Estruturas e offsets relevantes

### `param_1` (antes da reatribuição)
- `+0x1c`: índice usado para selecionar elemento do array de tamanhos.
- `+0x40`: ponteiro para estrutura intermediária.

### Estrutura intermediária apontada por `param_1 + 0x40`
- `+0x04`: ponteiro para outra estrutura.

### Estrutura apontada por `intermediária + 0x04`
- `+0x1c`: ponteiro para array de ints; o elemento selecionado por `param_1 + 0x1c` é dividido por 2 para obter `iVar5`.

### `param_2`
- `+0x108`: início de array de ints usado como índices/segmentos no loop.
- `+0x504`: quantidade de elementos processados no loop (`count`).
- `+0x510`: ponteiro para estrutura auxiliar `iVar1`.

### Estrutura auxiliar `iVar1 = *(param_2 + 0x510)`
- `+0x340`: multiplicador/stride inteiro usado para converter índice em offset de amostra.
- `+0x344 + k*4`: int associado ao segmento `k`, usado como posição/limite na saída (`iVar8`).

### `param_3`
- Array de ints.
- `param_3[0]`: índice inicial usado para calcular `iVar2`.
- `param_3[k]`: índice do segmento `k`, com bit 15 usado como flag; a máscara `0x7fff` remove esse bit.

### Global
- `DAT_1012a1a0`: array de `float`; usado como fator multiplicativo para a cauda do buffer quando `iVar8 < iVar5`.

## Chamadas importantes
- `_memset(param_4, 0, iVar5 << 2)`: zera o buffer de saída quando `param_3 == NULL`.
- `FUN_100f7ca7(local_c, iVar8, iVar3, iVar2, param_4)`: processa um segmento entre posições de saída `local_c` e `iVar8`, usando índices/posições de origem `iVar3` e `iVar2`.

## Passo a passo
1. Calcula `iVar5`, tamanho do buffer de saída em floats.
2. Obtém `iVar1 = *(param_2 + 0x510)`.
3. Se `param_3 == NULL`:
   - zera `param_4` com `iVar5 * 4` bytes;
   - retorna `0`.
4. Caso contrário:
   - calcula `iVar2 = stride * param_3[0]`, onde `stride = *(iVar1 + 0x340)`;
   - inicializa `local_c = 0` e `local_8 = 1`;
   - se `*(param_2 + 0x504) > 1`:
     - reatribui `param_1 = param_2 + 0x108`;
     - define `iVar3 = iVar2`;
     - percorre os segmentos de `1` até `count - 1`:
       - `k = *param_1`;
       - `uVar6 = param_3[k] & 0x7fff`;
       - por padrão mantém `iVar2 = iVar3`;
       - se `uVar6 == param_3[k]` (inferência: bit 15 não estava ativo):
         - `iVar2 = stride * uVar6`;
         - `iVar8 = *(iVar1 + 0x344 + k * 4)`;
         - chama `FUN_100f7ca7(local_c, iVar8, iVar3, iVar2, param_4)`;
         - `local_c = iVar8`;
       - incrementa `local_8`;
       - avança `param_1`;
       - `iVar3 = iVar2`;
   - se `iVar8 < iVar5`:
     - percorre a cauda do buffer de `iVar8` até `iVar5 - 1`;
     - multiplica cada float por `*(float *)(&DAT_1012a1a0 + iVar2 * 4)`;
   - retorna `1`.

## Observações de inferência
- A semântica exata de `param_1`, `param_2`, `param_3` e `FUN_100f7ca7` não é determinável apenas pelo trecho; os nomes acima são inferências.
- O teste `uVar6 == param_3[k]` indica que segmentos cujo índice original tem bit 15 ativo são ignorados (inferência).
- `iVar8` parece representar a última posição processada na saída; a cauda restante recebe um fator de escala global (inferência).

## Pseudocódigo limpo
```c
uint FUN_100f7bad(int *param_1, int param_2, int *param_3, void *param_4)
{
    int iVar5 = *(int *)(*(int *)(*(int *)(*(int *)((int)param_1 + 0x40) + 4) + 0x1c)
               + *(int *)((int)param_1 + 0x1c) * 4) / 2;

    int iVar8 = 0;
    int *iVar1 = *(int **)(param_2 + 0x510);

    if (param_3 == NULL) {
        memset(param_4, 0, iVar5 * sizeof(float));
        return 0;
    }

    int iVar2 = *(int *)(iVar1 + 0x340) * param_3[0];
    int local_c = 0;
    int local_8 = 1;

    if (*(int *)(param_2 + 0x504) > 1) {
        int *indices = (int *)(param_2 + 0x108);
        int iVar3 = iVar2;

        do {
            int k = *indices;
            uint uVar6 = (uint)param_3[k] & 0x7fff;

            iVar2 = iVar3;

            if (uVar6 == (uint)param_3[k]) {
                iVar2 = *(int *)(iVar1 + 0x340) * (int)uVar6;
                iVar8 = *(int *)(iVar1 + 0x344 + k * 4);

                FUN_100f7ca7(local_c, iVar8, iVar3, iVar2, param_4);
                local_c = iVar8;
            }

            local_8++;
            indices++;
            iVar3 = iVar2;
        } while (local_8 < *(int *)(param_2 + 0x504));
    }

    if (iVar8 < iVar5) {
        float *pf = (float *)((char *)param_4 + iVar8 * sizeof(float));
        int restante = iVar5 - iVar8;

        float fator = *(float *)(&DAT_1012a1a0 + iVar2 * sizeof(float));

        do {
            *pf = fator * *pf;
            pf++;
            restante--;
        } while (restante != 0);
    }

    return 1;
}
```