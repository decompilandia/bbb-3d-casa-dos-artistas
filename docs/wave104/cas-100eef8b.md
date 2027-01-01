# Relatório de tradução — `FUN_100eef8b`

## Nome provável (inferência)
`ConsultaBuffersCircularesStream` / função de obtenção de contagens de bytes em dois buffers circulares de um stream.

## Assinatura inferida
```c
int FUN_100eef8b(byte *stream, int *outBuffer1Bytes, int *outBuffer2Bytes);
```

## Parâmetros
- `param_1` (`byte *`): ponteiro para objeto stream/buffer (inferência). O byte em offset `0x00` contém flags de estado.
- `param_2` (`int *`): saída para a contagem calculada do primeiro buffer circular.
- `param_3` (`int *`): saída para a contagem calculada do segundo buffer circular.

## Passo a passo
1. Zera `*param_3` e `*param_2`.
2. Verifica se `param_1` não é nulo e se o bit 0 do byte em `param_1[0]` é `0`.
   - Se a condição falhar, retorna `0`.
3. Lê `uVar1 = *(uint *)(param_1 + 0x20)` e `uVar2 = *(uint *)(param_1 + 0x24)`.
4. Calcula o tamanho do primeiro buffer como `*(int *)(param_1 + 0x1c) - *(int *)(param_1 + 0x18)`.
5. Se `uVar1 < uVar2`, calcula:
   - `*param_2 = tamanhoBuffer1 - uVar2 + uVar1`
   - Caso contrário: `*param_2 = uVar1 - uVar2`
6. Lê `uVar1 = *(uint *)(param_1 + 0x30)` e `uVar2 = *(uint *)(param_1 + 0x34)`.
7. Calcula o tamanho do segundo buffer como `*(int *)(param_1 + 0x2c) - *(int *)(param_1 + 0x28)`.
8. Se `uVar1 < uVar2`, calcula:
   - `*param_3 = tamanhoBuffer2 - uVar2 + uVar1`
   - Caso contrário: `*param_3 = uVar1 - uVar2`
9. Retorna `1`.

## Globais / estrutura inferida
Não há globais explícitas. Estrutura inferida a partir de `param_1`:

| Offset | Tipo inferido | Uso |
|---|---:|---|
| `0x00` | `byte` | Flags de estado; bit 0 indica estado inválido/indisponível (inferência) |
| `0x18` | `int` | Base/início do primeiro buffer circular (inferência) |
| `0x1c` | `int` | Limite/fim do primeiro buffer circular (inferência) |
| `0x20` | `uint` | Ponteiro/índice A do primeiro buffer |
| `0x24` | `uint` | Ponteiro/índice B do primeiro buffer |
| `0x28` | `int` | Base/início do segundo buffer circular (inferência) |
| `0x2c` | `int` | Limite/fim do segundo buffer circular (inferência) |
| `0x30` | `uint` | Ponteiro/índice A do segundo buffer |
| `0x34` | `uint` | Ponteiro/índice B do segundo buffer |

A fórmula usada é típica de diferença circular entre dois ponteiros/índices em um buffer.

## Chamadas importantes
Nenhuma chamada de função é feita por `FUN_100eef8b`.

## Pseudocódigo limpo
```c
int ConsultaBuffersCircularesStream(byte *stream, int *outBuffer1Bytes, int *outBuffer2Bytes)
{
    *outBuffer2Bytes = 0;
    *outBuffer1Bytes = 0;

    if (stream == NULL)
        return 0;

    if ((stream[0] & 1) != 0)
        return 0;

    /* Primeiro buffer circular */
    {
        uint ptrA = *(uint *)(stream + 0x20);
        uint ptrB = *(uint *)(stream + 0x24);
        int bufferSize = *(int *)(stream + 0x1c) - *(int *)(stream + 0x18);

        if (ptrA < ptrB)
            *outBuffer1Bytes = bufferSize - ptrB + ptrA;
        else
            *outBuffer1Bytes = ptrA - ptrB;
    }

    /* Segundo buffer circular */
    {
        uint ptrA = *(uint *)(stream + 0x30);
        uint ptrB = *(uint *)(stream + 0x34);
        int bufferSize = *(int *)(stream + 0x2c) - *(int *)(stream + 0x28);

        if (ptrA < ptrB)
            *outBuffer2Bytes = bufferSize - ptrB + ptrA;
        else
            *outBuffer2Bytes = ptrA - ptrB;
    }

    return 1;
}
```