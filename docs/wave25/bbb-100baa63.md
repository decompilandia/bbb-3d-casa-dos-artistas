# Relatório de função `FUN_100baa63`

## Nome provável
`ConverterBufferImagemParaCinza` / `ReduzirCanaisParaLuminancia` (inferência). A função parece converter pixels coloridos (RGB/RGBA, 8 ou 16 bits por canal) para luminância (cinza ou cinza+alfa), atualizando o descritor do buffer.

## Parâmetros
- `param_1`: ponteiro para descritor/objeto de imagem ou textura (inferência), contendo pesos de luminância e tabelas LUT.
- `param_2`: ponteiro para descritor do frame/buffer (inferência), com contagem de pixels, tamanho, formato, bits por canal e canais.
- `param_3`: ponteiro para o buffer de pixels de entrada/saída.

## Retorno
- `0` se todos os pixels já eram essencialmente monocromáticos nos canais processados.
- `1` se algum pixel teve variação entre canais e precisou de conversão.

## Passo a passo
1. Lê `iVar1 = *param_2`, ou seja, a quantidade de pixels/blocos a processar.
2. Verifica se o formato em `param_2 + 8` tem o bit 1 ativo (`flags & 2`).
3. Se ativo, carrega os pesos `uVar10`, `uVar11`, `uVar12` de `param_1 + 0x22a`, `+0x22c`, `+0x22e`.
4. Se o formato for `2`:
   - Se bits por canal forem `8`:
     - Sem tabelas em `+0x168/+0x16c`: converte cada RGB para 1 byte de luminância; se R=G=B mantém o valor original.
     - Com tabelas: aplica LUT de entrada em cada canal e LUT de saída no resultado.
   - Caso contrário (16 bits):
     - Sem tabelas em `+0x174/+0x178`: converte cada terna de words para uma word de luminância.
     - Com tabelas: aplica LUTs indexadas por byte baixo e deslocamento em `+0x158`.
5. Se o formato for `6` (RGBA):
   - Se bits por canal forem `8`:
     - Sem tabelas: converte RGB para cinza e copia alfa.
     - Com tabelas: aplica LUTs e copia alfa.
   - Caso contrário (16 bits):
     - Sem tabelas: converte três words para luminância e copia a quarta word como alfa.
     - Com tabelas: aplica LUTs e copia alfa.
6. Atualiza o descritor:
   - `canais -= 2`;
   - limpa bit 1 do formato;
   - `bitsTotais = bitsPorCanal * canais`;
   - `tamanhoBytes = (bitsTotais * quantidadePixels + 7) >> 3`.
7. Retorna se houve conversão real.

## Globais/estruturas (offsets)

### `param_1` (inferência: imagem/textura)
- `+0x158`: `ushort` deslocamento para indexação de LUT.
- `+0x168`: `int` ponteiro/tabela LUT de saída, caminho 8 bits.
- `+0x16c`: `int` ponteiro/tabela LUT de entrada, caminho 8 bits.
- `+0x174`: `int` ponteiro/tabela LUT de saída, caminho 16 bits.
- `+0x178`: `int` ponteiro/tabela LUT de entrada, caminho 16 bits.
- `+0x22a`: `ushort` peso 0.
- `+0x22c`: `ushort` peso 1.
- `+0x22e`: `ushort` peso 2.

### `param_2` (inferência: descritor de frame/buffer)
- `+0`: `int` quantidade de pixels/blocos.
- `+4`: `int` tamanho em bytes.
- `+8`: `byte` formato/flags.
- `+9`: `char` bits por canal.
- `+10`: `char` quantidade de canais.
- `+11`: `byte` bits totais por pixel (`bitsPorCanal * canais`).

## Chamadas importantes
- Nenhuma chamada de função externa identificada.
- Acesso direto a tabelas LUT e ao buffer de pixels.

## Pseudocódigo limpo

