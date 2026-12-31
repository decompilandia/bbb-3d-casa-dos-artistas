# Relatório de tradução – `FUN_100eab90`

## Nome provável (inferência)
`DecodeAudioGranule` / `DecodificarGranuloEspectral` — decodifica um bloco de dados comprimidos em ponto flutuante para o buffer `param_2`, atualizando estado de bitstream e metadados em `param_4`.

## Assinatura provável
```c
int FUN_100eab90(
    void *ctx,          // param_1: contexto/bitstream (campos +0x4868/+0x486c)
    float *out,         // param_2: buffer de saída
    int *indices,       // param_3: índices/quantizadores consumidos
    void *cfg,          // param_4: configuração/estado do decodificador
    int channel,        // param_5: índice de canal/tabela
    int bitsAvail       // param_6: quantidade de bits disponível/offset inicial
);
```
Retorno: `0` em sucesso; `1` se houve subfluxo de bits (`param_6 < 0` ao final).

## Parâmetros
- `param_1` (`ctx`): ponteiro tratado como estrutura com estado de leitura de bits.
- `param_2` (`out`): buffer de floats de saída.
- `param_3` (`indices`): vetor de inteiros consumido durante a decodificação.
- `param_4` (`cfg`): estrutura de configuração/estado.
- `param_5` (`channel`): seletor de tabelas globais por canal.
- `param_6` (`bitsAvail`): valor inicial usado para calcular bits restantes: `remaining = cfg[+0x04] - bitsAvail`.

## Passo a passo
1. Calcula `remaining = *(int*)(cfg+0x04) - param_6`.
2. Calcula `iVar18 = (0x120 - *(int*)(cfg+0x08)) >> 1` (inferência: número de iterações de preenchimento/finalização).
3. Escolhe ramo conforme `*(int*)(cfg+0x10)`:
   - Se igual a `2`: ramo complexo com tabelas `DAT_101485b4/b0`, `DAT_10154164/60`, descritores de 4 inteiros e estado em `local_1c[3..6]`.
   - Caso contrário: ramo mais simples com tabelas `DAT_10122008` ou `DAT_101549f8`, `DAT_101485b8`, e preenchimento final até `0x900` bytes.
4. Em ambos os ramos:
   - Lê códigos de Huffman de tabelas apontadas por `PTR_DAT_10121e64` (índice `cfg[+0x18 + grupo*4] * 2`).
   - Cada símbodo Huffman fornece dois nibbles: `run = símbodo >> 4`, `val = símbodo & 0x0f`.
   - `run == 0x0f`: código de escape; lê bits extras usando `DAT_10121e60[índice*8]`, obtém índice em `DAT_1014c154`, aplica sinal.
   - `run == 0`: saída `0.0`.
   - Caso contrário: saída `± fVar1 * DAT_1014c118[run]`.
   - Repete para o segundo nibble.
   - Atualiza ponteiro de saída por `local_48` (1 ou 3 floats, conforme modo).
   - Consome bits do bitstream em `ctx+0x4868/+0x486c`.
5. No ramo `cfg[+0x10] == 2`:
   - Usa descritores de 4 inteiros: contador, offset no buffer, `local_4c`, `local_44`.
   - `local_4c == 3`: escala vem de `*(cfg+0x64)`; senão de `*(cfg+0x58 + local_4c*4)`.
   - Atualiza `cfg+0x30..+0x3c` com `local_1c[3..6] + 1`.
   - Calcula máximo entre `local_1c[3..5]`.
   - Define `cfg+0x40` por `DAT_1015a444` ou `DAT_1015a780`.
6. No ramo alternativo:
   - Escala sempre vem de `*(cfg+0x64)`.
   - Preenche restante com tabela `PTR_DAT_10121f64` indexada por `cfg+0x54`.
   - Zera até o fim do buffer de `0x900` bytes.
   - Define `cfg+0x3c = local_4c + 1` e `cfg+0x40 = DAT_1015a440[...]`.
7. Limpeza final comum do bitstream:
   - Se `remaining > 0x10`, consome blocos de 16 bits.
   - Se `remaining > 0`, consome bits restantes.
   - Se `remaining < 0`, retorna `1`.
8. Retorna `0`.

## Globais e estruturas (offsets)

### `ctx` (`param_1`)
- `+0x4868`: posição de bit atual (`uint`, 0..7).
- `+0x486c`: ponteiro para byte atual do bitstream (`char **`/`undefined1 **`).

