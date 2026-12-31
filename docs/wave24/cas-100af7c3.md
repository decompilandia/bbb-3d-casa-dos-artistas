# Relatório de análise — `FUN_100af7c3`

## Nome provável (inferência)
`LoadBMP` / `ReadBMPIntoDIB`: carrega um BMP a partir de um fluxo de leitura e cria/preenche um DIB usando um alocador de DIB.

## Assinatura provável (inferência)
```c
void* LoadBMP(void* dibAllocator,      // EBP+8
              void* streamReader,      // EBP+0xc
              void* stream,            // EBP+0x10
              int   pixelDataOffset);  // EBP+0x18  (offset para os pixels, ex.: bfOffBits)
```
Retorno: handle/ponteiro do DIB criado, ou `0` em casos não suportados; pode lançar exceção em falha de alocação.

## Parâmetros e variáveis principais
- `EBP+8` (`puVar5`): objeto alocador/gerenciador de DIB, acessado por vtable.
- `EBP+0xc` (`puVar4`): objeto leitor de fluxo, acessado por vtable; depois esse slot é reutilizado para armazenar `biWidth` e, em seguida, o handle do DIB.
- `EBP+0x10`: fluxo/arquivo passado aos métodos de leitura/busca.
- `EBP+0x18`: offset de dados de pixel usado para `Seek` após cabeçalho/paleta.
- `EBP-0x70`: buffer de 40 bytes do cabeçalho DIB (`BITMAPINFOHEADER`).

## Campos do cabeçalho lidos (offsets no buffer `EBP-0x70`)
- `EBP-0x70`: `biSize`
- `EBP-0x6c`: `biWidth`
- `EBP-0x68`: `biHeight`
- `EBP-0x62`: `biBitCount`
- `EBP-0x60`: `biCompression`
- `EBP-0x58`: `biXPelsPerMeter`
- `EBP-0x54`: `biYPelsPerMeter`
- `EBP-0x50`: `biClrUsed`
- `EBP-0x48..EBP-0x40`: máscaras de bitfields no caso 16 bpp

## Passo a passo
1. Chama `FUN_10099a6c()` (inferência: preparação de frame/SEH).
2. Lê 40 bytes do cabeçalho DIB do fluxo via `streamReader->Read(buffer, 0x28, 1, stream)`.
3. Copia campos para variáveis locais:
   - largura, altura, bits por pixel, compressão, DPI, cores usadas.
4. Calcula `stride = ((bpp * width + 7) / 8 + 3) & ~3`.
5. Se `bpp` não for 1, 4 ou 8:
   - Se `bpp == 16`:
     - Se compressão for `3` (`BI_BITFIELDS`), lê 12 bytes de máscaras; caso contrário usa máscaras padrão `0x7c00`, `0x3e0`, `0x1f`.
     - Cria DIB 16 bpp com as máscaras.
   - Se `bpp == 18` ou `bpp == 20` (inferência: tratados como 24/32 bpp com máscaras RGB padrão):
     - Cria DIB com máscaras `0xff`, `0xff00`, `0xff0000`.
     - Se o DIB for 32 bpp, chama método de vtable `0x1a` com flag `iVar6 == 4` (inferência: marca presença de alfa).
   - Caso contrário, retorna `0`.
   - Em todos os casos suportados:
     - Define DPI em `info+0x18` e `info+0x1c`.
     - Se `clrUsed*3 + 0x36 < pixelDataOffset`, faz `Seek(stream, pixelDataOffset, 0)`.
     - Obtém ponteiro de pixels via vtable `[4]`.
     - Lê `stride * height` bytes de pixels.
     - Retorna o DIB.
6. Se `bpp` for 1, 4 ou 8:
   - Calcula quantidade de cores da paleta:
     - Se `biClrUsed < 1`, usa `2^bpp` quando estiver entre 2 e 256; senão 0.
     - Se `biClrUsed >= 1`, mantém `biClrUsed`, exceto se `2^bpp` for inválido ou menor que `biClrUsed`, caso em que recalcula por `2^bpp`.
   - Cria DIB indexado com máscaras zero.
   - Define DPI.
   - Faz `Seek(stream, biSize + 0xe, 0)` (inferência: pula para início da paleta).
   - Obtém ponteiro da paleta via vtable `[0xd]`.
   - Lê `paletteCount` entradas de 3 bytes e converte BGR para RGB na paleta de 4 bytes.
   - Se `paletteCount*3 + 0x36 < pixelDataOffset`, faz `Seek(stream, pixelDataOffset, 0)`.
   - Decodifica pixels conforme `biCompression`:
     - `0` (`BI_RGB`):
       - Se altura `< 1`, lê linha por linha em ordem reversa usando vtable `[0x18]`.
       - Caso contrário, lê todos os pixels de uma vez via vtable `[0x10]`.
     - `1` (`BI_RLE8`): decodifica RLE 8 bpp.
     - `2` (`BI_RLE4`): decodifica RLE 4 bpp.
     - Outro valor: lança exceção com `"compression type not supported"`.
7. Retorna o DIB criado.

