# Relatório — digest-02 (Casa dos Artistas / Blitz3D)

Baseado apenas em `docs/wave4/data/digest-02.txt`. Inferências são probabilísticas; onde não há strings, a função é classificada com baixa confiança.

## 1. `FUN_10028e80` (0x10028e80, size 2850)
- **Provável função:** rotina grande de baixo nível que chama várias funções `FUN_1000xxxx` (helpers de runtime). Sem strings visíveis; usa muitas variáveis locais e ponteiros. Pode ser decodificação/transformação de dados ou processamento interno de estado.
- **Sistema:** runtime/utilidade (baixa confiança; sem evidência de GUI/rede/avatar/cena específica).

## 2. `FUN_10024340` (0x10024340, size 1771)
- **Provável função:** cálculo numérico com `float` e ponteiros (`float *param_2`), parâmetros inteiros e `char *`. Pode envolver geometria/interpolação ou processamento de vértices/coordenadas.
- **Sistema:** cena/avatar (provável, por uso intensivo de floats), com incerteza.

## 3. `FUN_10029e60` (0x10029e60, size 1317)
- **Provável função:** registro/binding de comandos da API gráfica Blitz3D (strings como `CountGfxDrivers`, `GfxDriverName`, `SetGfxDriver`, `GfxModeExists`, `GfxModeWidth/Height/Depth`, `AvailVidMem`, `TotalVidMem`, `GfxDriver3D`, `CountGfxModes3D`, `Graphics`, `Graphics3D`, `EndGraphics`, `SetGamma`, `UpdateGamma`, `GammaRed`). Associa nomes a handlers (`LAB_...`).
- **Sistema:** runtime/GUI (subsistema gráfico/visualização).

## 4. `FUN_10021a90` (0x10021a90, size 1017)
- **Provável função:** método `__thiscall` de iteração/manipulação de container (ponteiro `param_3`, sentinelas `DAT_1012b6b8`), com chamada a `FUN_10022330`. Padrão típico de lista/vetor.
- **Sistema:** utilidade/runtime (container de objetos; sem indicação direta de domínio).

## 5. `FUN_1002bbd0` (0x1002bbd0, size 1017)
- **Provável função:** mesmo padrão de container que `FUN_10021a90`, mas com sentinela `DAT_1012b75c` e helper `FUN_1002cd30`.
- **Sistema:** utilidade/runtime (container).

## 6. `FUN_1002e620` (0x1002e620, size 1017)
- **Provável função:** mesmo padrão de container, sentinela `DAT_1012b77c`, helper `FUN_1002ee90`.
- **Sistema:** utilidade/runtime (container).

## 7. `FUN_100300f0` (0x100300f0, size 1017)
- **Provável função:** mesmo padrão de container, sentinela `DAT_1012b798`, helper `FUN_10030a20`.
- **Sistema:** utilidade/runtime (container).

## 8. `FUN_100267f0` (0x100267f0, size 906)
- **Provável função:** função que recebe `char *param_5` (possível nome de arquivo/recurso) e vários inteiros; chama helpers de runtime e a si própria (recursão). Pode ser carregamento/parse de recurso.
- **Sistema:** runtime/cena (provável carregamento de assets), baixa confiança.

## 9. `FUN_10024b20` (0x10024b20, size 901)
- **Provável função:** retorna `bool`, recebe dois inteiros; muitas chamadas a helpers e variáveis de pilha. Pode ser teste (colisão/visibilidade/condição).
- **Sistema:** cena/avatar (provável teste geométrico/estado), baixa confiança.

## 10. `FUN_10028a80` (0x10028a80, size 780)
- **Provável função:** `__fastcall` com `char *param_1`; usa globais `DAT_1012b74a/744/73c/72c/754/74c`; inicializa chamando `FUN_1001a830`, loop `FUN_10026b80`, libera `FUN_10047dd0`, e cria objeto com `FUN_1003cf00(400,300,0,...,1)` (resolução 400x300). Sugere inicialização de modo gráfico/janela 3D.
- **Sistema:** runtime/GUI (inicialização gráfica).

## 11. `FUN_1002c2e0` (0x1002c2e0, size 774)
- **Provável função:** método `__thiscall` de inserção/deslocamento em vetor (manipula `param_2/param_3/param_4`, copia blocos de 4 `undefined4`). Utilitário de container.
- **Sistema:** utilidade/runtime (container).

## 12. `FUN_10022a00` (0x10022a00, size 664)
- **Provável função:** inicializa globais: `DAT_1012b6e8 = FUN_1003c750(0)`, `DAT_1012b6e0 = FUN_100519e0()`, `DAT_1012b6e4 = FUN_100519d0()`. Pode ser bootstrap de subsistema (candidato a rede/áudio/outro), mas sem strings não é possível confirmar.
- **Sistema:** runtime (inicialização de subsistema), domínio indeterminado (possível rede, baixa confiança).
