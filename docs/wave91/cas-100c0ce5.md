# Relatório de função decompilada

## Nome provável (inferência)
`DuplicarImagem2x` / expansão 2x por linhas (nearest-neighbor), provavelmente rotina interna de redimensionamento de imagem/buffer.

## Assinatura observada
```c
void FUN_100c0ce5(undefined4 *param_1, undefined4 param_2,
                   undefined4 *param_3, undefined4 *param_4)
```

## Parâmetros
- `param_1`: ponteiro para estrutura/objeto de controle; seus campos são usados para largura e quantidade de linhas.
- `param_2`: parâmetro não utilizado no corpo observado.
- `param_3`: ponteiro para array de ponteiros para linhas de origem (`undefined4 *`).
- `param_4`: ponteiro para ponteiro/variável contendo o array base de ponteiros para linhas de destino; é lido no início e depois reutilizado como cursor sobre `param_3`.

## Retorno
- `void`.

## Passo a passo
1. Converte `param_1` para inteiro em `iVar3`, preservando a estrutura original.
2. Obtém `puVar2 = *param_4`, ou seja, a base do array de ponteiros de linhas de destino.
3. Lê `*(iVar3 + 0x114)` como contador/limite do loop.
4. Se o contador for maior que zero:
   - reatribui `param_4 = param_3`, tornando-o cursor das linhas de origem;
   - reatribui `param_1 = puVar2`, tornando-o cursor das linhas de destino.
5. Para `iVar6 = 0, 2, 4, ...` enquanto `iVar6 < *(iVar3 + 0x114)`:
   - `puVar7 = *param_4`: ponteiro para a linha de origem atual.
   - `puVar4 = *param_1`: ponteiro para a linha de destino atual.
   - `puVar5 = puVar4 + *(iVar3 + 0x5c)`: fim da linha de destino.
   - Para cada posição da linha de destino, avançando de 2 em 2 bytes:
     - lê um byte da origem;
     - escreve esse byte duas vezes consecutivas na destino, duplicando horizontalmente.
   - Chama `FUN_100bb19d(puVar2, iVar6, puVar2, iVar6 + 1, 1, *(iVar3 + 0x5c))`, provavelmente copiando a linha `iVar6` para a linha `iVar6 + 1`, duplicando verticalmente.
   - Avança o cursor de origem em uma entrada.
   - Avança o cursor de destino em duas entradas.
   - Incrementa `iVar6` em 2.
6. Retorna.

## Globais / estruturas / offsets
- Estrutura apontada por `param_1`:
  - `+0x5c`: `int`, largura da linha de destino em bytes (inferência).
  - `+0x114`: `int`, limite/quantidade de linhas de destino processadas, em passos de 2 (inferência).
- `param_3`: array de ponteiros para buffers/linhas de origem (inferência).
- `param_4` inicial: ponteiro para ponteiro/variável contendo array base de ponteiros para linhas de destino (inferência).
- `puVar2`: base do array de ponteiros de linhas de destino (inferência).

## Chamadas importantes
- `FUN_100bb19d(puVar2, iVar6, puVar2, iVar6 + 1, 1, *(iVar3 + 0x5c))`
  - Argumentos observados: base de destino, linha origem `iVar6`, base de destino, linha destino `iVar6 + 1`, quantidade `1`, largura `*(iVar3 + 0x5c)`.
  - Provável cópia de uma linha para a próxima, usada para duplicação vertical (inferência).

## Pseudocódigo limpo
```c
void duplicar_2x(void *obj, unused, void **srcRows, void **dstRowsVar) {
    Obj *s = (Obj *)obj;
    void **dstRows = (void **)*dstRowsVar;
    int count = s->field_114;

    if (count <= 0) return;

    void **srcCursor = srcRows;
    void **dstCursor = dstRows;

    for (int i = 0; i < count; i += 2) {
        unsigned char *src = (unsigned char *)*srcCursor;
        unsigned char *dst = (unsigned char *)*dstCursor;
        unsigned char *end = dst + s->field_5c;

        for (; dst < end; dst += 2, src++) {
            unsigned char v = *src;
            dst[0] = v;
            dst[1] = v;
        }

        FUN_100bb19d(dstRows, i, dstRows, i + 1, 1, s->field_5c);

        srcCursor++;
        dstCursor += 2;
    }
}
```