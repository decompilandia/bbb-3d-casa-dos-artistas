# Relatório de decompilação — `FUN_100adb87`

## Nome provável (inferência)

`CarregarImagemPNG` / `LoadPNGImage` — rotina de leitura de arquivo/imagem PNG e criação de uma imagem Blitz3D via objeto com vtable.

## Assinatura provável (inferência)

```c
int CarregarImagemPNG(void *objetoImagem, int handleOuFlags);
```

- `objetoImagem` (EBP+0x0C): ponteiro para objeto com vtable usado para criar/liberar imagem e acessar scanlines/paleta.
- `handleOuFlags` (EBP+0x10): inteiro; se for `0`, a função retorna `0` sem carregar.
- Retorno: handle/ponteiro da imagem criada, ou `0` em falha.

## Visão geral

A função valida uma assinatura PNG, cria estruturas de leitura PNG, lê o cabeçalho `IHDR`, aplica transformações conforme o tipo de cor/profundidade, cria a imagem no objeto Blitz, lê os pixels para scanlines e finaliza a leitura. Em caso de erro, libera recursos e retorna `0`.

## Globais observadas

| Símbolo | Uso provável |
|---|---|
| `DAT_101337b4` | Recebe `handleOuFlags`; usado por helpers de I/O PNG. |
| `DAT_101337bc` | Recebe `objetoImagem`; usado por helpers de I/O PNG. |
| `_DAT_10102818` | Constante usada em ajuste de gama (`png_set_gamma`, inferência). |
| `ExceptionList` | Restauração padrão de SEH ao final. |

## Estruturas e offsets inferidos

### Objeto de imagem (`objetoImagem`, vtable)

Métodos chamados por índice da vtable (`índice * 4`):

| Índice | Offset | Uso provável |
|---:|---:|---|
| 0 | `+0x00` | Criar imagem: `(largura, altura, profundidade/formato, 0, 0)` |
| 2 | `+0x08` | Liberar/destruir imagem em falha: `(imagem, png, info)` |
| 6 | `+0x18` | Obter ponteiro de scanline: `()` |
| 7 | `+0x1C` | Obter formato/profundidade da imagem: `()` |
| 13 | `+0x34` | Obter/bloquear paleta: `(imagem)` |
| 16 | `+0x40` | Obter objeto auxiliar para transparência: `()` |
| 18 | `+0x48` | Obter valor auxiliar para tratamento de 32 bits: `()` |
| 24 | `+0x60` | Marcar que a imagem possui alpha/transparência: `()` |
| 26 | `+0x68` | Ajuste final para imagem 32 bits: `(imagem, flag)` |

### Objeto auxiliar de transparência

| Offset | Uso provável |
|---:|---|
| `+0x18` | Recebe valor de transparência (inferência) |
| `+0x1C` | Recebe valor de transparência (inferência) |

### Variáveis locais principais

| Local | Significado provável |
|---|---|
| EBP-0x14 | Estrutura de leitura PNG (`png_structp`) |
| EBP-0x18 | Estrutura de informação PNG (`png_infop`) |
| EBP-0x30 | Largura |
| EBP-0x24 | Altura |
| EBP-0x1C | Profundidade de bits por canal |
| EBP-0x34 | Tipo de cor PNG: 0, 2, 3, 4 ou 6 |
| EBP-0x28 | Handle/imagem criada |
| EBP-0x2C | Ponteiro de paleta/scanline auxiliar |
| EBP-0x3C | Quantidade de cores da paleta: `1 << profundidade` |
| EBP-0x20 | Array de ponteiros de scanline (`height * 4` bytes) |
| EBP-0x38 | Ponteiro para dados de paleta PNG |
| EBP-0x44 / EBP-0x40 | Valores auxiliares lidos da imagem (inferência: PLTE/tRNS/gAMA-related) |
| EBP-0x58 / EBP-0x5C | Valores de transparência |
| EBP-0x68 | Valor de gama (`double`) |

## Passo a passo

1. Inicializa `DAT_101337b4` e `DAT_101337bc`.
2. Se `handleOuFlags == 0`, vai para retorno `0`.
3. Lê 8 bytes da entrada via método 0 do objeto (`Read` inferência).
4. Verifica a assinatura PNG com `FUN_100b5c19`; se inválida, encerra.
5. Cria estrutura de leitura PNG com `FUN_100b08e5("1.0.12", ...)` (inferência: `png_create_read_struct`).
6. Cria estrutura de informação PNG com `FUN_100b5d3d` (inferência: `png_create_info_struct`).
7. Instala tratamento de erro via `__setjmp3` (inferência: `setjmp` do libpng).
8. Inicializa I/O com `FUN_100b5bec`.
9. Lê informações da imagem com `FUN_100b0af9`.
10. Obtém `IHDR` com `FUN_100b1b8d`: largura, altura, profundidade, tipo de cor.
11. Se profundidade for 16, reduz para 8 com `FUN_100b210d`.
12. Aplica transformações conforme tipo de cor:
    - tipo 2 (RGB): `FUN_100b1d44`
    - tipo 3 (paleta): se profundidade 2 ou 4, `FUN_100b1d4d` e força 8
    - tipo 6 (RGBA): `FUN_100b1d44`
    - tipo 0/4 (cinza/cinza+alpha): caminho de conversão/paleta
    - outros: lança exceção `"PNG format not supported"`
