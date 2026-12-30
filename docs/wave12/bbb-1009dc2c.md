# Relatório de decompilação — `FUN_1009dc2c`

## Nome provável

`ProcessPatternRow` / `UpdateModuleRow`  
**Inferência:** a função processa uma linha (row) de um padrão de música no estilo tracker/MOD, atualizando canais, notas, efeitos, volume, pan, pitch e controle de fluxo do padrão.

## Assinatura

```c
void ProcessPatternRow(ModulePlayer *ctx);  // param_1
```

## Objetivo

Lê a linha atual do padrão ativo, percorre todos os canais, aplica notas e comandos de efeito, atualiza vozes/sons associados e calcula eventual salto de padrão/linha.

---

## Parâmetros

| Parâmetro | Tipo inferido | Descrição |
|---|---|---|
| `param_1` / `ctx` | `ModulePlayer *` | Contexto do reprodutor de módulo/música |

---

## Estruturas e offsets inferidos

### Contexto principal (`ctx`)

| Offset | Nome inferido | Uso |
|---:|---|---|
| `+0x114` | `patterns` | Tabela de padrões |
| `+0x118` | `samples` | Tabela de ponteiros para samples |
| `+0x120` | `channels` | Array de estados de canal, stride `0x6C` |
| `+0x12C` (`300`) | `orderCount` | Quantidade de entradas na ordem de padrões |
| `+0x13C` | `sampleCount` | Quantidade de samples |
| `+0x140` | `channelCount` | Quantidade de canais/vozes |
| `+0x494` | `volumeScale` | Escala usada no cálculo de volume |
| `+0x4A5 + orderIndex` | `patternOrder` | Índice do padrão atual na ordem |
| `+0x5AC` | `patternBreakFlag` | Flag de quebra de padrão |
| `+0x5B4` | `globalVolumeOrSpeed` | Volume global ou velocidade, conforme comando |
| `+0x5BC` | `currentRow` | Linha atual do padrão |
| `+0x5C0` | `currentOrder` | Índice atual na ordem de padrões |
| `+0x5C4` | `fineVolume?` | Valor calculado por efeito `0x0E` caso `0x0E` |
| `+0x5CC` | `breakRow` | Linha de destino em quebra de padrão |
| `+0x5D0` | `breakPattern` | Padrão de destino em quebra de padrão |
| `+0x5DC` | `voiceThresholdA` | Limite usado para desligar vozes |
| `+0x5E0` | `voiceThresholdB` | Limite usado para desligar vozes |
| `+0x5FC + sample*4` | `sampleSlots` | Ponteiros para dados de sample |

### Estado de canal (`channels[i]`, stride `0x6C`)

| Offset | Nome inferido | Uso |
|---:|---|---|
| `+0x08` | `voiceList` | Lista encadeada de vozes do canal |
| `+0x10` | `sampleIndex` | Índice do sample ativo |
| `+0x11` | `note` | Nota tocada |
| `+0x14` | `period` | Período/frequência base |
| `+0x18` | `lastEffect` | Último comando de efeito |
| `+0x28` | `sampleOffset` | Offset de sample |
| `+0x3C` | `targetPeriod` | Período alvo em efeitos de slide |
| `+0x40` | `paramA` | Parâmetro de efeito |
| `+0x42` | `paramB` | Parâmetro de efeito |
| `+0x43` | `vibratoSpeed` | Velocidade de vibrato |
| `+0x44` | `vibratoDepth` | Profundidade de vibrato |
| `+0x46` | `paramC` | Parâmetro de efeito |
| `+0x47` | `tremoloSpeed` | Velocidade de tremolo |
| `+0x48` | `tremoloDepth` | Profundidade de tremolo |
| `+0x58` | `loopRow` | Linha de loop de padrão |
| `+0x5C` | `loopCount` | Contador de loop de padrão |
| `+0x62` | `effectFlags` | Flags de efeito e parâmetros empacotados |

### Nó de voz (`voice`)

| Offset | Nome inferido | Uso |
|---:|---|---|
| `+0` | `next` | Próximo nó da lista |
| `+2` (índice `[2]`) | `voiceHandlePtr` | Ponteiro para handle/objeto de voz |
| `+6` (byte em `+24`) | `voiceFlags` | Flags de processamento |
| `+7` (índice `[7]`) | `voicePeriod` | Período da voz |
| `+8` (índice `[8]`) | `voiceVolume` | Volume da voz |
| `+9` (índice `[9]`) | `voicePan` | Pan da voz |
| `+10` (índice `[10]`) | `voiceVolumeDelta` | Delta de volume |
| `+11` (índice `[11]`) | `voicePeriodDelta` | Delta de período |

### Sample (`local_14`)