```c
uint ConverterBufferImagemParaCinza(void *img, FrameDesc *desc, byte *buf)
{
    uint changed = 0;
    int count = desc->pixelCount;

    if (desc->format & 2) {
        ushort w0 = img->weight0; // +0x22a
        ushort w1 = img->weight1; // +0x22c
        ushort w2 = img->weight2; // +0x22e

        if (desc->format == 2) {
            if (desc->bpp == 8) {
                if (img->lutOut8 == 0 || img->lutIn8 == 0) {
                    for (int i = 0; i < count; i++) {
                        byte r = buf[0], g = buf[1], b = buf[2];
                        byte gray;
                        if (r == g && r == b) {
                            gray = b;
                        } else {
                            changed = 1;
                            gray = (byte)((b * w2 + g * w1 + r * w0) >> 15);
                        }
                        *buf = gray; // escrita no buffer de saída
                        buf += 3;    // leitura avança 3; saída avança 1 (inferência de aliasing)
                    }
                } else {
                    for (int i = 0; i < count; i++) {
                        byte tR = img->lutIn8[buf[0]];
                        byte tG = img->lutIn8[buf[1]];
                        byte tB = img->lutIn8[buf[2]];
                        byte gray;
                        if (tR == tG && tR == tB) {
                            gray = buf[2];
                        } else {
                            changed = 1;
                            gray = img->lutOut8[(tB * w2 + tG * w1 + tR * w0) >> 15];
                        }
                        *buf = gray;
                        buf += 3;
                    }
                }
            } else {
                if (img->lutOut16 == 0 || img->lutIn16 == 0) {
                    for (int i = 0; i < count; i++) {
                        ushort c0 = *(ushort *)(buf + 0);
                        ushort c1 = *(ushort *)(buf + 2);
                        ushort c2 = *(ushort *)(buf + 4);
                        if (c0 != c1 || c0 != c2) changed = 1;
                        ushort gray = (ushort)((c2 * w2 + c1 * w1 + c0 * w0) >> 15);
                        *(ushort *)buf = gray;
                        buf += 6;
                    }
                } else {
                    for (int i = 0; i < count; i++) {
                        ushort c0 = *(ushort *)(buf + 0);
                        ushort c1 = *(ushort *)(buf + 2);
                        ushort c2 = *(ushort *)(buf + 4);
                        if (c0 != c1 || c0 != c2) {
                            ushort v = (ushort)(
                                img->lutIn16[(c2 & 0xff) >> img->shift][c2 >> 8] * w2 +
                                img->lutIn16[(c1 & 0xff) >> img->shift][c1 >> 8] * w1 +
                                img->lutIn16[(c0 & 0xff) >> img->shift][c0 >> 8] * w0
                            ) >> 15;
                            changed = 1;
                            c0 = img->lutOut16[(v & 0xff) >> img->shift][v >> 8];
                        }
                        *(ushort *)buf = c0;
                        buf += 6;
                    }
                }
            }
        }

        if (desc->format == 6) {
            if (desc->bpp == 8) {
                if (img->lutOut8 == 0 || img->lutIn8 == 0) {
                    for (int i = 0; i < count; i++) {
                        byte r = buf[0], g = buf[1], b = buf[2], a = buf[3];
                        if (r != g || r != b) changed = 1;
                        *buf = (byte)(((g + r) * w1 + b * w2) >> 8);
                        buf[1] = a;
                        buf += 4;
                    }
                } else {
                    for (int i = 0; i < count; i++) {
                        byte tR = img->lutIn8[buf[0]];
                        byte tG = img->lutIn8[buf[1]];
                        byte tB = img->lutIn8[buf[2]];
                        if (tR != tG || tR != tB) {
                            changed = 1;
                            tR = img->lutOut8[(tB * w2 + tG * w1 + tR * w0) >> 15];
                        }
                        *buf = tR;
                        buf[1] = buf[3];
                        buf += 4;
                    }
                }
            } else {
                if (img->lutOut16 == 0 || img->lutIn16 == 0) {
                    for (int i = 0; i < count; i++) {
                        ushort c0 = *(ushort *)(buf + 0);
                        ushort c1 = *(ushort *)(buf + 2);
                        ushort c2 = *(ushort *)(buf + 4);
                        if (c0 != c1 || c0 != c2) changed = 1;
                        ushort gray = (ushort)((c2 * w2 + c1 * w1 + c0 * w0) >> 15);
                        *(ushort *)buf = gray;
                        *(ushort *)(buf + 2) = *(ushort *)(buf + 6);
                        buf += 8;
                    }
                } else {
                    for (int i = 0; i < count; i++) {
                        ushort c0 = *(ushort *)(buf + 0);
                        ushort c1 = *(ushort *)(buf + 2);
                        ushort c2 = *(ushort *)(buf + 4);
                        if (c0 != c1 || c0 != c2) {
                            ushort v = (ushort)(
                                img->lutIn16[(c2 & 0xff) >> img->shift][c2 >> 8] * w2 +
                                img->lutIn16[(c1 & 0xff) >> img->shift][c1 >> 8] * w1 +
                                img->lutIn16[(c0 & 0xff) >> img->shift][c0 >> 8] * w0
                            ) >> 15;
                            changed = 1;
                            c0 = img->lutOut16[(v & 0xff) >> img->shift][v >> 8];
                        }
                        *(ushort *)buf = c0;
                        *(ushort *)(buf + 2) = *(ushort *)(buf + 6);
                        buf += 8;
                    }
                }
            }
        }

        desc->channels -= 2;
        desc->format &= ~2;
        desc->packedBpp = desc->bpp * desc->channels;
        desc->byteSize = (desc->packedBpp * count + 7) >> 3;
    }

    return changed;
}
```