## Chamadas importantes
- `FUN_10099a6c()`: preparação de exceção/frame (inferência).
- `streamReader->Read(...)` via vtable `[0]`.
- `streamReader->Seek(...)` via vtable `[2]`.
- `dibAllocator->CreateDIB(...)` via vtable `[0]`.
- `dibAllocator->GetInfo(...)` via vtable `[0x10]`, com escrita em `+0x18` e `+0x1c`.
- `dibAllocator->GetBits(...)` via vtable `[4]`.
- `dibAllocator->GetPalette(...)` via vtable `[0xd]`.
- `dibAllocator->GetScanLine(...)` via vtable `[0x18]`.
- `dibAllocator->GetBitCount(...)` via vtable `[0x12]`.
- `dibAllocator->SetAlphaFlag(...)` via vtable `[0x1a]` (inferência).
- `FUN_100f84ce(int)`: provavelmente `abs` ou normalização de altura (inferência).
- `__CxxThrowException_8(...)`: lança exceções C++.

## Strings globais usadas
- `s_DIB_allocation_failed_10117a40`: falha de alocação do DIB.
- `s_compression_type_not_supported_10117bbc`: compressão não suportada.
- `DAT_1010aea0`: descritor de exceção C++.

## Pseudocódigo limpo (inferência)
```c
void* LoadBMP(void* dibAlloc, void* streamReader, void* stream, int pixelOffset)
{
    BITMAPINFOHEADER hdr;
    streamReader->Read(&hdr, 0x28, 1, stream);

    int width        = hdr.biWidth;
    int height       = hdr.biHeight;
    int bpp          = hdr.biBitCount;
    int compression  = hdr.biCompression;
    int clrUsed      = hdr.biClrUsed;

    int stride = ((bpp * width + 7) / 8 + 3) & ~3;

    // Caso não indexado
    if (bpp != 1 && bpp != 4 && bpp != 8) {
        void* dib;
        if (bpp == 16) {
            uint m0, m1, m2;
            if (compression == 3) {
                streamReader->Read(&m0, 4, 1, stream);
                streamReader->Read(&m1, 4, 1, stream);
                streamReader->Read(&m2, 4, 1, stream);
            } else {
                m0 = 0x7c00; m1 = 0x3e0; m2 = 0x1f;
            }
            dib = dibAlloc->CreateDIB(width, height, 16, m2, m1, m0);
        } else if (bpp == 18 || bpp == 20) {
            dib = dibAlloc->CreateDIB(width, height, bpp, 0xff, 0xff00, 0xff0000);
        } else {
            return 0;
        }

        if (!dib) throw "DIB allocation failed";

        auto* info = dibAlloc->GetInfo(dib);
        info->xpels = hdr.biXPelsPerMeter;
        info->ypels = hdr.biYPelsPerMeter;

        if (clrUsed * 3 + 0x36 < pixelOffset)
            streamReader->Seek(stream, pixelOffset, 0);

        void* bits = dibAlloc->GetBits(dib);
        streamReader->Read(bits, stride * height, 1, stream);
        return dib;
    }

    // Caso indexado: calcula paleta
    int paletteCount = clrUsed;
    if (clrUsed < 1) {
        int maxColors = 1 << bpp;
        paletteCount = (maxColors >= 2 && maxColors <= 256) ? maxColors : 0;
    } else {
        int maxColors = 1 << bpp;
        if (maxColors > 256 || maxColors < 2) maxColors = 0;
        if (maxColors < clrUsed) {
            maxColors = 1 << bpp;
            paletteCount = (maxColors >= 2 && maxColors <= 256) ? maxColors : 0;
        }
    }

    void* dib = dibAlloc->CreateDIB(width, height, bpp, 0, 0, 0);
    if (!dib) throw "DIB allocation failed";

    auto* info = dibAlloc->GetInfo(dib);
    info->xpels = hdr.biXPelsPerMeter;
    info->ypels = hdr.biYPelsPerMeter;

    streamReader->Seek(stream, hdr.biSize + 0x0e, 0);

    uint32_t* palette = dibAlloc->GetPalette(dib);
    for (int i = 0; i < paletteCount; i++) {
        unsigned char bgr[3];
        streamReader->Read(bgr, 3, 1, stream);
        palette[i] = bgr[0] | (bgr[1] << 8) | (bgr[2] << 16);
    }

    if (paletteCount * 3 + 0x36 < pixelOffset)
        streamReader->Seek(stream, pixelOffset, 0);

    // Decodificação dos pixels
    if (compression == 0) { // BI_RGB
        if (height < 1) {
            int rows = AbsOrNormalize(height); // inferência
            for (int i = 0; i < rows; i++) {
                void* scan = dibAlloc->GetScanLine(dib, width - i - 1);
                streamReader->Read(scan, stride, 1, stream);
            }
        } else {
            void* bits = dibAlloc->GetInfo(dib); // inferência: obtém buffer principal
            streamReader->Read(bits, stride * height, 1, stream);
        }
    } else if (compression == 1) { // BI_RLE8
        // decodificação RLE8
    } else if (compression == 2) { // BI_RLE4
        // decodificação RLE4
    } else {
        throw "compression type not supported";
    }

    return dib;
}
```