# Relatório de tradução — `FUN_100f5aa7`

## Nome provável
`processar_blocos_audio_em_canais` (inferência): acumula amostras de blocos obtidos de uma fonte em buffers separados por canal.

## Parâmetros
- `param_1`: ponteiro para estrutura de fonte/bloco de áudio (inferência).
  - `*param_1` (`param_1[0]`): quantidade de `float`s por bloco.
  - `param_1[3]`: base dos dados `float` dos blocos.
- `param_2`: ponteiro para array de ponteiros para buffers `float` de canais (inferência).
- `param_3`: offset inicial em amostras, usado para calcular o frame inicial (inferência).
- `param_4`: número de canais (inferência).
- `param_5`: contexto/handle passado ao produtor de blocos (inferência).
- `param_6`: quantidade adicional de amostras a processar, usada no limite final (inferência).

## Retorno
- `0`: processamento concluído/limite atingido.
- `-1` (`0xffffffff`): `FUN_100f56eb` retornou `-1`, indicando fim de dados ou erro (inferência).

## Passo a passo
1. Calcula o frame inicial: `iVar2 = param_3 / param_4`.
2. Inicializa o índice de canal atual: `iVar5 = 0`.
3. Entra em loop infinito.
4. Se o frame atual já atingiu ou passou do frame final `((param_6 + param_3) / param_4)`, retorna `0`.
5. Chama `FUN_100f56eb(param_1, param_5)` para obter o próximo bloco.
6. Se o resultado for `-1`, sai do loop e retorna `-1`.
7. Calcula o ponteiro para o bloco obtido:
   `pfVar4 = param_1[3] + (*param_1) * bloco * 4`.
8. Para cada um dos `*param_1` floats do bloco:
   - lê o ponteiro do canal atual em `param_2[iVar5]`;
   - incrementa `iVar5`;
   - acumula o float do bloco no buffer do canal no frame atual:
     `buffer_canal[iVar2] += *pfVar4`;
   - se `iVar5 == param_4`, reinicia o canal para `0` e avança o frame: `iVar2++`;
   - avança para o próximo float do bloco.
9. Repete até atingir o limite ou não haver mais blocos.

## Globais / estruturas e offsets
- Estrutura apontada por `param_1`:
  - offset `0` (`*param_1`): número de floats por bloco.
  - offset `12` (`param_1[3]`): base dos dados float dos blocos.
- Array apontado por `param_2`:
  - offset `iVar5 * 4`: ponteiro para o buffer float do canal atual.
- Buffer de canal:
  - offset `iVar2 * 4`: amostra/frame atual acumulada.

## Chamadas importantes
- `FUN_100f56eb(param_1, param_5)`: obtém o índice do próximo bloco; retorna `-1` em fim/erro (inferência).

## Pseudocódigo limpo
```c
uint32 processar_blocos_audio_em_canais(
    AudioSrc *src,
    int **channelBuffers,
    int startSample,
    int channelCount,
    void *context,
    int extraSamples)
{
    int frame = startSample / channelCount;
    int channel = 0;

    while (1) {
        int endFrame = (extraSamples + startSample) / channelCount;
        if (endFrame <= frame) {
            return 0;
        }

        int blockIndex = FUN_100f56eb(src, context);
        if (blockIndex == -1) {
            break;
        }

        float *block = (float *)(src->base + src->floatsPerBlock * blockIndex * 4);

        for (int i = 0; i < src->floatsPerBlock; i++) {
            float *buffer = (float *)channelBuffers[channel];
            channel++;

            buffer[frame] += *block;

            if (channel == channelCount) {
                channel = 0;
                frame++;
            }

            block++;
        }
    }

    return 0xFFFFFFFF;
}
```