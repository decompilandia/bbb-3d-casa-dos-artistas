# Casa dos Artistas (Blitz3D) — digest-01

Relatório baseado apenas em `docs/wave4/data/digest-01.txt` (12 funções). Inferências são probabilísticas.

## FUN_1001aca0 (size=2805)
- Provável função: registro de comandos da engine 3D (tabela de comandos Blitz3D), expondo LoaderMatrix, HWMultiTex, GfxDriverCaps3D, WBuffer, Dither, AntiAlias, WireFrame, AmbientLight, ClearCollisions/Collisions, UpdateWorld, CaptureWorld, RenderWorld, ClearWorld, ActiveTextures, TrisRendered, Stats3D, CreateTexture, LoadTexture, LoadAnimTexture.
- Sistema: **runtime** (API/comandos gráficos 3D).

## FUN_10020d80 (size=1161)
- Provável função: rotina recursiva de processamento/parse (chama a si mesma e helpers de baixo nível), sem strings visíveis; manipula ponteiros/variáveis locais.
- Sistema: **utilidade** (incerto; pode ser I/O/parse).

## FUN_1001a3d0 (size=1066)
- Provável função: inicialização/processamento de recursos (chama helpers de alocação/parse e FUN_1003bd70), sem strings.
- Sistema: **utilidade/cena** (incerto).

## FUN_1001e790 (size=1061, __thiscall)
- Provável função: método de objeto que percorre/ajusta estrutura ligada a `DAT_1012b644` (possível lista/árvore de nós), com chamadas a helpers de cópia.
- Sistema: **cena** (provável manipulação de grafo de objetos).

## FUN_1001d000 (size=1017, __thiscall)
- Provável função: método similar ao acima, ligado a `DAT_1012b62c`, percorre estrutura e copia dados.
- Sistema: **cena** (provável coleção/lista de nós).

## FUN_1001d6b0 (size=1017, __thiscall)
- Provável função: método similar, ligado a `DAT_1012b634`.
- Sistema: **cena** (provável coleção/lista de nós).

## FUN_1001ddc0 (size=1017, __thiscall)
- Provável função: método similar, ligado a `DAT_1012b63c`.
- Sistema: **cena** (provável coleção/lista de nós).

## FUN_100132b0 (size=787)
- Provável função: carregamento/construção de recurso a partir de nome de arquivo (`char *param_1`), retorna ponteiro; usa helpers de alocação/parse e FUN_1003bd70.
- Sistema: **cena/avatar** (provável carregamento de modelo/mesh; incerto).

## FUN_1000be70 (size=771)
- Provável função: processamento de entrada/IO (recebe int + undefined4), chama helpers de alocação/parse e FUN_1001b7a0.
- Sistema: **utilidade** (incerto).

## FUN_1001cd00 (size=764, __thiscall)
- Provável função: inserção/deslocamento em container estilo vector (memcpy de blocos de 6 bytes), parâmetros ponteiro/quantidade/fonte.
- Sistema: **utilidade** (coleção).

## FUN_1001ca70 (size=651, __thiscall)
- Provável função: inserção/deslocamento em container estilo vector (blocos de 64 bytes), parâmetros ponteiro/quantidade/fonte.
- Sistema: **utilidade** (coleção).

## FUN_10012c20 (size=641)
- Provável função: carregamento/construção de recurso a partir de nome de arquivo (`char *param_1`) com parâmetros adicionais, retorna ponteiro; usa helpers de alocação/parse.
- Sistema: **cena/avatar** (provável carregamento de modelo/mesh; incerto).

## Observação
Nenhuma string de domínio (rede/GUI) aparece no digest; classificações de rede/GUI não foram verificadas. Avatar/cena são inferências por padrão de carregamento de recursos.
