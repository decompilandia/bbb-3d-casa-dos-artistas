# Casa dos Artistas — digest-13 (12 funções)

Relatório baseado apenas no digest `docs/wave4/data/digest-13.txt`. Classificações são inferências, não verificadas.

## FUN_1009707e (size=2165)
- **Provável função:** rotina grande de inicialização/parse que chama `FUN_1008dcbd` (leitura de bytes) e `FUN_10099a6c`, manipulando flag em `unaff_EBP+0x14` e estado em `-0x44`; também invoca `FUN_10025aa0`, `FUN_1008f3aa`, `FUN_1008f484`. Possível validação/construção de estrutura a partir de dados.
- **Sistema:** runtime (parse/validação de dados).

## FUN_100978f3 (size=1451)
- **Provável função:** builder/parser que chama `FUN_1008dcbd` e helpers `FUN_10094720`/`FUN_10094737`, `FUN_10098070`/`FUN_100980ef`; inicializa campo `-4` conforme flag em `+0x14`.
- **Sistema:** runtime (construção de estrutura a partir de bytes).

## FUN_100961f0 (size=856)
- **Provável função:** aloca objeto de 0x10 bytes com vtable `PTR_FUN_101013b4`, inicializa campos e chama `FUN_10099362`; orquestra vários helpers (`FUN_1008cbab`, `FUN_1008cc47`, `FUN_1008d6c6`, `FUN_1008d932`, `FUN_10097056`, `FUN_10097e9e`, `FUN_10097ede`, `FUN_10098048`, `FUN_10098258`).
- **Sistema:** runtime (alocação/objeto; entidade específica indeterminada).

## FUN_10099c40 (size=664)
- **Provável função:** cópia de memória com sobreposição (memmove): quando destino está dentro da origem, copia de trás para frente em blocos de 4 bytes, tratando resto 0–3.
- **Sistema:** utilidade (memória).

## FUN_10095503 (size=460)
- **Provável função:** percorre array de `short` (`psVar10`) comparando valores (`sVar1` vs `sVar4`) em loop, usando helpers `FUN_100942cc` e `FUN_100957da`; provável processamento de sequência de shorts.
- **Sistema:** utilidade (manipulação de array/shorts).

## FUN_10097f11 (size=311)
- **Provável função:** parser de caractere/string com `Peek()` quando `pcVar2[4]=='\0'`, tratamento de sinal `'+'` em buffer local de 32 bytes, usando `FUN_1008fb2e` e `FUN_1008f3aa`.
- **Sistema:** runtime/utilidade (parse de texto).

## FUN_100966ec (size=302)
- **Provável função:** wrapper que chama `FUN_1009707e` e `FUN_1008fb2e`, setando bits de flag em `*puVar1` (bit 0 se parse ok, bit 2 se campo `-0x1c==0`); usa `FUN_1009934d`.
- **Sistema:** runtime (validação/flags de parse).

## FUN_100968a4 (size=298)
- **Provável função:** processa `double` em `+0x20`: se negativo, nega; chama `FUN_100978f3`; envolve conversão/normalização para estrutura.
- **Sistema:** runtime (conversão numérica/estrutura).

## FUN_100969ce (size=280)
- **Provável função:** chama `FUN_1008dcbd` e `FUN_100978f3`, manipula ponteiros/bytes (`byte *`), flags em `-4`/`iStack_30`; provável parse de bytes para estrutura.
- **Sistema:** runtime (parse de dados).

## FUN_10096c1f (size=277)
- **Provável função:** método `__thiscall` que invoca vtable `*param_1+0x14` para obter par de valores, e se `*param_8==0` chama `FUN_10097f11` (parser de caractere); coordena parse iterativo.
- **Sistema:** runtime (método de objeto/parse).

## FUN_10099021 (size=232)
- **Provável função:** conversão para minúsculas condicionada a tabela de locale (`DAT_101333a8`/`DAT_101333b8`); se sem locale, mapeia `A-Z` (0x41–0x5A) para `a-z` (+0x20).
- **Sistema:** utilidade (strings/case).

## FUN_10099230 (size=225)
- **Provável função:** conversão para maiúsculas condicionada a locale; se sem locale, mapeia `a-z` (0x61–0x7A) para `A-Z` (-0x20).
- **Sistema:** utilidade (strings/case).