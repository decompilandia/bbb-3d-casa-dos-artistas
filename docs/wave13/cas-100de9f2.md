# Relatório de análise — `FUN_100de9f2`

## Nome provável (inferência)

`Module_ProcessRow` / `MOD_PlayRow` — processa **uma linha (row) de pattern** de um módulo/tracker e atualiza as vozes de áudio dos canais.

A função recebe o estado global do player (`param_1`), lê a linha atual do pattern atual, interpreta comandos por canal (nota, instrumento, efeito) e atualiza estruturas de canal/voz.

---

## Parâmetro

| Parâmetro | Tipo inferido | Descrição |
|---|---:|---|
| `param_1` | `ModuleState *` | Estado do player de módulo/tracker. Contém patterns, canais, samples, vozes e parâmetros de reprodução. |

---

## Passo a passo de alto nível

1. Calcula o ponteiro para a linha atual do pattern atual:
   - pattern atual: `param_1->currentPattern` (`+0x5e0`);
   - ordem de patterns: `param_1->patternOrder` (`+0x4c5 + currentPattern`);
   - ponteiro do pattern: tabela em `param_1->patterns` (`+0x134`), entrada de 8 bytes;
   - deslocamento da linha: `numChannels * currentRow * 5`;
   - cada canal ocupa **5 bytes** na linha.

2. Se não houver dados de pattern ou número de canais inválido, retorna.

3. Para cada canal (`0 .. numChannels-1`):
   - lê os 5 bytes do comando do canal;
   - obtém a estrutura do canal (`stride 0x7C`);
   - obtém a cabeça da lista de vozes do canal;
   - separa o parâmetro do efeito em nibble alto (`bVar11`) e nibble baixo (`local_c`);
   - se a voz for a sentinela vazia, substitui por sample inválido global.

4. Se houver instrumento (`cmd[1] != 0`):
   - armazena `instrumento - 1` no canal;
   - se o instrumento existir e estiver carregado, chama `FUN_100cb3df(param_1, 3, instrumento)`.

5. Resolve o sample/instrumento atual:
   - se índice válido, usa `param_1->samples[instrumento]`;
   - senão usa sample inválido.

6. Salva volume/período antigos da voz.

7. Se o efeito anterior era `7` e o novo não é `7`, aplica ajuste de volume acumulado (`voice[12]`).

8. Atualiza efeito atual do canal e zera acumuladores da voz.

9. Se houver nota (`cmd[0] != 0`):
   - marca voz como ativa;
   - se voz for sentinela inválida, tenta alocar/obter voz real;
   - armazena nota no canal;
   - calcula período/frequência via `FUN_100de8f6(nota, sample->baseFreq)`;
   - define volume inicial do canal, se aplicável;
   - reseta parâmetros de vibrato/tremolo conforme flags;
   - se o efeito não for portamento (`3` ou `5`), aplica o período calculado;
   - define flag de nota ativa na voz.

10. Se houver instrumento, define volume padrão do sample na voz.

11. Zera deslizamento de período acumulado e ativa flags básicas.

12. Executa `switch(cmd[3])` (comando de efeito), incluindo:
    - portamento/tone portamento;
    - vibrato;
    - tremolo;
    - arpejo/set pan/volume;
    - sample offset;
    - position jump;
    - pattern break;
    - set volume;
    - extended effects (volume slides, fine slides, etc.);
    - set speed/tempo.

13. Percorre a lista de vozes do canal e aplica atualizações:
    - se volume+deslizamento for zero, desativa flag de nota;
    - se abaixo de limiar e CPU/mixagem permitir, marca para parada;
    - se flag de sample ativo, atualiza ponteiro de sample;
    - aplica volume, pan, frequência/período e parada de voz conforme flags.

14. Avança para o próximo canal (`pcVar10 += 5`).

---

## Estruturas e offsets inferidos

### Estado do módulo — `param_1`

