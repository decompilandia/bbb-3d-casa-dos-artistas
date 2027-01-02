# Fase 2 — decodificação estática de house.glw (BBB)

Revisão em 2027-01-02, a partir de HEAD `c261d87`. Fonte, aberta somente
para leitura: `~/workspace/bbb-3d/installed/app/gfx/scene/house.glw`.
**47.744 bytes**, SHA-256
`89ab4bcc9f4a55e100fe4d02e412bbfc253e361c3953baaa1549d50916136c0e`.
Não se usou a cópia histórica em `data/`. Nenhum asset foi copiado para o
repositório. Casa fica para depois.

**Resultado:** os 111 `MESH` e 181 `ENTI` têm agora todos os bytes
percorridos: **1.143 chunks, zero sobras**, inclusive strings variáveis,
camadas de textura, frames, keyframes e propriedades. A estrutura observada
é integralmente verificável pelo [parser stdlib](../tools/fase2_glw.py).
Isso não constitui um carregador executável da cena.

Neste documento, **comprovado** significa demonstrado nos bytes e, quando
se atribui semântica, também no fluxo estático do consumidor indicado.
**Inferência** identifica uma interpretação ainda sem esse vínculo completo.
**Desconhecido** identifica o que esta rodada não determinou. Faixas e
frequências usam **todos** os registros; aproximações decimais nas tabelas
não alteram os valores binários preservados pelo parser/JSON.

## G01 — envelope e identidade

Cada chunk é `tag ASCII[4]; u32le tamanho_payload; payload`. O tamanho não
inclui os oito bytes do cabeçalho. Não há padding entre chunks. Offsets são
físicos em hexadecimal; finais são exclusivos.

| Tag / campo | Cabeçalho | Payload | Bytes do payload | Final |
| --- | --- | --- | ---: | --- |
| `GLWF` | `0x0000` | `0x0008` | 47.736 | `0xba80` |
| Palavra inicial `u32le = 100` | — | `0x0008` | 4 | `0x000c` |
| `ENVI` | `0x000c` | `0x0014` | 99 | `0x0077` |
| `MSHS` | `0x0077` | `0x007f` | 11.662 | `0x2e0d` |
| `ENTS` | `0x2e0d` | `0x2e15` | 35.947 | `0xba80` |

A função de 100 como versão continua **inferência**. O parser aceita apenas
o perfil observado `GLWF/100`, com a ordem de tags documentada; rejeitar uma
variante não demonstra que o runtime também a rejeitaria. As leituras antigas
`MESHX`/`MESHf` misturavam `MESH` com o primeiro byte do comprimento: `58 00
00 00` = 88 e `66 00 00 00` = 102 nos primeiros registros.

## G02 — ENVI: tipos, valores e aplicação

Os quatro payloads somam 67 bytes; seus cabeçalhos somam 32. São **15 floats
finitos**, todos entre 0 e 300, duas palavras de um byte e uma string NUL.
Aqui não se deduzem os tipos apenas por números plausíveis: o dispatcher
`_freadglwchunks` chama leitores de byte/string/float na mesma ordem (G06).

| Tag; cabeçalho / payload / final | Layout exato do payload | Valores e semântica comprovada |
| --- | --- | --- |
| `AMBL`; `0x14 / 0x1c / 0x28` | `f32le r,g,b` (12 bytes) | `(110,110,110)`, argumentos RGB de `AmbientLight`. |
| `SKYB`; `0x28 / 0x30 / 0x3e` | `u8 enabled; string NUL path; f32le scale,y_offset` (14 bytes aqui) | `1; "sky\\"; 50; 0`. O byte controla a criação; o caminho é prefixo de faces; 50 escala a geometria do céu uniformemente e 0 desloca sua geometria em Y. |
| `CAME`; `0x3e / 0x46 / 0x5a` | `f32le r,g,b,near,far` (20 bytes) | `(0,0,0; 0,20000000298023224; 300)`. RGB de limpeza (`CameraClsColor`), seguido dos dois argumentos de `CameraRange`. **Não** são posição/rotação da câmera. |
| `FOGP`; `0x5a / 0x62 / 0x77` | `u8 mode; f32le r,g,b,near,far` (21 bytes) | `0; (0,0,0); 100; 200`. Argumentos de `CameraFogMode`, `CameraFogColor` e `CameraFogRange`. |