13. Se tipo de cor não for 6, define cor de fundo com `FUN_100b208b`.
14. Lê valores auxiliares com `FUN_100b1cdd`.
15. Lê gama com `FUN_100b1b64`; se existir, aplica com `FUN_100b2116`.
16. Atualiza informações com `FUN_100b0f93`.
17. Cria a imagem conforme tipo de cor:
    - tipo 0/4: imagem em escala de cinza e paleta gerada (`i, i, i`)
    - tipo 2: imagem 24 bits, com `FUN_100b1d7f`
    - tipo 3: imagem indexada e paleta copiada do PNG (ordem de bytes invertida)
    - tipo 6: imagem 32 bits
18. Se houver transparência (`FUN_100b1b21`), marca a imagem via método 24.
19. Se houver tRNS, obtém valores e preenche campos `+0x18/+0x1C` do objeto auxiliar.
20. Aloca `height * 4` bytes para ponteiros de scanline.
21. Para cada linha, obtém scanline via método 6, armazenando em ordem invertida.
22. Lê pixels com `FUN_100b138b`.
23. Se formato for 32 bits, obtém valor auxiliar e chama método 26.
24. Libera array de scanlines com `FUN_1009a7ab`.
25. Finaliza leitura com `FUN_100b13d8`.
26. Destrói estruturas PNG com `FUN_100b17b4`.
27. Retorna a imagem criada.
28. Em falha de alocação ou erro, libera paleta/scanlines, destrói PNG, libera imagem via método 2 e retorna `0`.

## Chamadas importantes

| Chamada | Papel provável |
|---|---|
| `FUN_10099a6c` | Prólogo/SEH da função. |
| `FUN_100b5c19` | Valida assinatura PNG. |
| `FUN_100b08e5` | Cria estrutura de leitura PNG. |
| `FUN_100b5d3d` | Cria estrutura de informação PNG. |
| `__setjmp3` | Instala `setjmp` para erros PNG. |
| `FUN_100b5bec` | Inicializa I/O do PNG. |
| `FUN_100b0af9` | Lê informações do PNG. |
| `FUN_100b1b8d` | Obtém `IHDR`. |
| `FUN_100b210d` | Reduz 16 bits para 8 bits. |
| `FUN_100b1d44` | Transformação de cor RGB/RGBA. |
| `FUN_100b1d4d` | Expande profundidades baixas de paleta. |
| `FUN_100b1d7f` | Ajuste para leitura 24 bits. |
| `FUN_100b2157` | Expansão de cinza para 8 bits (inferência). |
| `FUN_100b208b` | Define cor de fundo. |
| `FUN_100b1cdd` | Lê valores auxiliares da imagem. |
| `FUN_100b1b64` | Lê gama. |
| `FUN_100b2116` | Aplica gama. |
| `FUN_100b0f93` | Atualiza informações após transformações. |
| `FUN_100b1caa` | Obtém paleta PNG. |
| `FUN_100b1b21` | Verifica transparência/tRNS. |
| `FUN_100b1c5e` | Obtém valores de transparência. |
| `FUN_100b138b` | Lê imagem para scanlines. |
| `FUN_100b13d8` | Finaliza leitura PNG. |
| `FUN_100b17b4` | Destrói estruturas PNG. |
| `FUN_100b1ade` | Libera recurso auxiliar em falha. |
| `FUN_1009a7ab` | Libera memória. |
| `malloc` | Aloca array de scanlines. |
| `__CxxThrowException_8` | Lança exceção para formato PNG não suportado. |

## Pseudocódigo limpo

