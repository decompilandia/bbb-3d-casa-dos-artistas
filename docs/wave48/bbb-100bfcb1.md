# Relatório de tradução — `FUN_100bfcb1`

## Nome provável
`PNG_ProcessIHDR` / `LerChunkIHDR` (inferência: trata o chunk `IHDR` de PNG, conforme strings e campos).

## Assinatura provável
```c
void PNG_ProcessIHDR(PngReader *png, void *streamOrFile, int chunkSize);
```

## Parâmetros
- `param_1`: ponteiro para estrutura/estado de leitura PNG.
- `param_2`: recurso de entrada repassado à inicialização da imagem (inferência: arquivo/fluxo).
- `param_3`: tamanho do chunk; deve ser `13` (`0xd`).

## Passo a passo
1. Verifica se o bit 0 de `+0x68` já está setado; se sim, reporta erro `"Out of place IHDR"`.
2. Verifica se `param_3 == 13`; caso contrário, reporta erro `"Invalid IHDR chunk"`.
3. Marca o bit 0 de `+0x68`, indicando que o `IHDR` foi lido.
4. Lê 13 bytes do chunk para buffer local.
5. Chama `FUN_100bf935(png, 0)` (inferência: finalização/verificação de CRC do chunk).
6. Interpreta os 4 primeiros bytes como largura (`width`) em big-endian.
7. Interpreta os 4 bytes seguintes como altura (`height`) em big-endian.
8. Armazena `width` em `+0xc8` (200) e `height` em `+0xcc`.
9. Armazena profundidade de bits em `+0x127`, tipo de cor em `+0x126` e método de entrelaçamento em `+0x123`.
10. Determina o número de canais em `+0x12a` conforme o tipo de cor:
    - tipo `0`, `3` ou não reconhecido: `1` canal;
    - tipo `2` (RGB): `3` canais;
    - tipo `4` (grayscale + alpha): `2` canais;
    - tipo `6` (RGBA): `4` canais.
11. Calcula bits por pixel em `+0x129` = canais × profundidade de bits.
12. Calcula bytes por linha em `+0xd8` = `(bitsPerPixel * width + 7) >> 3`.
13. Chama `FUN_100c4627` para inicializar a imagem/bitmap com largura, altura, profundidade, tipo de cor, entrelaçamento, compressão e filtro.

## Estrutura/offsets observados
- `+0x68`: flags; bit 0 indica que `IHDR` já foi processado.
- `+0xc8` (`200`): largura da imagem.
- `+0xcc`: altura da imagem.
- `+0xd8`: bytes por linha de varredura (`(bpp * width + 7) / 8`).
- `+0x123`: método de entrelaçamento.
- `+0x126`: tipo de cor PNG.
- `+0x127`: profundidade de bits.
- `+0x129`: bits por pixel (`canais * profundidade`).
- `+0x12a`: número de canais/amostras por pixel.

## Layout do buffer local de 13 bytes (IHDR)
- bytes `0..3`: largura.
- bytes `4..7`: altura.
- byte `8`: profundidade de bits (`local_c`).
- byte `9`: tipo de cor (`local_b`).
- byte `10`: método de compressão (`local_a`).
- byte `11`: método de filtro (`local_9`).
- byte `12`: método de entrelaçamento (`local_8`).

## Chamadas importantes
- `FUN_100bf750`: reporta erro de formato/ordem.
- `FUN_100bf911`: lê dados do chunk para buffer local.
- `FUN_100bf935`: provável verificação/finalização de CRC do chunk (inferência).
- `FUN_100bf8db`: lê inteiro de 4 bytes em big-endian.
- `FUN_100c4627`: inicializa imagem/bitmap a partir dos parâmetros IHDR.

## Pseudocódigo limpo
```c
void PNG_ProcessIHDR(PngReader *png, void *stream, int chunkSize)
{
    if (png->flags & 1) {
        ReportPngError(png, "Out of place IHDR");
    }

    if (chunkSize != 13) {
        ReportPngError(png, "Invalid IHDR chunk");
    }

    png->flags |= 1;

    unsigned char ihdr[13];
    ReadChunkData(png, ihdr, 13);
    FinalizeChunkCrc(png, 0); // inferência

    uint32_t width  = ReadBigEndian32(ihdr + 0);
    uint32_t height = ReadBigEndian32(ihdr + 4);

    png->width  = width;
    png->height = height;

    png->bitDepth      = ihdr[8];
    png->colorType     = ihdr[9];
    png->interlaceType = ihdr[12];

    switch (png->colorType) {
        case 2: png->channels = 3; break; // RGB
        case 4: png->channels = 2; break; // grayscale + alpha
        case 6: png->channels = 4; break; // RGBA
        default: png->channels = 1; break; // grayscale/indexado/outros
    }

    png->bitsPerPixel = png->channels * png->bitDepth;
    png->bytesPerRow  = (png->bitsPerPixel * width + 7) >> 3;

    InitImage(png, stream, width, height,
              png->bitDepth, png->colorType,
              png->interlaceType, ihdr[10], ihdr[11]);
}
```