# Relatório Casa dos Artistas (Blitz3D) — wave4 digest-04

Baseado exclusivamente em `docs/wave4/data/digest-04.txt` (12 funções). Inferências marcadas como prováveis; não há strings disponíveis.

## 10040d20 (size=1918)
- Provável: rotina grande de inicialização/configuração de um objeto/estrutura (thiscall, recebe `param_1` objeto + `param_2`/`param_3`), com muitas variáveis locais e chamadas a funções da mesma família (`10040cb0`, `10040ce0`, `10041a40`, `10041be0`, `10041c30`, `10041c80`, `100420e0`, `100421f0`, `100424e0`). Pode ser construtor/serializer de estado.
- Sistema: runtime/cena (inferido pela densidade e ausência de strings; não confirmável).

## 100426d0 (size=1844)
- Provável: processamento iterativo com aritmética de ponto flutuante (`fVar3/fVar8/fVar9`) sobre um objeto (`param_1`) e ponteiro `param_2`, com loop inicial `iVar11 = 3`; possivelmente transformação/atualização de vértices ou animação.
- Sistema: avatar/cena (possível, mas não confirmado).

## 10044b20 (size=1304)
- Provável: ajuste de coordenadas por offsets do objeto (`param_1+0x124`, `+0x128`) e verificação de limites (`iVar3 < param_3`), sugerindo recorte/clipping de retângulo (scissor/viewport) em espaço de tela.
- Sistema: GUI (mais provável) / render de cena.

## 10045220 (size=1264)
- Provável: rotina de desenho/posicionamento com floats e um flag `char param_6`, chamando `FUN_10044200`, `FUN_100444b0` e `FUN_1009ac0d`; pode desenhar texto/sprite com recorte.
- Sistema: GUI (provável).

## 1003f630 (size=1061)
- Provável: handler de processamento de dados/estrutura referenciada por `param_3`, com checagem contra global `DAT_1012badc` e chamada inicial `FUN_1003f0e0`; padrão típico de despacho de mensagens/pacotes.
- Sistema: rede (provável, por padrão de dispatch).

## 1003fd40 (size=1017)
- Provável: handler análogo ao anterior, com global `DAT_1012bae4` e inicialização `FUN_10040770`; trata variação de tipo de mensagem.
- Sistema: rede (provável).

## 100435f0 (size=1017)
- Provável: handler análogo, com global `DAT_1012bb8c` e inicialização `FUN_10043eb0`; outro tipo de mensagem/estrutura.
- Sistema: rede (provável).

## 10047000 (size=913)
- Provável: rotina com tratamento de exceções (ExceptionList, `LAB_100fc6c4`) e múltiplas chamadas de inicialização (`FUN_10021610`, `FUN_10044270`, `FUN_100473a0`, `FUN_10047aa0`, `FUN_10048890`, `FUN_100492b0`, `FUN_100495f0`, `FUN_100496d0`, `FUN_100497b0`); pode ser inicializador de subsistema/módulo.
- Sistema: runtime (provável).

## 10045bb0 (size=841)
- Provável: operação com muitos ponteiros `uint*` e índices (`puVar1..puVar18`), chamando `FUN_1003bd70` e `FUN_100444b0`; pode ser manipulação de buffers/pixels ou tabela de cores.
- Sistema: GUI/render (provável, incerto).

## 10046730 (size=801)
- Provável: construtor de objeto complexo (`undefined4*` retorno) que chama `FUN_10043f20`, `FUN_10044800`, `FUN_10044a30`, `FUN_10047e80`, `FUN_1004aaf0`, `FUN_1004b230`, `FUN_1004b990`, `FUN_1004c0f0`; pode montar estrutura de cena/avatar.
- Sistema: cena/avatar (provável).

## 10041740 (size=714)
- Provável: atualização de estado/flags de um objeto: lê `*param_3`, extrai bits (`uVar6 & 0x10 | 8) >> 3`, compara com campo em `param_2*0x80+0x70c+param_1` e, se diferente, chama vtable `+0x94` e `FUN_10044400`; pode alternar modo/estado de animação.
- Sistema: avatar (provável).

## 10043f20 (size=692)
- Provável: construtor/inicializador de struct (`uint*`), preenchendo campos `param_1[0..5]`, `0xc`, `0xd` com parâmetros; pode representar pacote/registro de rede ou descritor.
- Sistema: utilidade/rede (incerto; formato de dados genérico).
