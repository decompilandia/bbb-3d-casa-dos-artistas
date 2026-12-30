# Relatório de reversão — `FUN_100defa3`

## Identificação

- **Nome provável:** `AtualizarCanaisDoModulo` *(inferência)*  
  Processa uma linha/row de um módulo musical estilo tracker (MOD/S3M/IT) e atualiza efeitos, volume, pitch e vozes dos canais.
- **Assinatura observada:** `void FUN_100defa3(int param_1)`
- **Parâmetro:** `param_1` = ponteiro para a estrutura de estado do player/módulo *(inferência)*.
- **Retorno:** nenhum.

## Objetivo provável

A função lê a row atual do padrão em execução, interpreta comandos/efeitos por canal e, em seguida, aplica essas mudanças às vozes ativas de cada canal (volume, pitch, pan, disparo/parada de voz).

## Estruturas e offsets relevantes

### Estado do player (`param_1`)

| Offset | Uso observado | Interpretação provável |
|---|---|---|
| `+0x134` | tabela de padrões | base da tabela de padrões |
| `+0x138` | tabela de samples | base da tabela de samples |
| `+0x140` | array de canais | base do array de canais |
| `+0x15c` | limite de samples | quantidade de samples válidos |
| `+0x160` | limite do loop | quantidade de canais |
| `+0x16c + i` | byte por canal | parâmetro por canal, usado em comando atrasado |
| `+0x4b4` | fator de escala | escala de volume, usado com `>> 7` |
| `+0x5d0` | contador/tick | tick atual do módulo |
| `+0x5dc` | linha atual | row atual do padrão |
| `+0x5e0` | ponteiro/ordem | usada para obter padrão atual; expressão ofuscada *(inferência)* |
| `+0x600` | limiar | limiar para ativar flag de corte/parada |

### Canal (tamanho `0x7c` bytes)

| Offset | Uso observado | Interpretação provável |
|---|---|---|
| `+0x10` | cabeça de lista ligada | lista de vozes do canal; se aponta para si, está vazia |
| `+0x20` | byte | índice do sample atual |
| `+0x21` | byte | nota atual |
| `+0x24` | `undefined4` | valor base de pitch, usado em comando atrasado |

### Nó de voz (array de `undefined4`)

| Índice | Offset | Uso observado | Interpretação provável |
|---|---|---|---|
| `[0]` | 0 | próximo nó | ponteiro de lista ligada |
| `[4]` | 16 | ponteiro interno | estrutura de voz/dispositivo |
| `[6]` | 24 | handle | handle de áudio/sample |
| `[8]` | 32 | byte de flags | bits de estado/efeitos |
| `[9]` | 36 | int | base de pitch/período |
| `[10]` | 40 | int | volume |
| `[11]` | 44 | int | índice/parâmetro de volume |
| `[12]` | 48 | int | pan/delta de pan |
| `[13]` | 52 | int | delta de pitch |

### Sample (`local_10`)

| Offset | Uso observado | Interpretação provável |
|---|---|---|
| `+0x148` | frequência base | base para conversão nota→frequência |
| `+300` | valor padrão | volume padrão usado em comando atrasado |

### Globais importantes

| Símbodo/constante | Uso |
|---|---|
| `DAT_1015aa20` | voz padrão/fallback quando lista vazia |
| `DAT_1015b1e0`, `DAT_1015b1f0`, `DAT_1015b1f4`, `_DAT_1015b2dc` | voz fallback alocada dinamicamente |
| `s_Invalid_Sample_1011baa0` | sample inválido |
| `0xDA7600` | constante de período/frequência |
| `0x7c` | tamanho do canal |
| `0x05` | tamanho do evento por canal |
| `0x40` | volume máximo |
| `0x38` | mínimo da base de pitch |

## Chamadas importantes

