# Relatório de função `FUN_100c10fb`

## Nome provável
`ConvertYUV444ToRGB24` ou equivalente de conversão de imagem planar YUV para RGB24 (inferência).

## Assinatura observada
```c
void FUN_100c10fb(int param_1, int *param_2, int param_3, undefined4 *param_4, int param_5);
```

## Parâmetros (inferência)
- `param_1`: ponteiro para estrutura de contexto/imagem contendo dimensões e tabelas de conversão.
- `param_2`: ponteiro para estrutura/array com referências às três planas fonte (Y, U/V ou Cb/Cr), organizadas por linha.
- `param_3`: índice/linha inicial de processamento; é convertido em offset de linha (`<< 2`) e depois sobrescrito pela altura.
- `param_4`: array de ponteiros para linhas de destino RGB; cada elemento é atualizado/avançado pela função.
- `param_5`: altura em linhas a processar.

## Campos/offsets observados
Em `param_1`:
- `+0x5c`: largura em pixels da linha (`iVar6`), usada como contador interno.
- `+0x120`: tabela/base auxiliar (`iVar7`), usada como base de saída dos bytes convertidos.
- `+0x1a4`: ponteiro para estrutura de tabelas YUV/RGB.

Na estrutura apontada por `param_1 + 0x1a4`:
- `+0x08`: tabela indexada pelo byte da segunda componente de croma (`iVar8`).
- `+0x0c`: tabela indexada pelo byte da primeira componente de croma (`iVar9`).
- `+0x10`: tabela indexada pelo byte da segunda componente de croma (`iVar10`).
- `+0x14`: tabela indexada pelo byte da primeira componente de croma (`iVar5`, após reatribuição).

Em `param_2`:
- `param_2[0]`: base de array de inteiros/ponteiros por linha para uma componente.
- `param_2[1]`: base de array de `byte *` por linha para outra componente.
- `param_2[2]`: base de array de inteiros/ponteiros por linha para a terceira componente.

## Passo a passo
1. Carrega `width = param_1[0x5c]`.
2. Carrega `baseTable = param_1[0x120]`.
3. Carrega ponteiro de tabelas `tables = param_1[0x1a4]`.
4. Extrai quatro tabelas de `tables`: `+8`, `+c`, `+10`, `+14`.
5. Se `param_5 <= 0`, retorna imediatamente.
6. Calcula offset inicial de linha: `rowOffset = param_3 << 2`.
7. Define `remainingHeight = param_5`.
8. Para cada linha:
   - Obtém ponteiro base da componente 1: `plane1 = param_2[1][rowOffset]`.
   - Obtém referência da componente 0: `plane0Ref = param_2[0][rowOffset]`.
   - Obtém referência da componente 2: `plane2Ref = param_2[2][rowOffset]`.
   - Calcula diferenças de ponteiros/offsets:
     - `diff0 = plane0Ref - plane1`
     - `diff2 = plane2Ref - plane1`
   - Obtém ponteiro de destino da linha: `dst = *param_4`.
   - Se `width != 0`, processa `width` pixels:
     - `cb = *plane1` (primeira componente de croma).
     - `cr = plane1[diff2]` (segunda componente de croma).
     - `y = plane1[diff0]` (luminância).
     - Escreve 3 bytes por pixel em `dst`:
       - `dst[2] = tables[+8][cr] + y + baseTable`
       - `dst[1] = ((tables[+14][cb] + tables[+10][cr]) >> 16) + y + baseTable`
       - `dst[0] = tables[+c][cb] + y + baseTable`
     - Avança `dst += 3`.
     - Avança `plane1 += 1`.
   - Avança `rowOffset += 4`.
   - Decrementa altura restante.
   - Avança `param_4` para próxima linha de destino.
9. Retorna.

## Chamadas importantes
- Nenhuma chamada de função externa direta é visível no decompilado.
- A conversão é feita por acesso a tabelas pré-calculadas e aritmética de ponteiros.

## Observações
- A função parece converter uma linha/imagem com uma amostra de Y, U e V por pixel, sugerindo YUV 4:4:4 ou dados já reamostrados (inferência).
- O destino usa 3 bytes por pixel, sugerindo RGB24 (inferência).
- A ordem exata das componentes Y/U/V e R/G/B depende da convenção do jogo/engine e não pode ser confirmada apenas pelo decompilado (inferência).

## Pseudocódigo limpo
```c
void ConvertYUVToRGB24(Context *ctx,
                       SourcePlanes *src,
                       int startRow,
                       uint32_t **dstRows,
                       int height)
{
    int width = ctx->width;          // +0x5c
    int baseTable = ctx->baseTable;  // +0x120
    YuvTables *t = ctx->tables;      // +0x1a4

    if (height <= 0)
        return;

    int rowOffset = startRow << 2;
    int rowsLeft = height;

    do {
        byte *planeU = src->planeRows1[rowOffset];   // param_2[1]
        int plane0Ptr = src->planeRows0[rowOffset];  // param_2[0]
        int plane2Ptr = src->planeRows2[rowOffset];  // param_2[2]

        int diff0 = plane0Ptr - (int)planeU;
        int diff2 = plane2Ptr - (int)planeU;

        byte *dst = (byte *)*dstRows;

        if (width != 0) {
            int x = width;
            do {
                byte u = *planeU;
                byte v = planeU[diff2];
                byte y = planeU[diff0];

                dst[2] = (byte)(t->table8[v] + y + baseTable);
                dst[1] = (byte)(((t->table5[u] + t->table10[v]) >> 16) + y + baseTable);
                dst[0] = (byte)(t->table9[u] + y + baseTable);

                dst += 3;
                planeU += 1;
                x--;
            } while (x != 0);
        }

        rowOffset += 4;
        rowsLeft--;
        dstRows++;
    } while (rowsLeft != 0);
}
```