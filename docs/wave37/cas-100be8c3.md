# Função `FUN_100be8c3` (inferência: processamento de um bloco de stream/áudio)

## Assinatura provável

```c
int FUN_100be8c3(void *stream, int *channelData);
```

- `stream` (`param_1`): objeto/estrutura principal do stream ou mixer.
- `channelData` (`param_2`): ponteiro para array de `int`, com um elemento por canal; usado como base para selecionar o callback do canal e como valor inicial de processamento.

## Passo a passo

1. Lê `totalBlocks = stream[0x11c]` e `secondary = stream[0x188]`.
2. Enquanto a posição atual (`stream[0x7c]/stream[0x80]`) for menor ou igual ao limite (`stream[0x84]/stream[0x88]`), chama a função em `stream[0x190]`; se ela retornar `0`, aborta e retorna `0`.
3. Inicializa o contador de canais `channelIndex = 0`.
4. Obtém o primeiro canal em `channel = stream[0xc4]`.
5. Se `stream[0x24] > 0`, percorre os canais:
   - Se `channel.active` (`channel[0x30]`) for diferente de zero:
     - Obtém um buffer via vtable em `stream[0x04]`, método `+0x20`, usando `secondary[0x48 + channelIndex]`, offset `stream[0x88] * channel[0x0c]`, tamanho `channel[0x0c]` e flag `0`.
     - Se o bloco atual não for o último (`stream[0x88] < totalBlocks - 1`), processa `channel[0x0c]` sub-blocos; caso contrário, processa `channel[0x20] % channel[0x0c]`, ajustando zero para `channel[0x0c]`.
     - Seleciona o callback do canal em `stream[0x19c]`, indexado por `channelIndex`.
     - Para cada sub-bloco:
       - Chama o callback com `stream`, `channel`, ponteiro atual do buffer, valor inicial `channelData[channelIndex]` e índice acumulado.
       - Avança o ponteiro do buffer em `0x80` bytes.
       - Avança o índice acumulado em `channel[0x24]`.
       - Avança o valor de processamento em `channel[0x24] * 4`.
   - Avança para o próximo canal: `channel += 0x54`, `channelIndex++`, ponteiro secundário `+= 4`.
6. Incrementa `stream[0x88]`.
7. Retorna `3` se ainda restam blocos (`stream[0x88] < totalBlocks`), senão `4` (inferência).

## Estruturas e offsets observados

### Objeto principal (`stream`, `param_1`)

| Offset | Uso observado |
|---|---|
| `+0x04` | Ponteiro para vtable/interface; método `+0x20` obtém/locka buffer. |
| `+0x24` | Quantidade de canais/entradas processadas. |
| `+0x7c` | Parte alta da posição atual (inferência). |
| `+0x80` | Parte baixa da posição atual (inferência). |
| `+0x84` | Parte alta do limite (inferência). |
| `+0x88` | Índice do bloco atual / parte baixa do limite; incrementado ao final. |
| `+0xc4` | Ponteiro para o primeiro canal/estrutura de canal. |
| `+0x11c` | Total de blocos (`iVar1`). |
| `+0x188` | Ponteiro para estrutura secundária; em `+0x48` há array de handles/ids. |
| `+0x190` | Ponteiro para função de atualização/preparação. |
| `+0x19c` | Base para array de callbacks por canal. |

### Estrutura de canal (`channel`, tamanho `0x54`)

| Offset | Uso observado |
|---|---|
| `+0x0c` | Tamanho do bloco/subdivisão do canal. |
| `+0x1c` | Quantidade de sub-blocos por iteração. |
| `+0x20` | Total ou valor usado no cálculo do resto do último bloco. |
| `+0x24` | Stride/avanço usado no processamento. |
| `+0x30` | Flag de ativo (`char`). |

### Estrutura secundária (`secondary = stream[0x188]`)

| Offset | Uso observado |
|---|---|
| `+0x48` | Array de valores passados ao método de obtenção de buffer, indexado por canal. |

## Chamadas importantes

- `stream[0x190](stream)`: preparação/atualização antes do processamento; retorno `0` cancela a operação.
- `stream->vtable[0x20](stream, handle, offset, blockSize, 0)`: obtém/locka buffer para o canal e bloco atual.
- `callback(stream, channel, bufferPtr, initialValue, accumulatedIndex)`: processamento específico do canal, selecionado por `stream[0x19c]`.

## Pseudocódigo limpo

```c
int ProcessStreamBlock(void *stream, int *channelData)
{
    int totalBlocks = stream->totalBlocks;          // +0x11c
    void *secondary = stream->secondary;            // +0x188

    // Aguarda/prepara até a posição atual alcançar o limite.
    while (stream->posHigh < stream->limitHigh ||
           (stream->posHigh == stream->limitHigh &&
            stream->posLow <= stream->blockIndex)) {
        if (stream->update(stream) == 0)
            return 0;
    }

    int channelIndex = 0;
    Channel *channel = stream->firstChannel;        // +0xc4

    if (stream->channelCount > 0) {                // +0x24
        uint *handles = &secondary->handles[0];    // secondary + 0x48

        do {
            if (channel->active) {                 // +0x30
                int **bufferList = stream->vtable->lockBuffer(
                    stream,
                    handles[channelIndex],         // secondary + 0x48
                    stream->blockIndex * channel->blockSize, // +0x88 * +0x0c
                    channel->blockSize,            // +0x0c
                    0);

                uint blocksToProcess;
                if (stream->blockIndex < totalBlocks - 1)
                    blocksToProcess = channel->blockSize; // +0x0c
                else {
                    blocksToProcess = channel->totalOrRemainder % channel->blockSize; // +0x20 % +0x0c
                    if (blocksToProcess == 0)
                        blocksToProcess = channel->blockSize;
                }

                ChannelCallback callback =
                    stream->callbacks[channelIndex]; // base +0x19c

                int value = channelData[channelIndex];
                int *buffer = *bufferList;

                if ((int)blocksToProcess > 0) {
                    uint remaining = blocksToProcess;
                    do {
                        int accumulated = 0;
                        uint sub = 0;

                        if (channel->subBlockCount != 0) { // +0x1c
                            do {
                                callback(stream, channel, buffer, value, accumulated);
                                buffer = (int *)((char *)buffer + 0x80);
                                accumulated += channel->stride; // +0x24
                                sub++;
                            } while (sub < channel->subBlockCount);
                        }

                        bufferList++;
                        remaining--;
                        value += channel->stride * 4; // +0x24
                    } while (remaining != 0);
                }
            }

            channelIndex++;
            channel = (Channel *)((char *)channel + 0x54);
            handles++;
        } while (channelIndex < stream->channelCount);
    }

    stream->blockIndex++;                          // +0x88

    return (stream->blockIndex < totalBlocks) ? 3 : 4;
}
```