# Relatório de tradução — `FUN_100c96ce`

## Nome provável (inferência)

`CopiarDeBufferCircular` / leitura de um buffer circular (ring buffer) para um destino, com callback opcional de transformação.

## Assinatura

```c
int FUN_100c96ce(int param_1, int param_2, int param_3);
```

- `param_1`: ponteiro para estrutura de buffer circular de origem (inferência).
- `param_2`: ponteiro para estrutura de destino/fluxo (inferência).
- `param_3`: código de status/flags de entrada; é retornado, possivelmente ajustado.

## Estruturas e offsets inferidos

### `param_1` — buffer circular de origem

| Offset | Tipo | Uso inferido |
|---|---:|---|
| `+0x28` | `int` | início/base do buffer circular |
| `+0x2c` | `int`/`uint` | fim/capacidade do buffer circular |
| `+0x30` | `uint` | cursor de leitura atual |
| `+0x34` | `uint` | cursor/limite de escrita ou posição de fim lógico |
| `+0x38` | `code *` | callback opcional de processamento/leitura |
| `+0x3c` | `undefined4` | contexto/estado passado e atualizado pelo callback |

### `param_2` — destino/fluxo

| Offset | Tipo | Uso inferido |
|---|---:|---|
| `+0x0c` | `int` | ponteiro atual de escrita no destino |
| `+0x10` | `uint` | quantidade restante a copiar |
| `+0x14` | `int` | quantidade já copiada / posição acumulada |
| `+0x30` | `undefined4` | resultado/estado retornado pelo callback |

## Passo a passo

1. Salva `param_2` em `iVar4` e lê o cursor de leitura `uVar1 = param_1[0x30]`.
2. Lê o limite/cursor `uVar7 = param_1[0x34]`.
3. Salva o ponteiro de destino atual em `local_8 = param_2[0x0c]`.
4. Se `uVar7 < uVar1`, ajusta `uVar7 = param_1[0x2c]`, tratando possível wrap do buffer circular.
5. Lê a quantidade restante do destino: `uVar2 = param_2[0x10]`.
6. Calcula a quantidade contígua disponível até o fim: `uVar6 = uVar7 - uVar1`.
7. Limita a cópia à quantidade restante: se `uVar2 < uVar6`, então `uVar6 = uVar2`.
8. Se houve bytes a copiar e `param_3 == -5`, converte `param_3` para `0` (inferência: normalização de status).
9. Atualiza o destino:
   - `param_2[0x14] += uVar6`
   - `param_2[0x10] = uVar2 - uVar6`
10. Se existir callback em `param_1[0x38]`:
    - chama `callback(param_1[0x3c], uVar1, uVar6)`
    - atualiza `param_1[0x3c]` e `param_2[0x30]` com o retorno.
11. Copia os bytes com `FUN_10076400(local_8, uVar1, uVar6)` (provável `memcpy`/cópia de memória).
12. Avança `local_8` e calcula `iVar3 = uVar1 + uVar6`.
13. Se a leitura atingiu o fim do buffer (`uVar1 + uVar6 == param_1[0x2c]`):
    - faz wrap: `iVar3 = param_1[0x28]`;
    - se `param_1[0x34] == param_1[0x2c]`, ajusta `param_1[0x34] = iVar3`;
    - lê novamente a quantidade restante do destino;
    - calcula a quantidade disponível após o wrap: `uVar7 = param_1[0x34] - iVar3`;
    - limita à quantidade restante;
    - repete a normalização de `param_3` se houver cópia;
    - atualiza contadores do destino;
    - chama callback, se existir;
    - copia com `FUN_10076400`;
    - avança ponteiros e `iVar3`.
14. Atualiza o cursor de leitura: `param_1[0x30] = iVar3`.
15. Atualiza o ponteiro de destino: `param_2_original[0x0c] = local_8`.
16. Retorna `param_3`.

## Chamadas importantes

- `FUN_10076400(dest, src, len)`: provável cópia de memória (`memcpy`/equivalente), usada para transferir bytes da origem para o destino.
- Callback em `param_1 + 0x38`: função opcional chamada com `(contexto, ponteiro_origem, quantidade)`; seu retorno atualiza o contexto em `param_1 + 0x3c` e é armazenado em `param_2 + 0x30`.

## Pseudocódigo limpo

```c
int CopiarDeBufferCircular(int buf, int dst, int status)
{
    int dstOriginal = dst;

    uint readPos = *(uint *)(buf + 0x30);
    uint limitPos = *(uint *)(buf + 0x34);
    int destPtr = *(int *)(dst + 0x0c);

    if (limitPos < readPos) {
        limitPos = *(uint *)(buf + 0x2c);
    }

    uint remaining = *(uint *)(dst + 0x10);
    uint chunk = limitPos - readPos;

    if (remaining < chunk) {
        chunk = remaining;
    }

    if (chunk != 0 && status == -5) {
        status = 0;
    }

    *(int *)(dst + 0x14) += chunk;
    *(uint *)(dst + 0x10) = remaining - chunk;

    if (*(code **)(buf + 0x38) != NULL) {
        undefined4 ctx = (*(code **)(buf + 0x38))(*(undefined4 *)(buf + 0x3c), readPos, chunk);
        *(undefined4 *)(buf + 0x3c) = ctx;
        *(undefined4 *)(dst + 0x30) = ctx;
    }

    FUN_10076400(destPtr, readPos, chunk);
    destPtr += chunk;

    int newReadPos = readPos + chunk;

    if (readPos + chunk == *(int *)(buf + 0x2c)) {
        newReadPos = *(int *)(buf + 0x28);

        if (*(int *)(buf + 0x34) == *(int *)(buf + 0x2c)) {
            *(int *)(buf + 0x34) = newReadPos;
        }

        remaining = *(uint *)(dst + 0x10);
        uint chunk2 = *(int *)(buf + 0x34) - newReadPos;

        if (remaining < chunk2) {
            chunk2 = remaining;
        }

        if (chunk2 != 0 && status == -5) {
            status = 0;
        }

        *(int *)(dst + 0x14) += chunk2;
        *(uint *)(dst + 0x10) = remaining - chunk2;

        if (*(code **)(buf + 0x38) != NULL) {
            undefined4 ctx2 = (*(code **)(buf + 0x38))(*(undefined4 *)(buf + 0x3c), newReadPos, chunk2);
            *(undefined4 *)(buf + 0x3c) = ctx2;
            *(undefined4 *)(dst + 0x30) = ctx2;
        }

        FUN_10076400(destPtr, newReadPos, chunk2);
        destPtr += chunk2;
        newReadPos += chunk2;
    }

    *(int *)(dstOriginal + 0x0c) = destPtr;
    *(int *)(buf + 0x30) = newReadPos;

    return status;
}
```