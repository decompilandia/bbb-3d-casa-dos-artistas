# Wave 3 — Decompilação (digest-03)

Relatório baseado exclusivamente em `docs/wave3/data/digest-03.txt`. Classificação de sistema entre: rede, GUI, avatar, cena, runtime, utilidade.

## 10014e71 (size=1946)
- **Sistema provável:** runtime/utilidade.
- **O que provavelmente faz:** Função de tamanho grande que inicializa um frame/estado (`FUN_1007622c`) e processa um ponteiro recebido em `unaff_EBP+8`, lendo seu primeiro byte e delegando a uma série de helpers (`FUN_10001b2f`, `FUN_10001e5b`, `FUN_10001fd7`, `FUN_10002204`, `FUN_10003c93`, `FUN_10003eea`, `FUN_10003f9a`, `FUN_10003fba`, `FUN_10004039`, `FUN_10004083`). Sem strings visíveis no digest, o comportamento exato não é determinável; aparenta ser uma rotina de tratamento/validação de dados de entrada com múltiplas sub-etapas.
- **Confiança:** baixa.

## 10015749 (size=1357)
- **Sistema provável:** GUI ( subsistema gráfico).
- **O que provavelmente faz:** Registra uma tabela de funções/API de graphics, expondo operações como `CountGfxDrivers`, `GfxDriverName`, `SetGfxDriver`, `CountGfxModes`, `GfxModeExists/Width/Height/Depth`, `AvailVidMem/TotalVidMem`, `GfxDriver3D`, `Graphics`/`Graphics3D`, `EndGraphics`, gamma (`SetGamma`, `UpdateGamma`, `GammaRed`), etc. É o ponto de registro/exportação do módulo de gráficos.
- **Confiança:** alta.

## 10012a22 (size=797)
- **Sistema provável:** cena (renderização).
- **O que provavelmente faz:** Calcula valores a partir de parâmetros float (`param_2` ponteiro de float, `param_3`, `param_4`) e chama helpers de transformação/quantização (`FUN_1002512d`, `FUN_100251ee`, `FUN_10025de7`, `FUN_10025deb`, `FUN_10025e70`). Uso intenso de floats e `float10` sugere interpolação/mistura de cores ou coordenadas 3D. Retorno `undefined4`.
- **Confiança:** média.

## 10014051 (size=680)
- **Sistema provável:** avatar/cena (animação).
- **O que provavelmente faz:** Processa um buffer ponteiro em `unaff_EBP+8`, chama helpers de leitura/decodificação (`FUN_10001fd7`, `FUN_10001e5b`, `FUN_10003f9a`, `FUN_10004083`) e valida contagem de frames, emitindo `s_Illegal_frame_count` via `FUN_1001fe83` quando `*(unaff_EBP+0x18) < 1`. Provavelmente carrega/valida sequência de frames de animação.
- **Confiança:** média-alta.

## 10010fca (size=661)
- **Sistema provável:** runtime (gerenciamento de objetos/estruturas).
- **O que provavelmente faz:** Manipula ponteiros/listas (`piVar9`, `DAT_100faa0c`) e chama helpers de alocação/comparação (`FUN_100694b4`, `FUN_10069550`, `FUN_10069565`). Aparência de rotina de inserção/busca/remoção em estrutura de dados ligada.
- **Confiança:** baixa-média.

## 10012124 (size=512)
- **Sistema provável:** GUI (entrada/input).
- **O que provavelmente faz:** Registra API de input: teclado (`KeyDown`, `KeyHit`, `GetKey`, `WaitKey`, `FlushKeys`), mouse (`MouseDown`, `MouseHit`, `GetMouse`, `WaitMouse`, `MouseX/Y/Z`, velocidades, `FlushMouse`, `MoveMouse`) e joystick (`JoyType`, `JoyDown`, `JoyHit`, ...). Ponto de registro/exportação do módulo de entrada.
- **Confiança:** alta.

## 10012d3f (size=453)
- **Sistema provável:** cena (renderização/texturização).
- **O que provavelmente faz:** Recebe `param_1`, `param_2`, `param_3` (floats), ajusta por `_DAT_100d1490`, converte para inteiros (`__ftol`) e chama `FUN_1002631b` em quatro cantos (i,j), (i+1,j), (i+1,j+1), (i,j+1), combinando resultados em retorno empacotado. Padrão típico de amostragem bilinear de textura/cor.
- **Confiança:** média-alta.

## 10013025 (size=428)
- **Sistema provável:** cena (texturas/buffers).
- **O que provável faz:** Inicializa buffer com `FUN_10015e6c`, verifica ponteiro em `unaff_EBP+0xc`, calcula `_Size = (FUN_10025de7()+1)*3` alinhado e aloca `_Dst`. Provavelmente prepara buffer de pixels/imagem para processamento de textura.
- **Confiança:** média.

## 10013d57 (size=366)
- **Sistema provável:** cena (geometria/malhas).
- **O que provavelmente faz:** Itera sobre array de ponteiros em `iVar4` (`*(iVar4+4)` até `*(iVar4+8)`), chamando helpers de processamento (`FUN_10013ec5`, `FUN_10015d60`, `FUN_10015db9`, `FUN_100166bf`, `FUN_1001ab7c`, `FUN_1002512d`, `FUN_100251ee`, `FUN_10025bc6`, `FUN_10025de7`). Provavelmente percorre vértices/elementos de uma malha aplicando transformações.
- **Confiança:** média.

## 10014c34 (size=355)
- **Sistema provável:** GUI (inicialização gráfica).
- **O que provavelmente faz:** Se `DAT_100faaa2 == '\0'`, chama `FUN_100131e5(400,300,0,2)` (modo gráfico 400x300); em seguida consulta estado de vídeo (`FUN_10026b51`, `FUN_10026231`, `FUN_10026290`, `FUN_10025df3`, `FUN_10025e0e`, `FUN_10025e29`) e configura viewport/desenho (`FUN_100251d7`, `FUN_100251ee`, `FUN_10025205`). Provavelmente inicializa o modo gráfico e o estado de renderização 2D/3D.
- **Confiança:** média-alta.

## 1001131e (size=337)
- **Sistema provável:** runtime (estruturas de dados).
- **O que provavelmente faz:** `__thiscall` que aloca nó de 0x18 bytes (`operator_new(0x18)`), inicializa campos e insere em lista ligada condicionalmente (atualiza `*param_4`, `*piVar5` conforme `param_3`/`param_5`). Incrementa contador `*(param_1+0xc)`. Provavelmente inserção ordenada em container/lista.
- **Confiança:** média.

## 100128e1 (size=321)
- **Sistema provável:** cena/avatar (decodificação de frame/imagem).
- **O que provavelmente faz:** Chama `FUN_10012891`, processa ponteiro `unaff_EBP+0xc` (lê primeiro byte, `FUN_10001fd7(0)`, `FUN_10001e5b`, liberação `FUN_10004083`/`FUN_10003f9a`) e valida via `FUN_10026e53(unaff_EBP-0x38,0)`. Padrão similar a `FUN_10014051`, sugerindo decodificação/validação de frame ou imagem.
- **Confiança:** média.
