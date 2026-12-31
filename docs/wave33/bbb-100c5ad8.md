# Relatório de tradução — `FUN_100c5ad8`

## Nome provável (inferência)
`RenderizarBlocoDeStream` / mixer de bloco de áudio de stream: garante dados de origem disponíveis, processa os canais ativos e avança o índice do bloco atual.

## Parâmetros
- `param_1`: ponteiro para a estrutura de estado do stream/mixer.
- `param_2`: ponteiro para array de bases de saída por canal (`int *`, usado como `int **` na prática).

## Passo a passo
1. Lê `totalBlocks` em `param_1 + 0x11c` e o gerenciador de buffers em `param_1 + 0x188`.
2. Enquanto a posição atual (`+0x7c/+0x80`) for menor ou igual à posição alvo (`+0x84/+0x88`), chama a função de preenchimento apontada por `*(param_1 + 0x190)`; se ela retornar 0, aborta retornando 0.
3. Se `channelCount` (`+0x24`) for maior que 0, percorre os descritores de canal começando em `+0xc4`, com passo `0x54`.
4. Para cada canal ativo (`desc + 0x30 != 0`):
   - Obtém ponteiro para blocos via método `+0x20` do objeto em `param_1 + 0x04`, usando handle em `bufMgr + 0x48`, offset `targetBlock * blockSize`, tamanho `blockSize`, flags 0.
   - Define quantos sub-blocos processar: `blockSize` (`desc + 0x0c`) se não for o último bloco; caso contrário, `totalSamples % blockSize`, ou `blockSize` se o resto for 0.
   - Obtém callback em tabela `param_1 + 0x19c`, com índice aparente `i + 1` (inferência).
   - Para cada sub-bloco:
     - Se `voiceCount` (`desc + 0x1c`) for maior que 0, chama o callback para cada voz, avançando o ponteiro do chunk em `0x80` e o índice de voz em `step` (`desc + 0x24`).
     - Avança para o próximo bloco e incrementa o offset de saída em `step * 4`.
5. Incrementa o índice do bloco atual em `param_1 + 0x88`.
6. Retorna 3 se ainda houver blocos a processar, ou 4 se terminou (inferência).

## Globais/estruturas (offsets)
### Estado do stream (`param_1`)
| Offset | Uso inferido |
|---|---|
| `+0x04` | Ponteiro para objeto com método de lock de buffer em `+0x20` |
| `+0x24` | Quantidade de canais/descritores |
| `+0x7c` | Posição atual, parte alta |
| `+0x80` | Posição atual, parte baixa |
| `+0x84` | Posição alvo, parte alta |
| `+0x88` | Índice/bloco atual e parte baixa da posição alvo |
| `+0xc4` | Ponteiro para array de descritores de canal |
| `+0x11c` | Total de blocos |
| `+0x188` | Ponteiro para gerenciador de buffers |
| `+0x190` | Ponteiro para objeto de preenchimento; primeiro método é chamado |
| `+0x19c` | Ponteiro para tabela de callbacks |

### Descritor de canal (tamanho `0x54`)
| Offset | Uso inferido |
|---|---|
| `+0x0c` | Tamanho do bloco (`blockSize`) |
| `+0x1c` | Quantidade de vozes |
| `+0x20` | Total de samples |
| `+0x24` | Passo (`step`) |
| `+0x30` | Flag de ativo |

### Gerenciador de buffers (`param_1 + 0x188`)
| Offset | Uso inferido |
|---|---|
| `+0x48` | Array de handles de buffer, um por canal |

## Chamadas importantes
- Função de preenchimento: `(*(code *)**(undefined4 **)(param_1 + 0x190))(param_1)`.
- Lock de buffer: `(*(code **)(*(int *)(param_1 + 4) + 0x20))(param_1, handle, targetBlock * blockSize, blockSize, 0)`.
- Callback por canal/voz: `pcVar3(param_1, desc, chunkPtr, outOffset, voiceIndex)`.

## Pseudocódigo limpo
```c
int RenderizarBlocoDeStream(StreamState *s, int **basesSaida)
{
    uint totalBlocos = s->totalBlocos;          // +0x11c
    void *gerBuffers = s->gerBuffers;            // +0x188

    while (s->posAtualHigh < s->posAlvoHigh ||
           (s->posAtualHigh == s->posAlvoHigh &&
            s->posAtualLow <= s->posAlvoLow)) {
        if (!s->preenchedor->Preencher(s))       // +0x190
            return 0;
    }

    if (s->qtdCanais > 0) {                     // +0x24
        CanalDesc *desc = s->canais;             // +0xc4
        void **handles = (void **)(gerBuffers + 0x48);
        int **saida = basesSaida;

        for (int i = 0; i < s->qtdCanais; i++, desc++, handles++, saida++) {
            if (!desc->ativo)                    // +0x30
                continue;

            int **blocos = (int **)s->objBuffer->Lock(
                s, *handles,
                s->blocoAtual * desc->tamanhoBloco, // +0x88, +0x0c
                desc->tamanhoBloco, 0);             // +0x0c

            uint qtdSubBlocos;
            if (s->blocoAtual < totalBlocos - 1)
                qtdSubBlocos = desc->tamanhoBloco; // +0x0c
            else {
                qtdSubBlocos = desc->totalSamples % desc->tamanhoBloco; // +0x20, +0x0c
                if (qtdSubBlocos == 0)
                    qtdSubBlocos = desc->tamanhoBloco;
            }

            RenderFn fn = s->callbacks[i + 1];   // +0x19c, índice inferido
            int offsetSaida = *saida;

            for (uint b = 0; b < qtdSubBlocos; b++) {
                int *chunk = *blocos;
                int indiceVoz = 0;
                uint v = 0;
                int *p = chunk;

                if (desc->qtdVozes != 0) {        // +0x1c
                    do {
                        fn(s, desc, p, offsetSaida, indiceVoz);
                        p = (int *)((char *)p + 0x80);
                        indiceVoz += desc->passo; // +0x24
                        v++;
                    } while (v < desc->qtdVozes);
                }

                blocos++;
                offsetSaida += desc->passo * 4;   // +0x24
            }
        }
    }

    s->blocoAtual++;                             // +0x88

    return (s->blocoAtual < totalBlocos) ? 3 : 4; // status inferido
}
```