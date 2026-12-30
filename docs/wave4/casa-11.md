# Digest 11 — Análise por função (Casa dos Artistas / Blitz3D)

Baseado exclusivamente em `docs/wave4/data/digest-11.txt` (12 funções, sem strings disponíveis).

## 1008d452 (size=628)
- Provável função: alocação/inicialização de estrutura (operator_new(0x18)) com chamadas encadeadas de init (FUN_1008cbab, FUN_1008cc47, FUN_1008d399, FUN_1008d6c6, FUN_1008d6f6, FUN_1008d932, FUN_1008f361); trata flag em `unaff_EBP+0xc & 2`.
- Sistema: runtime/utilidade (factory/constructor de objeto).

## 1008db13 (size=426)
- Provável função: checa flag `0x4000` em `iVar1+0xc`; se não setada, prepara buffer/objeto via FUN_1009dd1d e FUN_1008dcbd/FUN_1008e798; envolve FUN_1008f7a3.
- Sistema: runtime (processamento condicional de dados/objeto).

## 1008e2be (size=424)
- Provável função: obtém dado via FUN_1008dcbd, chama FUN_1008f7a3(uVar4,0,1), FUN_10001fd0(0), FUN_100930bf/FUN_10094720; copia byte em `iVar6+0xd`.
- Sistema: runtime/cena (inicialização/configuração de recurso).

## 1008beb5 (size=385)
- Provável função: incrementa contador `DAT_10113574` (init lazy) e registra ponteiro/tabela via FUN_1008c25e(&PTR_DAT_10114018), com FUN_1008c079/FUN_1008c197.
- Sistema: runtime (registro de classe/tabela).

## 1008b933 (size=383)
- Provável função: incrementa contador `DAT_1011343c` (init lazy) e registra via FUN_1002b930(&PTR_DAT_10114018).
- Sistema: runtime (registro de classe/tabela).

## 1008c4c5 (size=328)
- Provável função: __thiscall; se param_2==-1 retorna 0; opera buffers em param_1+0x20/+0x30; chama FUN_1008ca9a para escrever short; retorna param_2 & 0xffff ou 0xffff.
- Sistema: utilidade/runtime (inserção em fila/buffer de IDs).

## 1008c6f2 (size=286)
- Provável função: __fastcall; consulta buffers em param_1+0x1c/+0x2c/+0x50; chama FUN_1009cfbe; retorna short (-1 em falha).
- Sistema: utilidade/runtime (obtenção/remoção de próximo item).

## 1008d81c (size=278)
- Provável função: constructor __fastcall que copia campos de struct (offsets +0xc,+0x10,+0x14,+0x18) para objeto param_1 e chama FUN_1008d452, FUN_1008d9e5/FUN_1008da9e, FUN_1008ffc8, FUN_1002c9e0.
- Sistema: runtime/cena (wrapper/clone de objeto).

## 1008e1c8 (size=246)
- Provável função: loop `while(true)` com FUN_1009dd1d/FUN_1008dcbd/FUN_1008e798/FUN_1009dc93, mais FUN_1008f3aa/FUN_1008fb2e; parsing iterativo.
- Sistema: runtime (leitura/parsing de stream ou pacote).

## 1008dcda (size=204)
- Provável função: prepara via FUN_1009dd1d, chama FUN_1008e798/FUN_1008fb2e/FUN_1009dc93; processa bloco com flag em iVar8+0xc.
- Sistema: runtime (parsing de bloco de dados).

## 1008d12d (size=202)
- Provável função: inicialização lazy de singleton em `DAT_10133194` (operator_new(0x28) + FUN_1008d241) se for 0; chama FUN_1008cbab/FUN_1008cc47.
- Sistema: runtime (singleton de subsistema).

## 1008e612 (size=202)
- Provável função: formata texto via FUN_1009dd2f em buffer local_50 e escreve com std::ostreambuf_iterator; manipula param_4+0x14/+0xc.
- Sistema: GUI/utilidade (formatação/escrita de texto em stream).
