# Wave 3 — Decompilação digest-22

Baseado apenas em `docs/wave3/data/digest-22.txt` (12 funções). Todas pertencem aparentemente a uma biblioteca de decodificação de imagens PNG embutida (libpng), dadas strings como "Not a PNG file", "PNG file corrupted by ASCII conversion" e "NULL row buffer for row ...".

## 100bb020 (size=3599)
- Provável função: expansão de pixels de baixa profundidade/paleta (png_do_expand): converte 1/2/4-bit e imagens com paleta/tRNS para representação de 8-bit, usando muitos parâmetros de estado e buffers.
- Sistema: utilidade (processamento de imagem).

## 100b9403 (size=2340)
- Provável função: transformação de cor/gama em ponto flutuante (possivelmente png_do_gamma ou png_do_background), operando sobre linhas de pixels.
- Sistema: utilidade (processamento de imagem).

## 100bc828 (size=1507)
- Provável função: combinação/interpolação de linhas (possivelmente png_combine_row para imagens interlaçadas) com cálculos em ponto flutuante.
- Sistema: utilidade (processamento de imagem).

## 100baa63 (size=1469)
- Provável função: leitura/processamento de uma linha de imagem PNG (possivelmente png_read_row/png_read_filter_row), consultando campos 0x22a/0x22c/0x22e do estado.
- Sistema: utilidade (processamento de imagem).

## 100b7da1 (size=1177)
- Provável função: validação da assinatura/cabeçalho PNG, emitindo "Not a PNG file" / "PNG file corrupted by ASCII conversion".
- Sistema: utilidade (processamento de imagem).

## 100b9e7b (size=1017)
- Provável função: processamento de linha de varredura, verificando buffer de linha ("NULL row buffer for row ...") e aplicando transformações por passo/interlace.
- Sistema: utilidade (processamento de imagem).

## 100c015f (size=992)
- Provável função: transformação de cor/fundo em ponto flutuante (possivelmente png_do_background ou correção de gama), com vários parâmetros de imagem.
- Sistema: utilidade (processamento de imagem).

## 100b867f (size=988)
- Provável função: leitura de chunks/seções PNG, comparando identificadores de chunk (DAT_100d3bd4/DAT_100d3be4) e despachando para handlers (FUN_100bfcb1/FUN_100bff00).
- Sistema: utilidade (processamento de imagem).

## 100b8268 (size=970)
- Provável função: preparação/atualização de leitura da imagem (possivelmente png_read_update_info/png_start_read_image), verificando flags de bits e chamando rotinas auxiliares.
- Sistema: utilidade (processamento de imagem).

## 100c18c7 (size=917)
- Provável função: desfiltragem de linha PNG (png_read_filter_row/png_unfilter), manipulando buffers de bytes.
- Sistema: utilidade (processamento de imagem).

## 100bcfc0 (size=892)
- Provável função: liberação/destruição recursiva de dados/estruturas PNG (verificando flag 0x4000 e chamando FUN_100b8d85).
- Sistema: utilidade (processamento de imagem).

## 100bbe2f (size=880)
- Provável função: conversão de profundidade de bits (bit-depth conversion) de pixels PNG, com base no bit depth e presença de paleta/transparência.
- Sistema: utilidade (processamento de imagem).
