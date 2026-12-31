# Relatório de tradução — `FUN_100b30aa`

## Nome provável (inferência)
`ConverterImagemPara32Bits` / `bbConvertImageTo32` — converte uma imagem de origem com formato 1, 4, 8, 16 ou 24 bits para uma nova imagem de 32 bits.

## Parâmetros
- `param_1`: handle/ponteiro da imagem de origem. Se for `0`, a função retorna `0`.

## Retorno
- Handle da nova imagem de 32 bits em caso de sucesso.
- `0` em caso de entrada inválida, formato não suportado ou falha de criação/conversão.

## Passo a passo
1. Valida `param_1`; retorna `0` se for nulo.
2. Obtém largura (`uVar1`), altura (`iVar2`) e formato (`iVar3`) da imagem de origem.
3. Cria uma imagem de destino em 32 bits com máscaras `0xff`, `0xff00`, `0xff0000`.
4. Converte linha por linha conforme o formato da origem:
   - **Formato 1**: conversão de 1 bit por pixel.
   - **Formato 4**: conversão de 4 bits; se houver canal/alpha associado, converte e aplica alpha.
   - **Formato 8**: conversão de 8 bits; se houver canal/alpha associado, converte e aplica alpha.
   - **Formato 16**: detecta máscaras `0x1f`, `0x3e0`, `0x7c00`; usa conversão específica para 5-5-5 ou conversão alternativa.
   - **Formato 24**: conversão de 24 bits.
   - **Outros formatos**: retorna `0`.
5. Retorna o handle da imagem de destino.

## Globais/estruturas (offsets)
- Não há offsets explícitos de estruturas no trecho; os acessos a campos da imagem são encapsulados em funções auxiliares (inferência).
- Constantes relevantes:
  - Formatos: `1`, `4`, `8`, `0x10` (16), `0x18` (24).
  - Profundidade de destino: `0x20` (32 bits).
  - Máscaras de cor de destino: `0xff`, `0xff00`, `0xff0000`.
  - Máscaras detectadas no caso 16 bits: `0x1f`, `0x3e0`, `0x7c00`.

## Chamadas importantes (papéis inferidos)
- `FUN_100b2d10`: largura da imagem.
- `FUN_100b2d26`: altura da imagem.
- `FUN_100b2d3c`: formato da imagem.
- `FUN_100b29d4`: criação da imagem de destino 32 bits.
- `FUN_100b2e86`: bloqueio/obtenção de buffer da imagem.
- `FUN_100b2e2f`: obtenção de ponteiro/linha de pixels.
- `FUN_100b2edf`: conversão/desbloqueio para formato 1 bit.
- `FUN_100b2f30`: conversão de 4 bits.
- `FUN_100b2faa`: conversão de 8 bits.
- `FUN_100b2fea`: conversão de 16 bits no caso 5-5-5.
- `FUN_100b304b`: conversão alternativa de 16 bits.
- `FUN_100b3084`: conversão de 24 bits.
- `FUN_100b2c4a`: indica se existe alpha/máscara associada.
- `FUN_100b2ca0`: obtém buffer/canal alpha.
- `FUN_100b2c5b`: bloqueia/obtém dados do alpha.
- `FUN_100b338a`: aplica alpha à linha convertida.
- `FUN_100b2c18`, `FUN_100b2c28`, `FUN_100b2c39`: leitura de máscaras de cor da origem 16 bits.

## Pseudocódigo limpo

```c
int ConverterImagemPara32Bits(int imagemOrigem)
{
    if (imagemOrigem == 0)
        return 0;

    int largura = ObterLargura(imagemOrigem);
    int altura = ObterAltura(imagemOrigem);
    int formato = ObterFormato(imagemOrigem);

    int imagemDestino;

    switch (formato) {
        case 1:
            imagemDestino = CriarImagem32(largura, altura);
            if (!imagemDestino) return 0;
            for (int y = 0; y < altura; y++) {
                void *src = ObterLinha(imagemOrigem, y, largura, BloquearBuffer(imagemOrigem));
                void *dst = ObterLinha(imagemDestino, y, largura, src);
                Converter1Bit(dst);
            }
            return imagemDestino;

        case 4:
            imagemDestino = CriarImagem32(largura, altura);
            if (!imagemDestino) return 0;
            for (int y = 0; y < altura; y++) {
                void *src = ObterLinha(imagemOrigem, y, largura, BloquearBuffer(imagemOrigem));
                void *dst = ObterLinha(imagemDestino, y, largura, src);
                Converter4Bits(dst);
                if (TemAlpha(imagemOrigem)) {
                    void *alphaSrc = ObterBufferAlpha(imagemOrigem, largura);
                    void *alphaDst = ObterLinhaAlpha(imagemOrigem, alphaSrc);
                    void *dstAlpha = ObterLinha(imagemDestino, y, alphaDst);
                    AplicarAlpha(dstAlpha);
                }
            }
            return imagemDestino;

        case 8:
            imagemDestino = CriarImagem32(largura, altura);
            if (!imagemDestino) return 0;
            for (int y = 0; y < altura; y++) {
                void *src = ObterLinha(imagemOrigem, y, largura, BloquearBuffer(imagemOrigem));
                void *dst = ObterLinha(imagemDestino, y, largura, src);
                Converter8Bits(dst);
                if (TemAlpha(imagemOrigem)) {
                    void *alphaSrc = ObterBufferAlpha(imagemOrigem, largura);
                    void *alphaDst = ObterLinhaAlpha(imagemOrigem, alphaSrc);
                    void *dstAlpha = ObterLinha(imagemDestino, y, alphaDst);
                    AplicarAlpha(dstAlpha);
                }
            }
            return imagemDestino;

        case 16:
            imagemDestino = CriarImagem32(largura, altura);
            if (!imagemDestino) return 0;
            for (int y = 0; y < altura; y++) {
                void *src = ObterLinha(imagemOrigem, y, largura);
                void *dst = ObterLinha(imagemDestino, y, src);
                if (MascaraVermelha(imagemOrigem) == 0x1f &&
                    MascaraVerde(imagemOrigem) == 0x3e0 &&
                    MascaraAzul(imagemOrigem) == 0x7c00) {
                    Converter16Bits555(dst);
                } else {
                    Converter16BitsAlternativo(dst);
                }
            }
            return imagemDestino;

        case 24:
            imagemDestino = CriarImagem32(largura, altura);
            if (!imagemDestino) return 0;
            for (int y = 0; y < altura; y++) {
                void *src = ObterLinha(imagemOrigem, y, largura);
                void *dst = ObterLinha(imagemDestino, y, src);
                Converter24Bits(dst);
            }
            return imagemDestino;

        default:
            return 0;
    }
}
```

Observação: o decompilado original reutiliza variáveis e possui caminhos de falha que podem cair em ramos seguintes; o pseudocódigo acima normaliza esse fluxo para leitura (inferência).