### `cfg` (`param_4`)
- `+0x04`: valor base para cálculo de bits restantes.
- `+0x08`: usado em `(0x120 - valor) >> 1`.
- `+0x10`: seletor de modo (`2` vs. outro).
- `+0x14`: flag do ramo `cfg[+0x10] == 2`.
- `+0x18`, `+0x1c`, `+0x20`: índices de tabelas Huffman (3 inteiros).
- `+0x30`, `+0x34`, `+0x38`, `+0x3c`: estados/contadores de saída.
- `+0x40`: resultado de lookup em tabelas `DAT_1015a...`.
- `+0x4c`: flag de seleção de tabela no ramo alternativo.
- `+0x50`: fonte do deslocamento `bVar12 = (char)*(cfg+0x50) + 1`.
- `+0x54`: índice em `PTR_DAT_10121f64`.
- `+0x58 + local_4c*4`: ponteiro para tabela de escala (ramo complexo).
- `+0x64` (`100`): ponteiro para tabela de escala usada quando `local_4c == 3` ou no ramo alternativo.

### Tabelas globais
- `DAT_101485b4`, `DAT_101485b0`: ponteiros indexados por `channel * 3` (ramo complexo).
- `DAT_10154164`, `DAT_10154160`: limites/fins indexados por `channel * 0x0c` (ramo complexo).
- `DAT_101485b8`: ponteiros indexados por `channel * 0x0c` (ramo alternativo).
- `PTR_DAT_10121e64`: ponteiros de tabelas Huffman indexados por `iVar17 * 2`.
- `DAT_10121e60`: comprimentos de escape indexados por `iVar17 * 8`.
- `DAT_1014c118`: tabela de floats indexada por `run`/`val`.
- `DAT_1014c154`: tabela de floats indexada por valor de escape.
- `PTR_DAT_10121f64`: ponteiros Huffman indexados por `cfg[+0x54] * 2`.
- `DAT_1015a444`, `DAT_1015a780`, `DAT_1015a440`: lookups finais.
- `DAT_10122008`, `DAT_101549f8`: tabelas selecionadas por `cfg[+0x4c]`.
- `_DAT_10100498`: constante float inicial de `fVar1`.

## Chamadas importantes
- Nenhuma chamada de função externa explícita no decompilado; a rotina opera diretamente sobre tabelas globais e estado de bitstream.
- Operações relevantes: leitura de bits, decodificação Huffman, aplicação de escala/sinal e atualização de ponteiros.

## Pseudocódigo limpo

