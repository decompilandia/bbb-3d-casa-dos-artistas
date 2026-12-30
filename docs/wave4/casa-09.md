# Casa dos Artistas — Wave 4 digest-09 (12 funções)

Fonte: `docs/wave4/data/digest-09.txt`. Análise baseada apenas no digest (assinaturas, parâmetros, chamadas, tamanho). Sem strings disponíveis, as classificações são inferências.

## 10075d90 (size=2025)
- **Provável função:** Processamento de malha/vértices (transformação ou recálculo de geometria), iterando sobre arrays de `float` com chamadas a helpers de baixo nível.
- **Sistema:** cena (geometria/malha).

## 1007b970 (size=1540)
- **Provável função:** Teste de interseção/colisão ou raycast (retorna `undefined2`, recebe vetores `float*` e limiar `float`), possivelmente recursivo.
- **Sistema:** cena (colisão/geom).

## 1007bfe0 (size=1421)
- **Provável função:** Teste de colisão/visibilidade por objeto (retorna `byte`, recebe `this` float*, int, float, float*), usa helpers de colisão.
- **Sistema:** cena (colisão/geom).

## 1007b4b0 (size=1201)
- **Provável função:** Auxiliar de colisão/interseção (retorna `byte`, recebe int, float, três float*), similar a 1007bfe0.
- **Sistema:** cena (colisão/geom).

## 1007a070 (size=1025)
- **Provável função:** Percorrimento/processamento de estrutura encadeada de objetos (usa `DAT_1013261c`, ponteiros int*), chamadas a 10067150 e 10079c70.
- **Sistema:** runtime/cena (gerenciamento de entidades).

## 1007a740 (size=1017)
- **Provável função:** Percorrimento/processamento de outra estrutura encadeada (usa `DAT_10132624`), análogo a 1007a070.
- **Sistema:** runtime/cena (gerenciamento de entidades).

## 100745d0 (size=1009)
- **Provável função:** Cálculo de bounding box / transformação de vértices (vários vetores de 12 bytes, `__fastcall`).
- **Sistema:** cena (geometria).

## 10079290 (size=845)
- **Provável função:** Atualização/render de objeto (chama helpers de alto nível como 1001ca70, 1001cd00, 1006c210, 1006cce0, 100796d0).
- **Sistema:** cena (render/atualização).

## 10078fa0 (size=731)
- **Provável função:** Despacho de atualização/estado (chama múltiplos subsistemas: 100799b0, 10079bf0, 1007aeb0, 1007b1a0, 1007ed00, 1007faa0).
- **Sistema:** runtime/cena.

## 100786e0 (size=655)
- **Provável função:** Interpolação/cálculo de posição (retorna float*, recebe int*, float*, float), operações com float10.
- **Sistema:** cena (movimento/posicionamento) — possivelmente avatar.

## 10077c40 (size=648)
- **Provável função:** Gerenciamento de lista de objetos/filhos (retorna int*, recebe int*, int*, int, int).
- **Sistema:** runtime/cena.

## 1007ca60 (size=643)
- **Provável função:** Inicialização/criação de entidade (chama 10023780, 1003a3f0, 100674a0, 10069020/9050, 10077c30).
- **Sistema:** runtime/cena.

Observação: nenhuma função do digest apresenta strings indicativas de rede ou GUI; classificações de avatar são tentativas e incertas.
", path: "docs/wave4/casa-09.md")