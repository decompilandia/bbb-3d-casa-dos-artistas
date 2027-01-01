# Relatório de tradução — `FUN_100c38aa`

## Nome provável (inferência)
`StopOrResetChannel` / `ResetAudioChannelState` — função de parada/reinicialização de um canal de áudio/objeto de reprodução.

## Parâmetros
- `param_1`: ponteiro para estrutura/objeto de canal (`int *`).
- `param_2`: ponteiro para contexto/sistema associado (`int` usado como ponteiro/estrutura).
- `param_3`: ponteiro opcional de saída (`int *`) para receber o valor anterior de `param_1[0xf]`.

## Passo a passo
1. Se `param_3` for não nulo, copia o valor atual de `param_1[0xf]` para `*param_3`.
2. Se o estado/tipo em `*param_1` for `4` ou `5`, chama a função apontada por `param_2 + 0x24`, passando `*(param_2 + 0x28)` e `param_1[3]`.
3. Se o estado/tipo em `*param_1` for `6`, chama `FUN_100c917d(param_1[1], param_2)`.
4. Zera o estado/tipo: `*param_1 = 0`.
5. Copia `param_1[10]` para `param_1[0xd]` e `param_1[0xc]`.
6. Zera `param_1[7]` e `param_1[8]`.
7. Se existir callback em `param_1[0xe]`, chama-o com `(0, 0, 0)`, armazena o retorno em `param_1[0xf]` e também em `param_2 + 0x30`.

## Globais / estruturas (offsets)
### Estrutura apontada por `param_1`
- `+0x00` (`param_1[0]`): estado/tipo do canal.
- `+0x04` (`param_1[1]`): handle/objeto associado, usado quando estado é `6`.
- `+0x0C` (`param_1[3]`): identificador/voz usado quando estado é `4` ou `5`.
- `+0x1C` (`param_1[7]`): campo zerado na reinicialização.
- `+0x20` (`param_1[8]`): campo zerado na reinicialização.
- `+0x28` (`param_1[10]`): valor base copiado para os campos `+0x30` e `+0x34`.
- `+0x30` (`param_1[0xc]`): campo reinicializado com `param_1[10]`.
- `+0x34` (`param_1[0xd]`): campo reinicializado com `param_1[10]`.
- `+0x38` (`param_1[0xe]`): ponteiro de callback opcional.
- `+0x3C` (`param_1[0xf]`): resultado do callback / valor de saída opcional.

### Estrutura/contexto apontado por `param_2`
- `+0x24`: ponteiro de função chamado nos estados `4`/`5`.
- `+0x28`: argumento/contexto passado para essa função.
- `+0x30`: campo que recebe o retorno do callback de `param_1`.

## Chamadas importantes
- Chamada indireta via `param_2 + 0x24` para estados `4` e `5`.
- `FUN_100c917d(param_1[1], param_2)` para estado `6`.
- Callback opcional `param_1[0xe](0, 0, 0)`.

## Pseudocódigo limpo
```c
void ResetOrStopChannel(int *channel, int *context, int *outPreviousCallbackResult)
{
    if (outPreviousCallbackResult != NULL) {
        *outPreviousCallbackResult = channel[0x0F];
    }

    if (channel[0] == 4 || channel[0] == 5) {
        ((void (*)(void *, int))(context[0x09]))((void *)context[0x0A], channel[3]);
        /* offsets em bytes: context+0x24 e context+0x28 */
    }

    if (channel[0] == 6) {
        FUN_100c917d(channel[1], context);
    }

    channel[0] = 0;
    channel[0x0D] = channel[10];
    channel[0x0C] = channel[10];
    channel[7] = 0;
    channel[8] = 0;

    if (channel[0x0E] != 0) {
        int result = ((int (*)(int, int, int))channel[0x0E])(0, 0, 0);
        channel[0x0F] = result;
        context[0x0C] = result; /* offset +0x30 */
    }
}
```