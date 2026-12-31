# Relatório de função `FUN_100b1e6f`

## Nome provável
`ProcessarPesosDeVertices` / `ConstruirTabelaDeSkinning` (inferência).

## Assinatura
```c
undefined4 * FUN_100b1e6f(int param_1, uint *param_2);
```

## Parâmetros (inferência)
- `param_1`: contexto/objeto de malha ou superfície usado para acesso à tabela de vértices e helpers.
- `param_2`: ponteiro para estrutura de dados de pesos/ossos/vértices associada à malha.

## Retorno
- Ponteiro para array alocado de `int` (`puVar7`) em sucesso.
- `NULL` (`0`) em falha, via rótulo `LAB_100b20cb`.

## Passo a passo
1. Obtém `piVar1 = *(param_2 + 0x510)`, interpretado como estrutura/lista de ossos ou grupos de pesos.
2. Obtém `iVar2` pela cadeia `param_1 + 0x40 -> +4 -> +0x1c -> +0xb20`, interpretada como tabela base de vértices com stride `0x2c`.
3. Define `iVar14 = param_1 + 4`, usado como handle/superfície nos helpers.
4. Chama `FUN_100af39e(iVar14, 1)`; se o resultado não for `1`, falha e retorna `NULL`.
5. Aloca `puVar7` com tamanho `*(param_2 + 0x504) << 2` bytes, ou seja, um `int` por item da contagem em `+0x504`.
6. Preenche as duas primeiras posições de `puVar7` usando `FUN_100b1e5f(*(param_2 + 0x50c) - 1)` seguido de `FUN_100af39e(iVar14, ...)`.
7. Itera os grupos em `piVar1`, cuja quantidade está em `*piVar1`.
8. Para cada grupo:
   - lê índice do grupo em `piVar1`;
   - lê quantidade de vértices afetados em `piVar1[indice + 0x20]`;
   - lê quantidade de bits por entrada em `piVar1[indice + 0x30]`;
   - se bits != 0, lê bloco compactado via `FUN_100af6ae(piVar1[indice + 0x40] * 0x2c + iVar2, iVar14)`; falha se retornar `-1`.
   - para cada vértice afetado, extrai `bVar11` bits de `local_8`;
   - se `piVar1[uVar9 + indice * 8 + 0x50] < 0`, grava `0`;
   - senão mapeia o vértice com `FUN_100af6ae(... * 0x2c + iVar2, iVar14)` e grava o resultado; falha se `-1`.
   - avança `local_14` pela quantidade de vértices afetados.
9. Se `*(param_2 + 0x504) > 2`, executa segunda passagem para índices de `2` até `contagem - 1`.
10. Nessa passagem, para cada posição:
    - calcula `uVar9 = FUN_100b1e1d(piVar1[piVar12[0x3f] + 0xd1], piVar1[*piVar12 + 0xd1], puVar7[piVar12[0x3f]], puVar7[*piVar12], *local_18)`;
    - calcula `uVar13 = *(param_2 + 0x50c) - uVar9`;
    - define `local_20 = min(uVar9, uVar13)`;
    - se a entrada atual for `0`, grava `uVar9 | 0x8000`;
    - senão aplica ajuste baseado em `uVar4`, `uVar9`, `uVar13` e `local_20`, grava resultado em `*param_2`, e limpa o bit alto de `puVar7[piVar12[0x3f]]` e `puVar7[*piVar12]`.
11. Retorna `puVar7` em sucesso ou `NULL` em falha.

## Estruturas e offsets observados
- `param_1 + 0x40`: ponteiro para estrutura que leva à tabela de vértices.
- `param_1 + 0x40 -> +4 -> +0x1c -> +0xb20`: tabela de vértices, stride `0x2c` (inferência).
- `param_1 + 4`: handle/superfície passado aos helpers.
- `param_2 + 0x30c`: array de `int` usado na segunda passagem.
- `param_2 + 0x504`: contagem principal, usada para alocação e limite de laço (inferência: número de vértices).
- `param_2 + 0x50c`: valor usado em cálculo/complemento na segunda passagem (inferência: pode ser contagem relacionada).
- `param_2 + 0x510`: ponteiro para estrutura de grupos/ossos/pesos.
- `piVar1 + 0x00`: quantidade de grupos.
- `piVar1[grupo + 0x20]`: quantidade de vértices afetados pelo grupo.
- `piVar1[grupo + 0x30]`: bits por entrada compactada.
- `piVar1[grupo + 0x40]`: base/offset na tabela de vértices.
- `piVar1[grupo * 8 + uVar9 + 0x50]`: entrada por vértice afetado; valor negativo resulta em `0`.
- `piVar1 + 0xd1`: array auxiliar usado na segunda passagem (inferência).
- `piVar1 + 0xd3`: array auxiliar incrementado por grupo (inferência).
- `puVar7`: array alocado de `int`; bit `0x8000` usado como flag/marcação.

