# Relatório — digest-10 (Casa dos Artistas / Blitz3D)

Fonte: `docs/wave4/data/digest-10.txt` (12 funções). Observação: o digest não contém strings literais, portanto as classificações abaixo são inferências a partir de assinaturas, tipos e chamadas; não há evidência textual direta de nomes de sistemas.

## 1007fc70 (size=3083)
- Assinatura: `undefined4 * __thiscall FUN_1007fc70(undefined4 *param_1, int param_2)`; retorna ponteiro, muitas variáveis `float`/`short`/`int*`.
- Chamadas: `FUN_1000c180`, `FUN_1000d0e0`, `FUN_10023780`, `FUN_10025aa0`, `FUN_1002a590`, `FUN_1002a9a0`, `FUN_1002b350`, `FUN_1002b420`, `FUN_1002bb30`, `FUN_1002c5f0`.
- Provável função: inicialização/construção de um objeto com muitos campos numéricos (floats/shorts), possivelmente montagem de geometria/atributos de um elemento visual.
- Sistema: cena (ou avatar, se o objeto for um personagem); sem strings não dá para distinguir com segurança.

## 10089630 (size=2614)
- Assinatura: `void __thiscall FUN_10089630(int *param_1, undefined4 param_2, int param_3)`.
- Chamadas: `FUN_1000d0e0`, `FUN_10010400`, `FUN_10010520`, `FUN_10023780`, `FUN_10049410`, `FUN_10049570`, `FUN_10053b90`, `FUN_10053bb0`, `FUN_10060620`, `FUN_10068b40`.
- Provável função: rotina de atualização/processamento de um componente com várias sub-rotinas auxiliares; mistura de utilitários e possíveis operações de interface/estado.
- Sistema: GUI ou runtime (ambíguo); não confirmável apenas pelo digest.

## 10083f80 (size=1761)
- Assinatura: `void FUN_10083f80(uint *param_1, int param_2, char param_3, char param_4, undefined4 param_5)`.
- Chamadas incluem ela mesma (`FUN_10083f80`) e `FUN_10084670`, `FUN_10086000`, `FUN_10086350`, `FUN_10086650`, `FUN_10086940`, `FUN_1006d600`, `FUN_1006d930`, `FUN_1008cc5c`.
- Provável função: travessia/recursão sobre estrutura de dados (vários `uint`), com flags (`char`), provavelmente processamento de coleção/árvore.
- Sistema: runtime/utilidade.

## 10088600 (size=1539)
- Assinatura: `void __thiscall FUN_10088600(int param_1, int *param_2)`; muitas variáveis `float`.
- Chamadas: `FUN_10063640`, `FUN_10086940`, ela mesma (`FUN_10088600`), `FUN_1008b3b0`.
- Provável função: cálculo geométrico com floats e recursão, possivelmente atualização de transformação/posicionamento.
- Sistema: cena (ou avatar).

## 1007e220 (size=1475)
- Assinatura: `undefined4 __thiscall FUN_1007e220(int param_1, int param_2, int param_3)`; variáveis `float`, `bool`.
- Chamadas: `FUN_10010520`, `FUN_10010960`, `FUN_10010990`, `FUN_10011170`, `FUN_1006c160`, ela mesma (`FUN_1007e220`), `FUN_1007e7f0`, `FUN_10099434`.
- Provável função: teste/decisão com recursão e checagens booleanas, possivelmente colisão/visibilidade/validação.
- Sistema: cena (ou runtime).

## 10088c10 (size=1349)
- Assinatura: `void __thiscall FUN_10088c10(int *param_1, int *param_2)`; usa `undefined2`/`short*` e recursão.
- Chamadas: `FUN_10088600`, ela mesma (`FUN_10088c10`).
- Provável função: manipulação de estrutura com elementos curtos/índices, recursiva, possivelmente traversão de lista/árvore ligada a geometria.
- Sistema: runtime/utilidade (possivelmente cena).

## 1007e7f0 (size=1257)
- Assinatura: `uint FUN_1007e7f0(float *param_1, float *param_2)`; muitos floats e `float10`.
- Chamadas: `FUN_1000c180`, `FUN_1000d0e0`, `FUN_1000d6d0`, `FUN_10010960`, `FUN_10018e90`, `FUN_10018ec0`, `FUN_10018ee0`, `FUN_1005c310`, `FUN_1007c570`, ela mesma.
- Provável função: cálculo numérico/geométrico entre dois vetores/pontos, retornando status (`uint`).
- Sistema: cena (ou avatar).

## 1008ac70 (size=1213)
- Assinatura: `byte __thiscall FUN_1008ac70(int *param_1, float *param_2, float param_3, undefined4 param_4, undefined4 param_5)`.
- Chamadas: `FUN_1000d0e0`, `FUN_1000d6d0`, `FUN_10010400`, `FUN_10010520`, `FUN_10010960`, `FUN_10010990`, `FUN_10011150`, `FUN_100111b0`, `FUN_1006c160`, `FUN_10087e00`.
- Provável função: teste/consulta que retorna byte, usando floats e parâmetros de limiar/distância; possivelmente verificação de alcance/visibilidade.
- Sistema: cena (ou avatar).

## 1008a7e0 (size=1156)
- Assinatura: `byte __thiscall FUN_1008a7e0(int param_1, undefined4 param_2, undefined4 param_3, undefined4 param_4, int param_5, int param_6, int param_7, short *param_8, short *param_9, float *param_10)`.
- Chamadas: `FUN_10010520`, `FUN_10010960`, `FUN_10010990`, `FUN_1003bf70`, `FUN_1007b4b0`, `FUN_1007db00`, `FUN_1008a070`, ela mesma.
- Provável função: operação com muitos parâmetros (incluindo ponteiros curtos e float), retornando byte; possivelmente seleção/renderização/validação de elemento.
- Sistema: GUI ou cena (ambíguo).

## 10083b20 (size=1072)
- Assinatura: `undefined4 * FUN_10083b20(int param_1)`; muitos ponteiros locais (`int*`, `undefined4*`, `float*`).
- Chamadas: `FUN_10063640`, `FUN_1007e080`, ela mesma, `FUN_10083f50`, `FUN_10083f80`, `FUN_10084930`, `FUN_10085ed0`, `FUN_10086290`, `FUN_10086690`, `FUN_100868d0`.
- Provável função: construção/alocação de estrutura complexa com recursão e múltiplas sub-rotinas; provável parser/loader de dados.
- Sistema: runtime/utilidade (possivelmente cena).

## 1007f340 (size=1017)
- Assinatura: `void __thiscall FUN_1007f340(int param_1, undefined4 *param_2, int *param_3)`; manipula listas (`param_3 + 2`, comparação com `DAT_101328d4`).
- Chamadas: `FUN_1007f2f0`, ela mesma, `FUN_1008cbab`, `FUN_1008cc47`, `FUN_1008cc5c`.
- Provável função: iteração/manipulação de lista encadeada/estrutura de nós (avanço de ponteiros), possivelmente remoção/inserção.
- Sistema: runtime/utilidade.

## 10081ee0 (size=1017)
- Assinatura: `void __thiscall FUN_10081ee0(int param_1, undefined4 *param_2, int *param_3)`; estrutura análoga a `1007f340`, comparação com `DAT_10132900`.
- Chamadas: `FUN_100827b0`, ela mesma, `FUN_1008cbab`, `FUN_1008cc47`, `FUN_1008cc5c`.
- Provável função: iteração/manipulação de lista encadeada/estrutura de nós semelhante à anterior, com rotina auxiliar diferente.
- Sistema: runtime/utilidade.
