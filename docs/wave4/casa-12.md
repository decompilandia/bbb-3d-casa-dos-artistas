# Digest 12 — Casa dos Artistas (Blitz3D) — análise heurística

Baseado exclusivamente em `docs/wave4/data/digest-12.txt` (nomes de chamadas, assinaturas e cabeçalhos). Classificações são prováveis.

## 1. `FUN_1009315b` (size=2222)
- **Provável função:** inicialização/alocação de estrutura grande (muitas variáveis locais, várias chamadas auxiliares, retorno de ponteiro `undefined1 *`).
- **Sistema:** runtime/utilidade (infraestrutura de objeto/buffer).
- **Observação:** chama `FUN_1009315b` recursivamente e `FUN_10093fdf`/`FUN_100942cc`; sem strings, sem evidência direta de rede/GUI.

## 2. `FUN_10093a09` (size=1486)
- **Provável função:** factory/construtor condicional (`if (*(char *)(unaff_EBP + 0x14) == '\0')`) que prepara estrutura e chama `FUN_1008dcbd`.
- **Sistema:** utilidade/runtime (alocação/parse de dados).

## 3. `FUN_10090249` (size=1362)
- **Provável função:** criação de objeto com `operator_new(0x18)` e inicialização condicional.
- **Sistema:** runtime/utilidade (gerenciamento de memória/objetos).

## 4. `FUN_1009235a` (size=975)
- **Provável função:** processamento de buffer/entrada com `FUN_10094cc1(...,0,1)` e leitura de caractere/short via `FUN_10090208(0x30)`.
- **Sistema:** utilidade/parser.

## 5. `FUN_1008e798` (size=917)
- **Provável função:** leitura/interpretação de stream com chamada virtual `(**(code **)(iVar1 + 8))()` e `FUN_1008f7a3`.
- **Sistema:** utilidade/runtime (I/O abstrato).

## 6. `FUN_10092729` (size=843)
- **Provável função:** parser de token/entrada (`Peek()`, verificação de `param_2 + 4/5`, chamadas `FUN_1008fae4`/`FUN_1008ff9a`).
- **Sistema:** utilidade/parser.

## 7. `FUN_1008eb2d` (size=748)
- **Provável função:** parser similar a `FUN_10092729`, com tratamento de `+` em `param_1`.
- **Sistema:** utilidade/parser.

## 8. `FUN_10092ad2` (size=741)
- **Provável função:** cópia/ajuste de faixa de buffer baseado em tamanho (`*(...+0x14)`, offsets `+0x20`/`+0x24`).
- **Sistema:** utilidade/buffer.

## 9. `FUN_1008ee19` (size=691)
- **Provável função:** variante de `FUN_10092ad2` (mesma estrutura de cálculo de tamanho e offsets).
- **Sistema:** utilidade/buffer.

## 10. `FUN_10092e11` (size=686)
- **Provável função:** parser de inteiro (sinais `+`/`-`, prefixo `0x`/`0X`).
- **Sistema:** utilidade/parser numérico.

## 11. `FUN_1008f0cc` (size=661)
- **Provável função:** parser de inteiro análogo a `FUN_10092e11`.
- **Sistema:** utilidade/parser numérico.

## 12. `FUN_1008f92b` (size=441)
- **Provável função:** contagem/iteração sobre string (`while (cVar2 != '\0')`, incremento de `*(int *)(unaff_EBP + 0x10)`).
- **Sistema:** utilidade/string.

## Resumo
Todas as 12 funções parecem infraestrutura de runtime/utilidade (parsers, buffers, alocação/objetos). Não há evidência no digest de rede, GUI, avatar ou cena específicos.
