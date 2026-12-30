# Casa dos Artistas (Blitz3D) — Digest 03: análise de 12 funções

Base: `docs/wave4/data/digest-03.txt`. Apenas informações presentes no digest (assinaturas, chamadas, padrões do cabeçalho). Sem strings disponíveis em todas as entradas.

## 1) `0x1003b050` (size=1939)
- **Provável função:** dispatch/encaminhamento condicional. Checa a flag global `DAT_1012baae`; se não for zero, chama o ponteiro de função global `DAT_1010031c(param_2, param_3, param_4, param_5)` e repassa os argumentos. Também se chama recursivamente e invoca `FUN_1003acf0`, `FUN_100474e0`, `FUN_100475a0`, `FUN_10047e50`, `FUN_10047e60` e `FUN_10051790/7b0/7d0/7f0`.
- **Sistema:** incerto; padrão de indireção/forwarding sugere runtime/utilidade (possível camada de chamada condicional), sem evidência de rede/GUI/avatar/cena específica.

## 2) `0x1003ddc0` (size=1829)
- **Provável função:** manipulação de string/buffer. Retorna `char*`, recebe `char* param_1` e `param_2`; usa rotinas auxiliares de baixo nível (`FUN_10001b28`, `FUN_10001e54`, `FUN_10001fd0`, `FUN_100021fe`, `FUN_1000229a`, `FUN_1000322d`, `FUN_10004020`, `FUN_1001bcc0`) e se chama recursivamente.
- **Sistema:** utilidade (strings/buffers).

## 3) `0x10038f30` (size=1781)
- **Provável função:** operação sobre coleção/tabela indexada. Recebe `int param_1, uint param_2, uint param_3`; chama rotinas auxiliares (`FUN_10001e54`, `FUN_10001fd0`, `FUN_100021fe`, `FUN_10007210`, `FUN_10008d30`, `FUN_1001b7a0`), se chama recursivamente e invoca `FUN_10039630`, `FUN_10039650`, `FUN_100398b0`.
- **Sistema:** incerto; padrão genérico de runtime/utilidade (possível gerenciamento de recursos/estruturas), sem evidência direta de rede/GUI/avatar/cena.

## 4) `0x10033e10` (size=1017)
- **Provável função:** iterador/avanço em coleção. `__thiscall` com `param_2` (ponteiro de dados) e `param_3` (ponteiro para estrutura de iteração). Lê `piVar9 = *param_3` e `piVar5 = param_3 + 2`; se `piVar9 == DAT_1012b988`, usa `*piVar5`. Chama `FUN_100355c0` e rotinas CRT-like `FUN_1008cbab/c47/c5c`; se chama recursivamente.
- **Sistema:** runtime/utilidade (iteração de coleção).

## 5) `0x100344c0` (size=1017)
- **Provável função:** iterador/avanço em outra coleção. Mesmo padrão de `0x10033e10`, mas compara com `DAT_1012b990` e chama `FUN_10035670`.
- **Sistema:** runtime/utilidade (iteração de coleção).

## 6) `0x10034bd0` (size=1017)
- **Provável função:** iterador/avanço em outra coleção. Mesmo padrão, compara com `DAT_1012b998` e chama `FUN_100356f0`.
- **Sistema:** runtime/utilidade (iteração de coleção).

## 7) `0x10036c10` (size=1017)
- **Provável função:** iterador/avanço em outra coleção. Mesmo padrão, compara com `DAT_1012b9b4` e chama `FUN_10037480`.
- **Sistema:** runtime/utilidade (iteração de coleção).

## 8) `0x1003c0c0` (size=968)
- **Provável função:** validação/parse de buffer. Retorna `bool`, recebe `undefined1* param_1`; usa `FUN_10001b28`, `FUN_10001e54`, `FUN_10001f22`, `FUN_10001fa4`, `FUN_10001fd0`, se chama recursivamente e `FUN_1008cc5c`.
- **Sistema:** utilidade (validação de dados/buffer).

## 9) `0x10032450` (size=889)
- **Provável função:** transformação/processamento de um valor `uint`. Recebe `uint param_1` e usa vários buffers locais de 16 bytes; chama `FUN_10001fd0`, `FUN_10004050`, `FUN_10004180`, `FUN_100045d0`, `FUN_100047a0`, `FUN_10055ab0`, se chama recursivamente e `FUN_1008cc5c`.
- **Sistema:** incerto; padrão sugere utilidade/runtime (possível codificação/conversão), sem evidência direta de rede/GUI/avatar/cena.

## 10) `0x1003a0c0` (size=808)
- **Provável função:** fábrica/alocação de objeto. Sem parâmetros, retorna `int**`; chama `FUN_10001fd0`, `FUN_10008d30`, `FUN_10023780`, `FUN_10060620`, `FUN_100aa380`, se chama recursivamente e `FUN_1008cc5c`.
- **Sistema:** runtime/utilidade (alocação/criação de estrutura), sem evidência direta de avatar/cena.

## 11) `0x1003cf00` (size=691)
- **Provável função:** operação em container/índice. `__thiscall` recebe `int* param_1` (this), `int param_2`, `int param_3`, `undefined4 param_4`, `int param_5`, `uint param_6`; chama `FUN_1003c970`, `FUN_1003cd70`, `FUN_10051850`, `FUN_100518a0`, se chama recursivamente.
- **Sistema:** runtime/utilidade (manipulação de container/índice).

## 12) `0x10039e30` (size=653)
- **Provável função:** fábrica/alocação de objeto. Sem parâmetros, retorna `undefined*`; chama `FUN_10001fd0`, `FUN_1000229a`, `FUN_10008d30`, `FUN_100aa380`, se chama recursivamente e `FUN_1008cc5c`.
- **Sistema:** runtime/utilidade (alocação/criação de estrutura).
