# Relatório de análise — digest-13 (BBB3D)

Baseado exclusivamente em `docs/wave3/data/digest-13.txt` (12 funções). Sem strings disponíveis; classificações são inferências a partir de assinaturas, tipos, chamadas e estrutura do código. Nenhuma evidência de rede (sockets/protocolos) aparece no digest.

## 1. `FUN_10065d50` — 0x10065d50, size 3122
- **Assinatura:** `void __thiscall FUN_10065d50(int *this, undefined4, int)`
- **Indícios:** método de instância; muitas variáveis float/ponteiros; chamadas a rotinas auxiliares (`FUN_10007bda`, `FUN_1000882f`, `FUN_10027b2b`, `FUN_10027bd7`, `FUN_1002ec8c`, `FUN_1002eca4`, `FUN_10031070`, `FUN_10036d90`, `FUN_10047610`, `FUN_10050330`).
- **Provável função:** processamento geométrico em lote sobre dados da instância (transformação/iteração sobre vértices ou elementos), com múltiplos estágios auxiliares.
- **Sistema:** cena / runtime (geométrico).

## 2. `FUN_10065330` — 0x10065330, size 1347
- **Assinatura:** `void __thiscall FUN_10065330(int *this, int *param_2)`
- **Indícios:** método de instância; recursão sobre si mesma; chama `FUN_10064d20`; manipulação de ponteiros `int*`, `short*`, listas.
- **Provável função:** travessia/manipulação de estrutura encadeada (lista/árvore) associada à instância, possivelmente inserção/remoção/atualização de nós.
- **Sistema:** runtime / utilidade (estruturas de dados).

## 3. `FUN_10067590` — 0x10067590, size 1209
- **Assinatura:** `byte __thiscall FUN_10067590(int *this, float*, float, undefined4, undefined4)`
- **Indícios:** retorna byte (booleano/resultado); muitas variáveis float locais; chamadas a `FUN_10007bda`, `FUN_10007c5d`, `FUN_100087b3`, `FUN_10008812`, `FUN_1000882f`, `FUN_10008942`, `FUN_10008eb9`, `FUN_10031070`, `FUN_1003b7b0`, `FUN_100644f0`.
- **Provável função:** teste geométrico (interseção/culling/visibilidade) retornando sucesso/falha.
- **Sistema:** cena.

## 4. `FUN_10067100` — 0x10067100, size 1158
- **Assinatura:** `byte __thiscall FUN_10067100(int, undefined4, undefined4, undefined4, int, int, int, short*, short*, float*)`
- **Indícios:** retorna byte; recursão sobre si mesma; arrays locais de 12/20 bytes (prováveis vetores 3D); chamadas a `FUN_1001feef`, `FUN_100574a0`, `FUN_10059b10`, `FUN_10066990`, `FUN_10067100`.
- **Provável função:** processamento recursivo de geometria (triângulos/elementos) com resultado booleano.
- **Sistema:** cena.

## 5. `FUN_100669f0` — 0x100669f0, size 898
- **Assinatura:** `byte __thiscall FUN_100669f0(int, undefined4, undefined4, int, int, int, short*, short*, undefined4)`
- **Indícios:** retorna byte; recursão; chamadas a `FUN_100574a0`, `FUN_100644f0`, `FUN_100669f0`, `FUN_10066d80`; variáveis float.
- **Provável função:** sub-rotina de teste/processamento geométrico com resultado booleano, coordenando chamadas auxiliares.
- **Sistema:** cena.

## 6. `FUN_10066d80` — 0x10066d80, size 822
- **Assinatura:** `undefined4 FUN_10066d80(float*, undefined4*)`
- **Indícios:** função livre (não thiscall); recursão; muitas variáveis float; chamadas a `FUN_1003b7b0`, `FUN_10066d80`, `FUN_100670c0`, `FUN_10075bff`.
- **Provável função:** cálculo numérico/geométrico (possivelmente volumes/bounding boxes ou transformações) retornando status/valor.
- **Sistema:** cena / runtime.

