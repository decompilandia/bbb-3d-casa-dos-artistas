# Decompilação wave3 — digest-19

Relatório baseado exclusivamente em `docs/wave3/data/digest-19.txt` (12 funções). Sem strings disponíveis; classificações são inferências a partir de assinaturas, parâmetros, variáveis locais e chamadas.

## FUN_10097c33 (0x10097c33, 5523 bytes)
- Assinatura: `void FUN_10097c33(int param_1)`
- Chamadas: FUN_100770a9, FUN_10079114, FUN_10088d06, FUN_10089ccd, FUN_10089cfd, FUN_10089da9, FUN_10089fa6, FUN_1008a162, FUN_1008a218, FUN_1008ce88
- Análise: função grande, muitas variáveis locais (ponteiros, bytes, ints, bools), sem strings. Chama várias rotinas do bloco 0x10088xxx/0x10089xxx e 0x1008ce88, além de 0x100770a9/0x10079114. Indica processamento interno complexo sobre estrutura apontada por `param_1`, possivelmente manipulação de estado/objeto.
- Provável função: processamento/transformação de estado de objeto (iteração/atualização interna).
- Sistema: runtime (ou avatar/cena, incerto).

## FUN_10099545 (0x10099545, 3222 bytes)
- Assinatura: `undefined4 FUN_10099545(int param_1, int *param_2)`
- Chamadas: FUN_10084310, FUN_1008a8f9, FUN_1008b0ab, FUN_10091ae1, FUN_10091bd9, FUN_10091c33, FUN_10092475, FUN_100924e5, FUN_1009250a, FUN_10092650
- Análise: buffers locais grandes (`local_1220[768]`, `local_620[256]`, `local_120[192]`), muitas variáveis. Padrão típico de parsing/deserialização com tabelas temporárias. Chama rotinas 0x10091xxx/0x10092xxx (parsing/validação) e 0x10084310/0x1008a8f9/0x1008b0ab.
- Provável função: leitura/parsing de dados estruturados em buffer (possivelmente pacote/mensagem).
- Sistema: rede (mais provável) ou runtime.

## FUN_1009ba27 (0x1009ba27, 2415 bytes)
- Assinatura: `undefined4 FUN_1009ba27(uint param_1, int param_2)`
- Chamadas: FUN_1008a8f9, FUN_1008b0ab, FUN_10091ae1, FUN_10091bd9, FUN_10091c33, FUN_10092475, FUN_100924e5, FUN_1009250a, FUN_10092650, FUN_100926e1
- Análise: buffer local `local_12c[256]` e alguns ints. Mesmo conjunto de rotinas de parsing das funções acima, com variação de parâmetros (uint/int). Indica outra etapa de decodificação/validação.
- Provável função: decodificação/validação de dados (variante por tipo/entrada).
- Sistema: rede (mais provável) ou runtime.

## FUN_10094ec0 (0x10094ec0, 2263 bytes)
- Assinatura: `void FUN_10094ec0(float *param_1, float *param_2, float *param_3, float *param_4, float *param_5)`
- Chamadas: FUN_10094ec0 (recursiva)
- Análise: opera exclusivamente em floats, escrevendo em `param_3` combinações de elementos de `param_5` (índices 0..0x1f) multiplicadas por fatores de `PTR_DAT_100ea6e4`. Padrão de transformação (butterfly/DCT/FFT ou conversão de coeficientes). Recursão sugere processamento recursivo de blocos.
- Provável função: transformação matemática de arrays de floats (DSP/FFT/DCT).
- Sistema: utilidade (ou áudio, incerto).

## FUN_1009aa20 (0x1009aa20, 2022 bytes)
- Assinatura: `void FUN_1009aa20(int param_1)`
- Chamadas: FUN_1008ce88, FUN_1008d9b6, FUN_1009a1db, FUN_1009a202, FUN_1009a3c4, FUN_1009a6f8, FUN_1009a8c3, FUN_1009a906, FUN_1009aa20 (recursiva)
- Análise: recursiva, usa globals (overlap warning), bytes/ushorts, chamadas dentro do bloco 0x1009axxx. Indica travessia/processamento recursivo de estrutura ligada a 0x1009axxx (possível árvore/lista de avatar ou cena).
- Provável função: travessia/atualização recursiva de estrutura de dados.
- Sistema: avatar ou cena (incerto).

