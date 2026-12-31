# Relatório de tradução — `FUN_100abdb7`

## Nome provável
`ConverterImagemPara32Bits` *(inferência)* — converte uma imagem de origem em uma nova imagem de 32 bits, conforme o formato/bpp da origem.

## Parâmetros
- `param_1`: ponteiro/identificador da imagem de origem *(inferência)*.
- Retorno `int`: ponteiro/identificador da nova imagem 32-bit criada, ou `0` em caso de falha/entrada inválida.

## Passo a passo
1. Se `param_1 == 0`, retorna `0`.
2. Obtém da imagem de origem:
   - `uVar1` = largura *(inferência)*;
   - `iVar2` = altura *(inferência)*;
   - `iVar3` = formato/bits por pixel da origem *(inferência)*.
3. Cria uma imagem de destino com `FUN_100ab6d6(largura, altura, 32, 0xff, 0xff00, 0xff0000)`, ou seja, 32 bits com máscaras RGB padrão.
4. Converte linha por linha (`iVar6` de `0` até `altura - 1`), escolhendo a rotina conforme o formato de origem:
   - `1`: conversão simples por linha, finalizada com `FUN_100abbe3`.
   - `4`: conversão por linha com `FUN_100abc34`; se houver canal alfa (`FUN_100ab94d != 0`), processa alfa e chama `FUN_100ac097`.
   - `8`: conversão por linha com `FUN_100abcb4`; se houver alfa, processa alfa e chama `FUN_100ac097`.
   - `16`: verifica as máscaras `0x1f`, `0x3e0` e `0x7c00`; se coincidirem usa `FUN_100abcf5`, senão usa `FUN_100abd56`.
   - `24`: conversão por linha com `FUN_100abd91`.
   - Outro valor: retorna `0`.
5. Retorna a imagem de destino criada, ou `0` se a criação falhar.

## Globais / estruturas
- Nenhum offset de estrutura aparece diretamente neste trecho.
- As leituras de campos da imagem de origem ocorrem dentro dos helpers `FUN_100aba13`, `FUN_100aba29` e `FUN_100aba3f` *(inferência)*.
- Constantes relevantes:
  - `0x20` = 32 bits no destino;
  - `0xff`, `0xff00`, `0xff0000` = máscaras de canais da imagem 32-bit;
  - `0x1f`, `0x3e0`, `0x7c00` = máscaras usadas para detectar formato 16-bit específico.

## Chamadas importantes
- `FUN_100aba13(param_1)` — obtém largura *(inferência)*.
- `FUN_100aba29(param_1)` — obtém altura *(inferência)*.
- `FUN_100aba3f(param_1)` — obtém formato/bpp da origem *(inferência)*.
- `FUN_100ab6d6(...)` — cria imagem de destino 32-bit.
- `FUN_100abb8a(param_1)` — obtém dados/buffer da linha de origem *(inferência)*.
- `FUN_100abb33(...)` — processa/converte linha de imagem *(inferência)*.
- `FUN_100abbe3`, `FUN_100abc34`, `FUN_100abcb4`, `FUN_100abd91`, `FUN_100abcf5`, `FUN_100abd56` — conversores por formato *(inferência)*.
- `FUN_100ab94d(param_1)` — verifica presença de alfa *(inferência)*.
- `FUN_100ab9a3`, `FUN_100ab95e` — obtém/processa dados de alfa *(inferência)*.
- `FUN_100ac097(...)` — aplica/finaliza alfa na linha de destino *(inferência)*.
- `FUN_100ab91b`, `FUN_100ab92b`, `FUN_100ab93c` — obtém máscaras do formato 16-bit *(inferência)*.

## Pseudocódigo limpo

