# Relatório — digest-22 (12 funções)

Baseado apenas em `docs/wave4/data/digest-22.txt` (assinaturas, tamanhos, chamadas e cabeçalhos). Não há strings disponíveis; as classificações são inferências prováveis.

## FUN_100eb9c0
- Assinatura: `undefined4 FUN_100eb9c0(short *param_1, float *param_2, int *param_3, int param_4, int param_5, int param_6)`
- Tamanho: 4366
- Chamadas: apenas a si mesma (`FUN_100eb9c0`)
- Observação: rotina grande que opera diretamente sobre arrays `short`, `float` e `int`, com muitas variáveis locais escalares.
- Provável função: processamento/transformação de dados numéricos em lote (possivelmente vértices/índices/atributos), com padrão recursivo/iterativo.
- Sistema: cena (geometria) ou utilidade de baixo nível; não determinável com certeza.

## FUN_100eab90
- Assinatura: `undefined4 FUN_100eab90(short *param_1, float *param_2, int *param_3, int param_4, int param_5, int param_6)`
- Tamanho: 3618
- Chamadas: apenas a si mesma (`FUN_100eab90`)
- Observação: mesma forma de parâmetros da função anterior, porém menor; também manipula arrays numéricos.
- Provável função: rotina auxiliar de processamento de arrays, provavelmente complementar à anterior.
- Sistema: cena (geometria) ou utilidade de baixo nível.

## FUN_100e45bd
- Assinatura: `undefined4 FUN_100e45bd(uint param_1, int param_2)`
- Tamanho: 2690
- Chamadas: `FUN_100c5c0b`, `FUN_100c6028`, `FUN_100c6710`, `FUN_100c6afd`, `FUN_100d1d07`, `FUN_100d244c`, `FUN_100d2588`, `FUN_100d25e1`, `FUN_100d2ed8`, `FUN_100d2fa7`
- Observação: muitas variáveis locais incluindo buffer `local_144 [256]`; mistura de bytes/shorts/ints.
- Provável função: leitura/deserialização ou montagem de pacote/estrutura binária.
- Sistema: rede.

## FUN_100e5ffa
- Assinatura: `undefined4 FUN_100e5ffa(int param_1, int param_2)`
- Tamanho: 2139
- Chamadas: `FUN_100c5c0b`, `FUN_100c6afd`, `FUN_100d1d07`, `FUN_100d244c`, `FUN_100d2588`, `FUN_100d25e1`, `FUN_100d2ed8`, `FUN_100d2fa7`, `FUN_100d2fcc`, `FUN_100d3156`
- Observação: buffers locais `ushort local_3d0 [356]`, `ushort local_108 [100]`, `byte local_40 [32]`; padrão semelhante ao de protocolo.
- Provável função: processamento de dados binários/pacote, possivelmente variante da rotina anterior.
- Sistema: rede.

## FUN_100e8d00
- Assinatura: `void FUN_100e8d00(int param_1)`
- Tamanho: 2128
- Chamadas: `FUN_1009a9f0`, `FUN_100e8d00`
- Observação: uso intenso de floats e ponteiros para float/int; chamada recursiva a si mesma.
- Provável função: atualização de transformações/posições/estados numéricos associados a um objeto/entidade.
- Sistema: avatar ou cena.

## FUN_100e352c
- Assinatura: `void FUN_100e352c(int param_1)`
- Tamanho: 2000
- Chamadas: `FUN_100ca5b2`, `FUN_100cb3df`, `FUN_100e2d7a`, `FUN_100e2da1`, `FUN_100e2f63`, `FUN_100e319c`, `FUN_100e336a`, `FUN_100e33a9`, `FUN_100e352c`
- Observação: manipula bytes/ushorts e chama várias rotinas do mesmo grupo `FUN_100e2...`/`FUN_100e3...`, além de helpers `FUN_100ca...`/`FUN_100cb...`.
- Provável função: atualização de estado/interface ou processamento de lista de elementos de uma entidade.
- Sistema: GUI ou cena; não determinável com certeza.