## 7. `FUN_10065a70` — 0x10065a70, size 729
- **Assinatura:** `void __thiscall FUN_10065a70(int, short*, int, int, int, short*, short*, short*)`
- **Indícios:** método de instância; recursão; chamadas a `FUN_10065a70`, `FUN_1007768b`; variáveis short/int/float.
- **Provável função:** iteração sobre estrutura indexada (listas de índices/shorts) da instância, aplicando operação auxiliar.
- **Sistema:** cena / runtime.

## 8. `FUN_10069d5b` — 0x10069d5b, size 628
- **Assinatura:** `int FUN_10069d5b(void)`
- **Indícios:** função livre; usa `operator_new(0x18)`; chamadas a `FUN_100173d0`, `FUN_100174f0`, `FUN_100694b4`, `FUN_10069550`, `FUN_10069ca2`, `FUN_10069d5b`, `FUN_10069fcf`, `FUN_1006a20b`; recursão.
- **Provável função:** criação/alocação de objeto (factory/construtor) de tamanho 0x18, com inicialização e possíveis ramificações.
- **Sistema:** runtime / utilidade.

## 9. `FUN_10065880` — 0x10065880, size 482
- **Assinatura:** `void __thiscall FUN_10065880(int, short*, int, int, short*, short*)`
- **Indícios:** método de instância; recursão; chamadas a `FUN_10065880`, `FUN_1007768b`; variáveis short/uint/float.
- **Provável função:** processamento de pares/elementos indexados (shorts) da instância, possivelmente arestas ou faces.
- **Sistema:** cena.

## 10. `FUN_10067a50` — 0x10067a50, size 448
- **Assinatura:** `void __thiscall FUN_10067a50(float *this, float*, float*, float*)`
- **Indícios:** método de instância com ponteiro float; recursão; opera sobre componentes `*param_3` (x,y,z) copiando para locais; chamadas a `FUN_10067a50`.
- **Provável função:** transformação/combinação de vetores 3D (cópia e operação sobre componentes), possivelmente aplicação de matriz/offset.
- **Sistema:** cena (transformações 3D).

## 11. `FUN_1006a3ec` — 0x1006a3ec, size 426
- **Assinatura:** `void FUN_1006a3ec(void)`
- **Indícios:** função livre; verifica flag `(*(uint)(iVar1+0xc) & 0x4000)`; chamadas a `FUN_1006a596`, `FUN_1006b001`, `FUN_1006bbca`, `FUN_1006bbe1`, `FUN_10001e02`, `FUN_10001fd7`, `FUN_10003280`, `FUN_1000644c`, `FUN_10015fce`; recursão.
- **Provável função:** fluxo de controle/validação baseado em flags de objeto, possivelmente tratamento de exceção ou deserialização, delegando a helpers.
- **Sistema:** runtime / utilidade.

## 12. `FUN_1006ab97` — 0x1006ab97, size 424
- **Assinatura:** `undefined4 * FUN_1006ab97(void)`
- **Indícios:** função livre; retorna ponteiro; chama `FUN_1006a596`, `FUN_1006c01c`, `FUN_10015fce`, `FUN_10001e02`, `FUN_10001e5b`, `FUN_10001fd7`; recursão.
- **Provável função:** criação/alocação e inicialização de estrutura retornando ponteiro, com configuração via helpers.
- **Sistema:** runtime / utilidade.

## Observações gerais
- Nenhum digest apresenta strings; portanto não há evidência direta de rede, GUI ou avatar. As funções analisadas concentram-se em operações numéricas/geométricas e manipulação de estruturas, sugerindo predominantemente **cena** e **runtime/utilidade**.
- Várias funções são recursivas, indicando travessia de estruturas (listas/árvores) ou processamento recursivo de geometria.
- Retornos booleanos (`byte`) em `FUN_10067590`, `FUN_10067100`, `FUN_100669f0` sugerem testes (visibilidade/interseção) com sucesso/falha.
- `FUN_10069d5b` e `FUN_1006ab97` envolvem alocação (`operator_new`) e inicialização, típico de factory/construtor de objetos runtime.
