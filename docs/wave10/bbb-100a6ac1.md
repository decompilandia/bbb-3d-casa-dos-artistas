# Relatório da função `FUN_100a6ac1`

## Nome provável

`Channel_PlaySound` / `PlaySoundOnChannel` **(inferência)** — inicializa/reproduz um som em um canal de áudio do jogo.

## Assinatura provável

```c
int Channel_PlaySound(TSoundChannel *channel, TSound *sound);
```

- `param_1` (`channel`): objeto de canal de áudio (inferência).
- `param_2` (`sound`): objeto de som a ser tocado (inferência).
- Retorno: `1` em sucesso, `0` em falha; código de erro em `DAT_100feaf4`.

## Visão geral

A função associa um som a um canal, obtém ou reaproveita um buffer DirectSound, configura frequência/pan/posição inicial e, em alguns casos, executa uma rotina especial de inicialização para hardware/3D. Ela é protegida por uma seção crítica global.

## Passo a passo

1. Se `DAT_1011e39c != 0`, entra na seção crítica `DAT_1011e900`.
2. Se `sound->field_0x161 == 0`, define erro `0x0E` e retorna `0`.
3. Define `channel->sound = sound` (`param_1 + 0x54`).
4. Chama `FUN_100a6d5e(channel)` para resetar estado do canal (inferência).
5. Obtém/define o buffer principal em `channel + 0xA8`:
   - Se `sound->flags_byte & 0x40` estiver limpo, chama o sistema de som `DAT_1011e378->method_0x14(sound->field_0x161, &channel->buffer)`.
   - Se falhar, define erro `5` e retorna `0`.
   - Se a flag `0x40` estiver setada, assume que `sound->field_0x161` já é um buffer e o copia diretamente.
6. Zera `channel->secondary` (`param_1 + 0xAC`).
7. Se `sound->flags_byte & 0x10` estiver limpo **ou** `QueryInterface` do buffer para a IID `DAT_100d3440` tiver sucesso:
   - Se `channel->secondary != 0`, configura:
     - frequência a partir de `sound + 0x155`;
     - pan a partir de `sound + 0x159`;
     - chamada de método em `0x34` com `(0, 0, 0)` (provável reset de posição/play inicial; inferência).
   - Se não houver dispositivo global (`**(int **)PTR_DAT_100e885c == 0`) ou `sound->flags_uint & 0x1000` estiver limpo, vai para sucesso.
   - Caso contrário, executa inicialização especial:
     - Se `DAT_100eef54 < 8` ou `sound->flags_uint & 0x4000`:
       - `buffer->SetVolume(-10000)` (mudo inicial);
       - se falhar, erro `5`;
       - `buffer->Play(0, 0, 1)` (provável modo looping/inicialização; inferência).
     - Senão:
       - chama método `0x58` do buffer com `(2, 0, 0)`.
   - Se a operação acima for bem-sucedida:
     - Se `DAT_1011e394 != 0` e `channel->secondary != 0`, chama método `0` desse objeto com `DAT_100d3430` e `&channel->field_0xB0` (provável `QueryInterface` para interface de notificação; inferência).
     - Se `DAT_100eef54 < 8` ou `sound->flags_byte & 0x40`:
       - `buffer->Stop()`;
       - `buffer->SetCurrentPosition(0)`;
       - `FUN_100a6e81(channel, channel->field_0x20)` (provável aplicação de volume/pan/estado; inferência).
   - Vai para sucesso.
8. Em caso de falha, define `DAT_100feaf4 = 5`.
9. Sai da seção crítica, se aplicável.
10. Retorna `1` no sucesso ou `0` na falha.

## Globais e estruturas relevantes

### Globais

| Símbodo Ghidra | Uso provável |
|---|---|
| `DAT_1011e39c` | Flag indicando se a seção crítica de áudio está inicializada |
| `DAT_1011e900` | Seção crítica global de áudio |
| `DAT_100d1124` | Ponteiro para função de entrada na seção crítica |
| `DAT_100d1134` | Ponteiro para função de saída da seção crítica |
| `DAT_100feaf4` | Código do último erro de áudio |
| `DAT_1011e378` | Sistema/gerenciador de som |
| `PTR_DAT_100e885c` | Ponteiro para ponteiro do dispositivo de áudio global |
| `DAT_100eef54` | Versão do DirectSound/OS ou modo de compatibilidade (inferência) |
| `DAT_1011e394` | Gerenciador/callback de notificação de áudio (inferência) |
| `DAT_100d3440` | IID usado em `QueryInterface` (inferência) |
| `DAT_100d3430` | IID usado em `QueryInterface` para notificação (inferência) |

