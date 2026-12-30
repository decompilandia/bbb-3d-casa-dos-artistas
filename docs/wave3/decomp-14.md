# Wave 3 — Decompilação 14 (digest-14)

Baseado apenas em `docs/wave3/data/digest-14.txt`. Sem strings disponíveis; inferências limitadas às assinaturas, chamadas e cabeçalhos.

## 1006f969 (size=2222)
- Provável função: rotina grande e recursiva (chama a si mesma) com muitas variáveis locais/shorts; coordena várias sub-rotinas (FUN_1006a596, FUN_1006bbca, FUN_1006c9bd, FUN_100707ed, FUN_10015fce, FUN_1000644c e helpers de baixo nível). Possível avaliação/processamento de estrutura complexa ou despacho de operações.
- Sistema: runtime.

## 10070217 (size=1486)
- Provável função: rotina que inicializa estado (FUN_1007622c) e, conforme flag em `ebp+0x14`, chama FUN_1006a596 e várias sub-rotinas (FUN_1006bbca, FUN_1006c9bd, FUN_1006eb2c, FUN_10070b77, FUN_10070cef, FUN_10070e35, FUN_10015fce). Pode ser processamento/avaliação condicional de dados.
- Sistema: runtime.

## 1006c9fe (size=1362)
- Provável função: construtor/alocador de objeto (operator_new(0x18)) com inicialização via FUN_100694b4/FUN_10069550/FUN_1006a20b/FUN_1006c6fb e finalização/auxiliares FUN_1006eaec/FUN_1006f8e4/FUN_1006f941/FUN_1007087c/FUN_100174f0. Cria estrutura de 24 bytes.
- Sistema: cena/avatar (alocação de objeto; incerto entre cena e avatar).

## 1006eb7f (size=975)
- Provável função: rotina que obtém recurso via FUN_1007149a(...,0,1), usa FUN_1006c9bd(0x30) (bloco de 48 bytes) e helpers FUN_1006c74f/FUN_10070ad3/FUN_10070b60; processa dados de entrada em `ebp+0x18`.
- Sistema: utilidade (manipulação de buffer/stream).

## 1006b001 (size=917)
- Provável função: rotina que obtém recurso via FUN_1006c01c(...,0,1), chama FUN_100748a3 e helpers FUN_1006bc41/FUN_1006c2e3; processa dados em `ebp+0x18` e `ebp+0xc`.
- Sistema: utilidade (manipulação de buffer/stream).

## 1006ef4e (size=843)
- Provável função: parser de stream com `Peek()`; usa FUN_1006c9bd(0x30), FUN_1007149a(param_4,0,1), FUN_10071fb3(param_3), FUN_1006c299, FUN_1006c74f, FUN_10070ad3. Lê/valida bytes conforme param_2.
- Sistema: utilidade.

## 1006b396 (size=748)
- Provável função: parser de stream com `Peek()`; obtém recurso via FUN_1006c01c(param_4,0,1), valida via FUN_1006c2e3(param_3); trata sinal '+' em param_1. Lê/valida bytes conforme param_2.
- Sistema: utilidade.

## 1006f2f7 (size=741)
- Provável função: cópia/limitação de buffer: calcula quantidade restante a partir de tamanho em `*(ebp+0x14)+0x14`, offsets `ebp+0x20` e `ebp+0x24`; usa FUN_1006a596/FUN_1006c9bd/FUN_1006eb2c/FUN_1007149a e FUN_10015fce. Operação de MaxCount.
- Sistema: utilidade.

## 1006b682 (size=691)
- Provável função: variante da cópia/limitação de buffer de 1006f2f7, usando FUN_1006c01c em vez de FUN_1007149a; mesma lógica de offsets/tamanho.
- Sistema: utilidade.

## 1006f636 (size=686)
- Provável função: conversão de string para número: trata sinal '+'/'-', prefixo '0x'/'0X' (hexadecimal) e dígitos; retorna ponteiro (undefined4*). Função estilo strtol/atoi.
- Sistema: utilidade.

## 1006b935 (size=661)
- Provável função: variante da conversão de string para número (1006f636), usando FUN_1006c01c; trata sinal e prefixo hexadecimal.
- Sistema: utilidade.

## 10071cdc (size=460)
- Provável função: processamento de sequência de shorts (wide string): loop `while (*ps != 0)` comparando valores; usa helpers FUN_10001fab/FUN_10001fd7/FUN_1000644c/FUN_10070ad3/FUN_10071fb3. Possível transformação/validação de texto.
- Sistema: utilidade.