Evidência literal, sem cabeçalhos de chunk:

```text
0x1c AMBL  00 00 dc 42  00 00 dc 42  00 00 dc 42
0x30 SKYB  01  73 6b 79 5c 00  00 00 48 42  00 00 00 00
0x46 CAME  00 00 00 00  00 00 00 00  00 00 00 00  cd cc 4c 3e  00 00 96 43
0x62 FOGP  00  00 00 00 00  00 00 00 00  00 00 00 00  00 00 c8 42  00 00 48 43
```

`_floadskybox` constrói vértices com coordenadas ±1; passa o terceiro
argumento, recebido de `SKYB.scale`, aos três eixos de `ScaleMesh`
(`M+0x8a30`). Passa o quarto, `SKYB.y_offset`, ao Y de `PositionMesh`
(`M+0x8a52`), com X/Z zero. Portanto 50 é fator/semiextensão desse cubo,
não velocidade de animação; 0 é deslocamento vertical, não rotação.

**Limites:** só existe uma amostra de cada campo ENVI nesta instalação.
Não se estabeleceu unidade física para distâncias nem se testou o efeito
visual de modos de neblina. Tipos e destinos dos parâmetros são comprovados;
as convenções completas de cor, projeção e modos pertencem ao contrato do
runtime. Não se inferiu uma distribuição entre cenas inexistentes.

## G03 — MESH: cauda completa e suas 111 ocorrências

Depois de `string NUL name; string NUL resource`, seja `T` o início da cauda:

| Offset relativo | Tipo | Campo | Evidência |
| --- | --- | --- | --- |
| `T+0` | `u8` | `kind` | Seletor de criação/carregamento no consumidor. |
| `T+1` | `u8` | `layer_count` | Limite do laço de camadas; **4 em 111/111**. |
| `T+2`, repetido `layer_count` vezes | string ASCII NUL | `path` | Caminho de textura, frequentemente vazio. |
| Após cada `path` | `i32le flags; i32le blend; f32le u,v` | parâmetros da camada | `LoadTexture(path,flags)`, `TextureBlend(texture,blend)`, `ScaleTexture(texture,u,v)`; índice do laço em `EntityTexture`. |

As quatro entradas **não são subchunks**: não têm tag/comprimento. Cada uma
ocupa `strlen(path)+1+16` bytes. Logo a cauda ocupa
`2 + Σ(strlen(path)+17)` = **70 + Σ strlen(path)** para quatro camadas.
A fórmula fecha individualmente nos 111 registros (7.987 bytes de caudas).
Não há cauda opaca remanescente.

Exemplo `mesh`, cauda em `0x99`: `00 04`, seguido **quatro vezes** por
`00 | 09 00 00 00 | 02 00 00 00 | 00 00 80 3f | 00 00 80 3f`.
São string vazia, flags 9, blend 2, escalas 1/1. Tratar isso como uma
sequência de `u32` alinhados desde `T` produziria leitura incorreta.

| `kind` | Registros | Segunda string / destino comprovado no módulo |
| ---: | ---: | --- |
| 0 | 73 | Caminhos `.b3d`, 57 distintos; ramo `LoadMesh` (há alternativa `.GLM` no código, não exercida por estes bytes). |
| 2 | 8 | Oito caminhos `.png`; `LoadSprite`. |
| 3 | 1 | String vazia; `CreatePlane(2,0)`. |
| 4 | 26 | `"0"` (17) → `CreatePivot(0)`; `"2"` (9) → `CreateLight(2,0)`. É um subtipo textual, não caminho. |
| 5 | 2 | String vazia; ramo cria pivot; significado editorial do tipo **desconhecido**. |
| 8 | 1 | `col.bmp`; ramo cria pivot; papel desse nome **desconhecido**, sem carregamento dessa imagem neste ramo. |