```c
int DecodeBlock(ctx, out, indices, cfg, channel, bitsAvail) {
    int remaining = cfg->totalBits - bitsAvail;
    int fillCount = (0x120 - cfg->width) >> 1;
    float scale = CONST_FLOAT;

    if (cfg->mode == 2) {
        // inicialização de tabelas/estado (inferência)
        if (cfg->flag14 == 0) {
            state[1..3] = -1;
            desc = tableA[channel];
            end  = tableB[channel];
        } else {
            state[1..3] = 2;
            desc = tableC[channel];
            end  = tableD[channel];
        }
        state[3] = -1; // local_1c[6]

        for (group = 0; group < 2; group++) {
            int huffIndex = cfg->huffIndices[group];
            for (k = counter[group]; k != 0; k--) {
                if (descCount == 0) {
                    descCount = desc[0];
                    outPtr = out + desc[1];
                    local4c = desc[2];
                    local44 = desc[3];
                    desc += 4;
                    outCursor = outPtr;
                    if (local4c == 3) {
                        scale = *(float*)(*(int*)(cfg + 0x64) + (indices[0] << shift) * 4);
                        indices++;
                        stride = 1;
                    } else {
                        scale = *(float*)(*(int*)(cfg + 0x58 + local4c*4) + (indices[0] << shift) * 4);
                        indices++;
                        stride = 3;
                    }
                }

                // primeiro símbodo
                sym = DecodeHuffman(ctx, huffIndex, &remaining);
                run = sym >> 4;
                val = sym & 0x0f;
                WriteValue(ctx, cfg, outCursor, run, scale, &remaining, ...);
                outCursor += stride;

                // segundo símbodo
                WriteValue(ctx, cfg, outCursor, val, scale, &remaining, ...);
                outCursor += stride;

                descCount--;
            }
        }

        // zera descritores restantes
        while (desc < end) {
            if (descCount == 0) {
                descCount = desc[0];
                outPtr = out + desc[1];
                local4c = desc[2];
                local44 = desc[3];
                desc += 4;
                stride = (local4c == 3) ? 1 : 3;
            }
            *outPtr = 0.0f;
            outPtr[stride] = 0.0f;
            outPtr += stride * 2;
            descCount--;
        }

        cfg->state0 = state[0] + 1; // +0x30
        cfg->state1 = state[1] + 1; // +0x34
        cfg->state2 = state[2] + 1; // +0x38
        cfg->state3 = state[3] + 1; // +0x3c

        if (state[0] < state[1]) state[0] = state[1];
        if (state[0] < state[2]) state[0] = state[2];

        if (state[0] + 1 == 0)
            cfg->lookup = DAT_1015a444[channel*0x17 + state[3]];
        else
            cfg->lookup = DAT_1015a780[state[0] + 1 + channel*0x0e];

    } else {
        // ramo alternativo
        descPtr = cfg->flag4c ? DAT_101549f8 : DAT_10122008;
        tablePtr = DAT_101485b8[channel*0x0c];
        counterPtr = localCounters; // inferência
        huffPtr = cfg + 0x18;
        local4c = -1;
        local44 = 0;
        local48 = 0;
        groups = 3;

        for (group = 0; group < groups; group++) {
            int huffIndex = *huffPtr++;
            for (k = *counterPtr++; k != 0; k--) {
                if (local48 == 0) {
                    local48 = tablePtr[0];
                    scale = *(float*)(*(int*)(cfg + 0x64) + (indices[0] + descPtr[0]) << shift) * 4);
                    local44 = tablePtr[1];
                    descPtr++;
                    indices++;
                    tablePtr += 2;
                }

                sym = DecodeHuffman(ctx, huffIndex, &remaining);
                run = sym >> 4;
                val = sym & 0x0f;

                if (run == 0x0f) {
                    int extra = DAT_10121e60[huffIndex*8];
                    local4c = local44;
                    remaining -= 1 + extra;
                    ReadBits(ctx, extra, &escapeValue);
                    ReadBit(ctx, &sign);
                    *outCursor = sign ? -scale * DAT_1014c154[escapeValue]
                                      :  scale * DAT_1014c154[escapeValue];
                } else if (run == 0) {
                    *outCursor = 0.0f;
                } else {
                    ReadBit(ctx, &sign);
                    remaining--;
                    local4c = local44;
                    *outCursor = sign ? -scale * DAT_1014c118[run]
                                      :  scale * DAT_1014c118[run];
                }
                outCursor++;

                // segundo nibble, mesma lógica
                if (val == 0x0f) { ... }
                else if (val == 0) { *outCursor = 0.0f; }
                else { ... }

                outCursor++;
                local48--;
            }
        }

        // preenchimento final
        while (fillCount != 0 && remaining > 0) {
            int huffIndex = cfg->huffIndexFinal; // +0x54
            sym = DecodeHuffmanWithUnderflowCheck(ctx, huffIndex, &remaining);
            for (bit = 0; bit < 4; bit++) {
                if ((bit & 1) == 0 && local48 == 0) {
                    local48 = tablePtr[0];
                    local44 = tablePtr[1];
                    int add = descPtr[0];
                    descPtr++;
                    scale = *(float*)(*(int*)(cfg + 0x64) + (indices[0] + add) << shift) * 4);
                    tablePtr += 2;
                    indices++;
                }
                local48--;

                if (((int)sym & (8 >> bit)) == 0) {
                    *outCursor = 0.0f;
                } else {
                    remaining--;
                    ReadBit(ctx, &sign);
                    *outCursor = sign ? -scale : scale;
                }
                outCursor++;
            }
            fillCount--;
        }

        // zera até 0x900 bytes
        for (; outCursor < out + 0x900/sizeof(float); outCursor += 2) {
            outCursor[0] = 0.0f;
            outCursor[1] = 0.0f;
        }

        cfg->state3 = local4c + 1; // +0x3c
        cfg->lookup = DAT_1015a440[channel*0x17 + local4c + 1]; // +0x40
    }

    // limpeza final comum do bitstream
    if (remaining > 0x10) {
        int blocks = (remaining - 1) >> 4;
        remaining -= blocks * 0x10;
        for (i = 0; i < blocks; i++) {
            ctx->bitPos += 0x10;
            ctx->ptr += ctx->bitPos >> 3;
            ctx->bitPos &= 7;
        }
    }
    if (remaining > 0) {
        ctx->bitPos += remaining;
        ctx->ptr += ctx->bitPos >> 3;
        ctx->bitPos &= 7;
    } else if (remaining < 0) {
        return 1;
    }

    return 0;
}
```

Observação: partes como contadores iniciais em `local_1c[0..2]` e descritores são inferências de organização; os offsets e tabelas acima são exatamente os usados no decompilado.