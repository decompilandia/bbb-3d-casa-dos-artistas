# Digest 15 — Análise de funções (Casa dos Artistas / Blitz3D)

Baseado apenas no digest `docs/wave4/data/digest-15.txt` (12 funções). Inferências são probabilísticas; sem strings no digest, sistemas indicados por padrões de assinatura/chamadas.

## Por função

### 1. `FUN_100a6d21` (size=1825)
- **Provável função:** parser/deserializador de um buffer de bytes (`byte *param_2`) com parâmetros de saída (`undefined4 *param_3`), usando buffer local de ~512 bytes e chamando auxiliares de leitura (`FUN_100a7462`, `FUN_100a7497`, `FUN_100a74c8`, `FUN_100a7500`, `FUN_100a750d`, `FUN_100a751d`) e recursão própria.
- **Sistema:** rede (leitura de pacote/mensagem) ou runtime (deserialização). Sem strings, mais provável processamento de dados binários recebidos.

### 2. `FUN_100a5790` (size=846)
- **Provável função:** rotina de manipulação intensiva de inteiros/flags (muitas variáveis `uint`), chamando `FUN_100a92bd`; possivelmente cálculo/hash ou transformação de bits.
- **Sistema:** utilidade/runtime.

### 3. `FUN_1009fff3` (size=809)
- **Provável função:** gerenciamento de heap/blocos de memória (parâmetros `uint *param_1`, `int param_2`; aritmética com `param_1[3]`, `param_1[4]`, blocos de tamanho 0x204), chamando `FUN_1009a1d0`.
- **Sistema:** runtime (alocador de memória).

### 4. `FUN_100a031c` (size=777)
- **Provável função:** alocação de memória alinhada (cálculo `(int)param_1 + 0x17U & 0xfffffff0`) usando tabela global `DAT_1016a47c`/`DAT_1016a478`; chama `FUN_100a0625` e `FUN_100a06d6`.
- **Sistema:** runtime (alocador).

### 5. `FUN_100a07d1` (size=758)
- **Provável função:** liberação/ajuste de bloco de memória (usa `param_2 + -4`, tamanho alinhado, índices por página `>> 0xf`, blocos 0x204), recursiva.
- **Sistema:** runtime (free/coalescência de heap).

### 6. `FUN_100a3122` (size=691)
- **Provável função:** configuração de estado/flags a partir de bits de `param_3` (testa bits 0x10, 2, 1) e escreve códigos de erro `0xc000008f`/`0xc0000093`/`0xc0000091` em `param_1`; chama `FUN_100a3844`, `FUN_100a3852`.
- **Sistema:** runtime (controle de exceções/flags de FPU ou estado de operação).

### 7. `FUN_100a430e` (size=647)
- **Provável função:** rotina de inicialização/terminação: chama `FUN_1009de63(0xc)`, zera globais `DAT_10116d48`, `DAT_10116d38`, `DAT_10133540`, consulta `FUN_1009a5a5(&DAT_10101bd4)` e `FUN_1009dec4(0xc)`; pode executar callback `DAT_10100158`/`DAT_10100140`.
- **Sistema:** runtime (bootstrap/teardown de subsistema).

### 8. `FUN_100a60b5` (size=581)
- **Provável função:** inicialização condicional (`if (DAT_101333a8 == 0)`) de ponteiros `PTR_DAT_1011466c`/`PTR_DAT_10114670`, chamando `FUN_1009a7ab`, `FUN_100a755f`, `FUN_100a92bd`, `FUN_100a93f5`.
- **Sistema:** rede ou runtime (init de ponteiros globais/sockets).

### 9. `FUN_100a33d5` (size=535)
- **Provável função:** operação com `double`/`float10` condicionada por flags de `param_1`/`param_3`, chamando `FUN_100a3884` e `FUN_100a3783`; retorna `bool`.
- **Sistema:** runtime (matemática/FPU).

### 10. `FUN_100a0dbf` (size=520)
- **Provável função:** busca/lookup em estrutura de blocos via `PTR_LOOP_10116970`, percorrendo ponteiros e comparando limites (`param_1 <= *piVar5` e `param_1 < piVar5[1]`); chama `FUN_100a0ac7`, `FUN_100a0fc7`.
- **Sistema:** runtime (gerenciador de memória/heap).

### 11. `FUN_100a2416` (size=518)
- **Provável função:** rotina matemática com floats de precisão estendida (`float10`), `ABS`, testes de bits de expoente/mantissa (0x7fff, 0x7fffffff), recursiva.
- **Sistema:** runtime (aritmética de ponto flutuante).

### 12. `FUN_100a66d6` (size=516)
- **Provável função:** chamada indireta a função em `DAT_10133684` com códigos 0x1002/0x1001 e buffer `local_7c[120]`, usando `FUN_100a6cc7`, `FUN_100a48b0`, `FUN_100a6b2a`, `FUN_100a6b49`, `FUN_100a9650`; atualiza `DAT_1013367c`.
- **Sistema:** runtime/GUI (interação com API externa/OS) ou rede (consulta de estado). Sem strings, incerto.

## Resumo por sistema
- Rede: `FUN_100a6d21`, possivelmente `FUN_100a60b5`.
- GUI: nenhum claramente (talvez `FUN_100a66d6`).
- Avatar: nenhum identificado no digest.
- Cena: nenhum identificado no digest.
- Runtime/utilidade: demais funções (alocador de memória, matemática, bootstrap).