```c
int CarregarImagemPNG(void *img, int handleOuFlags)
{
    int resultado = 0;
    void *png = NULL;
    void *info = NULL;

    int largura = 0;
    int altura = 0;
    int bits = 0;
    int tipoCor = 0;

    void *scanlines = NULL;
    void *paleta = NULL;
    int imagem = 0;

    int temTransparencia = 0;
    double gama = 0.0;

    DAT_101337b4 = handleOuFlags;
    DAT_101337bc = img;

    if (handleOuFlags == 0)
        return 0;

    /* lê assinatura de 8 bytes */
    img->Ler(sig, 1, 8);                 // método 0 (inferência)

    if (ValidarAssinaturaPNG() != 0)     // FUN_100b5c19
        return 0;

    png = CriarEstruturaLeituraPNG("1.0.12", TratarErro, TratarErro);
    if (!png)
        return 0;

    info = CriarEstruturaInfoPNG();      // FUN_100b5d3d
    if (!info) {
        DestruirPNG();                   // FUN_100b17b4
        return 0;
    }

    if (setjmp(png) != 0) {              // __setjmp3
        DestruirPNG();
        return 0;
    }

    InicializarIO(png);                  // FUN_100b5bec
    LerInfoPNG(png, info);               // FUN_100b0af9
    ObterIHDR(png, info, &largura, &altura, &bits, &tipoCor); // FUN_100b1b8d

    if (bits == 16) {
        Reduzir16Para8(png);             // FUN_100b210d
        bits = 8;
    }

    switch (tipoCor) {
        case 2: /* RGB */
            TransformarCorRGB(png);      // FUN_100b1d44
            break;
        case 3: /* paleta */
            if (bits == 2 || bits == 4) {
                ExpandirPaleta(png);     // FUN_100b1d4d
                bits = 8;
            }
            break;
        case 6: /* RGBA */
            TransformarCorRGBA(png);     // FUN_100b1d44
            break;
        case 0: /* cinza */
        case 4: /* cinza + alpha */
            /* caminho de paleta/cinza */
            break;
        default:
            throw "PNG format not supported";
    }

    if (tipoCor != 6)
        DefinirFundo(png, &fundo);       // FUN_100b208b

    LerValoresAuxiliares(png, info, &a, &b); // FUN_100b1cdd

    if (LerGama(png, info, &gama))       // FUN_100b1b64
        AplicarGama(png, CONSTANTE_GAMA, gama); // FUN_100b2116

    AtualizarInfoPNG(png, info);         // FUN_100b0f93

    switch (tipoCor) {
        case 0:
        case 4:
            imagem = img->CriarImagem(largura, altura, bits, 0, 0); // método 0
            paleta = img->ObterPaleta(imagem);                     // método 13
            for (i = 0; i < (1 << bits); i++) {
                paleta[i*4 + 0] = (byte)i;
                paleta[i*4 + 1] = (byte)i;
                paleta[i*4 + 2] = (byte)i;
            }
            break;

        case 2:
            AjustarLeitura24Bits(png);   // FUN_100b1d7f
            imagem = img->CriarImagem(largura, altura, 24, 0, MASCARA_24); // método 0
            break;

        case 3:
            imagem = img->CriarImagem(largura, altura, bits, 0, 0); // método 0
            ObterPaletaPNG(png, info, &dadosPaleta); // FUN_100b1caa
            paleta = img->ObterPaleta(imagem);       // método 13
            for (i = 0; i < (1 << bits); i++) {
                paleta[i*4 + 2] = dadosPaleta[i*3 + 0];
                paleta[i*4 + 1] = dadosPaleta[i*3 + 1];
                paleta[i*4 + 0] = dadosPaleta[i*3 + 2];
            }
            break;

        case 6:
            imagem = img->CriarImagem(largura, altura, 32, 0, MASCARA_32); // método 0
            break;

        default:
            /* mantém imagem inalterada */
            break;
    }

    if (TemTransparenciaPNG()) {         // FUN_100b1b21
        img->MarcarAlpha();              // método 24
    }

    if (TemTransparenciaPNG()) {         // FUN_100b1b21
        LerTransparencia(png, info, &t0, &t1); // FUN_100b1c5e
        if (valido) {
            aux = img->ObterAuxiliar();  // método 16
            aux->campo_0x18 = t0;
            aux->campo_0x1C = t1;
        }
    }

    scanlines = malloc(altura * 4);
    if (!scanlines) {
        if (paleta)
            LiberarRecursoAuxiliar(png, paleta); // FUN_100b1ade
        DestruirPNG();
        img->LiberarImagem(imagem, png, info); // método 2
        LiberarMemoria();                 // FUN_1009a7ab
        return 0;
    }

    for (r = 0; r < altura; r++) {
        scanlines[altura - 1 - r] = img->ObterScanline(); // método 6
    }

    LerImagemParaScanlines(png, scanlines); // FUN_100b138b

    if (img->ObterFormato(imagem) == 32) { // método 7
        int x = img->ObterAuxiliar32();     // método 18
        img->Ajustar32Bits(imagem, x == 4); // método 26
    }

    if (scanlines)
        LiberarMemoria();                // FUN_1009a7ab

    FinalizarLeituraPNG(png, info);      // FUN_100b13d8

    if (png)
        DestruirPNG();                   // FUN_100b17b4

    return imagem;
}
```

> Observação: nomes de helpers, métodos da vtable e significado exato de alguns campos são inferências baseadas no fluxo decompilado e nos valores típicos de PNG.