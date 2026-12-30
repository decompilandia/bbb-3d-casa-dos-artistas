# Digest 07 — análise de 12 funções (Casa dos Artistas / Blitz3D)

Baseado exclusivamente em `docs/wave4/data/digest-07.txt`. Hipóteses marcadas como "provável"; sem afirmações não verificáveis.

## FUN_10061170 (size=3386)
- Assinatura: `void __thiscall FUN_10061170(int param_1, int param_2)`; muitas variáveis locais float/ponteiros.
- Chamadas: `FUN_1000c180`, `FUN_1000d0e0`, `FUN_1000d150`, `FUN_1000d6d0`, `FUN_10010520`, `FUN_10010960`, `FUN_10018e90`, `FUN_10018ec0`, `FUN_10018ee0`, `FUN_1005c310`.
- Provável: rotina grande de atualização/posicionamento envolvendo floats (locais `local_204/200/1fc`) e ponteiros; possivelmente atualiza estado de avatar/cena (transformações/posições).
- Sistema: avatar/cena.

## FUN_1005f5c0 (size=2096)
- Assinatura: `int * FUN_1005f5c0(int param_1)`; muitos ponteiros locais e chamada recursiva.
- Chamadas: `FUN_1000d0e0`, `FUN_1003a410`, `FUN_1005f280`, `FUN_1005f5c0` (self), `FUN_1005fdf0`, `FUN_1005fe70`, `FUN_100601c0`, `FUN_10063640`, `FUN_10068140`, `FUN_100699c0`.
- Provável: processamento/iteração recursiva de uma estrutura de dados (retorna ponteiro), possivelmente carregamento/parse ou despacho de mensagens; envolve outras rotinas do mesmo módulo.
- Sistema: runtime/rede (a classificar com mais contexto; digest não dá strings).

## FUN_10065080 (size=1549)
- Assinatura: `int * __thiscall FUN_10065080(int *param_1, undefined1 *param_2, uint param_3, int param_4, int param_5, int param_6, uint param_7)`.
- Chamadas: `FUN_10001b28`, `FUN_10001e54`, `FUN_10001fd0`, `FUN_10004180`, `FUN_1001b7a0`, `FUN_10045a10`, `FUN_10045a20`, `FUN_100466d0`, `FUN_100476e0`, `FUN_10047ac0`.
- Provável: construtor/inicializador de objeto/container com parâmetros de tamanho/capacidade; manipula memória e estruturas auxiliares.
- Sistema: utilidade/runtime.

## FUN_10062a90 (size=1373)
- Assinatura: `void FUN_10062a90(undefined4 param_1, int param_2)`.
- Chamadas: `FUN_1000d0e0`, `FUN_1000d100`, `FUN_1000d150`, `FUN_10010400`, `FUN_10010520`, `FUN_10010960`, `FUN_10011150`, `FUN_1003a3f0`, `FUN_10041f60`, `FUN_100423f0`.
- Provável: rotina de processamento com arrays locais (`local_28c`, `local_2a4`, `local_298`) e vários helpers de baixo nível; possivelmente atualização de cena/objeto.
- Sistema: cena (ou avatar).

## FUN_1005d460 (size=1112)
- Assinatura: `void __thiscall FUN_1005d460(int param_1, undefined4 *param_2, int *param_3)`.
- Chamadas: `FUN_1005d460` (self), `FUN_1005e6f0`, `FUN_10067150`, `FUN_1008cbab`, `FUN_1008cc47`, `FUN_1008cc5c`.
- Provável: função com tratamento de exceções (`ExceptionList`) e chamada recursiva; possivelmente operação sobre container/coleção (inserção/iteração) com rollback.
- Sistema: utilidade.

## FUN_10065690 (size=1102)
- Assinatura: `undefined4 * __thiscall FUN_10065690(undefined4 *param_1, undefined1 *param_2, uint param_3, int param_4, int param_5, int param_6, int param_7)`.
- Chamadas: `FUN_10001e54`, `FUN_10023780`, `FUN_1003a3f0`, `FUN_10045a10`, `FUN_10045a20`, `FUN_100466d0`, `FUN_100476e0`, `FUN_10047ac0`, `FUN_10047bf0`, `FUN_10047dd0`.
- Provável: construtor/fábrica de objeto complexo com vários parâmetros; aloca/inicializa estruturas.
- Sistema: utilidade/runtime.

## FUN_1005db70 (size=1017)
- Assinatura: `void __thiscall FUN_1005db70(int param_1, undefined4 *param_2, int *param_3)`.
- Chamadas: `FUN_1005db70` (self), `FUN_1005e830`, `FUN_1008cbab`, `FUN_1008cc47`, `FUN_1008cc5c`.
- Provável: operação recursiva sobre container/iterador (possível erase/remove) com tratamento de exceções.
- Sistema: utilidade.

## FUN_10066470 (size=1017)
- Assinatura: `void __thiscall FUN_10066470(int param_1, undefined4 *param_2, int *param_3)`.
- Chamadas: `FUN_10066420`, `FUN_10066470` (self), `FUN_1008cbab`, `FUN_1008cc47`, `FUN_1008cc5c`.
- Provável: similar a `FUN_1005db70` mas para outra estrutura/container; operação recursiva com exceções.
- Sistema: utilidade.

## FUN_10062700 (size=903)
- Assinatura: `void FUN_10062700(int param_1)`.
- Chamadas: `FUN_10023780`, `FUN_1003a410`, `FUN_10042e20`, `FUN_100432c0`, `FUN_10060620`, `FUN_10062700` (self), `FUN_10062a90`, `FUN_10063640`, `FUN_100637e0`, `FUN_10063830`; múltiplas `FUN_10081660` com globals.
- Provável: rotina de cleanup/liberação de recursos (chamadas repetidas a `FUN_10081660` com pares de globals) e iteração recursiva; possivelmente destruição de cena/objetos.
- Sistema: runtime/cena.

## FUN_10060b60 (size=881)
- Assinatura: `uint FUN_10060b60(float *param_1, undefined4 param_2, int *param_3, float *param_4, int param_5, int param_6)`.
- Chamadas: `FUN_1000d0e0`, `FUN_1000d6d0`, `FUN_10010520`, `FUN_10010960`, `FUN_10010990`, `FUN_10011150`, `FUN_10060b60` (self), `FUN_10068b00`, `FUN_10068b10`, `FUN_1007b2e0`.
- Provável: cálculo envolvendo floats (posições/distâncias) e recursão; possivelmente colisão/raycast/posicionamento de avatar.
- Sistema: avatar/cena.

## FUN_1005fe70 (size=834)
- Assinatura: `uint FUN_1005fe70(void)`; muitos floats locais; globals com overlap.
- Chamadas: `FUN_1005fe70` (self), `FUN_10078d00`, `FUN_1009c946`, `FUN_1009cac9`.
- Provável: rotina de cálculo/estado global (possivelmente tempo/aleatório/render) com recursão e chamadas a helpers matemáticos.
- Sistema: runtime (possivelmente rede? sem strings não é possível confirmar).

## FUN_100646f0 (size=755)
- Assinatura: `void __thiscall FUN_100646f0(int param_1, void *param_2, uint param_3, int param_4)`.
- Chamadas: `FUN_10001e54`, `FUN_10064520`, `FUN_100646f0` (self), `FUN_100649f0`, `FUN_1008cc5c`.
- Provável: operação de inserção/movimentação em container (blocos de 0x14 bytes) com tratamento de exceções; padrão de vector insert.
- Sistema: utilidade.
