# Casa dos Artistas — Digest 18 (12 funções)

Fonte: `docs/wave4/data/digest-18.txt`. Análise baseada apenas no digest (assinaturas, chamadas, tamanhos). Nenhuma string literal exceto a citada em `FUN_100b8803` ("Unknown zTXt compression type %d"), que indica processamento de chunk `zTXt` de PNG. Conjunto coerente com decodificador de imagens PNG (zlib/inflate, Huffman, scanlines, paleta, chunks).

## Por função

| Função | Tamanho | Provável função | Sistema |
|---|---|---|---|
| `FUN_100bc798` (uint*, int*, uint) | 2031 | Rotina central de decodificação/descompressão de dados binários (chama `FUN_100c1981/19b5`, `FUN_100c1f73/1f84`, `FUN_100c2392`, `FUN_100c2495/24c4`, `FUN_10099c40`); orquestra leitura de buffer e transformação de bytes. | utilidade |
| `FUN_100c19b5` (uint, int*, int) | 1430 | Processamento recursivo de blocos de bytes/buffer (autochamada + `FUN_100c24c4`, `FUN_100c2e5c`); provável decodificação de stream comprimido ou montagem de saída. | utilidade |
| `FUN_100beb17` (int, int*) | 1371 | Parsing/validação de estrutura de dados com campos curtos (locals `short`); autochamada + `FUN_100bb1db`; provável leitura de cabeçalho/chunk. | utilidade |
| `FUN_100c25b0` (int, int, short*, int*, int) | 1250 | Transformação sobre arrays de inteiros (16/8 elementos) com autochamada; provável filtro/decodificação de bloco (ex.: descompressão/inversão). | utilidade |
| `FUN_100b8f44` (int, int, int) | 993 | Rotina com floats e muitas chamadas auxiliares (`FUN_100b8534/557/6bf/6f5/719`, `FUN_100bd134/23c`, `FUN_100f84ce/8a28`); provável processamento de dados de imagem/coordenadas ou conversão de formato. | utilidade |
| `FUN_100bf662` (int, undefined4*) | 942 | Decodificação de chunk/dados com auxiliares `FUN_100bf30f/40f/662/a10`; provável extração de dados comprimidos (IDAT). | utilidade |
| `FUN_100c0272` (int*, int*) | 921 | Processamento de tabelas/estados com auxiliares `FUN_100bf30f/40f`, `FUN_100bff15`, autochamada; provável decodificação Huffman/inflate. | utilidade |
| `FUN_100ba6b3` (int) | 917 | Manipulação de bytes e ponteiros em `param_1+0xec/0x100`; autochamada + `FUN_10099c40`; provável leitura de scanline/paleta. | utilidade |
| `FUN_100c2003` (int*, uint, uint, int, int, int*, uint*, int, uint*, uint*) | 911 | Função com muitos parâmetros de entrada/saída e arrays locais; provável núcleo de inflate/deflate com controle de estado. | utilidade |
| `FUN_100bf072` (int*, char, int, int*) | 669 | Construção/manipulação de tabela de 257/260 entradas com autochamada; provável tabela de códigos Huffman. | utilidade |
| `FUN_100b8803` (int, int, int, int, uint, uint*) | 658 | Trata `zTXt` ("Unknown zTXt compression type %d"), ajusta ponteiros de buffer (`param_1+0x74/78/80/84`) e chama auxiliares de texto/compressão; provável processamento de chunk `zTXt` de PNG. | utilidade |
| `FUN_100ba42e` (int, byte*, uint) | 645 | Manipulação de bits/paleta (`param_1+0x10b/0x72/0xec`) com autochamada e `FUN_10099c40`; provável processamento de scanlines/paleta PNG. | utilidade |

## Observação
Todas as funções do digest 18 parecem pertencer ao mesmo subsistema de **utilidade** (decodificação de imagens PNG/recursos), não a rede, GUI, avatar, cena ou runtime diretamente, conforme evidências do digest (chamadas internas encadeadas, ausência de strings de UI/rede, e menção a `zTXt`).
