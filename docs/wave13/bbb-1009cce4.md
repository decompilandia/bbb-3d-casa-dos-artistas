# Relatório de decompilação — `FUN_1009cce4`

## Nome provável (inferência)
`ModuloMusical_ProcessarTick` / `TrackerPlayer_ProcessRow`  
Função de atualização por **tick/linha** de um módulo de música estilo tracker (MOD/XM-like), aplicando efeitos por canal e atualizando as vozes ativas.

## Parâmetros
- `param_1` (`int`/ponteiro): estado global do módulo/player de música (**inferência**). Não é apenas um canal; contém padrões, samples, canais, tick atual e parâmetros de mixagem.

## Visão geral
A função calcula o ponteiro da linha atual do padrão atual, percorre todos os canais, resolve o sample de cada canal, obtém o nó de voz associado, interpreta o efeito da linha (`row[3]`) e seu parâmetro (`row[4]`), aplica a lógica do efeito e depois atualiza todas as vozes vinculadas ao canal (frequência, volume, pan, sample, parada).

## Passo a passo
1. Calcula `local_10`, ponteiro para a linha atual do padrão:
   - usa tabela em `param_1 + 0x114`;
   - índice de padrão/ordem obtido via byte em `*(param_1 + 0x5c0) + 0x4a5 + param_1` (**inferência de estrutura indireta**);
   - adiciona `*(param_1 + 0x5bc) * *(param_1 + 0x140) * 5`, ou seja, deslocamento por ordem atual × número de canais × 5 bytes por linha.
2. Se `local_10 != 0` e `*(param_1 + 0x140) > 0`, entra no loop de canais.
3. Para cada canal:
   - calcula `iVar11 = canal * 0x6c + *(param_1 + 0x120)` (estado do canal, stride `0x6c`);
   - lê índice de sample em `iVar11 + 0x10`;
   - se índice válido, resolve sample em `*(param_1 + 0x118)[indice]`; senão usa `"Invalid Sample"`.
4. Obtém nó de voz:
   - `puVar1 = iVar11 + 8` é a cabeça da lista de vozes do canal;
   - `puVar8 = *puVar1`;
   - se a lista estiver vazia, usa nó global padrão `DAT_10120a00`.
5. Lê efeito e parâmetro:
   - `bVar3 = row[3]`;
   - `bVar9 = row[4]`;
   - `bVar4 = bVar9 & 0x0F`;
   - `bVar9 >>= 4`.
6. Zera campos de atualização da voz:
   - `puVar8[10] = 0` (deslocamento de pitch);
   - `puVar8[11] = 0` (delta de período);
   - byte de flags em `puVar8 + 6` (offset 24) = 0.
7. Despacha o efeito conforme `bVar3`:
   - `0x0A`: slide de volume/período com memória em `iVar11 + 0x55`, usando tick atual `% 3`;
   - `0x04`: chama `FUN_1009c396`;
   - `0x05`: aumenta período (`puVar8[7] += byte * 4`) e marca flag `0x01`;
   - `0x06`: diminui período; se resultado inválido marca flag `0x20`;
   - `0x07`: chama `FUN_1009c3d9`;
   - `0x08`: chama `FUN_1009db0a`;
   - `0x09`: manipula repetição/offset de sample e marca flag `0x02`;
   - `0x0B`: chama `FUN_1009db0a`;
   - `0x0C`: chama `FUN_1009c3d9` e depois `FUN_1009c396`;
   - `0x11`: se divisor de tick ativo, altera volume (`puVar8[8]`), pan (`puVar8[9]`), período base (`puVar8[7]`) e flags;
   - `0x12`: chama `FUN_1009c421`;
   - `0x13`: trata subcomandos `0xC` (note cut) e `0xD` (note delay/retrigger), inclusive alocação de voz via `FUN_1008cfcd` quando necessário;
   - `0x15`: chama `FUN_1009c4c7`;
   - caso não tratado: pode cair em `FUN_1009c396` (**inferência pelo fluxo**).
