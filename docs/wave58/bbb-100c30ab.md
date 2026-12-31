# Relatório de função decompilada

## Nome provável (inferência)
`ProcessChunkedStridedCopy` — rotina que percorre um conjunto de linhas/blocos em chunks e invoca um callback de cópia/transferência com ponteiro de origem, offset de destino e tamanho. Nome é inferência; função original `FUN_100c30ab`.

## Assinatura
```c
void FUN_100c30ab(void* param_1, int* param_2, char param_3);
```

## Parâmetros
- `param_1` (`undefined4`): contexto/opaco passado ao callback (inferência).
- `param_2` (`int*`): ponteiro para estrutura descritora em formato de array de `int` (campos abaixo).
- `param_3` (`char`): seletor de callback — `0` usa `param_2[10]`, caso contrário usa `param_2[11]`.

## Campos da estrutura `param_2` (índices de int; byte offset = índice×4)
| Índice | Byte offset | Uso observado |
|---|---|---|
| `[0]` | 0x00 | Ponteiro para array de ponteiros de origem; elemento acessado como `*(param_2[0] + iVar5*4)` (inferência: array de `void*`/`int*`). |
| `[1]` | 0x04 | Limite superior (linhas/unidades) usado para clamp do chunk. |
| `[2]` | 0x08 | Stride (unidades por linha/bloco); multiplica contagens para obter tamanho. |
| `[4]` | 0x10 | Total de linhas/unidades a processar (`iVar3` inicial). |
| `[5]` | 0x14 | Tamanho do chunk em linhas/unidades (`chunkRows`). |
| `[6]` | 0x18 | Offset inicial em linhas/unidades (`startRow`). |
| `[7]` | 0x1C | Outro limite superior usado para clamp do chunk. |
| `[10]` | 0x28 | Ponteiro de função (callback) usado quando `param_3 == 0`. |
| `[11]` | 0x2C | Ponteiro de função (callback) usado quando `param_3 != 0`. |

## Passo a passo
1. Inicializa `iVar5 = 0` (cursor de linha atual).
2. `iVar1 = param_2[2]` (stride).
3. `iVar4 = param_2[6] * iVar1` (offset de destino inicial em unidades de stride).
4. `iVar3 = param_2[4]` (total).
5. Se `total > 0`, entra em loop:
   - `iVar2 = total - iVar5` (restante).
   - Se `param_2[5] < restante`, `iVar2 = param_2[5]` (limita ao chunk).
   - `iVar3 = param_2[7] - (param_2[6] + iVar5)`; se `<= iVar2`, `iVar2 = iVar3` (clamp pelo limite 7).
   - `iVar3 = param_2[1] - (param_2[6] + iVar5)`; se `<= iVar2`, `iVar2 = iVar3` (clamp pelo limite 1).
   - Se `iVar2 < 1`, retorna imediatamente.
   - `iVar2 = iVar2 * iVar1` (converte contagem em tamanho).
   - Obtém ponteiro de origem: `*(param_2[0] + iVar5*4)`.
   - Se `param_3 == 0`: chama `param_2[10](param_1, param_2+10, src, iVar4, iVar2)`.
   - Senão: chama `param_2[11](param_1, param_2+10, src, iVar4, iVar2)`.
   - `iVar5 += param_2[5]` (avança pelo tamanho do chunk).
   - `iVar3 = param_2[4]` (restaura total para condição do loop).
   - `iVar4 += iVar2` (avança offset de destino).
   - Repete enquanto `iVar5 < total`.

## Globais/estruturas
- Nenhuma global explícita no trecho; toda a configuração vem via `param_2`.
- Estrutura é acessada como array de `int`; campos listados acima. Inferência: descritor de transferência de dados (possivelmente textura/malha) com callbacks de cópia.

## Chamadas importantes
- Callback indireto `param_2[10]` (quando `param_3 == 0`).
- Callback indireto `param_2[11]` (quando `param_3 != 0`).
- Assinatura inferida do callback: `void cb(void* ctx, void* descTail, void* src, int dstOffset, int size)`.

## Pseudocódigo limpo
```c
void ProcessChunkedStridedCopy(void* ctx, int* d, char useAlt) {
    int stride    = d[2];          // param_2[2]
    int dstOff    = d[6] * stride; // param_2[6] * stride
    int total     = d[4];          // param_2[4]
    int row       = 0;

    while (row < total) {
        int chunk = total - row;
        if (d[5] < chunk) chunk = d[5];                 // limita ao chunk

        int rem7 = d[7] - (d[6] + row);
        if (rem7 <= chunk) chunk = rem7;                 // clamp por d[7]

        int rem1 = d[1] - (d[6] + row);
        if (rem1 <= chunk) chunk = rem1;                 // clamp por d[1]

        if (chunk < 1) return;

        int size = chunk * stride;
        void* src = *(void**)(d[0] + row * 4);          // array de ponteiros de origem

        if (!useAlt)
            ((void(*)(void*,void*,void*,int,int))d[10])(ctx, d + 10, src, dstOff, size);
        else
            ((void(*)(void*,void*,void*,int,int))d[11])(ctx, d + 10, src, dstOff, size);

        row    += d[5];
        dstOff += size;
    }
}
```