Há 111 nomes MESH distintos. Os **69 valores distintos da segunda string**
são 57 caminhos B3D + 8 PNG + `col.bmp` + `""`, `"0"`, `"2"`.
Isso corrige a leitura anterior de “69 assets distintos”: a contagem era
de strings, não de arquivos carregados. Não se verificou existência nem se
abriu qualquer recurso referenciado.

| Tamanho da cauda | Registros | Explicação |
| ---: | ---: | --- |
| 70 | 100 | Quatro caminhos vazios. |
| 81 | 1 | `plane`: `sky\_dw.jpg` na camada 0. |
| 89 | 1 | `sprite003`: `..\common\smoke.png` na camada 0. |
| 90 | 6 | Cinco sprites `shrub_0[1-5].png` e `mesh062`/`sprites\logo_bbb.png`. |
| 92 | 2 | `sprite006`/`sprites\vase_plant.png`; `sprite009`/`sprites\palm_leave.png`. |
| 93 | 1 | `mesh072`/`textures\pool_water.jpg`. |

Distribuição **completa** dos parâmetros; valores decimais 0,2/0,15/0,5
representam os respectivos f32. Todos os 888 floats de camada são finitos,
positivos, entre aproximadamente 0,15 e 30.

| Camada | `(flags,blend,u,v)` | Ocorrências |
| --- | --- | ---: |
| 0 | `(9,2,1,1)` | 99 |
| 0 | `(13,2,1,1)` | 8 |
| 0 | `(9,2,30,30)` — `plane` | 1 |
| 0 | `(9,2,0.2,0.15)` — `mesh061`, caminho vazio | 1 |
| 0 | `(11,2,1,1)` — `sprite003` | 1 |
| 0 | `(9,2,0.5,0.5)` — `mesh072` | 1 |
| Cada uma de 1, 2, 3 | `(9,2,1,1)` | 103 por camada |
| Cada uma de 1, 2, 3 | `(9,1,1,1)` | 8 por camada |

Na camada 0 há 100 strings vazias e 11 não vazias/distintas. Nas camadas
1–3, todas as 333 strings são vazias. Dos oito `(13,2,1,1)`, sete são os
sprites de plantas e um é `mesh062` (logo); o sprite de fumaça usa 11.
Os oito blend 1 por camada 1–3 coincidem com os oito tipos 2.

**Comprovado:** tipos, tamanho, laços e parâmetros passados aos comandos.
**Desconhecido aqui:** significado individual dos bits de flags 9/11/13 e
dos códigos de blend, política para caminhos vazios, modos alternativos e
opções de tipos sem amostra. Não se converteu `ScaleTexture` em uma regra
inventada de repetição UV.

## G04 — ENTI: cabeçalho, níveis e propriedades

Os 181 nomes ENTI são distintos. Suas 111 referências textuais distintas
coincidem com os 111 nomes MESH, sem referência ausente e sem MESH não
referenciado. O consumidor faz `FindGMesh` (`M+0x11901`); isso confirma que
a segunda string seleciona um MESH, **não o nome do pai**.

Seja `T` o byte após as duas strings iniciais:

| Offset relativo | Tipo | Campo / aplicação comprovada | Distribuição entre 181 |
| --- | --- | --- | --- |
| `T+0` | `f32le` | shininess → `EntityShininess` | 0:175; 0,5:3; 1:3 |
| `T+4` | `f32le` | alpha → `EntityAlpha` | 1:178; ≈0,9:2; ≈0,7:1 |
| `T+8` | `f32le` | vermelho → `EntityColor`/`LightColor` | 255:165; 194:11; 191:3; 165:2 |
| `T+12` | `f32le` | verde | 255:165; 185:11; 191:3; 182:2 |
| `T+16` | `f32le` | azul | 255:165; 146:11; 189:5 |
| `T+20` | `u8` | blend → `EntityBlend` | 1:181 |
| `T+21` | `i32le` | efeitos → `EntityFX` | 1:146; 0:28; 17:7 |
| `T+25` | `u8` | visible: zero oculta, não zero mostra | 1:149; 0:32 |
| `T+26` | `u8` | quantidade de strings de opções | 4:181 |
| `T+27` em diante | `count` strings NUL | opções dependentes do tipo | 724 strings; sem padding |