```c
int ConverterImagemPara32Bits(void* imagemOrigem)
{
    if (imagemOrigem == NULL) {
        return 0;
    }

    int largura = ObterLargura(imagemOrigem);          // FUN_100aba13
    int altura  = ObterAltura(imagemOrigem);           // FUN_100aba29
    int formato = ObterFormatoOuBpp(imagemOrigem);     // FUN_100aba3f

    if (formato == 1) {
        int destino = CriarImagem32(largura, altura);
        if (destino == 0) return 0;

        for (int y = 0; y < altura; y++) {
            void* linhaOrigem = ObterLinhaOrigem(imagemOrigem);
            void* linhaDestino = ConverterLinha1bpp(imagemOrigem, y, largura, linhaOrigem);
            linhaDestino = EscreverLinhaDestino(destino, y, linhaDestino);
            FinalizarLinha1bpp(linhaDestino);
        }
        return destino;
    }

    if (formato == 4) {
        int destino = CriarImagem32(largura, altura);
        if (destino != 0) {
            for (int y = 0; y < altura; y++) {
                void* linhaOrigem = ObterLinhaOrigem(imagemOrigem);
                void* linhaDestino = ConverterLinha4bpp(imagemOrigem, y, largura, linhaOrigem);
                linhaDestino = EscreverLinhaDestino(destino, y, linhaDestino);
                FinalizarLinha4bpp(linhaDestino);

                if (TemAlfa(imagemOrigem)) {
                    void* alfaOrigem = ObterAlfa(imagemOrigem, largura);
                    void* alfaConvertido = ConverterAlfa(imagemOrigem, alfaOrigem);
                    void* linhaAlfaDestino = EscreverLinhaDestino(imagemOrigem, y, alfaConvertido);
                    linhaAlfaDestino = EscreverLinhaDestino(destino, y, linhaAlfaDestino);
                    AplicarAlfa(linhaAlfaDestino);
                }
            }
            return destino;
        }
        return 0; // conforme caminho de falha observado
    }

    if (formato == 8) {
        int destino = CriarImagem32(largura, altura);
        if (destino != 0) {
            for (int y = 0; y < altura; y++) {
                void* linhaOrigem = ObterLinhaOrigem(imagemOrigem);
                void* linhaDestino = ConverterLinha8bpp(imagemOrigem, y, largura, linhaOrigem);
                linhaDestino = EscreverLinhaDestino(destino, y, linhaDestino);
                FinalizarLinha8bpp(linhaDestino);

                if (TemAlfa(imagemOrigem)) {
                    void* alfaOrigem = ObterAlfa(imagemOrigem, largura);
                    void* alfaConvertido = ConverterAlfa(imagemOrigem, alfaOrigem);
                    void* linhaAlfaDestino = EscreverLinhaDestino(imagemOrigem, y, alfaConvertido);
                    linhaAlfaDestino = EscreverLinhaDestino(destino, y, linhaAlfaDestino);
                    AplicarAlfa(linhaAlfaDestino);
                }
            }
            return destino;
        }
        return 0; // conforme caminho de falha observado
    }

    if (formato == 16) {
        int destino = CriarImagem32(largura, altura);
        int y = 0;

        if (destino != 0 && altura > 0) {
            do {
                int m0 = ObterMascara0(imagemOrigem);
                int m1 = ObterMascara1(imagemOrigem);
                int m2 = ObterMascara2(imagemOrigem);

                if (m0 == 0x1f && m1 == 0x3e0 && m2 == 0x7c00) {
                    void* linha = EscreverLinhaDestino(imagemOrigem, y, largura);
                    linha = EscreverLinhaDestino(destino, y, linha);
                    Converter16bppCasoA(linha);
                } else {
                    void* linha = EscreverLinhaDestino(imagemOrigem, y, largura);
                    linha = EscreverLinhaDestino(destino, y, linha);
                    Converter16bppCasoB(linha);
                }

                y++;
            } while (y < altura);
        }
        return destino;
    }

    if (formato == 24) {
        int destino = CriarImagem32(largura, altura);
        int y = 0;

        if (destino != 0) {
            if (altura > 0) {
                do {
                    void* linha = EscreverLinhaDestino(imagemOrigem, y, largura);
                    linha = EscreverLinhaDestino(destino, y, linha);
                    Converter24bpp(linha);
                    y++;
                } while (y < altura);
                return destino;
            }
            return destino;
        }
        return 0;
    }

    return 0;
}
```