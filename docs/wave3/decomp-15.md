# Análise de preservação — digest-15 (12 funções decompiladas do BBB3D)

Baseado apenas em `docs/wave3/data/digest-15.txt`. Sem strings disponíveis; classificações são inferências dos padrões de chamadas/assinatura.

## 1. `FUN_1007385a` (addr 0x1007385a, size 2165)
- **Provável função:** rotina grande de processamento/serialização que aloca estado e delega a helpers (`FUN_1006a596`, `FUN_1006bbca`, `FUN_1006bc41`, `FUN_1007622c`), retornando ponteiro `undefined1 *`.
- **Sistema:** runtime/utilidade (infraestrutura de dados; sem strings para confirmar domínio).

## 2. `FUN_100740cf` (addr 0x100740cf, size 1451)
- **Provável função:** rotina recursiva (chama a si mesma) que inicializa/valida estrutura via `FUN_1006a596` e helpers `FUN_10074824/8a3/8ba`, retornando `undefined4 *`.
- **Sistema:** runtime (controle de fluxo/estado).

## 3. `FUN_100729c9` (addr 0x100729c9, size 856)
- **Provável função:** construtor/alocador (usa `operator_new(0x10)`, vtable `PTR_FUN_100d2394`, `FUN_10075b2d`) com ramificação por flag de entrada.
- **Sistema:** runtime/C++ (gerenciamento de objetos).

## 4. `FUN_10076400` (addr 0x10076400, size 664)
- **Provável função:** cópia de memória reversa (memmove para trás) de blocos de 4 bytes, com tratamento de alinhamento e casos residuais.
- **Sistema:** utilidade.

## 5. `FUN_10076990` (addr 0x10076990, size 664)
- **Provável função:** cópia de memória reversa idêntica em estrutura a `FUN_10076400` (memmove para trás).
- **Sistema:** utilidade.

## 6. `FUN_100746ed` (addr 0x100746ed, size 311)
- **Provável função:** parser/leitor de caracteres: verifica resultado de `FUN_1006c2e3`, usa `Peek()` e trata sinal `'+'`, preenchendo buffer local de 32 bytes.
- **Sistema:** utilidade/runtime (parsing de entrada).

## 7. `FUN_10072ec5` (addr 0x10072ec5, size 302)
- **Provável função:** rotina que chama `FUN_1007385a` e ajusta bits de flags em `*puVar1` (bit 0/2) conforme `FUN_1006c2e3` e estado interno.
- **Sistema:** runtime (orquestração de estado).

## 8. `FUN_1007307d` (addr 0x1007307d, size 298)
- **Provável função:** tratamento de `double`: toma valor absoluto (nega se `< 0`) e delega a `FUN_100740cf`; manipula flags em `unaff_EBP`.
- **Sistema:** utilidade (matemática/numérica).

## 9. `FUN_100731a7` (addr 0x100731a7, size 280)
- **Provável função:** rotina que inicializa via `FUN_1006a596` e chama `FUN_100740cf`, com manipulação de ponteiros/bytes locais.
- **Sistema:** runtime.

## 10. `FUN_10073436` (addr 0x10073436, size 277)
- **Provável função:** método `__thiscall` que invoca vtable em `*param_1 + 0x14`, repassa parâmetros e avalia flags em `*param_8` (bit/char).
- **Sistema:** runtime/C++ (despacho virtual de objeto).

## 11. `FUN_100757ec` (addr 0x100757ec, size 232)
- **Provável função:** conversão para minúsculas ASCII: se `0x40 < param_1 < 0x5b`, retorna `param_1 + 0x20` (com caminho alternativo dependente de `param_2`/globais).
- **Sistema:** utilidade.

## 12. `FUN_100759fb` (addr 0x100759fb, size 225)
- **Provável função:** conversão para maiúsculas ASCII: se `0x60 < param_1 < 0x7b`, retorna `param_1 - 0x20` (com caminho alternativo dependente de `param_2`/globais).
- **Sistema:** utilidade.