8. Para cada nó de voz do canal (`puVar8` na lista):
   - se `periodo + delta == 0`, desliga flag `0x01`;
   - se posição de reprodução abaixo de limiar e `FUN_10088d06()` acima de outro limiar, marca flag `0x20`;
   - se flag `0x08`: seleciona/atualiza sample com `FUN_10089ccd`;
   - se flag `0x02`: atualiza frequência/pitch com `FUN_10089fa6`;
   - se flag `0x04`: atualiza volume com `FUN_1008a162`;
   - se flag `0x01`: atualiza período/frequência com `FUN_10089da9(voice, 0xDA7600 / periodo)`;
   - se flag `0x20`: para a voz com `FUN_10089cfd` e zera `*(voice->channelOrSample + 0x2C)`.
9. Avança `local_10 += 5` e passa para o próximo canal.

## Offsets e estruturas

### `param_1` (estado do módulo/player) — inferência
| Offset | Tipo | Uso |
|---|---:|---|
| `+0x114` | ponteiro | tabela/estrutura de padrões |
| `+0x118` | ponteiro | array de ponteiros de samples |
| `+0x120` | ponteiro | array de estados de canal (stride `0x6C`) |
| `+0x13C` | int | limite de índice de sample |
| `+0x140` | int | número de canais |
| `+0x494` | int | fator usado no cálculo de frequência |
| `+0x4A0` | int | fator usado no cálculo de frequência |
| `+0x5B0` | int | tick atual / contador de tempo |
| `+0x5BC` | int | ordem/padrão atual |
| `+0x5C0` | ponteiro/int | base usada para obter índice de padrão |
| `+0x5DC` | int | limiar para corte de voz |
| `+0x5E0` | int | limiar de posição de reprodução |

### Canal (`stride 0x6C`)
| Offset | Tipo | Uso |
|---|---:|---|
| `+0x10` | byte | índice de sample |
| `+0x11` | byte | memória/parâmetro auxiliar |
| `+0x14` | int | período base da nota |
| `+0x30` | byte | velocidade de slide/portamento |
| `+0x37` | char | parâmetro do efeito `0x11` |
| `+0x38` | byte | divisor de tick |
| `+0x42` | byte | flag de reset de offset |
| `+0x46` | byte | flag de reset de offset |
| `+0x52` | byte/char | índice/offset de sample |
| `+0x53` | byte | contador |
| `+0x54` | byte | limite do contador |
| `+0x55` | byte | memória de slide |
| `+0x62` | byte | flags de sample |

### Nó de voz (`puVar8`, array de `undefined4`)
| Índice | Offset | Uso |
|---|---:|---|
| `[0]` | 0 | próximo nó da lista ligada |
| `[2]` | 8 | ponteiro auxiliar (sample/canal) |
| `[4]` | 16 | handle de voz |
| `[6]` | 24 | byte de flags |
| `[7]` | 28 | período base |
| `[8]` | 32 | volume |
| `[9]` | 36 | pan |
| `[10]` | 40 | deslocamento de pitch |
| `[11]` | 44 | delta de período |

## Chamadas importantes
### Efeitos/helpers internos
- `FUN_1009c396`
- `FUN_1009c3d9`
- `FUN_1009c421`
- `FUN_1009c4c7`
- `FUN_1009db0a`
- `FUN_1008cfcd` (alocação/seleção de voz, inferência)

### Controle de áudio
- `FUN_10088d06` (posição/tempo de reprodução, inferência)
- `FUN_10089ccd` (selecionar/atualizar sample)
- `FUN_10089fa6` (atualizar frequência/pitch)
- `FUN_1008a162` (atualizar volume)
- `FUN_10089da9` (atualizar período/frequência)
- `FUN_10089cfd` (parar voz)

### Globais
- `DAT_10120a00`: nó de voz padrão/fallback
- `DAT_101211a0`, `DAT_101211a8`, `DAT_101211ac`, `_DAT_10121294`: fallback de voz inválida
- `DAT_100ef5ec`: tabela de inteiros usada no efeito `0x0A`
- `s_Invalid_Sample_100e8980`: nome de sample inválido

