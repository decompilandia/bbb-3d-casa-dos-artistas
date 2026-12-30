# Relatório de decompilação — `FUN_100acdf3`

## Nome provável (inferência)

**Carregador de imagem TGA para DIB** — função equivalente a `LoadTGA` / `bbLoadTGA` no runtime Blitz3D/BBB3D.

O cabeçalho lido tem exatamente 18 bytes e corresponde ao formato TGA. A função cria um DIB via fábrica de DIB e preenche seus pixels, com suporte a 8 bits (paleta/RLE) e 15/16 bits (com conversão opcional para 16/24 bits).

---

## Assinatura observável (inferência)

A decompilação aparece como `void`, mas o código usa argumentos em `EBP+8` … `EBP+0x18`. Assinatura provável:

```c
int LoadTGA(void *dibFactory,      // EBP+8
            StreamOps *stream,      // EBP+0xC
            void *fileHandle,       // EBP+0x10
            void *unusedOrContext,  // EBP+0x14  (não referenciado no trecho visível)
            int flags);             // EBP+0x18  (bit 0 seleciona conversão/cor)
```

- Retorno: handle do DIB criado em sucesso; `0` em falha/entrada nula/formato não suportado.
- Em falha de alocação de DIB, lança exceção C++ com `__CxxThrowException_8`, não retorna.

---

## Parâmetros e papéis

| Slot | Nome inferido | Uso |
|---|---|---|
| `EBP+8` | `dibFactory` | Vtable de criação/acesso/liberação de DIB |
| `EBP+0xC` | `stream` | Ponteiro para tabela de operações de stream; `*(stream)` é a vtable |
| `EBP+0x10` | `fileHandle` | Handle repassado às operações de stream |
| `EBP+0x14` | `arg3` | Não referenciado no trecho visível |
| `EBP+0x18` | `flags` | Bit 0 usado para escolher modo de cor em 15/16 bits |

---

## Estruturas/vtables inferidas

### Stream (`*(EBP+0xC)`)

```c
typedef struct StreamOps {
    size_t (*read)(void *dst, size_t size, size_t count, void *handle); // [0]
    // [1] desconhecido
    int    (*seek)(void *handle, long offset, int whence);               // [2]
    long   (*tell)(void *handle);                                       // [3]
} StreamOps;
```

Uso observado:

- `stream->read(buf, 0x12, 1, handle)` lê cabeçalho TGA.
- `stream->tell(handle)` obtém posição após cabeçalho.
- `stream->seek(handle, idLength, SEEK_CUR)` pula campo ID.
- `stream->seek(handle, offset, SEEK_SET)` reposiciona no início dos pixels/colormap.

### Fábrica de DIB (`EBP+8`)

```c
typedef struct DibFactory {
    void *(*create)(int w, int h, int bits,
                    int maskR, int maskG, int maskB); // [0]
    // ...
    void (*free)(void *dib);                       // [8]  (inferido)
    // ...
    void *(*getBits)(void *dib);                    // [13] (0x0D)
} DibFactory;
```

Também é usada a função auxiliar:

```c
void *FUN_100ada83(DibFactory *factory, void *dib, int row, int hFlipFlag);
```

Provável obter ponteiro para uma scanline, considerando flip vertical/horizontal.

---

## Cabeçalho TGA mapeado (offsets no buffer `EBP-0x60`)

| Offset | Campo | Variável local |
|---:|---|---|
| `+0` | `idLength` | `EBP-0x60` |
| `+1` | `colorMapType` | `EBP-0x5F` |
| `+2` | `imageType` | `EBP-0x5E` |
| `+3` | `colorMapOrigin` | `EBP-0x5D` (ushort) |
| `+5` | `colorMapLength` | `EBP-0x5B` (ushort) |
| `+7` | `colorMapEntrySize` | `EBP-0x59` |
| `+12` | `width` | `EBP-0x54` (ushort) |
| `+14` | `height` | `EBP-0x52` (ushort) |
| `+16` | `pixelDepth` | `EBP-0x50` |
| `+17` | `descriptor` | `EBP-0x4F` |

Flags derivados:

- `vFlip = !(descriptor & 0x10)` → `EBP-0x2C`
  - TGA com origem inferior: inverte para DIB top-down.