O cabeçalho fixo tem **27 bytes**, não 28/32. Exemplo `casa`:

```text
0x2e27  00 00 00 00 | 00 00 80 3f | 00 00 7f 43 | 00 00 7f 43 | 00 00 7f 43
0x2e3b  01 | 01 00 00 00 | 01 | 04
0x2e42  00 00 00 00                         quatro strings vazias
0x2e46  45 46 52 4d 28 00 00 00            EFRM, payload de 40 bytes
```

As 905 leituras f32 desse cabeçalho são finitas: shininess 0–1, alpha
≈0,7–1, RGB 146–255. A interpretação como aparência é sustentada também
pelos consumidores, e não confundida com transformação. O código aplica
aparência conforme o tipo; isso não significa que cada pivot desenhe algo.

Distribuições completas das opções brutas (índices zero-based; `""` é vazia):

| Índice | Valores: frequência |
| ---: | --- |
| 0 | `""`:104; `"0"`:37; `"0.25 1024 1"`:30; `"200"`:2; `"15"`:2; `"16"`:2; `"10"`:2; `"5"`:1; `"2.0 1024 1"`:1 |
| 1 | `""`:103; `"1"`:33; `"0.0 90.0"`:26; `"2.0 1.5"`:7; `"1.0 1.0"`:6; `".3 .60"`:3; `".7 1.0"`:2; `"1.2 1.0"`:1 |
| 2 | `""`:144; `"2"`:8; `"5"`:7; `"1 10 0 1 0"`:5; `"1"`:4; `"0 1 0 1 0"`:3; `"1 20  0 1 0"`:2; `"1 5 0 1 0"`:2; `"0 4 0 1 0"`:2; `"0 2 0 1 0"`:2; `"1 12 0 1 0"`:1; `"1 20 0 1 0"`:1 |
| 3 | `""`:162; `"0.0 0.0"`:19 |

O duplo espaço em `"1 20  0 1 0"` é original. **Comprovado parcialmente:**
para sprites o código usa opções 0/1/2/3 em rotação, escala, modo de vista
e handle (`RotateSprite`, `ScaleSprite`, `SpriteViewMode`, `HandleSprite`).
Há ramos de luz/terreno/espelho e dados adicionais; sua interpretação
integral continua **desconhecida**, por isso o parser preserva strings
brutas, sem renomeá-las como parâmetros universais ou relações de pai.

Após essas strings, a sequência é **exatamente a mesma em 181/181**:

```text
GLWF
  ENVI -> AMBL, SKYB, CAME, FOGP
  MSHS -> 111 MESH
  ENTS -> 181 ENTI irmãos
    cabeçalho fixo + strings de opções
    EFRM: 40 bytes
    EANM: f32le limite_temporal + chunks EKFR de 40 bytes
    EFDS: zero ou mais chunks EFLD
      EFLD: string NUL chave + string NUL valor
```

São níveis de **contenção de chunks**, não uma árvore de pais entre ENTI.
Todos os filhos terminam exatamente no limite do pai. As caudas ENTI
somam 30.611 bytes e variam de 147 a 514. A fórmula por registro é
`27 + Σ(strlen(opção)+1) + 48 + (12+48*K) + (8+Σ(8+payload_EFLD))`,
com `K` keyframes. O mínimo 147 corresponde a quatro strings vazias,
um keyframe e EFDS vazio. O JSON fornece offsets, tamanhos e valores de
cada uma das 181 caudas, sem procurar tags por ocorrência ASCII.

