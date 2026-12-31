# Relatório de `FUN_100da3f6`

## Nome provável
Decodificador de blocos/linhas em estilo **IMA ADPCM** (inferência). Nome sugerido: `DecodeIMAADPCMRows` ou `ADPCM_DecodeRows`.

## Assinatura inferida
```c
unsigned char FUN_100da3f6(
    uint *src,
    short *dst,
    int rowCount,
    int srcStrideBytes,
    int samplesPerRow,
    int dstStrideSamples
);
```

## Parâmetros
- `param_1` (`src`): ponteiro para dados de origem. O primeiro `uint` de cada linha contém a amostra inicial nos 16 bits baixos e o índice de passo nos bits 16..23.
- `param_2` (`dst`): ponteiro de saída para amostras `short`.
- `param_3` (`rowCount`): número de linhas/blocos a processar.
- `param_4` (`srcStrideBytes`): avanço em bytes entre linhas de origem. É somado como inteiro ao ponteiro, não como múltiplo de `uint` (inferência pelo cast `(uint *)((int)param_1 + param_4)`).
- `param_5` (`samplesPerRow`): número de amostras por linha/bloco.
- `param_6` (`dstStrideSamples`): avanço em amostras (`short`) entre posições de saída.

## Globais / tabelas / chamadas importantes
- `DAT_101039d0`: tabela de deltas do índice, acessada como `int *`, indexada pelo nibble `0..15` (inferência: tabela de índice do IMA ADPCM).
- `DAT_10103a10`: tabela de passos, acessada como `short *`, indexada pelo índice atual `0..0x58` (inferência: tabela de step do IMA ADPCM).
- `FUN_100da39d`: função auxiliar que decodifica um nibble ADPCM em uma nova amostra, recebendo nibble, amostra anterior e passo atual (inferência).
- Retorno: `1` em sucesso; `0` se o índice inicial for maior que `0x58`.

## Passo a passo
1. Se `rowCount == 0`, retorna `1` sem processar.
2. Ajusta o contador e entra no laço por linhas.
3. Lê o primeiro `uint` da linha:
   - amostra inicial = 16 bits baixos;
   - índice = byte nos bits 16..23.
4. Se `índice > 0x58`, retorna `0`.
5. Escreve a amostra inicial na saída.
6. Posiciona um ponteiro de bytes imediatamente após o primeiro `uint`.
7. Para as amostras restantes da linha:
   - avança a saída por `dstStrideSamples`;
   - lê um byte compactado;
   - usa o nibble baixo para decodificar uma amostra via `FUN_100da39d`;
   - atualiza o índice com `DAT_101039d0[nibble]`, com clamp para `0..0x58`;
   - escreve a amostra;
   - avança a saída novamente;
   - se restava apenas uma amostra, encerra o par;
   - caso contrário, repete o processo com o nibble alto, usando a amostra recém-decodificada.
8. Avança a origem por `srcStrideBytes` bytes.
9. Repete até processar todas as linhas.
10. Retorna `1`.

## Pseudocódigo limpo
```c
unsigned char DecodeIMAADPCMRows(
    uint *src,
    short *dst,
    int rowCount,
    int srcStrideBytes,
    int samplesPerRow,
    int dstStrideSamples)
{
    if (rowCount == 0)
        return 1;

    rowCount--;

    do {
        uint index = (src[0] >> 16) & 0xFF;
        unsigned char *p = (unsigned char *)(src + 1);

        short prev = (short)src[0];
        int prevSample = prev;

        if (index > 0x58)
            return 0;

        *dst = prev;

        int remaining = samplesPerRow - 1;
        while (remaining != 0) {
            dst += dstStrideSamples;

            unsigned char packed = *p++;
            unsigned int nibble = packed & 0x0F;

            int sample = FUN_100da39d(
                nibble,
                prevSample,
                (int)(short)DAT_10103a10[index]
            );

            index = (uint)((int)DAT_101039d0[nibble] + (int)index);
            if ((int)index < 0)
                index = 0;
            else if (index > 0x58)
                index = 0x58;

            *dst = (short)sample;
            dst += dstStrideSamples;

            if (remaining == 1) {
                remaining -= 2;
                break;
            }

            nibble = packed >> 4;

            prevSample = FUN_100da39d(
                nibble,
                sample,
                (int)(short)DAT_10103a10[index]
            );

            index = (uint)((int)DAT_101039d0[nibble] + (int)index);
            if ((int)index < 0)
                index = 0;
            else if (index > 0x58)
                index = 0x58;

            *dst = (short)prevSample;

            remaining -= 2;
        }

        src = (uint *)((int)src + srcStrideBytes);

        int hasMore = rowCount != 0;
        rowCount--;
    } while (hasMore);

    return 1;
}
```