| Offset | Tipo inferido | Uso |
|---|---:|---|
| `+0x134` | `PatternTable *` | Tabela de patterns; entrada de 8 bytes, ponteiro de dados em `+4`. |
| `+0x138` | `Sample **` | Array de samples/instrumentos. |
| `+0x140` | `Channel *` | Array de canais, stride `0x7C`. |
| `+0x14c` | `int` | Limite/quantidade de patterns (comparado com índices). |
| `+0x15c` | `int` | Quantidade de samples/instrumentos. |
| `+0x160` | `int` | Quantidade de canais. |
| `+0x16c + canal` | `byte` | Valor inicial por canal (provável pan/volume inicial). |
| `+0x4b4` | `int` | Fator de escala de volume (`>> 7`). |
| `+0x4c5 + pattern` | `byte` | Ordem/índice real do pattern. |
| `+0x5cc` | `byte` | Flag de reset/fim. |
| `+0x5d4` | `int` | Velocidade/ticks por linha. |
| `+0x5dc` | `int` | Linha atual (row). |
| `+0x5e0` | `int` | Pattern atual. |
| `+0x5e4` | `int` | Valor calculado por efeito `E`. |
| `+0x5ec` | `int` | Próxima linha/jump. |
| `+0x5f0` | `int` | Próximo pattern. |
| `+0x5fc` | `int` | Limiar de mixagem/CPU. |
| `+0x600` | `int` | Limiar de volume/voz. |
| `+0x620 + inst*4` | `int *` | Ponteiro para instrumento carregado. |

### Canal — stride `0x7C`, base `param_1 + 0x140 + canal*0x7C`

| Offset | Tipo inferido | Uso |
|---|---:|---|
| `+0x10` | `VoiceNode *` | Cabeça da lista encadeada de vozes. |
| `+0x20` | `byte` | Instrumento atual (`cmd[1]-1`). |
| `+0x21` | `byte` | Nota atual. |
| `+0x24` | `int` | Período/frequência calculada. |
| `+0x28` | `char` | Comando de efeito atual. |
| `+0x38` | `int` | Offset/posição de sample. |
| `+0x4c` | `int` | Período alvo (portamento). |
| `+0x50` | `char` | Velocidade de portamento. |
| `+0x52` | `byte` | Parâmetro de efeito. |
| `+0x53` | `byte` | Parâmetro de efeito. |
| `+0x54` | `byte` | Parâmetro de efeito. |
| `+0x56` | `byte` | Parâmetro de efeito. |
| `+0x57` | `byte` | Parâmetro de efeito. |
| `+0x58` | `byte` | Parâmetro de efeito. |
| `+0x68` | `int` | Controle de repetição/delay. |
| `+0x6c` | `int` | Contador auxiliar de repetição. |
| `+0x72` | `byte` | Flags (nibbles de vibrato/tremolo/etc.). |

### Nó de voz — lista encadeada

| Índice | Offset | Tipo inferido | Uso |
|---:|---:|---:|---|
| `[0]` | `+0x00` | `VoiceNode *` | Próximo nó. |
| `[4]` | `+0x10` | `void *` | Objeto de voz/áudio. |
| `[6]` | `+0x18` | `void *` | Sample atual. |
| `[8]` | `+0x20` | `byte` | Flags da voz. |
| `[9]` | `+0x24` | `int` | Período atual. |
| `[10]` | `+0x28` | `int` | Volume atual. |
| `[11]` | `+0x2C` | `int` | Pan. |
| `[12]` | `+0x30` | `int` | Deslizamento de volume acumulado. |
| `[13]` | `+0x34` | `int` | Deslizamento de período acumulado. |

---

## Chamadas importantes