| Registro interno | Total | Conteúdo / distribuição comprovada |
| --- | ---: | --- |
| `EFRM` | 181 | Sempre 40 bytes; dez f32. |
| `EANM` | 181 | Payload 52:180; 148:1 (`wc_door`). Scalar inicial 10:180; 3:1. |
| `EKFR`, dentro de EANM | 183 | Sempre 40 bytes; um em 180 entidades, três em `wc_door`. |
| `EFDS` | 181 | Vazio em 92; um EFLD em 87; quinze EFLD em duas. |
| `EFLD`, dentro de EFDS | 117 | Exatamente duas strings NUL; 1.882 bytes de payload, 2.818 contando cabeçalhos. |

EFLD tem 15 chaves distintas: `class` aparece 89 vezes (48 valores distintos);
as outras 14 aparecem duas vezes cada: `entity`, `sizes`, `colors`, `lifes`,
`alphas`, `damping`, `chaos`, `bounce`, **`strech`**, `rotate`, `rate`,
`pos_offset`, `speed_offset`, `global_speed`. São propriedades textuais,
não campos binários tipados por este parser. Exemplos comprovados:
`casa`: `class=house`; `conf_chair`: `class=confchair`; os dois conjuntos
com quinze campos têm `class=particle_emitter`. A semântica das propriedades
no jogo e a relação indicada por `entity` não foram executadas/validadas.

## G05 — transformações e hierarquia

`EFRM` e `EKFR` compartilham o mesmo layout de **dez f32le**. O primeiro
float é temporal, não X: `_freadglwframe` o guarda no slot `+0x24`, enquanto
os nove seguintes vão para `+0x00..+0x20`. `_fgentitysettime` usa `+0x24`
para comparar tempos de keyframes; os slots restantes alimentam os comandos
de transformação. Assim a associação posição/rotação/escala é **comprovada**.

| Offset no payload | Campo | EFRM: mínimo .. máximo | Distintos | Zeros / uns |
| --- | --- | --- | ---: | ---: |
| `+0` | tempo | 0 .. 0 | 1 | 181 / 0 |
| `+4` | posição X | -31,9573784 .. 36,6743011 | 164 | 8 / 0 |
| `+8` | posição Y | -1,43868876 .. 35,9293251 | 88 | 67 / 0 |
| `+12` | posição Z | -35,2991982 .. 35,4124260 | 160 | 0 / 0 |
| `+16` | rotação, argumento pitch | -70,4714737 .. 8,53773543e-7 | 6 | 175 / 0 |
| `+20` | rotação, argumento yaw | -180 .. 180 | 28 | 116 / 0 |
| `+24` | rotação, argumento roll | -15,9549904 .. 89,9999924 | 6 | 175 / 0 |
| `+28` | escala X | 0,300000012 .. 120 | 30 | 0 / 139 |
| `+32` | escala Y | 0,100000001 .. 1,29999995 | 7 | 0 / 170 |
| `+36` | escala Z | 0,449999988 .. 120 | 31 | 0 / 139 |

Todos os 1.810 floats EFRM são finitos; as escalas são estritamente positivas.
Há 114 rotações exatamente nulas e 132 escalas exatamente `(1,1,1)`;
161 escalas ficam a menos de `2e-6` de `(1,1,1)`. Pequenos resíduos e `-0`
não são descartados. Os zeros de pitch/yaw são todos negativos nos bytes;
dos 175 zeros de roll, só um tem bit de sinal. Contagens de distintos
numéricos agregam `+0` e `-0`; o JSON também informa `negative_zero`.

Exemplo `casa`, EFRM cabeçalho `0x2e46`, payload `0x2e4e..0x2e76`:

```text
00 00 00 00                              tempo 0
00 00 00 00  00 00 00 00  00 00 a0 40    posição (0,0,5)
00 00 00 80  00 00 00 80  00 00 00 00    rotação (-0,-0,+0)
00 00 80 3f  00 00 80 3f  00 00 80 3f    escala (1,1,1)
```