- `hFlipFlag = (descriptor >> 5) & 1` → `EBP-0x24`
  - Repassado ao acessor de scanline.
- `alphaBits = descriptor & 0x0F` → inferido do mesmo byte.

---

## Fluxo passo a passo

1. Chama `FUN_10099a6c()` (prólogo/SEH do compilador).
2. Se `fileHandle == 0`, retorna `0`.
3. Lê 18 bytes do cabeçalho TGA.
4. Salva posição atual do stream em `EBP-0x28` (`tell`).
5. Pula campo ID: `seek(handle, idLength, SEEK_CUR)`.
6. Calcula:
   - `rowBytes8 = (width * bitsPerPixel + 7) / 8`
   - `vFlip`
   - `hFlipFlag`
7. Ramifica por `pixelDepth`.

---

## Caso `pixelDepth == 8`

1. Cria DIB 8 bits:
   ```c
   dib = factory->create(width, height, 8, 0, 0, 0);
   ```
2. Obtém ponteiro de bits/paleta:
   ```c
   bits = factory->getBits(dib);
   ```
3. Se `colorMapType == 0`: preenche paleta com rampa grayscale (256 entradas).
4. Se `colorMapType != 0`: lê entradas do colormap para a faixa `[colorMapOrigin, colorMapOrigin + colorMapLength)`, convertendo bytes para formato BGR da paleta. O trecho visível mostra duas variantes conforme `descriptor & 0x0F`.
5. `imageType = header[2]`:
   - `1` ou `3`: imagem não-RLE.
     - Se não há flip vertical: lê cada scanline de `row 0` a `height-1`.
     - Se há flip: lê de `height` até `1`, acessando `row-1`.
   - `9` ou `11`: decodifica RLE.
     - Controle `< 0x80`: sequência literal de `ctrl + 1` bytes.
     - Controle `>= 0x80`: repetição de `ctrl - 0x7F` vezes do próximo byte.
     - Ao completar uma linha (`colOffset >= rowBytes`), avança para a próxima scanline considerando `vFlip`.
   - Outros valores: libera DIB (`factory[8]`) e retorna `0`.

---

## Caso `pixelDepth > 14` (visível para 15/16 bits)

O trecho visível trata principalmente 15/16 bits (`pixelDepth < 0x11`).

1. Se `flags & 1 == 0`:
   - saída 16 bits
   - máscaras `0x7C00`, `0x03E0`, `0x001F`
2. Se `flags & 1 != 0`:
   - saída 24 bits
   - máscaras `0xFF0000`, `0x00FF00`, `0x0000FF`
3. Cria DIB:
   ```c
   dib = factory->create(width, height, outBits, maskR, maskG, maskB);
   ```
4. Calcula:
   - `bytesPerPixel = outBits / 8` (`2` ou `3`)
   - `rowBytes = (width * outBits + 7) / 8`
5. Se `colorMapType != 0`, calcula tamanho do colormap e pula:
   ```c
   skip = ((colorMapEntrySize + 7) / 8) * colorMapLength;
   ```
6. Reposiciona stream:
   - `seek(handle, tellAfterHeader, SEEK_SET)`
   - `seek(handle, idLength + 18 + skip, SEEK_SET)`
7. `imageType`:
   - Se não for `2`: entra em ramificação adicional.
     - Se `imageType == 10`: decodifica RLE 15/16 bits.
       - Literal: lê 2 bytes por pixel e escreve.
       - Run: lê 2 bytes e repete o pixel.
       - Conversão:
         - saída 16 bits: `pixel & 0x7FFF`
         - saída 24 bits: expande canais de 5 bits para 8 bits
       - Avança linhas considerando `vFlip`.
   - Caso não-RLE (`imageType == 2`) e profundidades maiores que 16 não aparecem completamente no trecho fornecido.

---

## Chamadas importantes