| Chamada | Papel provável |
|---|---|
| `FUN_100de8f6(note, baseFreq)` | converte nota em frequência |
| `FUN_100de90e(channel)` | liberação/portamento de nota *(inferência)* |
| `FUN_100de956(channel)` | efeito/ação de canal *(inferência)* |
| `FUN_100e5082(channel)` | efeito/ação de canal *(inferência)* |
| `FUN_100ca74c(player, channel)` | aloca voz dinamicamente |
| `FUN_100c3b37()` | contador/temporizador usado no limiar |
| `FUN_100c4e35(voicePtr+0x10, sample)` | associa sample à voz |
| `FUN_100c514a(handle, volume)` | aplica volume |
| `FUN_100c5311(handle, pitch)` | aplica pitch |
| `FUN_100c4f6b(handle, period)` | aplica período/frequência |
| `FUN_100c4ec0(handle)` | para a voz |

## Passo a passo

1. Calcula o ponteiro para a row atual do padrão.
   - Usa tabela de padrões, ordem atual, row atual e quantidade de canais.
   - Se o ponteiro for zero ou não houver canais, retorna.

2. Para cada canal:
   - Obtém a estrutura do canal.
   - Seleciona o sample atual; se índice inválido, usa sample inválido.
   - Obtém a voz ativa; se a lista estiver vazia, usa voz padrão.
   - Lê o comando (`event[-1]`) e o parâmetro (`event[0]`).
   - Separa parâmetro em nibble alto (`hi`) e baixo (`lo`).
   - Zera deltas de pan/pitch e flags da voz.

3. Interpreta o comando:
   - `0`: arpeggio; calcula delta de pitch conforme tick `% 3`.
   - `1`: slide de pitch para baixo, com clamp mínimo.
   - `2`: slide de pitch para cima.
   - `3`: chama `FUN_100de90e`.
   - `4`: chama `FUN_100e5082`.
   - `5`: chama `FUN_100de90e`, depois ajuste de volume.
   - `6`: chama `FUN_100e5082`, depois ajuste de volume.
   - `7`: chama `FUN_100de956`.
   - `0xA`: volume slide.
   - `0xE`: comandos estendidos:
     - `0xE9`: retrig condicional.
     - `0xEC`: note cut condicional.
     - `0xED`: note delay/alocação de voz e ajustes condicionais.
   - Comandos com ajuste de volume usam nibble alto para aumentar e nibble baixo para diminuir, com clamp em `0..0x40`.

4. Após interpretar o comando, percorre a lista de vozes do canal:
   - Limpa flag de pitch se a soma de pitch for zero.
   - Ativa flag de corte se pan+volume estiver abaixo do limiar e o temporizador permitir.
   - Se flag de sample estiver ativa, associa sample.
   - Se flag de volume estiver ativa, aplica volume.
   - Se flag de pitch estiver ativa, aplica pitch.
   - Se flag de período estiver ativa, aplica período/frequência.
   - Se flag de corte estiver ativa, para a voz e zera estado interno.

5. Avança para o próximo canal, próximo evento e próxima entrada do array de canais.

## Pseudocódigo limpo