`conf_chair`, payload EFRM `0x2f10`: posição
`(2.451650619506836, 0.15000000596046448, -20.8045597076416)`, rotação
nula e escala `(1,1,1)`. Estes números não dependem de um render plausível.

Nos **183 EKFR**, todos os 1.830 floats são finitos. Posições, pitch e roll
são zero em todos; yaw é zero em 181 e tem dois valores não nulos.
Escala Y é sempre 1; X/Z são 1 em 180 e têm três valores próximos de 1
no único registro com animação adicional:

| ENTI / offset do payload EKFR | Tempo | Yaw | Escala X = Z (Y=1) |
| --- | ---: | ---: | ---: |
| `wc_door` / `0x5b91` | 0 | -0 | 0,9999997019767761 |
| `wc_door` / `0x5bc1` | 1 | -89,74189758300781 | 0,9999988675117493 |
| `wc_door` / `0x5bf1` | 3 | -89,32644653320312 | 0,999998927116394 |

O scalar EANM é um **limite temporal**: é armazenado no slot de entidade
`+0x34` e usado para limitar o argumento de `GEntitySetTime` ao intervalo
`[0,limite]`. Não foi chamado de FPS. Todos os outros EANM têm limite 10
e um único keyframe no tempo 0. Unidade do tempo em segundos continua
**desconhecida** nesta análise.

**Hierarquia comprovada nos bytes:** os 181 ENTI são filhos diretos de
ENTS; não há ENTI dentro de ENTI, identificador de pai decodificado nem
chunk de parentesco neste exemplar. A segunda string é referência MESH,
e EFRM/EKFR pertencem à entidade que os contém. Não há base para montar
uma árvore de entidades a partir dos nomes ou da propriedade `entity`.

**Limite dessa conclusão:** a árvore criada em execução pode ter nós
adicionais. O ramo de sprite copia um nó, nomeia-o `_child` e chama
`EntityParent` em `M+0x12302`, com o handle da própria entidade como pai;
não lê ali um pai serializado. As transformações base chegam a
`PositionEntity`/`RotateEntity`/`ScaleEntity` com argumento `global=0`
(coordenadas locais no contrato desses comandos). A relação exata entre
frames base, animação interpolada e nós gerados ainda requer uma tradução
completa do animador. Os valores próximos de ±90/180 e o uso de
`RotateEntity` sustentam graus como **inferência**; orientação dos eixos,
ordem de composição de Euler, handedness e conversão para outro motor
continuam **desconhecidas**, assim como unidade física das posições.

## G06 — evidência do consumidor Blitz (estática)

Foi lido, sem executar, o PE externo
`~/workspace/bbb-3d/unpacked/bbb3d-unpacked.exe`, SHA-256
`4aa74b885611b3162da1207cef99d1ac43e2770597dabe3b2a78a9af92fe01f1`.
Usaram-se `PE`/`module_tables` do [auditor de símbolos](../tools/fase2_simbolos.py)
para resolver as referências `rel`/`abs`, e `objdump -D -Mintel` nos bytes
originais. **Não** se tratou o alvo numérico aparente de uma instrução ainda
não relocada como endereço real. A base física do módulo é `0x130f9c`;
a base VA de armazenamento `S=0x10131b9c`, não a base de execução desconhecida.