| Função | Papel inferido |
|---|---|
| `FUN_100cb3df(param_1, 3, instrumento)` | Dispara/carrega instrumento. |
| `FUN_100ca74c(param_1, canalPtr)` | Obtém ou cria voz real para o canal. |
| `FUN_100de8f6(nota, baseFreq)` | Calcula período/frequência da nota. |
| `FUN_100ca501(param)` | Transforma parâmetro (provável volume/velocidade). |
| `FUN_100ca5b2(param_1, valor)` | Ajusta velocidade global/tempo. |
| `FUN_100c3b37()` | Obtém posição/limite de mixagem. |
| `FUN_100c4e35(samplePtr, sample)` | Atualiza ponteiro de sample na voz. |
| `FUN_100c514a(voice, volume)` | Aplica volume na voz. |
| `FUN_100c5311(voice, pan)` | Aplica pan na voz. |
| `FUN_100c4f6b(voice, periodo)` | Aplica frequência/período na voz. |
| `FUN_100c4ec0(voice)` | Para voz / reseta offset. |

---

## Pseudocódigo limpo

```c
void Module_ProcessRow(ModuleState *m)
{
    // ponteiro para a linha atual do pattern atual
    unsigned char *row = GetPatternRow(m);
    if (!row || m->numChannels <= 0)
        return;

    for (int ch = 0; ch < m->numChannels; ch++) {
        unsigned char *cmd = row + ch * 5;

        Channel *c = &m->channels[ch];
        VoiceNode *voice = c->voiceList; // cabeça da lista

        unsigned char param = cmd[4];
        unsigned char hi = param >> 4;
        unsigned char lo = param & 0x0F;

        // sentinela de sample inválido
        if (voice == &c->voiceList)
            voice = &invalidSample;

        // instrumento
        if (cmd[1] != 0) {
            c->instrument = cmd[1] - 1;
            int *instPtr = m->instruments[cmd[1]];
            if (instPtr && *instPtr)
                TriggerInstrument(m, 3, cmd[1]);
        }

        Sample *s = (c->instrument < m->numSamples)
                        ? m->samples[c->instrument]
                        : &invalidSample;

        uint oldVolume = voice->volume;
        uint oldPeriod  = voice->period;

        // ajuste acumulado se efeito anterior era tremolo/vibrato (7)
        if (c->effect == 7 && cmd[3] != 7)
            voice->volume += voice->volSlide;

        c->effect = cmd[3];
        voice->volSlide = 0;
        voice->flags = 0;

        // nota presente
        if (cmd[0] != 0) {
            voice->flags |= 0x20;

            if (voice == &invalidSample)
                voice = AllocateVoice(m, c);

            c->note = cmd[0];
            c->period = ComputePeriod(cmd[0], s->baseFreq);

            voice->pan = m->channelInitPan[ch];

            // reset de vibrato/tremolo se necessário
            if ((c->flags & 0x0F) < 4) c->param52 = 0;
            if ((c->flags & 0xF0) < 0x40) c->param56 = 0;

            if (cmd[3] != 3 && cmd[3] != 5)
                voice->period = c->period;

            voice->flags = 8;
        }

        // volume padrão do sample
        if (cmd[1] != 0)
            voice->volume = s->defaultVolume;

        voice->periodSlide = 0;
        voice->flags |= 7;

        // interpretação do efeito
        switch (cmd[3]) {
            case 3: // tone portamento
                if (param != 0) c->portamentoSpeed = param;
                // fallthrough
            case 5: // tone portamento + volume slide
                c->targetPeriod = c->period;
                voice->flags &= 0xF6;
                break;

            case 4: // vibrato
                if (hi != 0) c->param53 = hi;
                if (lo != 0) c->param54 = lo;
                break;

            case 7: // tremolo
                if (hi != 0) c->param57 = hi;
                if (lo != 0) c->param58 = lo;
                voice->flags &= 0xFD;
                break;

            case 8: // set pan
                voice->pan = param << 1;
                voice->flags |= 4;
                break;

            case 9: // sample offset
                if (param != 0) c->sampleOffset = param;
                {
                    uint pos = c->sampleOffset << 8;
                    if (pos < s->length + s->loopLength)
                        voice->audioObj->position = pos;
                    else
                        voice->flags = (voice->flags & 0xF7) | 0x20;
                }
                break;

            case 0x0B: // position jump
                m->nextRow = 0;
                m->nextPattern = param;
                if (m->nextPattern >= m->numPatterns) {
                    m->nextPattern = 0;
                    m->resetFlag = 1;
                }
                endedPattern = true;
                break;

            case 0x0C: // set volume
                voice->volume = param;
                break;

            case 0x0D: // pattern break
                m->nextRow = (hi * 10) + lo;
                if (m->nextRow > 0x3F) m->nextRow = 0;
                if (!endedPattern)
                    m->nextPattern = m->currentPattern + 1;
                if (m->nextPattern >= m->numPatterns) {
                    m->nextPattern = 0;
                    m->resetFlag = 1;
                }
                break;

            case 0x0E: // extended effects
                switch (hi) {
                    case 1: voice->period -= lo * 4; break;
                    case 2: voice->period += lo * 4; break;
                    case 4: c->flags = (c->flags & 0xF0) | lo; break;
                    case 5: s->baseFreq = TransformParam(lo); break;
                    case 6:
                        if (lo == 0)
                            c->repeatDelay = m->currentRow;
                        else {
                            if (c->repeatCounter == 0)
                                c->repeatCounter = lo;
                            else
                                c->repeatCounter--;
                            if (c->repeatCounter != 0)
                                m->nextRow = c->repeatDelay;
                        }
                        break;
                    case 7: c->flags = (c->flags & 0x0F) | (lo << 4); break;
                    case 8:
                        voice->pan = lo << 4;
                        voice->flags |= 4;
                        break;
                    case 0x0A:
                        voice->volume += lo;
                        if (voice->volume > 0x40)
                            voice->volume = 0x40;
                        break;
                    case 0x0B:
                        voice->volume -= lo;
                        if (voice->volume < 0)
                            voice->volume = 0;
                        break;
                    case 0x0D:
                        voice->flags = 0;
                        voice->volume = oldVolume;
                        voice->period = oldPeriod;
                        break;
                    case 0x0E:
                        m->param5e4 = m->speed * lo;
                        break;
                }
                break;

            case 0x0F: // set speed/tempo
                if (param < 0x20)
                    m->speed = param;
                else
                    SetGlobalSpeed(m, param);
                break;
        }

        // atualização das vozes do canal
        for (VoiceNode *node = c->voiceList->next;
             node != c->voiceList;
             node = node->next) {

            uint nodeVolume = node->volume;

            if (node->period + node->periodSlide == 0)
                node->flags &= 0xFE;

            if ((node->volume + node->volSlide) < m->voiceThreshold &&
                m->mixPosition < GetMixPosition()) {
                node->flags = 0x20;
            }

            if (node->flags & 8)
                node->sample = UpdateSamplePtr(node->audioObj->samplePtr, s);

            if (node->flags & 2)
                ApplyVolume(node->sample, (node->volume + node->volSlide) * m->volumeScale >> 7);

            if (node->flags & 4) {
                uint pan = FloatToInt();
                ApplyPan(node->sample, pan);
            }

            if (node->flags & 1) {
                int period = node->period + node->periodSlide;
                if (period < 1) period = 1;
                ApplyPeriod(node->sample, (int)(0xDA7600 / period));
            }

            if (node->flags & 0x20) {
                StopVoice(node->sample);
                node->audioObj->position = 0;
            }
        }
    }
}
```

### Observações

- O byte `cmd[2]` não é usado nesta função; pode ser campo reservado, volume não implementado ou dado ignorado. Isso é uma inferência.
- Os nomes dos campos e funções são inferidos a partir dos offsets e padrões de uso.
- A função parece pertencer a um player de módulo (estilo MOD/XM/S3M), não a um sistema genérico de áudio.