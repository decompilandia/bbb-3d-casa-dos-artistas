# Relatório de tradução — `FUN_100d2ed8`

## Nome provável
Rotina de mixagem de áudio para um canal/voz: provavelmente `MixSound`/`MixVoice`/`bbMixChannel` (inferência). Ela agenda ou executa a mixagem de `param_3` amostras, consumindo `param_2 * param_3` amostras da origem.

## Assinatura provável
```c
int MixAudio(int source, int step, int count, Voice *voice);
```

- `source` (`param_1`): ponteiro para amostra/objeto de áudio de origem (inferência).
- `step` (`param_2`): passo de consumo da origem por amostra de saída; se `0`, vira `1`; se o produto `step * count` for negativo, a operação é invalidada.
- `count` (`param_3`): quantidade de amostras de saída a processar.
- `voice` (`param_4`): ponteiro para estrutura de canal/voz de destino (inferência).

## Retorno
- `-1`: erro/parâmetros inválidos.
- `0`: operação invalidada por direção negativa (`step * count < 0`).
- `>= 0`: quantidade de amostras de origem efetivamente consumidas (`step * count`, possivelmente reduzida por limite).

## Passo a passo
1. Valida `voice` e `source`; se algum for nulo, força `step = -1`.
2. Se `step * count < 0`, considera direção inválida e retorna `0`.
3. Se `step == 0`, normaliza para `1`.
4. Se `voice->limit != -1` (`+0x34`), calcula a posição base:
   - se `voice->mode == 0` (`+0x20`), usa `voice->position` (`+0x24`);
   - caso contrário, usa `voice->base` (`+0x0c`).
5. Se o consumo ultrapassaria o limite, reduz `count` para caber no intervalo permitido.
6. Se `voice->mode == 0`:
   - enfileira um trabalho de mixagem em um array rotativo de 64 entradas, stride `0x1c`;
   - preenche origem, destino, passo, quantidade e status;
   - incrementa `voice->refCount` (`+0x28`);
   - incrementa o índice rotativo global;
   - notifica o mixer com `FUN_100cea89`;
   - retorna `step * count`.
7. Se `voice->mode != 0`:
   - chama `FUN_100d3282(voice)` para preparação/bloqueio (inferência);
   - chama `FUN_100d2c9f(source, step, count, voice)` para mixagem direta;
   - retorna o valor produzido por essa função.
8. Se o retorno for não negativo, atualiza `voice->position` (`+0x24`) somando as amostras consumidas.
9. Retorna a quantidade consumida.

## Globais / estruturas relevantes

### Globais
- `DAT_1013a890`: índice rotativo da fila de mixagem, mascarado com `0x3f`; incrementado a cada enfileiramento.
- `DAT_1013a888`: contexto/handle do mixer passado para `FUN_100cea89`.
- `DAT_1015aac0` ... `DAT_1015aad9`: array de 64 registros de mixagem, tamanho `0x1c` (28 bytes) cada.

### Estrutura de `voice` (`param_4`)
| Offset | Campo provável | Uso |
|---:|---|---|
| `+0x0c` | `base` | posição base usada em modo direto/streaming |
| `+0x20` | `mode`/`flags` | `0` = enfileiramento assíncrono; diferente de `0` = processamento direto |
| `+0x24` | `position` | posição atual de leitura/mixagem; atualizada ao final |
| `+0x28` | `refCount`/`activeJobs` | incrementado ao enfileirar trabalho |
| `+0x34` | `limit` | limite máximo da posição; `-1` significa sem limite |

### Registro de mixagem enfileirado (`stride 0x1c`)
| Offset relativo | Campo |
|---:|---|
| `+0x00` | status/parâmetro inicial (`0`) |
| `+0x04` | ponteiro para `voice` |
| `+0x08` | ponteiro para `source` |
| `+0x0c` | `step` |
| `+0x10` | `count` |
| `+0x19` | byte de status/controle (`0`) |

## Chamadas importantes
- `FUN_100cea89(DAT_1013a888, 0)`: notifica/atualiza o mixer após enfileirar trabalho (inferência).
- `FUN_100d3282(param_4)`: preparação/bloqueio do canal em modo direto (inferência).
- `FUN_100d2c9f(param_1, param_2, param_3, param_4)`: mixagem direta no canal (inferência).

## Pseudocódigo limpo
```c
int MixAudio(int source, int step, int count, Voice *voice)
{
    if (voice == NULL || source == NULL) {
        step = -1;
    } else if (step * count < 0) {
        step = 0;
    } else {
        if (step == 0)
            step = 1;

        if (voice->limit != -1) {
            int base = (voice->mode == 0) ? voice->position : voice->base;

            if ((unsigned)(voice->limit + 1) < (unsigned)(step * count + base)) {
                count = ((voice->limit - base) + 1) / step;
            }
        }

        if (voice->mode == 0) {
            int idx = (mixQueueTail & 0x3f) * 0x1c;

            mixQueue[idx + 0x00] = 0;
            mixQueue[idx + 0x04] = 0;        // campo status dword
            mixQueue[idx + 0x08] = voice;     // +0x04 real? ver tabela
            mixQueue[idx + 0x0c] = source;    // inferência de layout
            mixQueue[idx + 0x10] = step;
            mixQueue[idx + 0x14] = count;
            mixQueue[idx + 0x19] = 0;

            voice->refCount++;
            mixQueueTail++;

            NotifyMixer(mixerContext, 0);
            step = step * count;
        } else {
            PrepareVoice(voice);
            step = MixDirect(source, step, count, voice);
        }

        if (step >= 0) {
            voice->position += step;
        }
    }

    return step;
}
```

> Observação: o pseudocódigo acima preserva a lógica do decompilado. O mapeamento exato dos campos do registro enfileirado deve ser confirmado, pois o decompilado usa aritmética de ponteiros sobre `DAT_1015aac0`; a tabela de offsets é a interpretação mais provável (inferência).