## FUN_100e523d
- Assinatura: `void FUN_100e523d(int param_1)`
- Tamanho: 1837
- Chamadas: `FUN_100c3b37`, `FUN_100c4e35`, `FUN_100c4ec0`, `FUN_100c4f6b`, `FUN_100c514a`, `FUN_100c5311`, `FUN_100ca501`, `FUN_100ca5b2`, `FUN_100ca74c`, `FUN_100cb3df`
- Observação: acessa `param_1 + 0x134`; usa bytes, bool e ponteiros para char; chama muitos helpers de baixo nível.
- Provável função: processamento/atualização de estrutura interna de uma entidade, possivelmente texto/estado.
- Sistema: GUI ou runtime; não determinável com certeza.

## FUN_100e6926
- Assinatura: `undefined1 FUN_100e6926(int param_1, int param_2, uint param_3, int *param_4, int param_5)`
- Tamanho: 1783
- Chamadas: `FUN_10099c40`, `FUN_100c5ee2`, `FUN_100c5f98`, `FUN_100c6028`, `FUN_100c6197`, `FUN_100c69d2`, `FUN_100c6baa`, `FUN_100c6c47`, `FUN_100c6d27`, `FUN_100c6da7`
- Observação: retorna byte; possui buffers locais de 64 bytes e campos `short`/`undefined2`; muitos helpers de processamento.
- Provável função: rotina de validação/conversão/leitura de dados binários, retornando status.
- Sistema: rede ou utilidade; não determinável com certeza.

## FUN_100e98b0
- Assinatura: `undefined4 FUN_100e98b0(int param_1, uint *param_2, int param_3, int param_4, int param_5)`
- Tamanho: 1737
- Chamadas: apenas a si mesma (`FUN_100e98b0`)
- Observação: acessa `param_1 + 0x486c` e `param_1 + 0x4868`; trata bytes/uint; recursiva.
- Provável função: processamento de fluxo/buffer associado a um objeto, possivelmente decodificação ou varredura.
- Sistema: runtime ou rede; não determinável com certeza.

## FUN_100ee250
- Assinatura: `void FUN_100ee250(int param_1, int *param_2, int *param_3, int param_4, int param_5, int param_6)`
- Tamanho: 1718
- Chamadas: apenas a si mesma (`FUN_100ee250`)
- Observação: uso de floats, ints e ponteiros; muitas variáveis locais.
- Provável função: cálculo/atualização numérica em lote, possivelmente transformação de dados.
- Sistema: cena ou avatar; não determinável com certeza.

## FUN_100e3d78
- Assinatura: `void FUN_100e3d78(int param_1)`
- Tamanho: 1716
- Chamadas: `FUN_100e2d7a`, `FUN_100e2da1`, `FUN_100e2f20`, `FUN_100e2f63`, `FUN_100e2fdc`, `FUN_100e308b`, `FUN_100e319c`, `FUN_100e336a`, `FUN_100e33a9`, `FUN_100e3d78`
- Observação: acessa `param_1 + 0x134`, `+0x5e0`, `+0x4c5`, `+0x5dc`, `+0x160`; manipula bytes; recursiva.
- Provável função: processamento de estrutura/elementos de uma entidade, com múltiplas etapas auxiliares.
- Sistema: GUI, cena ou runtime; não determinável com certeza.

## FUN_100e9f80
- Assinatura: `undefined4 FUN_100e9f80(int param_1, uint *param_2, int param_3, int param_4, int param_5)`
- Tamanho: 1490
- Chamadas: apenas a si mesma (`FUN_100e9f80`)
- Observação: acessa `param_1 + 0x486c` e `param_1 + 0x4868`; estrutura muito semelhante a `FUN_100e98b0`.
- Provável função: variante de processamento de fluxo/buffer associado a um objeto.
- Sistema: runtime ou rede; não determinável com certeza.