## Pseudocódigo limpo

```c
void ModuloMusical_ProcessarTick(MusicState *m)
{
    byte *row = CalcularLinhaAtual(m);
    if (!row || m->numChannels <= 0)
        return;

    for (int ch = 0; ch < m->numChannels; ch++) {
        ChannelState *cs = &m->channels[ch]; // stride 0x6C

        char *sampleName;
        if (cs->sampleIndex < m->sampleCount)
            sampleName = m->samples[cs->sampleIndex];
        else
            sampleName = "Invalid Sample";

        VoiceNode *voice = cs->voiceListHead;
        if (voice == &cs->voiceListHead)
            voice = &g_DefaultVoice;

        byte effect = row[3];
        byte param  = row[4];
        byte hi = param >> 4;
        byte lo = param & 0x0F;

        voice->pitchOffset = 0;
        voice->periodDelta = 0;
        voice->flags = 0;

        if (effect < 0x0B) {
            if (effect == 0x0A) {
                /* slide com memória; usa tick atual % 3 */
                /* infere: atualiza periodDelta e marca flag de período */
            } else if (effect == 0x04) {
                Helper_1009c396(cs);
            } else if (effect == 0x05) {
                if (cs->slideSpeed < 0xE0)
                    voice->period += cs->slideSpeed * 4;
                voice->flags |= 0x01;
            } else if (effect == 0x06) {
                if (cs->slideSpeed < 0xE0) {
                    voice->period -= cs->slideSpeed * 4;
                    if (voice->period > 0)
                        voice->flags |= 0x01;
                    else
                        voice->flags |= 0x20;
                }
            } else if (effect == 0x07) {
                Helper_1009c3d9(cs);
            } else if (effect == 0x08) {
                Helper_1009db0a(cs);
            } else if (effect == 0x09) {
                /* manipulação de offset/repetição de sample */
                voice->flags |= 0x02;
            }
        } else {
            if (effect == 0x0B) {
                Helper_1009db0a(cs);
            } else if (effect == 0x0C) {
                Helper_1009c3d9(cs);
                Helper_1009c396(cs);
            } else if (effect == 0x11) {
                if (cs->tickDivider != 0 &&
                    m->currentTick % cs->tickDivider == 0) {
                    /* altera volume, pan, período base e flags */
                }
            } else if (effect == 0x12) {
                Helper_1009c421(cs);
            } else if (effect == 0x13) {
                if (hi == 0x0C && m->currentTick == lo) {
                    voice->volume = 0;
                    voice->flags |= 0x02;
                } else if (hi == 0x0D && m->currentTick == lo) {
                    /* retrigger / delay de nota; pode alocar voz */
                }
            } else if (effect == 0x15) {
                Helper_1009c4c7(cs);
            } else {
                /* caso não tratado: pode cair no helper de vibrato */
                Helper_1009c396(cs);
            }
        }

        /* Atualiza todas as vozes do canal */
        for (VoiceNode *v = cs->voiceListHead; v != &cs->voiceListHead; v = v->next) {
            if (v->period + v->periodDelta == 0)
                v->flags &= ~0x01;

            if (v->volume + v->pitchOffset < m->thresholdA &&
                GetPlaybackPositionOrTime() > m->thresholdB) {
                v->flags = 0x20;
            }

            if (v->flags & 0x08)
                v->voiceHandle = SetSample(v->auxPtr, sampleName);

            if (v->flags & 0x02)
                UpdateFrequency(v->voiceHandle,
                    (v->pitchOffset + v->volume) * m->factorA * m->factorB >> 13);

            if (v->flags & 0x04)
                UpdateVolume(v->voiceHandle, ConvertToLong(v->volume));

            if (v->flags & 0x01) {
                int period = v->period + v->periodDelta;
                if (period < 1) period = 1;
                UpdatePeriodFrequency(v->voiceHandle, 0xDA7600 / period);
            }

            if (v->flags & 0x20) {
                StopVoice(v->voiceHandle);
                v->auxPtr->field_2C = 0;
            }
        }

        row += 5;
    }
}
```