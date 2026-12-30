# Relatório de decompilação — `FUN_100b4e5a`

## Nome provável (inferência)
**Carregador de imagem PNG para objeto Blitz3D** (provável `LoadPNG`/`LoadImagePNG`/rotina interna de leitura PNG), retornando handle da imagem/ textura criada ou `0` em falha.

## Assinatura provável (inferência)
```c
// EBP+8  = ponteiro para vtable/fábrica de imagem ou textura (objeto destino)
// EBP+12 = ponteiro de stream/leitor (passado em DAT_1011e8b4)
// EBP+16 = int flags/parâmetro (armazenado em DAT_1011e8ac)
int LoadPNGImage(void *imageFactory, void *stream, int flags);
```
A assinatura real no Ghidra aparece como `void`, mas a função acessa `EBP+8`, `EBP+12` e `EBP+16`, indicando parâmetros na pilha.

## Parâmetros e globais
- `DAT_1011e8ac` (`EBP+16`): flag/parâmetro de carga; se for `0`, a função sai sem carregar.
- `DAT_1011e8b4` (`EBP+12`): ponteiro do stream/leitor PNG.
- `DAT_100d3b78`: valor usado em ajuste de gama (provável gama padrão).
- `s_1_0_12_...`: string de versão do libpng (`"1.0.12"`).
- `s_PNG_format_not_supported_...`: mensagem de erro para formatos PNG não suportados.

## Passo a passo (alto nível)
1. Inicializa estado local e salva referências globais (`DAT_1011e8ac`, `DAT_1011e8b4`).
2. Se o flag for `0`, encerra retornando `0`.
3. Lê cabeçalho inicial do stream (`8` bytes) via vtable do stream.
4. Cria estrutura de leitura PNG (`FUN_100b7b8d`) com versão `"1.0.12"` e handlers de erro/aviso.
5. Cria estrutura de informação PNG (`FUN_100bcf5c`).
6. Configura `setjmp` para tratamento de erro do libpng.
7. Inicializa leitura, associa função de leitura ao stream e lê informações do cabeçalho IHDR:
   - largura, altura, profundidade de bits, tipo de cor, interlace, etc.
8. Ajusta formato conforme tipo/interlace:
   - converte paleta para RGB quando necessário;
   - trata imagens em tons de cinza;
   - expande 16 bits quando necessário;
   - rejeita formatos não suportados com exceção `"PNG format not supported"`.
9. Configura gama/cor de fundo quando aplicável.
10. Lê informações adicionais (`png_read_update_info`) e gama.
11. Cria objeto imagem/textura via vtable do parâmetro `EBP+8`:
    - método `[0]`: cria buffer com largura, altura, profundidade e flags.
12. Trava/obtém buffer da imagem:
    - método `[0xd]`: obtém ponteiro de pixels/paleta.
13. Trata casos por tipo de imagem (interlace 0, 2, 3, 4, 6), incluindo:
    - imagem em tons de cinza com paleta gerada;
    - imagem com paleta RGB;
    - imagem RGBA/32 bits;
    - imagem com transparência (`tRNS`) e ajuste de máscara/cor-chave.
14. Aloca array de ponteiros de linha (`malloc(height * 4)`).
15. Lê pixels da imagem (`FUN_100b8632`) para o buffer.
16. Se formato for 32 bits, informa à imagem se há 4 componentes (`FUN_... [0x1a]`).
17. Libera array de linhas.
18. Finaliza leitura PNG (`FUN_100b867f`).
19. Destrói estruturas PNG (`FUN_100b8a5b`).
20. Retorna handle da imagem criada; em erro retorna `0`.

## Estruturas/offsets locais (inferência)
Variáveis locais em `EBP`:

- `EBP-0x70`: estrutura de leitura PNG (`png_structp`).
- `EBP-0x18`: estrutura de informação PNG (`png_infop`).
- `EBP-0x30`: largura (`width`).
- `EBP-0x24`: altura (`height`).
- `EBP-0x1c`: profundidade de bits / tipo de cor resultante.
- `EBP-0x34`: tipo de interlace / modo de cor (`0,2,3,4,6`).
- `EBP-0x28`: handle da imagem criada.
- `EBP-0x2c`: ponteiro do buffer travado / dados de pixels ou paleta.
- `EBP-0x20`: array de ponteiros de linhas.
- `EBP-0x3c`: tamanho da paleta (`1 << depth`).
- `EBP-0x38`: ponteiro para dados de paleta (quando aplicável).
- `EBP-0x44`, `EBP-0x40`: valores de informação adicional (possivelmente `num_trans`, `trans`).
- `EBP-0x54`: contador/flag auxiliar.
- `EBP-0x68`: valor de gama.
- `EBP-0x58`, `EBP-0x5c`: dimensões/parâmetros de transparência (inferência).
- `EBP-0x48`: flag de transparência.
- `EBP-0x7c`...: estrutura de cor de fundo (`png_color_16`/background).
- `EBP-0x4c`: ponteiro para string de exceção.

## Vtable do objeto imagem/textura (inferência)
Métodos chamados via `puVar8 = *(EBP+8)`:

- `[0]`: cria imagem/textura (`width, height, depth, flags`).
- `[2]`: libera/destrói imagem em caso de erro.
- `[6]`: obtém/altera pixel ou linha? (usado no loop de paleta).
- `[7]`: obtém formato/profundidade? (usado no loop de paleta).
- `[0xd]` (13): trava buffer e retorna ponteiro de pixels/paleta.
- `[0x10]` (16): define cor-chave/máscara (quando transparência).
- `[0x12]` (18): obtém número de mipmaps/níveis.
- `[0x18]` (24): destrava buffer.
- `[0x1a]` (26): marca presença de alpha/mipmaps.

