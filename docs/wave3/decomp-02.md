# Decompilação Wave 3 — digest-02 (12 funções)

Baseado exclusivamente no digest-02.txt (endereço, tamanho, strings, chamadas, início do C).

## 1. `FUN_1000bedf` (0x1000bedf, size 2767)
- **Provável função:** registro de comandos/variáveis da API da engine 3D (LoaderMatrix, HWMultiTex, WBuffer, Dither, AntiAlias, WireFrame, AmbientLight, ClearCollisions/Collisions, UpdateWorld, CaptureWorld, RenderWorld, ClearWorld, ActiveTextures, TrisRendered, Stats3D, CreateTexture/LoadTexture/LoadAnimTexture/FreeTexture/TextureBlend) junto a um callback `param_1`.
- **Sistema:** cena/runtime (engine 3D / script binding).

## 2. `FUN_10010922` (0x10010922, size 694)
- **Provável função:** inicialização de subsistema com estado global (`DAT_100fa9d0=0`, `DAT_100fa9bc=-1`, `DAT_100fa9b8=0`), chamada de `FUN_10010ce3(0)` e loop sobre estrutura apontada por `DAT_100fa9b4`.
- **Sistema:** runtime (gerenciamento de estado/recursos).

## 3. `FUN_1000da1e` (0x1000da1e, size 672)
- **Provável função:** operação sobre nó/lista de objetos de cena: recebe ponteiro em parâmetro, compara com global `DAT_100fa970`, inicializa via `FUN_1000f3ea` e auxiliares `FUN_100694b4/69550/69565`.
- **Sistema:** cena/runtime (manipulação de entidades).

## 4. `FUN_1000dd85` (0x1000dd85, size 672)
- **Provável função:** análoga à anterior, operando sobre global `DAT_100fa978` e inicializador `FUN_1000f420`.
- **Sistema:** cena/runtime (manipulação de entidades).

## 5. `FUN_1000eae3` (0x1000eae3, size 671)
- **Provável função:** operação sobre global `DAT_100fa990` com inicializador `FUN_1000f61b` e auxiliares comuns.
- **Sistema:** cena/runtime (manipulação de entidades).

## 6. `FUN_1000d579` (0x1000d579, size 661)
- **Provável função:** operação sobre global `DAT_100fa968` com inicializador `FUN_1000cfad`.
- **Sistema:** cena/runtime (manipulação de entidades).

## 7. `FUN_1000e0ec` (0x1000e0ec, size 661)
- **Provável função:** operação sobre global `DAT_100fa980` com inicializador `FUN_1000f4b0`.
- **Sistema:** cena/runtime (manipulação de entidades).

## 8. `FUN_1000e591` (0x1000e591, size 661)
- **Provável função:** operação sobre global `DAT_100fa988` com inicializador `FUN_1000f540`.
- **Sistema:** cena/runtime (manipulação de entidades).

## 9. `FUN_1000f8e7` (0x1000f8e7, size 661)
- **Provável função:** operação sobre global `DAT_100fa998` com inicializador `FUN_1000ff91`.
- **Sistema:** cena/runtime (manipulação de entidades).

## 10. `FUN_1000fbb2` (0x1000fbb2, size 661)
- **Provável função:** operação sobre global `DAT_100fa9a0` com inicializador `FUN_1000ffc7`.
- **Sistema:** cena/runtime (manipulação de entidades).

## 11. `FUN_1000ba53` (0x1000ba53, size 609)
- **Provável função:** criação/inicialização de estrutura (alocação `operator_new(0x84)`), definindo `DAT_100fa950`/`DAT_100fa948`, chamando `FUN_10027507`, `FUN_1000bcb4`, `FUN_1000cc15`.
- **Sistema:** cena/runtime (gerenciador de mundo/contêiner).

## 12. `FUN_1000b608` (0x1000b608, size 535)
- **Provável função:** cálculo geométrico com parâmetros float (`param_2..param_6`) e variáveis float locais; transformação numérica (matriz/vetor/iluminação) em ponto flutuante.
- **Sistema:** cena/render (matemática 3D).