```c
void AtualizarCanaisDoModulo(PlayerState *s)
{
    /* Expressão ofuscada: obtém ponteiro da row atual do padrão. */
    byte *row = ObterRowAtualDoPadrao(s);
    if (row == NULL) return;
    if (s->channelCount <= 0) return;

    byte *event = row + 4;          /* cada canal consome 5 bytes */
    int channelOffset = 0;
    int channelNo = 0;

    do {
        Channel *ch = (Channel *)(s->channels + channelOffset);

        Sample *sample;
        if (ch->sampleIndex < s->sampleCount)
            sample = s->samples[ch->sampleIndex];
        else
            sample = &invalidSample;

        VoiceNode *voice = ch->voiceHead;
        if (voice == &ch->voiceHead)   /* lista vazia */
            voice = &defaultVoice;

        byte cmd   = event[-1];
        byte param = event[0];
        byte lo    = param & 0x0F;
        byte hi    = param >> 4;

        voice->panDelta   = 0;
        voice->pitchDelta = 0;
        voice->flags      = 0;

        if (cmd < 6) {
            switch (cmd) {
                case 5:
                    NoteReleaseOrPortamento(ch);
                    goto volumeAdjust;

                case 0:
                    if (param != 0) {
                        int baseNote = ch->note;
                        if (s->tick % 3 == 1)
                            voice->pitchDelta =
                                Freq(baseNote + hi, sample->baseFreq) -
                                Freq(baseNote, sample->baseFreq);
                        else if (s->tick % 3 == 2)
                            voice->pitchDelta =
                                Freq(baseNote + lo, sample->baseFreq) -
                                Freq(baseNote, sample->baseFreq);
                        voice->flags |= 0x01;
                    }
                    break;

                case 1:
                    voice->pitchBase += param * -4;
                    if (voice->pitchBase < 0x38)
                        voice->pitchBase = 0x38;
                    voice->flags |= 0x01;
                    break;

                case 2:
                    voice->pitchBase += param * 4;
                    voice->flags |= 0x01;
                    break;

                case 3:
                    NoteReleaseOrPortamento(ch);
                    break;

                case 4:
                    ChannelEffect(ch);
                    break;
            }
        } else {
            if (cmd != 6) {
                if (cmd == 7) {
                    TremoloOrEffect(ch);
                } else if (cmd == 0x0A) {
                    if (hi == 0) {
                        if (lo != 0) {
                            voice->volume -= lo;
                            if (voice->volume < 0) voice->volume = 0;
                        }
                    } else {
                        voice->volume += hi;
                        if (voice->volume > 0x40) voice->volume = 0x40;
                    }
                    voice->flags |= 0x02;
                } else if (cmd == 0x0E) {
                    if (hi == 9) {
                        if (lo != 0 && (s->tick % lo == 0))
                            voice->flags |= 0x0E;
                    } else if (hi == 0x0C) {
                        if (s->tick == lo)
                            voice->volume = 0;
                    } else if (hi == 0x0D) {
                        if (s->tick == lo) {
                            if (voice == &defaultVoice) {
                                voice = AllocateVoice(s, ch);
                                if (voice == NULL)
                                    voice = &fallbackVoice;
                            }
                            if (event[-3] != 0) {
                                voice->flags |= 0x02;
                                voice->volume = sample->defaultVolume;
                            }
                            voice->volumeIndex = s->perChannelBytes[channelNo];
                            voice->flags |= 0x0D;
                            voice->pitchBase = ch->basePitch;
                        } else {
                            voice->flags &= 0xF4;
                        }
                    }
                }
                goto afterCommand;
            }

            ChannelEffect(ch);
            goto volumeAdjust;
        }

    volumeAdjust:
        if (hi == 0) {
            if (lo != 0) {
                voice->volume -= lo;
                if (voice->volume < 0) voice->volume = 0;
            }
        } else {
            voice->volume += hi;
            if (voice->volume > 0x40) voice->volume = 0x40;
        }
        voice->flags |= 0x02;

    afterCommand:

        for (VoiceNode *v = ch->voiceHead; v != &ch->voiceHead; v = v->next) {
            if (v->pitchBase + v->pitchDelta == 0)
                v->flags &= ~0x01;

            if ((v->panDelta + v->volume < s->threshold) &&
                (GetTimerOrCounter() > s->someCounter))
                v->flags |= 0x20;

            if (v->flags & 0x08)
                v->handle = AttachSample(v->voicePtr + 0x10, sample);

            if (v->flags & 0x02)
                ApplyVolume(v->handle, (v->panDelta + v->volume) * s->volumeScale >> 7);

            if (v->flags & 0x04) {
                int p = FloatToInt(...);   /* __ftol */
                ApplyPitch(v->handle, p);
            }

            if (v->flags & 0x01)
                ApplyPeriod(v->handle, 0xDA7600 / max(1, v->pitchBase + v->pitchDelta));

            if (v->flags & 0x20) {
                StopVoice(v->handle);
                v->voicePtr->state = 0;
            }
        }

        channelNo++;
        channelOffset += 0x7C;
        event += 5;

    } while (channelNo < s->channelCount);
}
```

## Observações finais

- A interpretação dos comandos como efeitos de tracker é uma **inferência** baseada nos valores e comportamentos observados.
- A expressão que obtém o padrão atual é ofuscada no código decompilado; sua leitura exata deve ser validada em análise dinâmica.
- `FUN_100de90e`, `FUN_100de956` e `FUN_100e5082` não foram detalhadas aqui; seus nomes exatos permanecem inferidos.