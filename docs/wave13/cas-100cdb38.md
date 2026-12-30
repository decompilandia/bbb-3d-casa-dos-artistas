# Relatório de decompilação — `FUN_100cdb38`

## Nome provável (inferência)
`Sound_ConvertVoiceBuffers` / `Mixer_UpdateVoiceConversion` — função de conversão/preparação de buffers de áudio por voz/canal.

## Assinatura
```c
uint FUN_100cdb38(int unusedParam, int bufferIndex);
```
- Retorno: sempre `0`.
- `unusedParam` (`param_1`): não é usado no código; pode ser `this`/contexto descartado (inferência).
- `bufferIndex` (`param_2`): índice do buffer de destino dentro da estrutura da voz (usado em `voice.dest[bufferIndex]`).

## Passo a passo
1. Obtém `iVar4 = g_engine[0x30]`.
2. Chama `FUN_100d6b32(g_engine + 0x74)` para preparar/bloquear o mixer.
3. Zera `iVar4[0x28]`.
4. Chama `FUN_100cf1bf(0, g_engine[0x48])`.
5. Itera sobre `g_voiceCountA + g_voiceCountB` vozes.
6. Para cada voz:
   - Se `channel.status == 0`:
     - Lê `formatType = sound.formatType`.
     - Se `formatType` for um dos dois tipos especiais (`DAT_1011d7b8` ou `DAT_1011d7bc`):
       - Obtém buffer de destino `_Dst = channel.dest[bufferIndex]`.
       - Obtém fonte `psVar8 = engine->sourceTable->pcmPtr + (formatType != firstType ? 2 : 0)`.
       - Lê `conversionCode = sound.conversionCode`.
       - Converte `g_samplesPerBlock` amostras `short` para o formato de destino conforme `conversionCode`.
       - Em casos não suportados/zerados, chama `_memset(_Dst, 0, g_samplesPerBlock * 4)` (inferência).
   - Avança índices das tabelas.
7. Se `g_flag_10138bdc != 0`, chama `FUN_100e8450()`.
8. Chama `FUN_100d6b3e(g_engine + 0x74, 0x5a)` e armazena o float resultante em `g_engine[0x24]`.
9. Retorna `0`.

## Globais e estruturas (offsets)

### Estado principal
- `g_engine = PTR_DAT_1011b8c4`
  - `+0x24`: `float` resultado final (tempo/CPU? inferência)
  - `+0x30`: ponteiro para estado secundário (`iVar4`)
  - `+0x48`: argumento para `FUN_100cf1bf`
  - `+0x74`: estrutura do mixer/sincronização
  - `+0xaf4`: ponteiro para tabela de fontes; em `+0x17c`: ponteiro PCM de origem

### Contadores/tabelas
- `g_voiceCountA = DAT_10138bb0`
- `g_voiceCountB = DAT_10138bb8`
- `g_samplesPerBlock = DAT_10138bd4`
- `g_channelTable = DAT_10138be0`: array de structs de `0x10` bytes por voz
  - `+0x00`: `int status` (`0` = processar)
  - `+0x08 + bufferIndex*4`: `double* dest` (buffer de saída)
- `g_soundTable = DAT_10138be4`: array de structs de `0x34` bytes por voz
  - `+0x00`: `int formatType` (comparado com `DAT_1011d7b8`/`DAT_1011d7bc`)
  - `+0x10`: `int conversionCode`
- `g_postProcessFlag = DAT_10138bdc`

### Constantes
- `DAT_1011d7b8`, `DAT_1011d7bc`: dois tipos especiais de fonte/formato (inferência: variantes de PCM).

## Chamadas importantes
- `FUN_100d6b32(g_engine + 0x74)` — preparação/bloqueio do mixer (inferência).
- `FUN_100cf1bf(0, g_engine[0x48])` — inicialização/reset (inferência).
- `FUN_100e8450()` — pós-processamento condicional.
- `FUN_100d6b3e(g_engine + 0x74, 0x5a)` — retorna float armazenado em `g_engine[0x24]` (tempo/CPU? inferência).
- `_memset` — zera buffers em casos não suportados.

## Códigos de conversão observados
- `0`: troca bytes do `short` para buffer de 2 bytes.
- `1`: expande para 3 bytes.
- `2`: expande para 4 bytes.
- `3`: converte para `float` com troca de bytes.
- `4`: converte para `double`/64 bits (operação com `__allshl`, artefato de decompilação; semântica exata incerta).
- `0x10`: copia `short` diretamente.
- `0x11`, `0x12`: expansões de 3/4 bytes.
- `0x13`: converte `short` para `float`.
- `0x14`: converte `short` para `double`.
- Alguns códigos intermediários (`5..10`, `0x15..0x1a`, etc.) resultam em `_memset(..., 0)` ou nenhuma operação, conforme ramificações do decompilado (inferência).

## Pseudocódigo limpo
```c
uint Sound_ConvertVoiceBuffers(int unusedParam, int bufferIndex)
{
    void* secondary = g_engine->secondary;          // +0x30
    Mixer_Prepare(g_engine + 0x74);                // FUN_100d6b32
    secondary->field_28 = 0;                       // +0x28
    InitSomething(0, g_engine->field_48);          // FUN_100cf1bf

    int totalVoices = g_voiceCountA + g_voiceCountB;
    int channelOff = 0;
    int soundOff = 0;
    int sampleCount = g_samplesPerBlock;

    for (int voice = 0; voice < totalVoices; voice++) {
        Channel* ch = (Channel*)(g_channelTable + channelOff);
        Sound* snd = (Sound*)(g_soundTable + soundOff);

        if (ch->status == 0) {
            int formatType = snd->formatType;

            if (formatType == TYPE_A || formatType == TYPE_B) {
                double* dst = ch->dest[bufferIndex]; // +0x08 + bufferIndex*4
                short* src = (short*)(g_engine->sourceTable->pcmPtr // +0xaf4 -> +0x17c
                             + (formatType != TYPE_A ? 2 : 0));

                int code = snd->conversionCode;      // +0x10

                switch (code) {
                    // conversões de PCM short para diversos formatos
                    case 0:  ConvertTo8BitSwapped(dst, src, sampleCount); break;
                    case 1:  ConvertTo24Bit(dst, src, sampleCount); break;
                    case 2:  ConvertTo32Bit(dst, src, sampleCount); break;
                    case 3:  ConvertToFloatSwapped(dst, src, sampleCount); break;
                    case 4:  ConvertToDouble64(dst, src, sampleCount); break; // semântica incerta
                    case 0x10: CopyShort(dst, src, sampleCount); break;
                    case 0x11: ConvertTo24BitVariant(dst, src, sampleCount); break;
                    case 0x12: ConvertTo32BitVariant(dst, src, sampleCount); break;
                    case 0x13: ConvertToFloat(dst, src, sampleCount); break;
                    case 0x14: ConvertToDouble(dst, src, sampleCount); break;
                    default:
                        if (code is in unsupported range)
                            memset(dst, 0, sampleCount * 4);
                        break;
                }
            }
        }

        channelOff += 0x10;
        soundOff += 0x34;
        sampleCount = g_samplesPerBlock; // restaurado a cada voz
    }

    if (g_postProcessFlag)
        PostProcess(); // FUN_100e8450

    g_engine->field_24 = (float)MeasureMixer(g_engine + 0x74, 0x5a); // FUN_100d6b3e
    return 0;
}
```