| Offset | Nome inferido | Uso |
|---:|---|---|
| `+0x110` | `sampleLengthA` | Limite para offset de sample |
| `+0x114` | `sampleLengthB` | Limite para offset de sample |
| `+0x130` | `defaultVolume` | Volume padrão do sample |
| `+0x144` | `basePeriodOrFineTune` | Base para cálculo de período |

---

## Passo a passo

1. Inicializa `ctx->breakPattern = -1` e `ctx->breakRow = -1`.
2. Calcula ponteiro para a linha atual do padrão ativo:
   - obtém padrão pela ordem atual;
   - soma `channelCount * currentRow * 5` bytes, pois cada canal ocupa 5 bytes na linha.
3. Se o ponteiro for válido e houver canais, percorre cada canal.
4. Para cada canal:
   - lê os 5 bytes da nota/comando;
   - obtém o estado do canal e sua lista de vozes;
   - se a lista estiver vazia, usa sentinelas de sample inválido;
   - se houver nota de sample (`pcVar10[1]`), ajusta `sampleIndex` e pode chamar preparação do sample;
   - resolve ponteiro do sample ou usa sample inválido;
   - salva volume e período anteriores da voz;
   - se o último efeito foi tremolo/vibrato e o novo não for, ajusta volume;
   - atualiza `lastEffect`;
   - limpa deltas/flags temporários.
5. Se houver nota (`*pcVar10 != 0`):
   - marca voz como ativa;
   - se necessário, aloca nova voz;
   - calcula período a partir da nota e da base do sample;
   - define pan inicial do canal;
   - limpa parâmetros antigos quando aplicável;
   - se o comando não for slide de período, define período da voz;
   - marca voz com flag `8`.
6. Se houver sample, define volume padrão do sample.
7. Limpa delta de período e ajusta flags da voz.
8. Aplica o comando de efeito `pcVar10[3]` conforme tabela abaixo.
9. Percorre a lista de vozes do canal e atualiza:
   - desativa bit de ativação se período+delta for zero;
   - desliga voz se volume estiver abaixo do limite e condição de tempo for atendida;
   - atualiza ponteiro de sample se flag de sample estiver ativa;
   - aplica volume;
   - aplica pan;
   - aplica período/frequência;
   - desliga voz se flag de mute/stop estiver ativa.
10. Avança para o próximo canal e para os próximos 5 bytes.
11. Ao final, retorna.

---

## Comandos de efeito inferidos (`pcVar10[3]`)

| Valor | Nome provável | Ação principal |
|---:|---|---|
| `0x03` | Portamento / tone portamento | Define parâmetro; cai no caso `0x05` |
| `0x05` | Portamento + volume slide | Define período alvo; limpa flags de ativação de slide |
| `0x04` | Vibrato | Define velocidade/profundidade de vibrato |
| `0x07` | Tremolo | Define velocidade/profundidade de tremolo |
| `0x08` | Set pan | Define pan da voz |
| `0x09` | Sample offset | Define offset de sample |
| `0x0B` | Pattern jump | Define padrão de destino; pode marcar quebra |
| `0x0C` | Set volume | Define volume da voz |
| `0x0D` | Pattern break | Calcula linha de destino; pode avançar padrão |
| `0x0E` | Efeitos estendidos | Vários subcomandos pelo nibble alto |
| `0x0F` | Set speed/tempo | Define velocidade ou chama rotina de tempo |

### Subcomandos de `0x0E`

| Nibble alto | Ação inferida |
|---:|---|
| `1` | Slide de período para baixo |
| `2` | Slide de período para cima |
| `4` | Seleciona forma de onda de vibrato |
| `5` | Ajusta fine tune do sample |
| `6` | Controle de loop de padrão |
| `7` | Seleciona forma de onda de tremolo |
| `8` | Define tremolo/pan? via caso `0x08` |
| `0xA` | Volume slide para cima |
| `0xB` | Volume slide para baixo |
| `0xD` | Restaura volume e período anteriores |
| `0xE` | Calcula valor em `ctx->fineVolume?` |

---

## Chamadas importantes

| Função | Uso inferido |
|---|---|
| `FUN_1008d9b6(ctx, 3, sample)` | Prepara/carrega sample |
| `FUN_1008cfcd(ctx, channelState)` | Aloca nova voz |
| `FUN_1009daf2(note, sampleBase)` | Converte nota em período |
| `FUN_1008cdd7(value)` | Fine tune ou ajuste de frequência |
| `FUN_1008ce88(ctx, value)` | Ajusta velocidade/tempo |
| `FUN_10088d06()` | Obtém tempo/tick atual |
| `FUN_10089ccd(handlePtr, sample)` | Atualiza ponteiro de sample da voz |
| `FUN_10089fa6(handle, volume)` | Aplica volume à voz |
| `FUN_1008a162(handle, pan)` | Aplica pan à voz |
| `FUN_10089da9(handle, period)` | Aplica período/frequência à voz |
| `FUN_10089cfd(handle)` | Desliga/para a voz |
| `__ftol()` | Conversão float para inteiro |

