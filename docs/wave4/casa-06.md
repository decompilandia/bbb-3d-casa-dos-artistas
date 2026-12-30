# Casa dos Artistas — digest-06 (12 funções)

Relatório baseado exclusivamente em `docs/wave4/data/digest-06.txt`. Sem strings disponíveis; classificações são hipóteses de baixa/média confiança.

## 1. FUN_1005b7e0 (size=2700)
- Assinatura: `void FUN_1005b7e0(undefined4 param_1)`
- Chamadas: FUN_10001e54, FUN_10001fd0, FUN_1000c180, FUN_1000d0e0, FUN_10010520, FUN_10010960, FUN_10010990, FUN_10018e90, FUN_10018f20, FUN_10019cf0
- Observações: maior função do digest; muitas variáveis locais (incluindo float `fVar13`, ponteiros); sem recursão explícita nas calls listadas.
- Hipótese: rotina complexa de processamento/transformação de dados (possível montagem de estrutura ou atualização de estado), com múltiplas sub-rotinas auxiliares.
- Sistema provável: runtime/utilidade (confiança baixa).

## 2. FUN_10057560 (size=2301)
- Assinatura: `void FUN_10057560(int *param_1)`
- Chamadas: FUN_1000d0e0, FUN_10010520, FUN_10057560 (recursiva), FUN_10057e60, FUN_10058760, FUN_10058ac0, FUN_100591b0, FUN_10066d70, FUN_10067150, FUN_1006b800
- Observações: recebe ponteiro; muitas variáveis float/ponteiros para float; recursão; chamadas para módulo 1006xxxx (possível I/O/render).
- Hipótese: travessia/processamento de estrutura hierárquica com dados float (geometria/transformações), possivelmente atualização de nós.
- Sistema provável: cena/avatar (confiança média-baixa).

## 3. FUN_10055ba0 (size=1582)
- Assinatura: `undefined1 * FUN_10055ba0(undefined1 *param_1, float param_2)`
- Chamadas: FUN_10001b28, FUN_10001e54, FUN_10001fa4, FUN_10001fd0, FUN_100021fe, FUN_1000229a, FUN_1000310e, FUN_10004020, FUN_10004050, FUN_10004180
- Observações: retorna ponteiro; recebe buffer e float; muitas chamadas de utilitários 1000xxxx; variáveis double/char.
- Hipótese: formatação/conversão de valor float em string/buffer (auxiliar de texto).
- Sistema provável: GUI/utilidade (confiança média-baixa).

## 4. FUN_100580e0 (size=1412)
- Assinatura: `undefined1 * FUN_100580e0(int *param_1)`
- Chamadas: FUN_10001fd0, FUN_100021fe, FUN_1000d0e0, FUN_1000d150, FUN_10010400, FUN_10010520, FUN_1001b7a0, FUN_10057560, FUN_100580e0 (recursiva), FUN_10058910
- Observações: recursiva; chama FUN_10057560; retorna ponteiro; variáveis char/int/float.
- Hipótese: busca/travessia recursiva em estrutura (possivelmente árvore de cena) com processamento associado.
- Sistema provável: cena (confiança média-baixa).

## 5. FUN_1005b2b0 (size=1316)
- Assinatura: `void FUN_1005b2b0(void)`
- Chamadas: FUN_10001e54, FUN_10001fd0, FUN_1000c180, FUN_1000d0e0, FUN_1003a410, FUN_1005a5e0, FUN_1005a680, FUN_1005ad90, FUN_1005b2b0 (recursiva), FUN_1005c3f0
- Observações: sem parâmetros; recursiva; estrutura local com bytes/shorts/uints; chama FUN_1003a410 e 1005c3f0.
- Hipótese: rotina de atualização/loop de estado (possível processamento de pacotes/entradas) sem argumentos explícitos.
- Sistema provável: runtime/rede (confiança baixa).