## Chamadas importantes
- `FUN_100af39e(iVar14, 1)`: validação/inicialização inicial; falha se diferente de `1`.
- `FUN_100a8d3c(param_1, tamanho)`: alocação associada a `param_1`.
- `FUN_100b1e5f(...)`: helper de cálculo, provavelmente relacionado a bits/quantidade (inferência).
- `FUN_100af6ae(vertexPtr, iVar14)`: mapeamento/busca de vértice; retorna índice ou `-1` em falha.
- `FUN_100b1e1d(...)`: helper usado na segunda passagem; código não fornecido, semântica exata não determinada.

## Pseudocódigo limpo
```c
undefined4 * FUN_100b1e6f(int param_1, uint *param_2)
{
    int *weightData = *(int **)(param_2 + 0x510);
    int *vertexTable = *(int *)(*(int *)(*(int *)(*(int *)(param_1 + 0x40) + 4) + 0x1c) + 0xb20);
    int surface = param_1 + 4;

    if (FUN_100af39e(surface, 1) != 1)
        return NULL;

    undefined4 *out = FUN_100a8d3c(param_1, *(param_2 + 0x504) * sizeof(int));

    out[0] = FUN_100af39e(surface, FUN_100b1e5f(*(param_2 + 0x50c) - 1));
    out[1] = FUN_100af39e(surface, FUN_100b1e5f(*(param_2 + 0x50c) - 1));

    int pos = 2;
    int groupCount = *weightData;
    int *groupPtr = weightData;

    for (int g = 0; g < groupCount; g++) {
        groupPtr++;
        uint packed = 0;
        int groupIndex = *groupPtr;
        int affectedCount = weightData[groupIndex + 0x20];
        byte bits = (byte)weightData[groupIndex + 0x30];

        if (bits != 0) {
            packed = FUN_100af6ae(weightData[groupIndex + 0x40] * 0x2c + vertexTable, surface);
            if (packed == 0xFFFFFFFF)
                goto fail;
        }

        int *dst = out + pos;
        for (int i = 0; i < affectedCount; i++) {
            uint idx = (1u << (bits & 0x1F)) - 1u) & packed;
            packed >>= (bits & 0x1F);

            if (weightData[idx + groupIndex * 8 + 0x50] < 0) {
                *dst = 0;
            } else {
                int v = FUN_100af6ae(weightData[idx + groupIndex * 8 + 0x50] * 0x2c + vertexTable, surface);
                *dst = v;
                if (v == -1)
                    goto fail;
            }
            dst++;
        }
        pos += affectedCount;
    }

    if (*(param_2 + 0x504) > 2) {
        int *idxArray = (int *)(param_2 + 0x30c);
        int *auxPtr = weightData + 0xd3;
        undefined4 *cur = out + 2;

        for (int i = 2; i < *(param_2 + 0x504); i++) {
            uint uVar9 = FUN_100b1e1d(
                weightData[idxArray[0x3F] + 0xd1],
                weightData[*idxArray + 0xd1],
                out[idxArray[0x3F]],
                out[*idxArray],
                *auxPtr
            );

            uint uVar13 = *(param_2 + 0x50c) - uVar9;
            uint local_20 = (uVar9 <= uVar13) ? uVar9 : uVar13;

            uint uVar4 = *cur;
            if (uVar4 == 0) {
                *cur = uVar9 | 0x8000;
            } else {
                int iVar14;
                if (uVar4 < local_20 * 2) { // interpretação aproximada do teste de sinal/overflow
                    if ((int)uVar9 < (int)uVar13)
                        iVar14 = uVar4 - uVar9;
                    else
                        iVar14 = (uVar13 - uVar4) - 1;
                } else if ((uVar4 & 1) == 0) {
                    iVar14 = (int)uVar4 >> 1;
                } else {
                    iVar14 = -((int)(uVar4 + 1) >> 1);
                }
                *cur = iVar14 + uVar9;
                out[idxArray[0x3F]] &= 0x7FFF;
                out[*idxArray] &= 0x7FFF;
            }

            i++;
            auxPtr++;
            idxArray++;
            cur++;
        }
    }

    return out;

fail:
    return NULL;
}
```