| Evidência | Offsets no módulo BBB (`M+`) |
| --- | --- |
| Leitores byte/int/float/string | Entradas `0xec30 / 0xec70 / 0xecb0 / 0xecf0`; chamadas a `ReadByte/ReadInt/ReadFloat` em `0xec45/0xec85/0xecc5`. String lê bytes em `0xed07`, testa zero em `0xed0f`. |
| Dispatcher de tags | `_freadglwchunks=0xff90`; literais AMBL/SKYB/CAME/FOGP nos operandos `0x10127/0x1017e/0x101d5/0x1022c`. |
| ENVI: sequência de leitores | AMBL f32: `0x10579/0x1059d/0x105c1`; SKYB byte/string/f32/f32: `0x105ea/0x1062d/0x10646/0x1066a`; CAME cinco f32: `0x10693..0x10723`; FOGP byte em `0x1074c`, cinco f32 `0x1076b..0x107fb`. |
| Aplicação ENVI | `_fapplygenv=0x12fd0`; chamadas `AmbientLight=0x13040`, `LoadSkybox=0x13266` (também outros ramos de extensão), `CameraFogMode/Color/Range=0x13e14/0x13e8b/0x13ee4`, `CameraClsColor/Range=0x13f5b/0x13fb4`. |
| Geometria SKYB | `_floadskybox=0x7f60`; `ScaleMesh=0x8a30`, `PositionMesh=0x8a52`, com argumentos correspondentes aos dois f32. |
| MESH: cabeçalho e camada | `_freadglwmesh=0x10d20`; duas strings `0x10d72/0x10d90`, dois bytes `0x10da9/0x10db1`; camada string/int/int/f32/f32 `0x11406/0x1141f/0x11427/0x1142f/0x1143c`; laço `0x1159e..0x115b1`. |
| MESH: uso dos parâmetros | `LoadTexture=0x114be`, `TextureBlend=0x114ea`, `ScaleTexture=0x11509`, `EntityTexture=0x11539`. |
| ENTI: cabeçalho e opções | `_freadglwentity=0x117c0`; duas strings `0x11864/0x11882`; cinco f32 `0x11a17..0x11a73`; byte/int/byte/byte `0x11a8a/0x11a9c/0x11aae/0x11ac0`; laço de strings `0x11ad4..0x11b23`. |
| ENTI: aparência/visibilidade | `EntityShininess/Alpha/Color/Blend/FX=0x12844/0x12869/0x128b6/0x128e1/0x12906`; `ShowEntity/HideEntity=0x12a38/0x12a5d`; outro ramo usa `LightColor=0x129e9`. |
| Frames e tempo | `_freadglwframe=0x12e50`; dez leituras f32 `0x12ea1..0x12f70`, primeiro valor guardado em `+0x24`; `_fgentitysettime=0x14460`, clamp `0x144a4..0x14506`, comparação do tempo do keyframe `0x146f5..0x14749`. |
| Transformação base | No mesmo `_fgentitysettime`, slots do frame `+0/4/8` → `PositionEntity=0x145b2`; `+0xc/0x10/0x14` → `RotateEntity=0x14601`; `+0x18/0x1c/0x20` → `ScaleEntity=0x146a0`. |

Por exemplo, em `M+0x1141f` os bytes `e8 fc ff ff ff` são uma chamada cujo
patch `rel` em `M+0x11420` nomeia `_fglwreadint`; em `M+0x1142f`, a mesma
forma de instrução tem patch em `M+0x11430` nomeando `_fglwreadfloat`.
Isso diferencia os dois inteiros das duas escalas mesmo quando vários
valores constantes admitiriam outras leituras numéricas.

Para inspecionar esse trecho diretamente, sem gerar/copiar módulo binário:

```sh
objdump -D -Mintel --start-address=0x10142f91 --stop-address=0x10143152 \
  ~/workspace/bbb-3d/unpacked/bbb3d-unpacked.exe
```

Os limites são `S+0x113f5` e `S+0x115b6`. A resolução simbólica vem das
tabelas do recurso explicadas em [FASE2-simbolos](FASE2-simbolos.md), não
do texto dos alvos aparentes do objdump. `_floadglworld=M+0xf3a0` continua
sendo a entrada catalogada; esta rodada examinou os trechos consumidores
necessários, sem alegar tradução integral de todos os corpos do módulo.

## Comparação com outros GLW