## FUN_1009b282 (0x1009b282, 1605 bytes)
- Assinatura: `void FUN_1009b282(int param_1)`
- Chamadas: FUN_1009a1db, FUN_1009a202, FUN_1009a381, FUN_1009a3c4, FUN_1009a43b, FUN_1009a4e8, FUN_1009a5f0, FUN_1009a6f8, FUN_1009a8c3, FUN_1009a906
- Análise: acessa `param_1 + 0x114`, `+0x5c0`, byte em offset 0x4a5, chamadas do bloco 0x1009axxx. Processamento de estado/índice de objeto, sem recursão visível.
- Provável função: atualização de estado de objeto com base em índice/flag.
- Sistema: avatar ou cena (incerto).

## FUN_10090e70 (0x10090e70, 1296 bytes)
- Assinatura: `undefined4 FUN_10090e70(uint param_1, uint param_2, undefined4 param_3, int param_4, undefined4 param_5)`
- Chamadas: FUN_10084310, FUN_10090ce0, FUN_10090e20, FUN_10090e70 (recursiva), FUN_10091bd9, FUN_10091c33, FUN_10092475, FUN_1009250a, FUN_10092650, FUN_100926e1
- Análise: usa muitos parâmetros em stack (`in_stack_...`), chama rotinas de parsing 0x10091xxx/0x10092xxx e recursão. Indica processamento recursivo de dados com contexto em stack.
- Provável função: processamento recursivo de pacote/estrutura com contexto.
- Sistema: rede (mais provável) ou runtime.

## FUN_1009416c (0x1009416c, 1222 bytes)
- Assinatura: `undefined4 FUN_1009416c(int param_1, int *param_2, int *param_3, uint *param_4, undefined4 *param_5, uint *param_6, uint *param_7)`
- Chamadas: FUN_10076400, FUN_10091ae1, FUN_10091bd9, FUN_10092475, FUN_10092650, FUN_100926e1, FUN_100940ac, FUN_1009416c (recursiva)
- Análise: buffers locais `local_26c[260]`, `local_164[256]`, vários campos. Recursiva. Padrão de parsing/decodificação com múltiplos ponteiros de saída.
- Provável função: decodificação de dados com saída múltipla (recursiva).
- Sistema: rede (mais provável) ou runtime.

## FUN_100937c1 (0x100937c1, 1115 bytes)
- Assinatura: `undefined4 FUN_100937c1(int param_1, int *param_2, int *param_3, uint *param_4, int *param_5, undefined4 *param_6)`
- Chamadas: FUN_10076400, FUN_10091ae1, FUN_10091bd9, FUN_10091c33, FUN_10092475, FUN_10092650, FUN_100926e1, FUN_100937c1 (recursiva)
- Análise: buffers locais `local_28c[260]`, `local_188[65]`, `local_84[44]`. Recursiva. Similar a FUN_1009416c, outra variante de parsing.
- Provável função: decodificação de dados com saída múltipla (variante).
- Sistema: rede (mais provável) ou runtime.

## FUN_10090375 (0x10090375, 880 bytes)
- Assinatura: `void FUN_10090375(uint param_1, int *param_2, int *param_3)`
- Chamadas: FUN_10004d83, FUN_10090375 (recursiva)
- Análise: variáveis short*, short, uint. Processa shorts (amostras?) recursivamente. Chamada a FUN_10004d83. Pode ser processamento de áudio (PCM) ou índices.
- Provável função: processamento recursivo de dados curtos (shorts).
- Sistema: utilidade (ou áudio, incerto).

## FUN_1008f687 (0x1008f687, 853 bytes)
- Assinatura: `uint FUN_1008f687(void)`
- Chamadas: FUN_1008f0e3, FUN_1008f687 (recursiva), FUN_10091c33, FUN_10091e40, FUN_1009202a, FUN_1009fb3b, FUN_1009fc80, FUN_1009fcaf, FUN_1009fcdc
- Análise: inicializa campos de `PTR_DAT_100e885c` (0x4c/0x4d/0x4e, 0x34), chama rotinas 0x1009fcxx (inicialização de subsistema) e 0x10091xxx/0x10092xxx. Sem parâmetros. Indica inicialização/configuração de um subsistema global.
- Provável função: inicialização/configuração de subsistema global.
- Sistema: runtime (ou GUI, incerto).

## FUN_1008e47b (0x1008e47b, 840 bytes)
- Assinatura: `undefined4 FUN_1008e47b(undefined4 param_1, int param_2)`
- Chamadas: FUN_1008e47b (recursiva), FUN_1008f527, FUN_10094818, FUN_10094824, FUN_1009f1b0
- Análise: usa `PTR_DAT_100e885c`, double/float10, buffers. Processamento numérico com chamadas a 0x100948xx e 0x1009f1b0. Pode ser cálculo/interpolação.
- Provável função: cálculo numérico (float/double) sobre estado global.
- Sistema: utilidade (ou avatar/cena, incerto).

---

Observação: ausência de strings no digest limita identificação precisa; classificações são probabilísticas.
