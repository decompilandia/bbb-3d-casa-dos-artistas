# Relatório de tradução — `FUN_100c7cd0`

## Nome provável (inferência)
**Mixer/streaming de canais de áudio** — função que prepara um bloco de entrada quando necessário, calcula quantas amostras podem ser misturadas e chama o mixer para preencher parte do buffer de saída.

## Assinatura observada
```c
void FUN_100c7cd0(
    int *param_1,   // objeto/mixer principal
    int *param_2,   // array de ponteiros de fonte, um por canal
    int *param_3,   // ponteiro para índice do bloco atual
    undefined4 param_4, // não usado no código visível (inferência: reservado/formato)
    int param_5,    // base do buffer de saída
    int *param_6,   // ponteiro para posição atual no buffer de saída
    int param_7     // tamanho total do buffer de saída
);
```

## Passo a passo
1. `iVar3 = param_1` (objeto principal).
2. `iVar2 = *(iVar3 + 0x1a0)` (estado do mixer).
3. Se `*(iVar3 + 0x114) <= *(iVar2 + 0x5c)`:
   - o bloco atual já foi consumido; reinicia preparação.
   - `local_8 = *(iVar3 + 0xc4)` (base do array de estados de canal).
   - Se `*(iVar3 + 0x24) > 0`, percorre os canais:
     - `iVar4` começa em `iVar2 + 0x0c` e avança de 4 em 4.
     - chama a função indireta em `iVar4 + 0x28` (array de callbacks em `iVar2 + 0x34`), passando:
       - objeto principal;
       - estado do canal atual (`local_8`);
       - ponteiro de fonte atual + `*(iVar4 + 0x58) * *param_3 * 4` (array de multiplicadores em `iVar2 + 0x64`);
       - `iVar4` como contexto.
     - avança ponteiro de fonte, estado de canal em `+0x54` e contador.
   - zera `*(iVar2 + 0x5c)` (posição no bloco).
4. Calcula `uVar5 = *(iVar3 + 0x114) - *(iVar2 + 0x5c)`.
5. Limita `uVar5` por `*(iVar2 + 0x60)` (amostras disponíveis).
6. Limita `uVar5` por `param_7 - *param_6` (espaço restante na saída).
7. Chama método indireto em `*(iVar3 + 0x1a4) + 4`, passando:
   - objeto principal;
   - `iVar2 + 0x0c`;
   - `*(iVar2 + 0x5c)`;
   - `param_5 + *param_6 * 4`;
   - `uVar5`.
8. Atualiza `*param_6 += uVar5`.
9. Atualiza `*(iVar2 + 0x60) -= uVar5`.
10. Atualiza `*(iVar2 + 0x5c) += uVar5`.
11. Se `*(iVar3 + 0x114) <= *(iVar2 + 0x5c)`, incrementa `*param_3`.

## Globais / estruturas e offsets
### Objeto principal (`param_1`)
- `+0x24`: número de canais/fontes.
- `+0xc4`: base do array de estados de canal; stride `0x54`.
- `+0x114`: tamanho do bloco em amostras (inferência).
- `+0x1a0`: ponteiro para estado do mixer.
- `+0x1a4`: ponteiro para tabela de métodos/callbacks; método usado está em `+4`.

### Estado do mixer (`iVar2`)
- `+0x0c`: base de array de contexto; avanço de 4 bytes por canal.
- `+0x34`: array de ponteiros de função por canal (inferência: `iVar2 + 0x0c + i*4 + 0x28`).
- `+0x5c`: posição atual dentro do bloco.
- `+0x60`: amostras restantes disponíveis na entrada atual.
- `+0x64`: array de multiplicadores por canal (inferência: `iVar2 + 0x0c + i*4 + 0x58`).

### Estados de canal
- stride `0x54`; campos internos não detalhados pelo código visível.

## Chamadas importantes
- Callback por canal: `*(iVar2 + 0x34 + i*4)` (função indireta).
- Mixer principal: `*(*(param_1 + 0x1a4) + 4)` (método indireto).

## Pseudocódigo limpo
```c
void MixStream(int *obj, int *srcArray, int *blockIndex,
               undefined4 unused, int outBase, int *outPos, int outSize)
{
    MixerState *s = *(MixerState **)(obj + 0x1a0);

    if (*(int *)(obj + 0x114) <= s->pos) {
        int count = *(int *)(obj + 0x24);
        ChannelState *ch = (ChannelState *)(obj + 0xc4);
        int *src = srcArray;

        for (int i = 0; i < count; i++) {
            int *ctx = (int *)(s->base + 0x0c) + i;
            void (*convert)(int *, ChannelState *, void *, int *) =
                (void (*)(int *, ChannelState *, void *, int *))ctx[10]; // s+0x34
            int mult = ctx[22]; // s+0x64

            convert(obj, ch, (void *)(src[0] + mult * (*blockIndex) * 4), ctx);

            src++;
            ch = (ChannelState *)((char *)ch + 0x54);
        }

        s->pos = 0;
    }

    unsigned int toMix = *(unsigned int *)(obj + 0x114) - s->pos;
    if (s->available < toMix) toMix = s->available;

    unsigned int remainingOut = outSize - *outPos;
    if (remainingOut < toMix) toMix = remainingOut;

    void (*mix)(int *, void *, int, void *, unsigned int) =
        (void (*)(int *, void *, int, void *, unsigned int))(*(int *)(obj + 0x1a4) + 4);

    mix(obj, (void *)(s->base + 0x0c), s->pos,
        (void *)(outBase + *outPos * 4), toMix);

    *outPos += toMix;
    s->available -= toMix;
    s->pos += toMix;

    if (*(int *)(obj + 0x114) <= s->pos) {
        (*blockIndex)++;
    }
}
```