Busca recursiva, sem distinção de caixa na extensão, em toda a instalação
externa `~/workspace/bbb-3d/installed/app/`: **1 arquivo `.glw`**, o próprio
`gfx/scene/house.glw`, com 111 MESH, 181 ENTI, 183 EKFR e 117 EFLD.
**Não há segunda amostra BBB para comparar layouts.** Isso não comprova
universalidade do esquema em outros jogos/versões. A instalação Casa e
suas cópias no repositório não foram usadas como comparação nesta rodada.

## Reprodução e alcance do check

Da raiz do repositório, sem dependências externas e sem escrever arquivos:

```sh
python3 -B tools/fase2_glw.py --check
python3 -B tools/fase2_glw.py --json
# Entradas explícitas também aceitam arquivos ou diretórios:
python3 -B tools/fase2_glw.py --check ~/workspace/bbb-3d/installed/app/
```

O padrão descobre `.glw` recursivamente nessa instalação externa, relativa
ao diretório pai do repositório. `--check` valida: envelope completo,
comprimentos em todos os níveis, tags/ordem do perfil observado, strings
NUL limitadas ao payload pai, contadores de camadas/opções, tamanho exato
dos frames, floats finitos, unicidade de nomes e referências ENTI→MESH.
Toda folha e todo contêiner precisam terminar no limite, incluindo o
arquivo externo. Não pula tags desconhecidas nem aceita caudas opacas.
Retorna 1 com offset/contexto em erro. Não exige números/hash fixos de
house para aprovar outra amostra estruturalmente válida; os imprime para
comparação. O formato fora do perfil documentado é rejeitado explicitamente.

`--json` faz a mesma validação e imprime no stdout todos os registros,
limites físicos, campos e estatísticas: distribuições das camadas/opções,
classes e chaves; mínimo/máximo/distintos/zeros/uns/zeros negativos dos
frames. Não abre os caminhos encontrados dentro do GLW nem gera assets.

Além do check positivo no original e da saída JSON, foram rejeitadas **21
mutações sintéticas em memória** (truncamento, comprimentos internos, tags,
strings, contadores, float não finito, nomes duplicados e referências).
Também foram conferidas 15 chamadas do consumidor diretamente nos bytes e
nas tabelas de relocação do PE. Nenhum original foi alterado.

## Lacunas atualizadas

- **L05-V — aberta:** significado normativo de 100, versões alternativas,
  ordem/obrigatoriedade universal das tags e tratamento runtime de tags
  desconhecidas. O parser especifica apenas o perfil observado.
- **L05-E — estrutura e destinos resolvidos neste exemplar:** tipos e
  aplicação dos 15 f32, dois bytes e caminho ENVI comprovados. Restam
  unidades físicas e contrato completo dos modos do runtime, sem ensaio visual.
- **L05-M — caudas resolvidas neste exemplar:** 111/111 totalmente consumidas;
  seletor, contador e quatro entradas de textura comprovados. Restam bits de
  flags/blend, comportamento de recursos vazios e semântica editorial dos
  tipos 5/8 e variantes não amostradas. Não há importador B3D/GLM implementado.
- **L05-R — parcialmente resolvida:** segunda string ENTI é buscada por
  `FindGMesh` e todos os nomes casam. Permanecem regras de caminho/caixa,
  duplicatas no runtime e recursos ausentes; nenhum asset referenciado foi aberto.
- **L05-T — estrutura e slots resolvidos neste exemplar:** 181 cabeçalhos,
  181 frames base, 183 keyframes e 117 campos percorridos; posição/rotação/
  escala, tempo e limite temporal ligados aos consumidores. Não há pai
  serializado identificado. Restam contrato integral das quatro opções por
  tipo, propriedades do jogo, composição/interpolação da animação, hierarquia
  criada em execução, eixos, ordem de Euler e unidades.

**Rodou:** parser/check estático, estatística de todos os registros e
inspeção estática dos trechos Blitz necessários. **Não rodou:** nenhum jogo,
nenhum render, carregamento de modelos/texturas, execução do módulo Blitz
ou simulação da hierarquia/animação. Sem commit ou push nesta rodada.
