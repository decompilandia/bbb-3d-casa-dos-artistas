# Relatório de função decompilada

## Nome provável
`FUN_100c12fd` — provável rotina de conversão de linhas de imagem planar (inferência: YUV/planar → RGBA), usando tabelas pré-calculadas e clamp por endereço.

## Assinatura inferida
```c
void FUN_100c12fd(
    void *ctx,            // param_1
    int *planeBases,      // param_2
    int startRow,         // param_3
    void **outRows,       // param_4
    int rowCount          // param_5
);
```

## Parâmetros
- `param_1`: ponteiro para estrutura de contexto/configuração.
- `param_2`: ponteiro para base de 4 arrays indexados por linha (offsets/ponteiros de planos).
- `param_3`: índice inicial de linha, em unidades de 4 bytes (`<< 2`).
- `param_4`: ponteiro para array de ponteiros de saída, um por linha.
- `param_5`: quantidade de linhas a processar.

## Passo a passo
1. Lê do contexto:
   - `iVar7 = *(int *)(param_1 + 0x5c)` — largura em pixels (inferência).
   - `iVar8 = *(int *)(param_1 + 0x120)` — base de tabela de clamp/saturação (inferência).
   - `iVar6 = *(int *)(param_1 + 0x1a4)` — ponteiro para estrutura de tabelas.
2. Lê quatro tabelas da estrutura apontada por `iVar6`:
   - `iVar9  = *(int *)(iVar6 + 0x08)`
   - `iVar10 = *(int *)(iVar6 + 0x0c)`
   - `iVar11 = *(int *)(iVar6 + 0x10)`
   - `iVar6  = *(int *)(iVar6 + 0x14)` (reuso da variável)
3. Se `param_5 > 0`, inicializa `iVar14 = param_3 << 2`.
4. Para cada linha (`local_8 = param_5`):
   - Obtém ponteiros/offsets da linha atual a partir de `param_2[0..3] + iVar14`.
   - `pbVar13` é ponteiro para bytes da linha fonte.
   - Calcula offsets relativos à fonte:
     - `iVar17 = *piVar1 - pbVar13`
     - `iVar18 = *piVar2 - pbVar13`
     - `iVar15 = *piVar3 - pbVar13`
   - Avança `iVar14 += 4`.
   - Se largura `iVar7 != 0`:
     - Obtém ponteiro de saída `*param_4`.
     - Usa `param_3` como contador de largura.
     - Para cada pixel:
       - `uVar16 = pbVar13[iVar17]` (inferência: componente U)
       - `bVar4 = *pbVar13` (inferência: Y)
       - `bVar5 = pbVar13[iVar18]` (inferência: V)
       - Escreve 4 bytes de saída:
         - byte 0: clamp/base lookup com tabela `iVar9` e `bVar5`
         - byte 1: clamp/base lookup com tabelas `iVar6`, `iVar11` e `bVar4`/`bVar5`
         - byte 2: clamp/base lookup com tabela `iVar10` e `bVar4`
         - byte 3: `pbVar13[iVar15]` (inferência: alfa)
       - Avança fonte e destino.
   - Avança para próxima linha: `local_8--`, `param_4++`.

## Globais / estruturas e offsets
### Contexto `param_1`
- `+0x5c`: largura em pixels (inferência).
- `+0x120`: base/endereço de tabela de clamp/saturação (inferência).
- `+0x1a4`: ponteiro para estrutura de tabelas.

### Estrutura de tabelas (apontada por `param_1 + 0x1a4`)
- `+0x08`: tabela de `int` indexada por byte (`iVar9`).
- `+0x0c`: tabela de `int` indexada por byte (`iVar10`).
- `+0x10`: tabela de `int` indexada por byte (`iVar11`).
- `+0x14`: tabela de `int` indexada por byte (`iVar6`).

### `param_2`
Tratado como base de 4 arrays:
- `[0]`: array de `int` por linha; valor usado como ponteiro/offset (`piVar1`).
- `[1]`: array de `byte *` por linha; ponteiro fonte (`pbVar13`).
- `[2]`: array de `int` por linha; valor usado como ponteiro/offset (`piVar2`).
- `[3]`: array de `int` por linha; valor usado como ponteiro/offset (`piVar3`).

### `param_4`
- Array de ponteiros de saída, um por linha processada.

## Chamadas importantes
- Nenhuma chamada de função identificada.
- Apenas acessos a memória, tabelas e aritmética de ponteiros.

## Pseudocódigo limpo
```c
typedef struct {
    int *t0; // +0x08
    int *t1; // +0x0c
    int *t2; // +0x10
    int *t3; // +0x14
} TableSet;

typedef struct {
    int width;      // +0x5c
    int clampBase;  // +0x120, inferência
    TableSet *tables; // +0x1a4
} Context;

void FUN_100c12fd(Context *ctx, int *planeBases[4],
                   int startRow, void **outRows, int rowCount)
{
    TableSet *ts = ctx->tables;
    int width = ctx->width;
    int base = ctx->clampBase;

    int *t0 = ts->t0;
    int *t1 = ts->t1;
    int *t2 = ts->t2;
    int *t3 = ts->t3;

    int idx = startRow << 2;

    for (int row = 0; row < rowCount; row++) {
        int *p0 = (int *)(planeBases[0] + idx);
        unsigned char *src = *(unsigned char **)(planeBases[1] + idx);
        int *p1 = (int *)(planeBases[2] + idx);
        int *p2 = (int *)(planeBases[3] + idx);

        idx += 4;

        if (width != 0) {
            int offU = *p0 - (int)src;   // inferência
            int offV = *p1 - (int)src;   // inferência
            int offA = *p2 - (int)src;   // inferência

            unsigned char *dst = (unsigned char *)outRows[row];
            int n = width;

            do {
                unsigned char u = src[offU];
                unsigned char y = *src;
                unsigned char v = src[offV];

                dst[0] = *(unsigned char *)(base - t0[v] - u + 0xFF);
                dst[1] = *(unsigned char *)(base - ((t3[y] + t2[v]) >> 16) - u + 0xFF);
                dst[2] = *(unsigned char *)(base - t1[y] - u + 0xFF);
                dst[3] = src[offA];

                src++;
                dst += 4;
            } while (--n != 0);
        }
    }
}
```