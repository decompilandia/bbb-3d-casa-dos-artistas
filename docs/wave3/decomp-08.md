# Relatório de análise — digest-08 (BBB3D)

Baseado exclusivamente no digest `docs/wave3/data/digest-08.txt` (12 funções). Inferências marcadas como prováveis/incertas; sem afirmações não verificáveis.

## 10031ab0 (size=2373)
- **Provável função:** processamento de estrutura baseada em ponteiros para `float` (possivelmente vértices/transformações/malha), com chamadas a várias rotinas da mesma faixa (`10032xxx`) e `10040f20`; inclui chamada recursiva a si mesma.
- **Sistema:** avatar/cena (manipulação de dados geométricos/transformações). Incerto se é animação ou cálculo de bounding box.

## 10031580 (size=1238)
- **Provável função:** cálculo/interpolação envolvendo vários `float` (stack com `fStack_*`) e chamadas a rotinas `10054xxx`, além de `10031070`/`10031a60`.
- **Sistema:** avatar (animação/transformação). Incerto; pode ser utilidade matemática associada a cena.

## 100310f0 (size=1168)
- **Provável função:** função de criação/inicialização que retorna `int *`, encadeando chamadas a `10031580`, `10031ab0`, `10032690`, `10032fd0`, `100419b0`, `10044c40`, `10046d50`; muitos ponteiros locais.
- **Sistema:** runtime/cena (factory/alocação de estrutura). Incerto.

## 1003050a (size=1079)
- **Provável função:** processamento com `double`/`float` e retorno `undefined1 *`; chama rotinas de baixo nível `1000xxxx` e `10030941`/`10030956`.
- **Sistema:** utilidade (possível conversão/formatação numérica). Incerto.

## 1002f8aa (size=872)
- **Provável função:** manipulação de arrays/buffers locais (`local_128`, `local_ac`, etc.) e chamada a `1002ef16` e `1007929c`; parâmetro `int *`.
- **Sistema:** runtime/GUI (processamento de buffer/evento). Incerto; sem strings para confirmar.

## 1002e505 (size=661)
- **Provável função:** operação sobre estrutura/lista ligada (`DAT_100fb0b0`, ponteiros `piVar*`), com chamadas a `1002eaca`, `1002e9aa`, `1002e9ee` e rotinas `10069xxx`.
- **Sistema:** runtime/rede (possível gerenciamento de conexões/listas). Incerto.

## 1002f002 (size=617)
- **Provável função:** geração/escrita de bytes de código (`0x53`, `0x55`, `0x8b`, chamadas a `1002f26b`) em buffer apontado por `param_1`.
- **Sistema:** runtime (geração dinâmica de código). 

## 1002f4cb (size=550)
- **Provável função:** variante da anterior, geração de bytes de código com casos por `param_3` (`0x10`/`0x18`) e chamadas a `1002f6f1` etc.
- **Sistema:** runtime (geração dinâmica de código).

## 1002ffe2 (size=483)
- **Provável função:** função de parsing/decodificação que retorna `int`, usa buffer `DAT_100d1424` quando ausente e chama `1002fc12`, `1002fd59`, `1002fee6`, `100301c5`, `10030250`, `100302f3`.
- **Sistema:** utilidade/runtime (decodificação). Incerto.

## 1002d6f9 (size=464)
- **Provável função:** operação de container dinâmico (reserva/inserção em array de `undefined4`, ponteiros em `param_1+4/+8/+c`).
- **Sistema:** utilidade (estrutura de dados).

## 1002d0fd (size=459)
- **Provável função:** processamento com `float` e chamada indireta via `DAT_100d1328`, além de `1002d2c8`, `1002d9b4`, `1001fd54`, `1007740e`.
- **Sistema:** cena/avatar (transformações). Incerto.

## 1002fd59 (size=397)
- **Provável função:** manipulação de bits/máscaras (`param_3 >> 9 & 1`) e tabelas locais (`local_7c`, `local_38`), retorna `uint`.
- **Sistema:** utilidade (bitmask/hash/codificação). Incerto.