| Chamada | Papel |
|---|---|
| `FUN_10099a6c()` | Prólogo/SEH gerado pelo compilador |
| `stream->read` | Leitura de cabeçalho, paleta, pixels, controles RLE |
| `stream->tell` | Marca posição após cabeçalho TGA |
| `stream->seek` | Pula ID, colormap e reposiciona no início dos pixels |
| `factory->create` | Aloca DIB 8/16/24 bits |
| `factory->getBits` | Obtém ponteiro para bits/paleta do DIB |
| `factory->free` (offset 8, inferido) | Libera DIB em formato não suportado |
| `FUN_100ada83` | Obtém ponteiro de scanline com flips |
| `__CxxThrowException_8` | Lança exceção em falha de alocação |

---

## Globais/strings

| Símbodo | Uso |
|---|---|
| `s_DIB_allocation_failed_10117a40` | Mensagem de erro ao falhar alocação de DIB |
| `DAT_1010aea0` | Informação de tipo para exceção C++ |

---

## Pseudocódigo limpo

```c
int LoadTGA(DibFactory *factory, StreamOps *stream, void *file,
            void *unused, int flags)
{
    TgaHeader h;
    int vFlip, hFlipFlag;
    void *dib = NULL;
    long afterHeader;
    int rowBytes;

    if (file == NULL)
        return 0;

    stream->read(&h, 18, 1, file);
    afterHeader = stream->tell(file);

    stream->seek(file, h.idLength, SEEK_CUR);

    vFlip = !(h.descriptor & 0x10);
    hFlipFlag = (h.descriptor >> 5) & 1;
    rowBytes = (h.width * h.pixelDepth + 7) / 8;

    if (h.pixelDepth == 8) {
        int row = vFlip ? h.height - 1 : 0;
        int col = 0;

        dib = factory->create(h.width, h.height, 8, 0, 0, 0);
        if (dib == NULL) throw "DIB allocation failed";

        unsigned char *bits = factory->getBits(dib);

        if (h.colorMapType == 0) {
            // paleta grayscale
            for (int i = 0; i < 256; i++)
                setPaletteEntry(bits, i, i, i, i);
        } else {
            int start = h.colorMapOrigin;
            int end   = h.colorMapOrigin + h.colorMapLength;
            for (int i = start; i < end; i++) {
                unsigned char tmp[4];
                stream->read(tmp, 3, 1, file);
                // conversão conforme descriptor & 0x0F, conforme trecho visível
                setPaletteEntry(bits, i, tmp[0], tmp[1], tmp[2]);
            }
        }

        if (h.imageType == 1 || h.imageType == 3) {
            // não-RLE
            if (!vFlip) {
                for (int y = 0; y < h.height; y++) {
                    void *scan = FUN_100ada83(factory, dib, y, hFlipFlag);
                    stream->read(scan, rowBytes, 1, file);
                }
            } else {
                for (int y = h.height; y != 0; y--) {
                    void *scan = FUN_100ada83(factory, dib, y - 1, hFlipFlag);
                    stream->read(scan, rowBytes, 1, file);
                }
            }
        } else if (h.imageType == 9 || h.imageType == 11) {
            // RLE 8 bits
            while (1) {
                unsigned char ctrl;
                stream->read(&ctrl, 1, 1, file);

                if (ctrl >= 0x80) {
                    int run = ctrl - 0x7F;
                    unsigned char index;
                    stream->read(&index, 1, 1, file);

                    for (int k = 0; k < run; k++) {
                        void *scan = FUN_100ada83(factory, dib, row, hFlipFlag);
                        ((unsigned char *)scan)[col] = index;
                        col++;
                        if (col >= rowBytes) {
                            col = 0;
                            row++;
                            if (row >= h.height) goto done8;
                            int srcRow = vFlip ? h.height - row - 1 : row;
                            /* scan recalculado na próxima iteração */
                        }
                    }
                } else {
                    int run = ctrl + 1;
                    for (int k = 0; k < run; k++) {
                        unsigned char index;
                        stream->read(&index, 1, 1, file);
                        void *scan = FUN_100ada83(factory, dib, row, hFlipFlag);
                        ((unsigned char *)scan)[col] = index;
                        col++;
                        if (col >= rowBytes) {
                            col = 0;
                            row++;
                            if (row >= h.height) goto done8;
                        }
                    }
                }
            }
        } else {
            factory->free(dib);
            return 0;
        }
    } else if (h.pixelDepth > 14 && h.pixelDepth < 17) {
        int outBits, bytesPerPixel;
        unsigned int maskR, maskG, maskB;

        if ((flags & 1) == 0) {
            outBits = 16; bytesPerPixel = 2;
            maskR = 0x7C00; maskG = 0x03E0; maskB = 0x001F;
        } else {
            outBits = 24; bytesPerPixel = 3;
            maskR = 0xFF0000; maskG = 0x00FF00; maskB = 0x0000FF;
        }

        dib = factory->create(h.width, h.height, outBits, maskR, maskG, maskB);
        if (dib == NULL) throw "DIB allocation failed";

        rowBytes = (h.width * outBits + 7) / 8;

        int skip = 0;
        if (h.colorMapType != 0)
            skip = ((h.colorMapEntrySize + 7) / 8) * h.colorMapLength;

        stream->seek(file, afterHeader, SEEK_SET);
        stream->seek(file, h.idLength + 18 + skip, SEEK_SET);

        if (h.imageType != 2) {
            if (h.imageType == 10) {
                // RLE 15/16 bits
                int rowCounter = 0;
                int colOffset = 0;

                while (1) {
                    int srcRow = vFlip ? h.height - rowCounter - 1 : rowCounter;
                    void *scan = FUN_100ada83(factory, dib, srcRow, hFlipFlag);

                    unsigned char ctrl;
                    stream->read(&ctrl, 1, 1, file);

                    if (ctrl >= 0x80) {
                        int run = ctrl - 0x7F;
                        unsigned short pixel;
                        stream->read(&pixel, 2, 1, file);

                        for (int k = 0; k < run; k++) {
                            if (outBits == 16) {
                                *(unsigned short *)((char *)scan + colOffset) = pixel & 0x7FFF;
                            } else {
                                // expansão de 5 bits para 8 bits
                                unsigned char r = (pixel & 0x1F) * 255 / 31;
                                unsigned char g = ((pixel >> 5) & 0x1F) * 255 / 31;
                                unsigned char b = ((pixel >> 10) & 0x1F) * 255 / 31;
                                ((unsigned char *)scan)[colOffset + 0] = b;
                                ((unsigned char *)scan)[colOffset + 1] = g;
                                ((unsigned char *)scan)[colOffset + 2] = r;
                            }

                            colOffset += bytesPerPixel;
                            if (colOffset >= rowBytes) {
                                colOffset = 0;
                                rowCounter++;
                                if (rowCounter >= h.height) goto done16;
                            }
                        }
                    } else {
                        int run = ctrl + 1;
                        for (int k = 0; k < run; k++) {
                            unsigned short pixel;
                            stream->read(&pixel, 2, 1, file);

                            if (outBits == 16) {
                                *(unsigned short *)((char *)scan + colOffset) = pixel & 0x7FFF;
                            } else {
                                unsigned char r = (pixel & 0x1F) * 255 / 31;
                                unsigned char g = ((pixel >> 5) & 0x1F) * 255 / 31;
                                unsigned char b = ((pixel >> 10) & 0x1F) * 255 / 31;
                                ((unsigned char *)scan)[colOffset + 0] = b;
                                ((unsigned char *)scan)[colOffset + 1] = g;
                                ((unsigned char *)scan)[colOffset + 2] = r;
                            }

                            colOffset += bytesPerPixel;
                            if (colOffset >= rowBytes) {
                                colOffset = 0;
                                rowCounter++;
                                if (rowCounter >= h.height) goto done16;
                            }
                        }
                    }
                }
            }
        }

        // Caso imageType == 2 (não-RLE) e profundidades > 16:
        // não aparecem completamente no trecho fornecido.
    }

done8:
done16:
    return (int)dib;
}
```

---

## Inferências e limitações

- A assinatura real pode diferir; os nomes de parâmetros são inferidos.
- O caso `imageType == 2` para 15/16 bits não está totalmente visível, mas provavelmente faz leitura linha a linha com a mesma lógica de flip.
- Profundidades 24/32 bits não aparecem no trecho fornecido; não se pode afirmar suporte completo além do visível.
- `factory[8]` é inferido como liberação de DIB.
- O quarto argumento (`EBP+0x14`) não é usado no trecho visível.
- A condição `descriptor & 0x0F` na paleta é usada conforme o código, mas a semântica exata do quarto byte da paleta permanece inferência.