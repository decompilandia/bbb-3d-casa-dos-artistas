# Relatório de função decompilada

## Nome provável
`FUN_100da69e` — provável rotina de leitura/preenchimento de buffer de áudio/stream associada a um canal/objeto de som (inferência).

## Assinatura
```c
bool FUN_100da69e(
    int param_1,      // objeto/canal de áudio (inferência)
    int param_2,      // buffer secundário/intermediário (inferência)
    int param_3,      // quantidade solicitada para leitura no caminho secundário (inferência)
    int param_4,      // buffer de destino; se 0, não lê
    uint *param_5     // entrada/saída: tamanho solicitado e quantidade efetivamente lida (inferência)
);
```

## Parâmetros
- `param_1`: estrutura principal do canal/objeto de áudio.
- `param_2`: ponteiro para buffer auxiliar usado no caminho com sample secundário.
- `param_3`: quantidade a ler no caminho secundário.
- `param_4`: buffer de destino final; valor `0` encerra sem leitura.
- `param_5`: ponteiro para `uint`; usado como tamanho solicitado e atualizado com quantidade lida.

## Passo a passo
1. Se `param_4 == 0`, zera `*param_5` e retorna `false`.
2. Obtém `piVar4 = *(int **)(*(int *)(param_1 + 0x30) + 0x164)`.
3. Se `piVar4 != NULL`:
   - Se o callback em `param_1 + 0x2b0` for igual a `FUN_100daa39`:
     - Se o byte em `piVar4[8] + 0x32` não tiver bit `0x40`, segue para o caminho alternativo.
     - Caso contrário, avança `piVar4 += 0xc`.
   - Se `piVar4` for válido e tiver dados (`piVar4[1] != 0 || *piVar4 != 0`):
     - Se `param_2 == 0`, zera `*param_5` e retorna `false`.
     - Calcula posição atual do stream via `FUN_100d3235(*(param_1 + 0x34))`.
     - Se a leitura ultrapassaria o limite `*(param_1 + 0x4c8) + *(param_1 + 0x4c4)`, ajusta `param_3` para o restante disponível.
     - Se `param_3 != 0` e a leitura de `param_3` bytes em `param_2` for completa:
       - Chama `FUN_100d80cd(piVar4, param_2, param_3, param_4, param_5)`.
       - Retorna `true`.
     - Caso contrário, zera `*param_5` e retorna `false`.
4. Caminho alternativo/fallback:
   - Calcula posição atual do stream.
   - Verifica se `*param_5 + posição` ultrapassa `*(param_1 + 0x4c8) + *(param_1 + 0x4c4)`.
   - Se ultrapassar, ajusta `*param_5` para o restante disponível.
   - Inverte a flag de disponibilidade.
   - Se o byte em `*(param_1 + 0x30) + 0x124` não tiver bit `0x10`:
     - `uVar5 = 1`, `uVar3 = *param_5`.
   - Caso contrário:
     - `uVar5 = 2`, `uVar3 = *param_5 >> 1`.
   - Lê do stream para `param_4` com tamanho `uVar5` e quantidade `uVar3`.
   - Atualiza `*param_5 = uVar3`.
   - Se a quantidade lida diferir da solicitada, marca resultado como `false`.
5. Retorna `local_5`.

## Globais / estruturas e offsets
- `param_1 + 0x30`: ponteiro para objeto/estrutura associada (inferência).
- `obj + 0x124`: byte de flags; bit `0x10` altera modo de leitura (inferência).
- `obj + 0x164`: ponteiro para estrutura de sample/buffer secundário (inferência).
- `param_1 + 0x2b0`: ponteiro de função/callback comparado com `FUN_100daa39`.
- `param_1 + 0x34`: handle/stream passado às funções de leitura/posicionamento.
- `param_1 + 0x4c4`, `param_1 + 0x4c8`: inteiros usados como base/limite de região (inferência).
- `piVar4[8] + 0x32`: byte de flags da estrutura secundária; bit `0x40` controla avanço de ponteiro.
- `piVar4 + 0xc`: avanço de 12 `int`s (48 bytes) no ponteiro secundário (inferência).

## Chamadas importantes
- `FUN_100d3235(stream)`: provável obtenção da posição atual do stream (inferência).
- `FUN_100d2ed8(dest, tamanho, quantidade, stream)`: provável leitura estilo `fread`, retorna quantidade lida.
- `FUN_100d80cd(piVar4, param_2, param_3, param_4, param_5)`: processamento/conversão do buffer lido (inferência).
- `FUN_100daa39`: função usada como referência de callback.

## Pseudocódigo limpo
```c
bool read_or_fill_audio_buffer(
    int channel,
    int auxBuffer,
    int auxCount,
    int destBuffer,
    uint *ioCount)
{
    uint requested;
    int *sample;
    int pos;
    bool ok;
    uint readCount;
    uint unitSize;

    if (destBuffer == 0) {
        *ioCount = 0;
        return false;
    }

    sample = *(int **)(*(int *)(channel + 0x30) + 0x164);

    if (sample != NULL) {
        if (*(code **)(channel + 0x2b0) == FUN_100daa39) {
            if ((*(unsigned char *)(sample[8] + 0x32) & 0x40) == 0) {
                goto fallback;
            }
            sample += 0xc;
        }

        if (sample != NULL && (sample[1] != 0 || sample[0] != 0)) {
            if (auxBuffer == 0) {
                *ioCount = 0;
                return false;
            }

            pos = FUN_100d3235(*(int *)(channel + 0x34));
            if ((uint)(*(int *)(channel + 0x4c8) + *(int *)(channel + 0x4c4))
                <= (uint)(pos + auxCount)) {
                pos = FUN_100d3235(*(int *)(channel + 0x34));
                auxCount = (*(int *)(channel + 0x4c8) - pos) + *(int *)(channel + 0x4c4);
            }

            if (auxCount != 0) {
                int read = FUN_100d2ed8(auxBuffer, 1, auxCount, *(int *)(channel + 0x34));
                if (read == auxCount) {
                    FUN_100d80cd(sample, auxBuffer, auxCount, destBuffer, ioCount);
                    return true;
                }
            }

            *ioCount = 0;
            return false;
        }
    }

fallback:
    pos = FUN_100d3235(*(int *)(channel + 0x34));
    ok = ((uint)(*(int *)(channel + 0x4c8) + *(int *)(channel + 0x4c4))
          <= *ioCount + (uint)pos);

    if (ok) {
        pos = FUN_100d3235(*(int *)(channel + 0x34));
        *ioCount = (*(int *)(channel + 0x4c8) - pos) + *(int *)(channel + 0x4c4);
    }

    ok = !ok;
    requested = *ioCount;

    if ((*(unsigned char *)(*(int *)(channel + 0x30) + 0x124) & 0x10) == 0) {
        unitSize = 1;
        readCount = requested;
    } else {
        unitSize = 2;
        readCount = requested >> 1;
    }

    readCount = FUN_100d2ed8(destBuffer, unitSize, readCount, *(int *)(channel + 0x34));
    *ioCount = readCount;

    if (readCount != requested) {
        ok = false;
    }

    return ok;
}
```