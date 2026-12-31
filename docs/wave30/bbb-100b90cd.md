# Relatório de função decompilada

## Nome provável (inferência)
`ConverterPixelsRemovendoPrimeiroCanal` — converte um buffer de pixels de `N` canais para `N-1` canais, descartando o primeiro canal de cada pixel (ex.: ARGB → RGB, ou formato de 2 canais → 1 canal).

## Assinatura inferida
```c
void ConverterPixelsRemovendoPrimeiroCanal(
    CabecalhoImagem *hdr,   // param_1
    unsigned char *buffer,  // param_2
    unsigned char flags     // param_3
);
```

## Estrutura inferida de `param_1`
| Offset | Tipo | Nome provável | Observação |
|---:|---|---|---|
| `+0` | `uint` | `quantidadePixels` | Número de pixels processados. |
| `+4` | `uint` | `tamanhoBytes` | Tamanho em bytes após conversão. |
| `+8` | `uint` | `flags` | Byte baixo usado para limpar bit 2 ao final. |
| `+9` | `unsigned char` | `bitsPorCanal` | `8` ou `16`. |
| `+10` | `unsigned char` | `canais` | `4` ou `2` na entrada; vira `3` ou `1`. |
| `+11` | `unsigned char` | `bitsPorPixel` | Resultado: `24`, `48`, `8` ou `16`. |

## Parâmetros
- `param_1`: ponteiro para cabeçalho/metadados do buffer de imagem.
- `param_2`: ponteiro para os dados de pixels, usado como origem e destino.
- `param_3`: byte de flags; o bit `0x80` seleciona o ramo alternativo de conversão.

## Passo a passo
1. Lê `quantidadePixels = *param_1`.
2. Se `canais == 4`:
   - Se `bitsPorCanal == 8`:
     - Ramo normal (`!(flags & 0x80)`): para cada pixel, copia bytes `1,2,3` para `0,1,2`, avançando destino em 3 e origem em 4.
     - Ramo alternativo (`flags & 0x80` e mais de 1 pixel): converte a partir do segundo pixel, escrevendo em `destino[3..5]` a partir de `origem[4..6]`.
     - Define `bitsPorPixel = 24`.
     - `quantidadePixels *= 3`.
   - Caso contrário, trata como 16 bits por canal:
     - Ramo normal: copia bytes `2..7` para `0..5`, avançando destino em 6 e origem em 8.
     - Ramo alternativo: converte a partir do segundo pixel, escrevendo em `destino[6..11]` a partir de `origem[8..13]`.
     - Define `bitsPorPixel = 48`.
     - `quantidadePixels *= 6`.
   - Atualiza `tamanhoBytes = quantidadePixels`.
   - Define `canais = 3`.
3. Se `canais == 2`:
   - Se `bitsPorCanal == 8`:
     - Ramo normal: copia byte `1` para byte `0`, avançando destino em 1 e origem em 2.
     - Ramo alternativo: copia byte `0` para byte `0`, avançando destino em 1 e origem em 2.
     - Define `bitsPorPixel = 8`.
     - `tamanhoBytes = quantidadePixels`.
   - Caso contrário, trata como 16 bits por canal:
     - Ramo normal: copia bytes `2,3` para `0,1`, avançando destino em 2 e origem em 4.
     - Ramo alternativo: para mais de 1 pixel, copia `destino[4],destino[5]` para `origem[2],origem[3]`, avançando destino em 4 e origem em 2.
     - Define `bitsPorPixel = 16`.
     - `tamanhoBytes = quantidadePixels * 2`.
   - Define `canais = 1`.
4. Se `canais` não for `4` nem `2`, retorna sem alterar o buffer.
5. Limpa o bit 2 do byte de flags em `offset +8`: `flags &= ~0x04`.

## Chamadas importantes
- Nenhuma chamada externa é feita.
- A função realiza apenas manipulação direta de memória e atualização de metadados do cabeçalho.

## Pseudocódigo limpo
```c
void ConverterPixelsRemovendoPrimeiroCanal(CabecalhoImagem *hdr,
                                           unsigned char *buffer,
                                           unsigned char flags)
{
    unsigned char *src = buffer;
    unsigned char *dst = buffer;
    uint n = hdr->quantidadePixels;

    if (hdr->canais == 4) {
        if (hdr->bitsPorCanal == 8) {
            if (!(flags & 0x80)) {
                for (; n != 0; n--) {
                    dst[0] = src[1];
                    dst[1] = src[2];
                    dst[2] = src[3];
                    dst += 3;
                    src += 4;
                }
            } else if (n > 1) {
                int restante = n - 1;
                do {
                    dst[3] = src[4];
                    dst[4] = src[5];
                    dst[5] = src[6];
                    restante--;
                    dst += 3;
                    src += 4;
                } while (restante != 0);
            }
            hdr->bitsPorPixel = 24;
            n = hdr->quantidadePixels * 3;
        } else {
            if (!(flags & 0x80)) {
                for (; n != 0; n--) {
                    dst[0] = src[2];
                    dst[1] = src[3];
                    dst[2] = src[4];
                    dst[3] = src[5];
                    dst[4] = src[6];
                    dst[5] = src[7];
                    dst += 6;
                    src += 8;
                }
            } else if (n > 1) {
                int restante = n - 1;
                do {
                    dst[6] = src[8];
                    dst[7] = src[9];
                    dst[8] = src[10];
                    dst[9] = src[11];
                    dst[10] = src[12];
                    dst[11] = src[13];
                    restante--;
                    dst += 6;
                    src += 8;
                } while (restante != 0);
            }
            hdr->bitsPorPixel = 48;
            n = hdr->quantidadePixels * 6;
        }

        hdr->tamanhoBytes = n;
        hdr->canais = 3;
    } else if (hdr->canais == 2) {
        if (hdr->bitsPorCanal == 8) {
            if (!(flags & 0x80)) {
                for (; n != 0; n--) {
                    dst[0] = src[1];
                    dst += 1;
                    src += 2;
                }
            } else {
                for (; n != 0; n--) {
                    dst[0] = src[0];
                    dst += 1;
                    src += 2;
                }
            }
            hdr->bitsPorPixel = 8;
            hdr->tamanhoBytes = hdr->quantidadePixels;
        } else {
            if (!(flags & 0x80)) {
                for (; n != 0; n--) {
                    dst[0] = src[2];
                    dst[1] = src[3];
                    dst += 2;
                    src += 4;
                }
            } else if (n > 1) {
                int restante = n - 1;
                do {
                    src[2] = dst[4];
                    src[3] = dst[5];
                    restante--;
                    dst += 4;
                    src += 2;
                } while (restante != 0);
            }
            hdr->bitsPorPixel = 16;
            hdr->tamanhoBytes = hdr->quantidadePixels * 2;
        }

        hdr->canais = 1;
    } else {
        return;
    }

    *(unsigned char *)&hdr->flags &= (unsigned char)~0x04;
}
```