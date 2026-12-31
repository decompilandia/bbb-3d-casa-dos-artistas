# Relatório de `FUN_100c0ba3`

## Nome provável (inferência)
`ExpandirLinhas8bpp` / `BlitScaleTextureRows`: expande horizontalmente cada byte da origem em `bVar3` bytes e verticalmente cada linha de origem em `uVar9` linhas de destino.

## Assinatura observada
```c
void FUN_100c0ba3(int param_1, undefined4 *param_2, undefined4 *param_3, undefined4 *param_4)
```

## Parâmetros
- `param_1`: ponteiro para estrutura principal do objeto (`iVar4`), contendo limites, stride e ponteiro para tabela de formato.
- `param_2`: inicialmente ponteiro para estrutura cujo campo `+4` é usado como índice de formato; depois é reutilizado como cursor no array de linhas de origem.
- `param_3`: array de ponteiros para linhas/buffers de origem (`undefined4 **` na prática).
- `param_4`: ponteiro para uma variável/array que contém o ponteiro para o array de linhas/buffers de destino; a função faz `param_4 = *param_4` antes de usar.

## Estruturas e offsets
### Objeto principal (`param_1`)
- `+0x5c`: `int stride` — tamanho em bytes de uma linha/buffer de destino; usado como limite do laço interno e passado para `FUN_100bb19d`.
- `+0x114`: `int totalRowCount` — limite do laço externo, comparado com o índice acumulado `param_1`.
- `+0x1a0`: ponteiro para tabela/estrutura de formato (`piVar1`).

### Tabela de formato (`*piVar1`)
- índice base: `*(int *)(formatObj + 4)`, onde `formatObj` é o valor inicial de `param_2`.
- `+0x8c + índice`: byte `bVar3` / `uVar7` — fator de expansão horizontal, em bytes, por byte de origem.
- `+0x96 + índice`: byte `uVar9` — fator de expansão vertical, número de linhas de destino geradas por linha de origem.

### Cursores
- `param_2`, após reatribuição: cursor no array de ponteiros de origem; avança de 1 elemento por iteração externa.
- `local_8`: cursor no array de ponteiros de destino; avança de `uVar9` elementos por iteração externa.
- `param_3`, dentro do laço interno: cursor de escrita atual na linha de destino.

## Passo a passo
1. Salva `param_1` em `iVar4`.
2. Dereferencia `param_4` uma vez, obtendo o ponteiro base do array de destino.
3. Obtém a tabela de formato em `*(iVar4 + 0x1a0)`.
4. Lê o índice de formato de `*(param_2_inicial + 4)`.
5. Calcula `uVar9` como byte da tabela em `+0x96 + índice`.
6. Calcula `bVar3`/`uVar7` como byte da tabela em `+0x8c + índice`.
7. Se `*(iVar4 + 0x114) > 0`, inicia o processamento:
   - reatribui `param_2 = param_3`, passando a tratá-lo como array de linhas de origem;
   - define `local_8 = param_4`, cursor do array de destino.
8. Para cada iteração externa:
   - lê `puVar8 = *param_2`, ponteiro da linha de origem;
   - lê `puVar10 = *local_8`, ponteiro da linha de destino atual;
   - calcula `puVar5 = puVar10 + *(iVar4 + 0x5c)` como fim do buffer de destino;
   - salva `param_3 = puVar10` como início/cursor de escrita.
9. No laço interno, enquanto `puVar10 < puVar5`:
   - lê um byte `uVar2` da origem e avança `puVar8`;
   - se `uVar7 != 0`, expande esse byte em `uVar7` bytes no destino:
     - escreve `uVar7 >> 2` dwords com o byte repetido;
     - escreve `uVar7 & 3` bytes restantes;
     - avança o cursor de escrita em `uVar7` bytes.
10. Se `uVar9 > 1`, chama `FUN_100bb19d(param_4, param_1, param_4, param_1 + 1, uVar9 - 1, *(iVar4 + 0x5c))`.
11. Atualiza `param_1 += uVar9`.
12. Avança `param_2` em 1 elemento.
13. Avança `local_8` em `uVar9` elementos.
14. Repete até `param_1 >= *(iVar4 + 0x114)`.

## Chamadas importantes
- `FUN_100bb19d(param_4, param_1, param_4, param_1 + 1, uVar9 - 1, *(iVar4 + 0x5c))`
  - Inferência: propaga/preenche as `uVar9 - 1` linhas de destino adicionais a partir da linha recém gerada, usando `stride` como tamanho.

## Pseudocódigo limpo
```c
void ExpandRows(int obj,
                FormatInfo *formatObj,   // param_2 inicial
                uint32_t **srcRows,      // param_3
                uint32_t ***dstRowsPtr)  // param_4
{
    uint32_t **dstRows = *dstRowsPtr;
    Table *table = *(Table **)(obj + 0x1a0);

    int formatIndex = formatObj->field_04;          // +4
    uint8_t vScale = table->bytes[0x96 + formatIndex]; // uVar9
    uint8_t hScale = table->bytes[0x8c + formatIndex]; // bVar3 / uVar7

    int totalRows = *(int *)(obj + 0x114);
    int stride    = *(int *)(obj + 0x5c);

    int dstIndex = 0;
    uint32_t **srcCursor = srcRows;
    uint32_t **dstCursor = dstRows;

    if (totalRows > 0) {
        do {
            uint8_t *src = (uint8_t *)*srcCursor;
            uint8_t *dst = (uint8_t *)*dstCursor;
            uint8_t *dstEnd = dst + stride;

            uint8_t *write = dst;

            while (write < dstEnd) {
                uint8_t value = *src++;
                if (hScale != 0) {
                    /* equivalente ao preenchimento por dwords + bytes restantes */
                    for (uint32_t i = 0; i < hScale; i++) {
                        write[i] = value;
                    }
                    write += hScale;
                }
            }

            if (vScale > 1) {
                FUN_100bb19d(dstRows, dstIndex, dstRows,
                             dstIndex + 1, vScale - 1, stride);
            }

            dstIndex += vScale;
            srcCursor++;
            dstCursor += vScale;

        } while (dstIndex < totalRows);
    }
}
```