## Chamadas importantes (biblioteca PNG / engine)
- `FUN_1007622c`: prólogo/ajuste de frame (inferência).
- `FUN_100bce38`: verificação inicial da engine (inferência).
- `FUN_100b7b8d`: cria `png_struct` de leitura.
- `FUN_100bcf5c`: cria `png_info`.
- `FUN_100bd406` + `__setjmp3`: configura tratamento de erro PNG.
- `FUN_100bce0b`: inicialização de IO PNG (inferência).
- `FUN_100b7da1`: associa função de leitura ao stream.
- `FUN_100b8e34`: `png_get_IHDR`.
- `FUN_100b93b0`: ajuste de bits (strip 16 / expand).
- `FUN_100b93fa`: conversão cinza → RGB (inferência).
- `FUN_100b8ff2`: conversão paleta → RGB (inferência).
- `FUN_100b8fe9`: ajuste de ordem de bytes (BGR/swap, inferência).
- `FUN_100b932e`: ajuste de gama/fundo (inferência).
- `FUN_100b8f83`: `png_read_update_info`.
- `FUN_100b8e0b`: `png_get_gAMA`.
- `FUN_100b93b9`: `png_set_gamma`.
- `FUN_100b823a`: `png_read_info`.
- `FUN_100b8dc8`: verifica transparência/validade de chunk (inferência).
- `FUN_100b8f04`: obtém dados de transparência (inferência).
- `FUN_100b8632`: `png_read_image`.
- `FUN_100b867f`: `png_read_end`.
- `FUN_100b8a5b`: `png_destroy_read_struct`.
- `FUN_100b8d85`: libera paleta (inferência).
- `malloc` / `FUN_10079cd3`: alocação/liberação de memória.

## Pseudocódigo limpo (inferência)
```c
int LoadPNGImage(void *imgFactory, void *stream, int flags)
{
    int width, height, bitDepth, interlace;
    void *pngPtr, *infoPtr;
    void *image = 0;
    void *buffer = 0;
    void **rowPtrs = 0;
    int paletteSize = 0;
    int hasTrans = 0;

    InitFrame();
    g_flag = flags;
    g_stream = stream;

    if (flags == 0) return 0;

    ReadStreamHeader(stream, 8);

    pngPtr = CreatePngReadStruct("1.0.12", ErrorHandler, WarnHandler);
    if (!pngPtr) return 0;

    infoPtr = CreatePngInfo();
    if (!infoPtr) { DestroyPng(pngPtr); return 0; }

    if (setjmp(pngPtr->jmpbuf) == 0) {
        InitPngIo(pngPtr);
        SetPngReadFn(pngPtr, stream);
        GetIHDR(pngPtr, infoPtr, &width, &height, &bitDepth, &colorType, &interlace);

        // Ajustes de formato
        if (bitDepth == 16) Strip16(pngPtr);
        if (colorType == GRAY) {
            if (bitDepth < 8) Expand(pngPtr);
            // em alguns casos converte para RGB
        }
        if (colorType == PALETTE) {
            if (bitDepth < 8) Expand(pngPtr);
            PaletteToRgb(pngPtr);
        }
        if (interlace == 3/4/6) { ... }
        if (formato_nao_suportado) throw "PNG format not supported";

        // Gama / fundo
        SetupGamma(pngPtr, ...);
        ReadUpdateInfo(pngPtr, infoPtr);

        // Cria imagem
        image = imgFactory->Create(width, height, bitDepth, 0);
        buffer = imgFactory->Lock(image); // vtable[13]

        // Tratamento por tipo
        if (interlace == 0) {
            // tons de cinza / paleta gerada
            paletteSize = 1 << bitDepth;
            for (i = 0; i < paletteSize; i++)
                buffer[i] = gray(i);
        } else if (interlace == 2) {
            image = imgFactory->Create(width, height, 24/32, ...);
        } else if (interlace == 3) {
            image = imgFactory->Create(width, height, bitDepth, ...);
            GetPalette(pngPtr, infoPtr, &paletteData);
            for (i...) buffer[i] = paletteData[i];
        } else if (interlace == 4) {
            // mesmo caminho de 0
        } else if (interlace == 6) {
            image = imgFactory->Create(width, height, 32, ...);
        }

        // Transparência
        if (HasTrans(pngPtr, infoPtr)) {
            GetTransData(pngPtr, infoPtr, &w, &h);
            if (hasTrans == 1) {
                obj = imgFactory->Method16();
                obj->field_18 = w;
                obj->field_1C = h;
            }
        }

        rowPtrs = malloc(height * 4);
        if (rowPtrs) {
            for (y = 0; y < height; y++)
                rowPtrs[height - 1 - y] = imgFactory->GetRow(image, y); // inferência
            ReadImage(pngPtr, rowPtrs);
            if (bitDepth == 32) {
                int levels = imgFactory->GetMipLevels(image);
                imgFactory->SetHasAlpha(image, levels == 4);
            }
            free(rowPtrs);
            ReadEnd(pngPtr, infoPtr);
            DestroyPng(pngPtr, infoPtr);
            return image;
        } else {
            if (buffer) FreeBuffer(pngPtr, buffer);
            DestroyPng(pngPtr, infoPtr);
            imgFactory->FreeImage(image);
            return 0;
        }
    }

    DestroyPng(pngPtr, infoPtr);
    return 0;
}
```

## Observações
- Nomes de funções auxiliares e métodos de vtable são **inferências** baseadas em padrões de libpng e Blitz3D.
- A função é essencialmente um adaptador entre libpng e o sistema de imagens/texturas do engine.
- O valor de retorno é o handle da imagem criada ou `0` em caso de erro/alocação falha.