### Offsets de `channel` (`param_1`)

| Offset | Campo provável |
|---:|---|
| `+0x20` | Valor/estado passado para `FUN_100a6e81` (inferência: volume ou estado do canal) |
| `+0x54` | Som atualmente associado ao canal |
| `+0xA8` | Buffer principal DirectSound |
| `+0xAC` | Interface secundária obtida por `QueryInterface` |
| `+0xB0` | Interface de notificação/terciária (inferência) |

### Offsets de `sound` (`param_2`)

| Offset | Campo provável |
|---:|---|
| `+0x13C` | Flags de 32 bits (`0x1000`, `0x4000`) |
| `+0x13D` | Flags de 8 bits (`0x10`, `0x40`) |
| `+0x155` | Frequência ou parâmetro equivalente |
| `+0x159` | Pan ou parâmetro equivalente |
| `+0x161` | Handle/ponteiro de dados ou buffer de som |

## Chamadas importantes

- `FUN_100a6d5e(channel)`: reset/preparação do canal (inferência).
- `DAT_1011e378->method_0x14(...)`: criação/obtenção do buffer de som.
- `QueryInterface` para `DAT_100d3440`: obtenção de interface secundária.
- Métodos do buffer DirectSound:
  - `0x30`: provável `Play`
  - `0x34`: provável `SetCurrentPosition` ou equivalente
  - `0x3C`: provável `SetVolume`
  - `0x40`: provável `SetPan`
  - `0x44`: provável `SetFrequency`
  - `0x48`: provável `Stop`
  - `0x58`: método adicional, provavelmente específico de versão/hardware (inferência)
- `FUN_100a6e81(channel, channel->field_0x20)`: atualização final do canal (inferência).
- Funções de lock/unlock via `DAT_100d1124` / `DAT_100d1134`.

## Pseudocódigo limpo

```c
int Channel_PlaySound(TSoundChannel *channel, TSound *sound)
{
    if (g_audioLockInitialized)
        EnterCriticalSection(&g_audioCriticalSection);

    if (sound->dataOrBuffer == 0) {
        g_lastAudioError = 0x0E;
        goto fail;
    }

    channel->sound = sound;
    ResetChannel(channel);

    if (!(sound->flags8 & 0x40)) {
        HRESULT hr = g_soundSystem->CreateOrGetBuffer(
            sound->dataOrBuffer,
            &channel->dsBuffer
        );
        if (hr != 0) {
            g_lastAudioError = 5;
            goto fail;
        }
    } else {
        channel->dsBuffer = sound->dataOrBuffer;
    }

    channel->secondaryBuffer = 0;

    if (!(sound->flags8 & 0x10) ||
        SUCCEEDED(QueryInterface(channel->dsBuffer, IID_SECONDARY, &channel->secondaryBuffer))) {

        if (channel->secondaryBuffer != 0) {
            channel->secondaryBuffer->SetFrequency(sound->frequency, 0);
            channel->secondaryBuffer->SetPan(sound->pan, 0);
            channel->secondaryBuffer->Method_0x34(0, 0, 0);
        }

        if (g_audioDevice == 0 || !(sound->flags32 & 0x1000))
            goto success;

        HRESULT hr;
        if (g_dsVersion < 8 || (sound->flags32 & 0x4000)) {
            hr = channel->dsBuffer->SetVolume(-10000);
            if (hr != 0) goto fail;
            hr = channel->dsBuffer->Play(0, 0, 1);
        } else {
            hr = channel->dsBuffer->Method_0x58(2, 0, 0);
        }

        if (hr == 0) {
            if (g_notifyManager != 0 && channel->secondaryBuffer != 0)
                channel->secondaryBuffer->QueryInterface(
                    IID_NOTIFY,
                    &channel->notifyBuffer
                );

            if (g_dsVersion < 8 || (sound->flags8 & 0x40)) {
                channel->dsBuffer->Stop();
                channel->dsBuffer->SetCurrentPosition(0);
                UpdateChannel(channel, channel->field_0x20);
            }
            goto success;
        }
    }

fail:
    g_lastAudioError = 5;

    if (g_audioLockInitialized)
        LeaveCriticalSection(&g_audioCriticalSection);

    return 0;

success:
    if (g_audioLockInitialized)
        LeaveCriticalSection(&g_audioCriticalSection);

    return 1;
}
```

## Observações

- Os nomes de campos e métodos são inferências baseadas nos offsets e assinaturas observadas.
- A função parece ser o núcleo de reprodução de um som em canal, com caminhos diferentes para versões antigas do DirectSound, buffers já existentes e inicialização especial de hardware/3D.