---

## Pseudocódigo limpo

```c
void ProcessPatternRow(ModulePlayer *ctx)
{
    int channelIndex;
    char *rowPtr;
    char *notePtr;

    ctx->breakPattern = -1;
    ctx->breakRow = -1;

    rowPtr = GetPatternRowPtr(ctx); // inferido
    if (!rowPtr || ctx->channelCount <= 0)
        return;

    notePtr = rowPtr;

    for (channelIndex = 0; channelIndex < ctx->channelCount; channelIndex++) {
        ChannelState *ch = &ctx->channels[channelIndex];
        VoiceNode *voice = ch->voiceList;
        VoiceNode **voiceListPtr = &ch->voiceList;

        unsigned char effectParam = notePtr[4];
        unsigned char highNibble = effectParam >> 4;
        unsigned char lowNibble = effectParam & 0x0F;

        if (voice == voiceListPtr) {
            voice = &invalidSampleSentinel;
            // inicializa sentinelas de sample inválido
        }

        if (notePtr[1] != 0) {
            ch->sampleIndex = notePtr[1] - 1;
            if (sampleExists(ctx, notePtr[1]))
                PrepareSample(ctx, notePtr[1]);
        }

        Sample *sample = (ch->sampleIndex < ctx->sampleCount)
            ? ctx->samples[ch->sampleIndex]
            : &invalidSample;

        unsigned int oldVolume = voice->voiceVolume;
        unsigned int oldPeriod = voice->voicePeriod;

        if (ch->lastEffect == 0x07 && notePtr[3] != 0x07)
            voice->voiceVolume += voice->voiceVolumeDelta;

        ch->lastEffect = notePtr[3];
        voice->voiceVolumeDelta = 0;
        voice->voiceFlags = 0;

        if (notePtr[0] != 0) {
            voice->voiceFlags |= 0x20;

            if (voice == &invalidSampleSentinel) {
                voice = AllocateVoice(ctx, ch);
                if (!voice)
                    voice = &fallbackInvalidSample;
            }

            ch->note = notePtr[0];
            ch->period = NoteToPeriod(ch->note, sample->basePeriodOrFineTune);
            voice->voicePan = channelIndex; // inferido

            if ((ch->effectFlags & 0x0F) < 4)
                ch->paramB = 0;
            if ((ch->effectFlags & 0xF0) < 0x40)
                ch->paramC = 0;

            if (notePtr[3] != 0x03 && notePtr[3] != 0x05)
                voice->voicePeriod = ch->period;

            voice->voiceFlags = 8;
        }

        if (notePtr[1] != 0)
            voice->voiceVolume = sample->defaultVolume;

        voice->voicePeriodDelta = 0;
        voice->voiceFlags |= 7;

        switch (notePtr[3]) {
            case 0x03:
                if (notePtr[4] != 0)
                    ch->paramA = notePtr[4];
                /* fallthrough */
            case 0x05:
                ch->targetPeriod = ch->period;
                voice->voiceFlags &= 0xF6;
                break;

            case 0x04:
                if (highNibble != 0) ch->vibratoSpeed = highNibble;
                if (lowNibble != 0) ch->vibratoDepth = lowNibble;
                break;

            case 0x07:
                if (highNibble != 0) ch->tremoloSpeed = highNibble;
                if (lowNibble != 0) ch->tremoloDepth = lowNibble;
                voice->voiceFlags &= 0xFD;
                break;

            case 0x08:
                ch->effectFlags = (ch->effectFlags & 0xF0) | (lowNibble << 4);
                /* caso combinado com 0x08 de 0x0E */
                voice->voicePan = notePtr[4] << 1;
                voice->voiceFlags |= 4;
                break;

            case 0x09:
                if (notePtr[4] != 0)
                    ch->sampleOffset = notePtr[4];
                {
                    unsigned int offset = ch->sampleOffset << 8;
                    if (offset < sample->sampleLengthA + sample->sampleLengthB)
                        voice->voiceHandlePtr[0x2C] = offset;
                    else
                        voice->voiceFlags = (voice->voiceFlags & 0xF7) | 0x20;
                }
                break;

            case 0x0B:
                ctx->breakRow = 0;
                ctx->breakPattern = notePtr[4];
                if (ctx->orderCount <= ctx->breakPattern) {
                    ctx->breakPattern = 0;
                    ctx->patternBreakFlag = 1;
                }
                breakFlagSet = 1; // inferido
                break;

            case 0x0C:
                voice->voiceVolume = notePtr[4];
                break;

            case 0x0D:
                {
                    unsigned int row = (notePtr[4] & 0x0F) + (highNibble * 10);
                    ctx->breakRow = row;
                    if (row > 0x3F)
                        ctx->breakRow = 0;
                    if (!breakFlagSet) // inferido
                        ctx->breakPattern = ctx->currentOrder + 1;
                    if (ctx->orderCount <= ctx->breakPattern) {
                        ctx->breakPattern = 0;
                        ctx->patternBreakFlag = 1;
                    }
                }
                break;

            case 0x0E:
                switch (highNibble) {
                    case 1:
                        voice->voicePeriod += (lowNibble * -4);
                        break;
                    case 2:
                        voice->voicePeriod += (lowNibble * 4);
                        break;
                    case 4:
                        ch->effectFlags = (ch->effectFlags & 0xF0) | lowNibble;
                        break;
                    case 5:
                        sample->basePeriodOrFineTune = FineTune(lowNibble);
                        break;
                    case 6:
                        if (lowNibble == 0) {
                            ch->loopRow = ctx->currentRow;
                        } else {
                            unsigned int count = (ch->loopCount == 0) ? lowNibble : ch->loopCount - 1;
                            ch->loopCount = count;
                            if (count != 0)
                                ctx->currentRow = ch->loopRow - 1;
                        }
                        break;
                    case 7:
                        ch->effectFlags = (ch->effectFlags & 0x0F) | (lowNibble << 4);
                        break;
                    case 8:
                        voice->voicePan = lowNibble << 4;
                        voice->voiceFlags |= 4;
                        break;
                    case 0xA:
                        voice->voiceVolume += lowNibble;
                        if (voice->voiceVolume > 0x40)
                            voice->voiceVolume = 0x40;
                        break;
                    case 0xB:
                        if (voice->voiceVolume < lowNibble)
                            voice->voiceVolume = 0;
                        else
                            voice->voiceVolume -= lowNibble;
                        break;
                    case 0xD:
                        voice->voiceFlags = 0;
                        voice->voiceVolume = oldVolume;
                        voice->voicePeriod = oldPeriod;
                        break;
                    case 0xE:
                        ctx->fineVolume = ctx->globalVolumeOrSpeed * lowNibble; // inferido
                        break;
                }
                break;

            case 0x0F:
                if (notePtr[4] < 0x20)
                    ctx->globalVolumeOrSpeed = notePtr[4];
                else
                    SetSpeedOrTempo(ctx, notePtr[4]);
                break;
        }

        // Atualiza todas as vozes do canal
        for (VoiceNode *v = *voiceListPtr; v != voiceListPtr; v = v->next) {
            unsigned int period = v->voicePeriod;
            unsigned int volume = v->voiceVolume;

            if (v->voicePeriod + v->voicePeriodDelta == 0)
                v->voiceFlags &= 0xFE;

            if ((int)(v->voiceVolume + v->voiceVolumeDelta) < ctx->voiceThresholdB &&
                GetCurrentTick() > ctx->voiceThresholdA) {
                v->voiceFlags = 0x20;
            }

            if (v->voiceFlags & 8)
                v->voiceHandlePtr = UpdateSamplePtr(v->voiceHandlePtr, sample);

            if (v->voiceFlags & 2)
                ApplyVolume(v->voiceHandlePtr, (v->voiceVolume + v->voiceVolumeDelta) * ctx->volumeScale >> 7);

            if (v->voiceFlags & 4) {
                int panValue = (int)__ftol(); // valor inferido da pilha/registrador
                ApplyPan(v->voiceHandlePtr, panValue);
            }

            if (v->voiceFlags & 1) {
                int p = v->voicePeriod + v->voicePeriodDelta;
                if (p < 1) p = 1;
                ApplyPeriod(v->voiceHandlePtr, (int)(0xDA7600LL / p));
            }

            if (v->voiceFlags & 0x20) {
                StopVoice(v->voiceHandlePtr);
                v->voiceHandlePtr[0x2C] = 0;
            }
        }

        notePtr += 5;
    }
}
```

## Inferências e incertezas

- Os nomes de funções, estruturas e campos são inferidos a partir dos offsets e do comportamento.
- `param_1` é tratado como reprodutor de módulo estilo tracker, mas o formato exato (MOD, S3M, XM, IT) não pode ser determinado apenas por esta função.
- Alguns campos como `voiceThresholdA/B`, `fineVolume?`, `paramA/B/C` têm função aproximada.
- O valor usado em `__ftol()` não é explicitamente visível no pseudocódigo; provavelmente vem de registrador/pilha e representa pan ou valor derivado.
- A flag `breakFlagSet` é inferida para explicar o comportamento de `0x0B` e `0x0D`; o código original usa uma variável booleana local `bVar5`.
- A rotina `GetPatternRowPtr` e funções auxiliares são inferidas, pois o cálculo original acessa diretamente tabelas do contexto.