## 6. FUN_10055480 (size=1293)
- Assinatura: `int FUN_10055480(int param_1, undefined4 param_2, undefined4 *param_3)`
- Chamadas: FUN_10001b28, FUN_10001f22, FUN_10053e90, FUN_10054f50, FUN_10055120, FUN_10055350, FUN_10055480 (recursiva), FUN_1008cc5c, FUN_100ab7e8, FUN_100ab94d
- Observações: recursiva; chama helpers do mesmo módulo; chamadas 1008/100ab (RTL/CRT); retorna int.
- Hipótese: processamento recursivo com retorno de status/código (possível parsing/validação).
- Sistema provável: utilidade/runtime (confiança baixa).

## 7. FUN_10057030 (size=1240)
- Assinatura: `void FUN_10057030(int *param_1)`
- Chamadas: FUN_1000d0e0, FUN_10010520, FUN_100156b0, FUN_10057030 (recursiva), FUN_10057510, FUN_10077ed0, FUN_10077ff0, FUN_10078190, FUN_10078280, FUN_10078370
- Observações: muitas variáveis float; recursiva; chamadas 1007xxxx (possível render/visual).
- Hipótese: atualização/render de objeto com transformações float (matrizes/vetores).
- Sistema provável: cena/avatar (confiança média-baixa).

## 8. FUN_1005a120 (size=1203)
- Assinatura: `undefined4 FUN_1005a120(void)`
- Chamadas: FUN_10001e54, FUN_10001fd0, FUN_1003a410, FUN_1005a120 (recursiva), FUN_1005a5e0, FUN_1005a680, FUN_1005a7b0, FUN_1005b2b0, FUN_1005c3d0
- Observações: sem parâmetros; retorna undefined4; chama outras rotinas do módulo 1005/1005b2b0; recursiva.
- Hipótese: orquestrador/loop de alto nível que invoca atualizações de estado.
- Sistema provável: runtime (confiança baixa).

## 9. FUN_10056bd0 (size=1105)
- Assinatura: `int * FUN_10056bd0(void)`
- Chamadas: FUN_10001fd0, FUN_100021fe, FUN_10056bd0 (recursiva), FUN_10057030, FUN_10057560, FUN_100580e0, FUN_10058a10, FUN_10068140, FUN_100699c0, FUN_1006b2d0
- Observações: retorna ponteiro; sem parâmetros; chama várias rotinas de cena/processamento (10057030, 10057560, 100580e0) e 1006xxxx.
- Hipótese: fábrica/obtenção de estrutura (alocação/inicialização) retornando ponteiro.
- Sistema provável: runtime/cena (confiança baixa).

## 10. FUN_10058d30 (size=1061)
- Assinatura: `void __thiscall FUN_10058d30(int param_1, undefined4 *param_2, int *param_3)`
- Chamadas: FUN_10058d30 (recursiva), FUN_10059730, FUN_1008cbab, FUN_1008cc47, FUN_1008cc5c
- Observações: método de classe (__thiscall); manipula param_3 como lista/ponteiro; compara com DAT_1012bde8; recursiva.
- Hipótese: iteração/atualização em coleção/contêiner (possível lista de objetos).
- Sistema provável: utilidade/runtime (confiança média-baixa).

## 11. FUN_100530c0 (size=1017)
- Assinatura: `void __thiscall FUN_100530c0(int param_1, undefined4 *param_2, int *param_3)`
- Chamadas: FUN_100530c0 (recursiva), FUN_10053910, FUN_1008cbab, FUN_1008cc47, FUN_1008cc5c
- Observações: método de classe; estrutura análoga a FUN_10058d30, mas compara com DAT_1012bd5c.
- Hipótese: iteração/atualização em outra coleção/contêiner.
- Sistema provável: utilidade/runtime (confiança média-baixa).

## 12. FUN_1005a7b0 (size=965)
- Assinatura: `void FUN_1005a7b0(void)`
- Chamadas: FUN_10001fd0, FUN_10010990, FUN_100111b0, FUN_1001a800, FUN_1001b7a0, FUN_1003a410, FUN_1005a5e0, FUN_1005a680, FUN_1005a7b0 (recursiva), FUN_1005abe0
- Observações: sem parâmetros; recursiva; chama 1001xxxx e 1003a410/1005abe0.
- Hipótese: rotina auxiliar de processamento (possível tratamento de mensagens/pacotes) sem argumentos explícitos.
- Sistema provável: rede/runtime (confiança baixa).
