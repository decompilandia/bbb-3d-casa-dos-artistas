# Relatório de função (inferência)

## Nome provável
`AtualizarOuFinalizarBufferDeAudio` (inferência)

## Assinatura
```c
undefined4 FUN_100d3add(int param_1, int param_2);
```

## Parâmetros
- `param_1`: ponteiro para objeto/estrutura principal do jogo que contém estado de áudio.
- `param_2`: flag de modo (usado como `char`): `0` = preparar/criar buffer; diferente de `0` = finalizar/atualizar e liberar buffer.

## Retorno
- `1` se o estado de áudio (`puVar3`) existir e for processado.
- `0` em caso de sistema de áudio não inicializado ou estado ausente.

## Passo a passo
1. Obtém `puVar3 = *(param_1 + 0xa24)`, ponteiro para a estrutura de estado de áudio.
2. Se `DAT_1013a9d4 == 0`, define `DAT_101337d8 = 2` e retorna `0`.
3. Se `DAT_1013a9d4 != 0`:
   - Se `puVar3 == NULL`, define `DAT_101337d8 = 0xb` e retorna `0`.
   - Se `*(char *)(param_1 + 0x5cb) != 0`:
     - Se `(char)param_2 == 0`:
       - Cria/prepara um buffer em `puVar3[1]` usando `DAT_1013a9d0`, com `*puVar3` como parâmetro e tamanho `0x1000`.
       - Se a criação for bem-sucedida, obtém uma posição em `puVar3[8]` a partir do buffer criado.
       - Converte/obtém um valor base de tempo em `puVar3[4..5]` a partir de `puVar3[8]`.
     - Senão:
       - Chama método de parada/reset em `DAT_1013a9d0`.
       - Chama `FUN_100d3c2c(param_1)`.
       - Obtém posição/tempo atual em `local_c/local_8` e cursor em `param_2`.
       - Atualiza `puVar3[9] += param_2 - puVar3[8]`.
       - Atualiza acumulador de 64 bits `puVar3[6..7]` com o delta de tempo `local_c/local_8 - puVar3[4..5]`.
       - Chama método em `*puVar3` com `puVar3[9]`.
       - Libera o buffer `puVar3[1]` e zera `puVar3[1]`.
   - Retorna `1`.

## Globais e estruturas (offsets)
- `DAT_1013a9d4`: flag/ponteiro de sistema de áudio inicializado (inferência).
- `DAT_101337d8`: código de estado/erro.
- `DAT_1013a9d0`: ponteiro para objeto/dispositivo de áudio.

Estrutura apontada por `param_1`:
- `+0x5cb`: `char` flag de processamento de áudio ativo (inferência).
- `+0xa24`: ponteiro para estrutura de estado de áudio (`puVar3`).

Estrutura apontada por `puVar3` (array de `uint`/ponteiros):
- `[0]` / `+0x00`: ponteiro/objeto base usado para método `+0x54`.
- `[1]` / `+0x04`: ponteiro para buffer criado/liberado.
- `[4]` / `+0x10`: tempo base, parte baixa (64 bits com `[5]`).
- `[5]` / `+0x14`: tempo base, parte alta.
- `[6]` / `+0x18`: acumulador de tempo, parte baixa (64 bits com `[7]`).
- `[7]` / `+0x1c`: acumulador de tempo, parte alta.
- `[8]` / `+0x20`: posição/cursor anterior.
- `[9]` / `+0x24`: posição/cursor atualizado.

## Chamadas importantes
- `FUN_100d3c2c(param_1)`: rotina auxiliar de processamento/finalização de áudio (inferência).
- Método `DAT_1013a9d0 + 0x10`: criação/preparação de buffer.
- Método `DAT_1013a9d0 + 0x14`: parada/reset com argumentos zerados.
- Método `DAT_1013a9d0 + 0x30`: obtenção de tempo base a partir de posição.
- Método `DAT_1013a9d0 + 0x3c`: obtenção de tempo atual (64 bits em `local_c/local_8`) e cursor em `param_2`.
- Método `*puVar3 + 0x54`: atualização usando `puVar3[9]`.
- Método `puVar3[1] + 0x08`: liberação do buffer (inferência: `Release`).
- Método `puVar3[1] + 0x14`: obtenção de posição em `puVar3[8]`.

## Pseudocódigo limpo
```c
uint FUN_100d3add(int obj, int mode)
{
    uint *state = *(uint **)(obj + 0xa24);

    if (DAT_1013a9d4 == 0) {
        DAT_101337d8 = 2;
        return 0;
    }

    if (state == NULL) {
        DAT_101337d8 = 0xb;
        return 0;
    }

    if (*(char *)(obj + 0x5cb) != 0) {
        if ((char)mode == 0) {
            int hr = audioDevice->CreateOrPrepareBuffer(
                audioDevice, state[0], 0x1000, 0, 0, &state[1]);

            if (hr >= 0) {
                buffer = (int *)state[1];
                buffer->GetPosition(buffer, &state[8]);
                audioDevice->GetBaseTime(audioDevice, state[8], &state[4]);
            }
        } else {
            audioDevice->StopOrReset(audioDevice, 0, 0, 0, 0);
            FUN_100d3c2c(obj);

            uint64_t now;
            uint cursor;
            audioDevice->GetCurrentTimeAndCursor(audioDevice, &now, &cursor);

            state[9] += cursor - state[8];

            uint64_t baseTime = ((uint64_t)state[5] << 32) | state[4];
            uint64_t delta = now - baseTime;

            uint64_t acc = ((uint64_t)state[7] << 32) | state[6];
            acc += delta;
            state[6] = (uint)acc;
            state[7] = (uint)(acc >> 32);

            ((int *)state[0])->UpdatePosition((int *)state[0], state[9]);

            ((int *)state[1])->Release((int *)state[1]);
            state[1] = 0;
        }
    }

    return 1;
}
```