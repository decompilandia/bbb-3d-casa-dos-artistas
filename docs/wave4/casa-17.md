# Relatório wave4 – digest-17 (12 funções)

Fonte: `docs/wave4/data/digest-17.txt`. Análise baseada apenas no digest (assinaturas, chamadas e strings visíveis). Onde não há evidência direta, a hipótese é marcada como provável/indício.

## 1) `FUN_100b3dc5` (size 3645)
- Chamadas: `FUN_10099c40`, `FUN_100b3dc5` (recursiva).
- Indícios: função grande com muitos parâmetros (`int *param_1`, `byte *param_2`, vários `int`, `byte param_12`); manipula flags em `*(byte *)(param_1 + 2)`; lê `param_1` como estrutura com offsets; ramificação por `param_4 != 0`.
- Hipótese: processamento/decodificação de blocos de dados de imagem (possivelmente PNG), operando sobre buffers e flags de estado.
- Sistema: runtime (carregamento de assets/imagem).

## 2) `FUN_100acdf3` (size 3193)
- Chamadas: `FUN_10099a6c`, `FUN_100acdf3`, `FUN_100ada83`.
- Indícios: retorna `undefined4`; prólogo padrão `FUN_10099a6c`; sem strings no digest; manipulação de pilha/variáveis locais.
- Hipótese: rotina de processamento interno (possivelmente parsing/transformação de dados) sem evidência de rede/GUI no digest.
- Sistema: utilidade/runtime (indeterminado com certeza).

## 3) `FUN_100b2160` (size 2368)
- Chamadas: `FUN_1009aa09`, `FUN_100b2160`, `FUN_100b5609`, `FUN_100f8973`.
- Indícios: uso de floats/doubles e `ushort`; globais com sobreposição de símbolos; chama `FUN_100b5609` (possível transformação de cor/pixel).
- Hipótese: conversão/transformação numérica de dados de imagem (ex.: ajuste de cor/gama).
- Sistema: runtime (imagem).

## 4) `FUN_100b5609` (size 1507)
- Chamadas: `FUN_1009aa09`, `FUN_100b1aa8`, `FUN_100b5609` (recursiva).
- Indícios: parâmetro `uint param_1`; uso de floats; chama `FUN_100b1aa8`.
- Hipótese: rotina auxiliar de processamento de imagem (possivelmente interpolação/transformação).
- Sistema: runtime (imagem).

## 5) `FUN_100b3807` (size 1470)
- Chamadas: `FUN_100b3807` (recursiva).
- Indícios: parâmetros `int param_1`, `int *param_2`, `byte *param_3`; verifica flag `*(param_2 + 2) & 2`; lê `ushort` em offsets `0x22a`, `0x22c`, `0x22e` de `param_1`.
- Hipótese: escrita/leitura de linhas (rows) de imagem com base em dimensões armazenadas na estrutura.
- Sistema: runtime (imagem).

## 6) `FUN_100af7c3` (size 1436)
- Chamadas: `FUN_10099a6c`, `FUN_100af7c3`, `FUN_100f84ce`.
- Indícios: prólogo padrão; sem strings; manipulação de ponteiros `undefined4 *`.
- Hipótese: rotina interna de processamento/validação de dados (sem evidência direta de subsistema).
- Sistema: utilidade/runtime (indeterminado).

## 7) `FUN_100af246` (size 1382)
- Chamadas: `FUN_10099a6c`, `FUN_100af246`, `FUN_100f84ce`.
- Indícios: chama função ponteiro `(*puVar2)(unaff_EBP + -0x70, 0x28, 1, ...)` (padrão de leitura de 0x28 bytes de stream/arquivo); lê `ushort` em `EBP-0x62`.
- Hipótese: leitura de cabeçalho/registro de 40 bytes de um stream (arquivo/recurso).
- Sistema: runtime (carregamento de recurso), possivelmente arquivo.

## 8) `FUN_100ae120` (size 1288)
- Chamadas: `FUN_10099a6c`, `FUN_10099c40`, `FUN_1009a7ab`, `FUN_100ae120`, `FUN_100ae65e`.
- Indícios: manipulação de bytes/chars e ponteiros; sem strings no digest.
- Hipótese: processamento de dados binários/texto (possivelmente pacote ou buffer).
- Sistema: utilidade/runtime (indeterminado; sem evidência de rede).

## 9) `FUN_100ae7ac` (size 1242)
- Chamadas: `FUN_1009a7ab`, `FUN_100ab7e8`, `FUN_100ae776`, `FUN_100ae7ac`, `FUN_100aec86`.
- Indícios: parâmetros `undefined4 *param_1`, `undefined4 *param_2`, `int param_3`; uso de `size_t` e bytes; variáveis de tamanho (`local_48`, `local_44`, etc.).
- Hipótese: cópia/transformação de buffers com tamanhos explícitos (possivelmente descompressão ou conversão).
- Sistema: utilidade/runtime.

## 10) `FUN_100adb87` (size 1195)
- Chamadas: `FUN_10099a6c`, `FUN_1009a7ab`, `FUN_100adb87`, `FUN_100b08e5`, `FUN_100b0af9`, `FUN_100b0f93`, `FUN_100b138b`, `FUN_100b13d8`, `FUN_100b17b4`, `FUN_100b1ade`.
- Indícios: armazena `DAT_101337b4 = *(EBP+0x10)` e `puVar8 = *(EBP+0xc)`; orquestra várias rotinas `FUN_100b0...`/`FUN_100b1...` associadas a PNG (ver item 11).
- Hipótese: orquestrador de decodificação de imagem PNG (inicialização/controle de fluxo).
- Sistema: runtime (carregamento de imagem).

## 11) `FUN_100b0af9` (size 1178)
- Chamadas: `FUN_100b0af9`, `FUN_100b5c19`, `FUN_100b5ce6`, `FUN_100b6173`, `FUN_100b61c4`, `FUN_100b8534`, `FUN_100b86bf`, `FUN_100b86f5`, `FUN_100b8a95`, `FUN_100b8ba2`.
- Indícios: strings `"Not a PNG file"` e `"PNG file corrupted by ASCII conversion"`; verifica byte em offset 300 < 8; manipula assinatura/estado.
- Hipótese: validação inicial de arquivo PNG (assinatura) e tratamento de erro de corrupção.
- Sistema: runtime (leitura de PNG).

## 12) `FUN_100b2bf4` (size 1017)
- Chamadas: `FUN_1009dd2f`, `FUN_100b1d88`, `FUN_100b1dae`, `FUN_100b1ddb`, `FUN_100b1e28`, `FUN_100b1fcc`, `FUN_100b2bf4`, `FUN_100b2fed`, `FUN_100b30fc`, `FUN_100b3280`.
- Indícios: string `"NULL row buffer for row %ld, pass %d"`; verifica `*(param_1 + 0xec) == 0`; manipula `param_1 + 0x108` (tipo de cor) e `param_1 + 0x11a` (largura?).
- Hipótese: processamento de linhas (rows) de imagem PNG, com erro se buffer de linha nulo.
- Sistema: runtime (decodificação PNG).
