# Fase 2 — contrato dos símbolos e do módulo Blitz

Validação do checkpoint em 2027-01-02, sobre HEAD `8e9f0d8`. Este documento
complementa o [inventário inicial](FASE2-inventario.md), sem reescrever suas
conclusões históricas. BBB permanece a primeira referência de implementação;
Casa fornece comparação independente. Nenhum commit foi feito pelo executor.

**Resultado:** os símbolos têm agora domínio e base verificáveis. O módulo
Blitz está no recurso PE `10/1111/1033`, com bytes de código/dados e três
tabelas de ligação. Os 7.799 corpos C exportados pertencem ao acervo Ghidra
existente; sua documentação completa não significa que os corpos do módulo
Blitz tenham sido exportados. Nenhuma função `_f` definida no módulo tem uma
entrada C exata nesse acervo.

## Contrato e fontes

O [gerador](../tools/fase2_simbolos.py) usa somente Python e sua biblioteca
padrão. Lê os executáveis **desempacotados**, os `.c` externos e os índices
documentais locais; não inicia executáveis nem copia binários ou assets.
Por padrão, procura os originais no diretório pai deste repositório:

| Jogo / chave | PE relativo a `~/workspace/` | Corpos C externos |
| --- | --- | --- |
| BBB / `bbb` | `bbb-3d/unpacked/bbb3d-unpacked.exe` | `bbb-3d/decomp/*.c` |
| Casa / `cas` | `casa-dos-artistas/unpacked/casa3d-unpacked.exe` | `casa-dos-artistas/decomp/*.c` |

Identidade SHA-256 dos PEs lidos:

```text
BBB  4aa74b885611b3162da1207cef99d1ac43e2770597dabe3b2a78a9af92fe01f1
Casa 1b691308edfc3ab1987a896437c68b81710a5acd925e934c93a49c8fc4f25f25
```

Fontes auxiliares: `docs/wave1/data/funcs-{bbb,casa}.txt` para conferir o
conjunto `_f`, `docs/wave4/data/globals-{bbb,casa}.txt` para auditar o índice
histórico, e `docs/wave*/*.md` para localizar traduções pelo par jogo/VA.
A existência de uma tradução é vínculo documental, sem revalidar aqui toda
a semântica desses relatórios.

**Símbolo** é um nome distinto na união das três tabelas do módulo; não é
sinônimo de função. Registros do runtime não referenciados pelo módulo ficam
no inventário de runtime, fora do total de símbolos. A família é lexical:
`_f`, `_tt`, `_` seguido de dígito, ou `outro`. Os rótulos numéricos não são
classificados automaticamente como funções, globais ou tipos.

## Bases e endereços

Todos os offsets e VAs escritos com `0x` são hexadecimais; contagens e
comprimentos sem prefixo são decimais. Os dois PEs têm ImageBase
`0x10000000`. O RVA é relativo à ImageBase; sua conversão para offset físico
usa a seção PE correspondente: `PointerToRawData + RVA - VirtualAddress`.
Somar apenas a ImageBase a um valor histórico não recupera o destino.

| Campo | BBB | Casa |
| --- | --- | --- |
| Entrada PE / export `_bbWinMain@0` | `0x1000147e` | `0x10001473` |
| Export `runtimeGetRuntime` | `0x100013d8` | `0x100013cd` |
| RVA do recurso `10/1111/1033` | `0x131b98` | `0x16d398` |
| Offset físico do recurso | `0x130f98` | `0x16c798` |
| Comprimento do recurso | 1.579.227 | 1.751.849 |
| Comprimento do bloco (`module_size`) | 897.012 | 962.420 |
| Início físico dos bytes do bloco (`module_file`) | `0x130f9c` | `0x16c79c` |
| VA de armazenamento desses bytes (`S`) | `0x10131b9c` | `0x1016d39c` |

Seja `B` a base devolvida pela alocação em execução e `d` o offset de uma
definição. Seu endereço de execução será `B+d`; **B não foi observado** nesta
análise estática. O endereço dos bytes armazenados é `S+d`, e seu offset
físico é `module_file+d`. `S+d` não é o endereço de execução do módulo.

Exemplo BBB: `_frunbbb` tem definição em `M+0xcf3d0`, bytes no arquivo em
`0x20036c` e VA de armazenamento `0x10200f6c`; sua entrada da tabela começa
em `0x22a27a`. São três coordenadas distintas. `__MAIN` define `M+0`; o
catálogo o conserva como `modulo_dado_ou_rotulo`, porque essa categoria é
conservadora e não uma classificação semântica de cada entrada.

## E01 — estrutura do recurso, confirmada pelos bytes

`PE.resource()` percorre os diretórios PE pelo caminho numérico
`(10, 1111, 1033)` — tipo RCDATA, ID 1111, idioma 1033. `module_tables()`
consome a folha inteira, sem sobras, no seguinte formato observado:

```text
u32le comprimento_do_bloco
byte[comprimento_do_bloco] código/dados armazenados
u32le quantidade_def
  repetir: nome ASCII terminado em NUL; u32le offset_no_bloco
u32le quantidade_rel
  repetir: nome ASCII terminado em NUL; u32le offset_do_patch_no_bloco
u32le quantidade_abs
  repetir: nome ASCII terminado em NUL; u32le offset_do_patch_no_bloco
```

| Tabela | BBB: entradas / offset físico do contador | Casa: entradas / offset físico do contador |
| --- | --- | --- |
| `def` | 11.306 / `0x20bf90` | 12.967 / `0x257710` |
| `rel` | 26.894 / `0x22c923` | 31.689 / `0x27cc31` |
| `abs` | 8.588 / `0x294a71` | 9.674 / `0x2f712f` |

As definições são únicas por nome; todos os valores estão dentro do bloco,
e cada patch tem quatro bytes disponíveis. Um nome pode aparecer em vários
patches. `def@...` identifica o início físico da entrada que contém o nome,
não o início do corpo nem o campo numérico isolado.

O gerador também exige o prólogo `53 56 57 55` em todas as 1.097/1.159
definições `_f` BBB/Casa e o primeiro `u32le` igual a 5 nas 112/115 definições
`_tt`. São verificações locais de bytes; não demonstram assinaturas,
extensões dos corpos ou o esquema completo dos tipos.

## E02 — consumidor das tabelas e relocação

Fontes conferidas diretamente: BBB `decomp/10001680.c`, `10001a24.c`,
`10001aa9.c` e `1000147e.c`; Casa `10001675.c` e `10001473.c`.
Os nomes C são endereços das exportações Ghidra externas. Traduções úteis:
[carregador BBB](wave11/bbb-10001680.md),
[entrada BBB](wave13/bbb-1000147e.md) e
[entrada Casa](wave15/cas-10001473.md).

O carregador BBB busca o recurso de tipo 10 e ID `0x457` (=1111), lê seu
comprimento inicial, aloca o bloco e copia os bytes. A primeira tabela
insere no mapa nomes com destino `B+offset`; o auxiliar `10001a24.c` lê
nome NUL e inteiro e soma `DAT_100fa6c0`. As duas tabelas seguintes usam o
nome para resolver o destino. Para um patch em `P=B+offset_do_patch`, alvo
resolvido `T` e inteiro de 32 bits original `v`, o pseudocódigo aplica:

```text
rel: novo_u32 = v + T - P
abs: novo_u32 = v + T
```

As operações de palavra são interpretadas módulo 2^32. Não substituir
`P` por `P+4` nessa fórmula: o adendo já presente nos bytes faz parte da
relocação. O gerador confere os limites e inventaria as posições; não
aplica patches nem executa o bloco. Essa leitura do carregador corrige a
interpretação histórica dos nomes como “mídias”: aqui são entradas de
ligação de código/dados.

Após carregar e ligar, `bbWinMain` passa o ponteiro do bloco ao método
`+0x24` do runtime. Isso estabelece a ligação estática entre o recurso e
o fluxo de inicialização; não demonstra ainda menus, regras ou estados
de jogo. A base alocada é `DAT_100fa6c0` no BBB e `DAT_1012ab80` na Casa.

## E03 — registro do runtime e vínculo a corpos existentes

`registry()` lê chamadas `(*param_1)(assinatura, destino)` nos `.c` e
recupera a string ASCII no VA correspondente do PE. Mantém a assinatura
original e o destino literal `FUN_`, `LAB_` ou `DAT_`. A chave segue o
carregador: assinatura iniciada por `_` ganha mais um `_`; nos demais
casos, extrai-se o nome do comando, converte-se para minúsculas e antepõe-se
`_f`. Exemplos: `_bbAbs` → `__bbAbs`; `$Trim$string` → `_ftrim`.

Âncoras BBB: `1000501e.c` registra os auxiliares Blitz e os descritores de
tipo; `1000bedf.c` registra comandos 3D. Ver
[registro Blitz](wave16/bbb-1000501e.md) e
[registro 3D](wave24/bbb-1000bedf.md). Cada linha do catálogo informa
arquivo/linha do registro e VA da string. Isso comprova o vínculo do nome
ao destino registrado, sem atribuir a esse handler a lógica BBB inteira.

| Registro / cobertura exata | BBB | Casa |
| --- | ---: | ---: |
| Chaves registradas no runtime | 575 | 588 |
| Símbolos externos usados pelo módulo | 363 | 389 |
| Externos sem registro correspondente | 0 | 0 |
| Registros também definidos pelo módulo | 1 (`_ftrim`) | 1 (`_ftrim`) |
| Handlers externos | 360 | 386 |
| Handlers com `.c` e tradução no VA exato | 192 | 66 |
| Handlers sem cobertura exata (L02-H) | 168 | 320 |
| Descritores de dados externos | 3 | 3 |

A definição do módulo prevalece sobre o registro homônimo; por isso
`_ftrim` não é contado como import. Os três descritores usados são
`__bbIntType`, `__bbFltType`, `__bbStrType`; a regra do gerador é
destino `DAT_` e chave terminada em `Type`.

`corpo_C=1` exige arquivo `decomp/<VA exato>.c`. Uma entrada `LAB_` pode
apontar para código contido em outro corpo exportado: ausência de arquivo
exato não prova ausência de instruções. Uma tradução do registrador
comprova o registro, sem substituir a tradução do destino.

## Totais e revisão do índice histórico

| Conjunto | BBB | Casa |
| --- | ---: | ---: |
| Símbolos distintos | 11.669 | 13.356 |
| Nomeados (exclui rótulos numéricos) | 1.711 | 1.813 |
| Rótulos numéricos | 9.958 | 11.543 |
| Família `_f`, módulo + runtime | 1.420 | 1.506 |
| `_f` definidos no módulo | 1.097 | 1.159 |
| `_f` externos de runtime | 323 | 347 |
| `_f` com entrada C exata | 170 | 52 |
| `_f` sem entrada C exata | 1.250 | 1.454 |
| Família `_tt` | 112 | 115 |
| Família `outro` | 179 | 192 |
| Definições totais no módulo | 11.306 | 12.967 |
| Entradas C exatas dos símbolos do módulo | 0 | 0 |
| Corpos C existentes no acervo inteiro | 4.083 | 3.716 |

Os índices antigos de globais têm 923 entradas BBB e 1.010 Casa: 500/556
valores coincidem com **definições**, 421/452 com **posições de patch**, e
2/2 ficam fora das tabelas. Os nomes ausentes são `_child` e `_leave` em
ambos os jogos. Logo, o índice mistura domínios; seu valor não pode ser
tratado uniformemente como endereço de dado ou função. A coluna
`historico` preserva a entrada antiga para comparação; não é uma segunda
fonte de endereço resolvido. A origem desses dois nomes permanece aberta.

## Lacunas L01 e L02

**L01 — módulo Blitz.** A localização do bloco, as bases de armazenamento e
o vínculo símbolo → offset foram demonstrados. Permanecem:

- **L01-C:corpo_modulo_nao_exportado:** exportar/desmontar os corpos das
  1.097 funções BBB e 1.159 Casa a partir do módulo, preservando adendos e
  referências; recuperar assinaturas, fluxo e comportamento. Os bytes
  existem no recurso; falta sua representação C exata no acervo atual.
- **L01-T:tipo_extensao_nao_demonstrados:** identificar significado, tipo,
  extensão e uso de rótulos/dados, inclusive os `_tt`. Nome, tag 5 ou
  distância até o próximo símbolo não bastam para provar um layout.
- **L01-H (narrativa):** explicar `_child`/`_leave` do índice histórico e
  a extração que os produziu. Não inventar destinos para incluí-los no TSV.

**L02 — fronteira jogo/runtime.** Os 363/389 externos têm registro estático,
mas isso não recupera os locais de chamada nem o contrato de cada chamada
do jogo. **L02-H:handler_sem_exportacao_C_exata** identifica os 168/320
handlers sem par corpo/tradução exato. É necessário localizar seus limites
e ABI, conferindo os consumidores do módulo. `dado_sem_corpo` marca os
descritores de dados e não exige artificialmente um corpo de função.
Os nomes das funções próprias sugerem sistemas, mas qualquer descrição de
suas regras continua **inferência** até analisar seus corpos.

## Artefatos e reprodução

- [simbolos.tsv](fase2/simbolos.tsv): união integral das tabelas, uma linha
  por jogo/símbolo, incluindo todos os rótulos numéricos. `definicao_M` é o
  offset de definição; `definicao_arquivo` é o início da entrada da tabela;
  `destino_arquivo` aponta aos bytes do destino. Os campos `patches_rel` e
  `patches_abs` listam offsets no bloco. Para imports, os campos de definição
  ficam vazios e o destino é o VA estático do runtime.
- [runtime.tsv](fase2/runtime.tsv): todos os registros, incluindo os não
  usados e os sombreados; separa tradução do registrador e do destino.
- [simbolos-resumo.json](fase2/simbolos-resumo.json): hashes, bases,
  contagens e resultados das verificações do gerador.
- [simbolos-catalogo.md](fase2/simbolos-catalogo.md): catálogo nomeado do
  checkpoint, conservado; a seção abaixo é gerada pelo script atual.
  Rótulos numéricos permanecem integralmente no TSV.

Reprodução a partir da raiz do repositório, com os originais disponíveis:

```sh
python3 tools/fase2_simbolos.py
python3 tools/fase2_simbolos.py --check
```

Para outra raiz externa, usar `--originais /caminho/que/contem/os/dois/jogos`.
O relatório narrativo deve existir antes da primeira execução: o gerador
preserva o prefixo e substitui o conteúdo após seu marcador. Não escreve
nos originais. `--check` compara as quatro saídas sem gravá-las; o catálogo
separado do checkpoint não é uma saída do `main()` atual.

Resultado da reprodução desta retomada: os dois TSVs e o catálogo separado
ficaram idênticos ao checkpoint. O JSON ganhou somente os campos
`function_prologues_verified` (BBB 1.097, Casa 1.159) e
`type_tags_5_verified` (BBB 112, Casa 115), já calculados pelo gerador em
disco e ausentes no JSON interrompido. Nenhum total anterior mudou.
O documento presente é novo e recebe o catálogo após o marcador. A segunda
verificação por `--check` terminou em `CHECK OK`. A comparação das linhas
das tabelas do catálogo separado com as regeneradas também foi idêntica,
normalizando somente o caminho relativo dos links. A conferência por
conjuntos confirmou novamente 4.083/4.083 corpos BBB e 3.716/3.716 Casa
com relatório por VA: 7.799/7.799 no total.

**O que roda:** a auditoria estática Python dos dois PEs e a produção e
comparação dos catálogos. **O que não foi executado:** binários originais,
relocação em memória, módulo Blitz, renderização, menus, simulação social,
provas, saves ou rede. Não há jogo jogável entregue por esta análise.

<!-- CATALOGO GERADO: python3 tools/fase2_simbolos.py -->

## Catálogo integral gerado — símbolos nomeados BBB e Casa

Gerado por `python3 tools/fase2_simbolos.py`; evidências e lacunas definidas acima.

Uma linha por par jogo/símbolo. Rótulos que começam por `_` + dígito estão integralmente no TSV. 
`M+` é offset no bloco alocado; `S=` é VA de armazenamento dos bytes, **não VA de execução**. 
“sem C” significa ausência de entrada exata exportada; uma tradução do registrador prova o registro, não substitui o handler.

### BBB

| Símbolo | Origem/domínio | Corpo / endereço | Evidência | Lacuna |
| --- | --- | --- | --- | --- |
| `__DATA` | modulo_dado_ou_rotulo | M+0xdaa98; S=0x1020c634; sem C | def@0x225aff;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `__MAIN` | modulo_dado_ou_rotulo | M+0x0; S=0x10131b9c; sem C | def@0x225b0a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `__bbAbs` | runtime_handler | 0x10004d83; [wave226/bbb-10004d83.md](wave226/bbb-10004d83.md) | 1000501e.c:47;string@0x100de94c;E03 | — |
| `__bbDimArray` | runtime_handler | 0x10004448; [wave118/bbb-10004448.md](wave118/bbb-10004448.md) | 1000501e.c:19;string@0x100deae0;E03 | — |
| `__bbFAbs` | runtime_handler | 0x10004db0; sem C/tradução exata | 1000501e.c:50;string@0x100de934;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbFPow` | runtime_handler | 0x10004e14; sem C/tradução exata | 1000501e.c:53;string@0x100de91c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbFSgn` | runtime_handler | 0x10004dc2; [wave167/bbb-10004dc2.md](wave167/bbb-10004dc2.md) | 1000501e.c:51;string@0x100de92c;E03 | — |
| `__bbFltType` | runtime_dado | 0x100fa808; sem C/tradução exata | 1000501e.c:6;string@0x100deb94;E03 | dado_sem_corpo |
| `__bbIntType` | runtime_dado | 0x100fa80c; sem C/tradução exata | 1000501e.c:5;string@0x100deba0;E03 | dado_sem_corpo |
| `__bbMod` | runtime_handler | 0x10004da4; sem C/tradução exata | 1000501e.c:49;string@0x100de93c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjCompare` | runtime_handler | 0x100046da; sem C/tradução exata | 1000501e.c:30;string@0x100dea38;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjDelete` | runtime_handler | 0x100045aa; [wave58/bbb-100045aa.md](wave58/bbb-100045aa.md) | 1000501e.c:26;string@0x100dea78;E03 | — |
| `__bbObjDeleteEach` | runtime_handler | 0x10004669; sem C/tradução exata | 1000501e.c:27;string@0x100dea64;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjEachFirst` | runtime_handler | 0x10004797; sem C/tradução exata | 1000501e.c:37;string@0x100de9d8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjEachNext` | runtime_handler | 0x100047b8; [wave218/bbb-100047b8.md](wave218/bbb-100047b8.md) | 1000501e.c:38;string@0x100de9c8;E03 | — |
| `__bbObjFirst` | runtime_handler | 0x10004734; [wave230/bbb-10004734.md](wave230/bbb-10004734.md) | 1000501e.c:33;string@0x100dea14;E03 | — |
| `__bbObjFromHandle` | runtime_handler | 0x10004a72; [wave187/bbb-10004a72.md](wave187/bbb-10004a72.md) | 1000501e.c:41;string@0x100de998;E03 | — |
| `__bbObjInsBefore` | runtime_handler | 0x10004752; [wave218/bbb-10004752.md](wave218/bbb-10004752.md) | 1000501e.c:35;string@0x100de9f8;E03 | — |
| `__bbObjLast` | runtime_handler | 0x10004743; sem C/tradução exata | 1000501e.c:34;string@0x100dea08;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjNew` | runtime_handler | 0x100044d0; sem C/tradução exata | 1000501e.c:25;string@0x100dea88;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjNext` | runtime_handler | 0x10004700; [wave193/bbb-10004700.md](wave193/bbb-10004700.md) | 1000501e.c:31;string@0x100dea2c;E03 | — |
| `__bbObjPrev` | runtime_handler | 0x1000471a; [wave191/bbb-1000471a.md](wave191/bbb-1000471a.md) | 1000501e.c:32;string@0x100dea20;E03 | — |
| `__bbObjRelease` | runtime_handler | 0x10004690; [wave173/bbb-10004690.md](wave173/bbb-10004690.md) | 1000501e.c:28;string@0x100dea54;E03 | — |
| `__bbObjStore` | runtime_handler | 0x100046bc; [wave208/bbb-100046bc.md](wave208/bbb-100046bc.md) | 1000501e.c:29;string@0x100dea48;E03 | — |
| `__bbObjToHandle` | runtime_handler | 0x10004a04; [wave136/bbb-10004a04.md](wave136/bbb-10004a04.md) | 1000501e.c:40;string@0x100de9ac;E03 | — |
| `__bbReadStr` | runtime_handler | 0x10004c10; sem C/tradução exata | 1000501e.c:46;string@0x100de954;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbRestore` | runtime_handler | 0x10004ad8; sem C/tradução exata | 1000501e.c:43;string@0x100de97c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbSgn` | runtime_handler | 0x10004d8e; sem C/tradução exata | 1000501e.c:48;string@0x100de944;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbStrCompare` | runtime_handler | 0x1000414b; sem C/tradução exata | 1000501e.c:12;string@0x100deb44;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbStrConcat` | runtime_handler | 0x1000411c; sem C/tradução exata | 1000501e.c:13;string@0x100deb34;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbStrConst` | runtime_handler | 0x100042b5; [wave164/bbb-100042b5.md](wave164/bbb-100042b5.md) | 1000501e.c:18;string@0x100deaec;E03 | — |
| `__bbStrFromFloat` | runtime_handler | 0x10004245; [wave113/bbb-10004245.md](wave113/bbb-10004245.md) | 1000501e.c:17;string@0x100deaf8;E03 | — |
| `__bbStrFromInt` | runtime_handler | 0x100041b0; [wave113/bbb-100041b0.md](wave113/bbb-100041b0.md) | 1000501e.c:15;string@0x100deb18;E03 | — |
| `__bbStrLoad` | runtime_handler | 0x10004091; sem C/tradução exata | 1000501e.c:9;string@0x100deb70;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbStrRelease` | runtime_handler | 0x100040ee; [wave222/bbb-100040ee.md](wave222/bbb-100040ee.md) | 1000501e.c:10;string@0x100deb60;E03 | — |
| `__bbStrStore` | runtime_handler | 0x10004107; [wave222/bbb-10004107.md](wave222/bbb-10004107.md) | 1000501e.c:11;string@0x100deb54;E03 | — |
| `__bbStrToFloat` | runtime_handler | 0x1000421c; [wave205/bbb-1000421c.md](wave205/bbb-1000421c.md) | 1000501e.c:16;string@0x100deb08;E03 | — |
| `__bbStrToInt` | runtime_handler | 0x1000418a; [wave210/bbb-1000418a.md](wave210/bbb-1000418a.md) | 1000501e.c:14;string@0x100deb28;E03 | — |
| `__bbStrType` | runtime_dado | 0x100fa804; sem C/tradução exata | 1000501e.c:7;string@0x100deb88;E03 | dado_sem_corpo |
| `__bbUndimArray` | runtime_handler | 0x100043d1; sem C/tradução exata | 1000501e.c:20;string@0x100dead0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbVecAlloc` | runtime_handler | 0x100042ea; [wave213/bbb-100042ea.md](wave213/bbb-100042ea.md) | 1000501e.c:22;string@0x100deab0;E03 | — |
| `__bbVecFree` | runtime_handler | 0x10004315; [wave107/bbb-10004315.md](wave107/bbb-10004315.md) | 1000501e.c:23;string@0x100deaa4;E03 | — |
| `_aagame_memoria_pieces` | modulo_dado_ou_rotulo | M+0xd0bc0; S=0x1020275c; sem C | def@0x225b15;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_aagame_puzzles_pieces` | modulo_dado_ou_rotulo | M+0xd0bdc; S=0x10202778; sem C | def@0x225b30;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_aasciitoscancode` | modulo_dado_ou_rotulo | M+0xd09b8; S=0x10202554; sem C | def@0x225b4b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_adkeylist` | modulo_dado_ou_rotulo | M+0xd0b44; S=0x102026e0; sem C | def@0x225b61;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_agcargs` | modulo_dado_ou_rotulo | M+0xd0c1c; S=0x102027b8; sem C | def@0x225b70;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_aglw_stack` | modulo_dado_ou_rotulo | M+0xd0a08; S=0x102025a4; sem C | def@0x225b7d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_agparsedstr` | modulo_dado_ou_rotulo | M+0xd09f0; S=0x1020258c; sem C | def@0x225b8d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_amd5_x` | modulo_dado_ou_rotulo | M+0xd0b54; S=0x102026f0; sem C | def@0x225b9e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_anumpadscancodes` | modulo_dado_ou_rotulo | M+0xd09c8; S=0x10202564; sem C | def@0x225baa;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ascancodetoascii` | modulo_dado_ou_rotulo | M+0xd09a4; S=0x10202540; sem C | def@0x225bc0;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_atxv` | modulo_dado_ou_rotulo | M+0xd0b10; S=0x102026ac; sem C | def@0x225bd6;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_faccentmapisaccent` | modulo_funcao | M+0x1650; S=0x101331ec; sem C | def@0x225be0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_faccentmapresult` | modulo_funcao | M+0x1750; S=0x101332ec; sem C | def@0x225bf8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_faccepttcpstream` | runtime_handler | 0x1001a5ea; [wave155/bbb-1001a5ea.md](wave155/bbb-1001a5ea.md) | 1001a713.c:21;string@0x100e20dc;E03 | — |
| `_facos` | runtime_handler | 0x1001df0a; sem C/tradução exata | 1001e08d.c:9;string@0x100e2680;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_factivetextures` | runtime_handler | 0x1000ba4d; sem C/tradução exata | 1000bedf.c:18;string@0x100e08b8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_faddtriangle` | runtime_handler | 0x10008081; [wave153/bbb-10008081.md](wave153/bbb-10008081.md) | 1000bedf.c:73;string@0x100e0220;E03 | — |
| `_faddvertex` | runtime_handler | 0x10007fce; [wave107/bbb-10007fce.md](wave107/bbb-10007fce.md) | 1000bedf.c:72;string@0x100e0240;E03 | — |
| `_fadminwindowevent` | modulo_funcao | M+0xa53f0; S=0x101d6f8c; sem C | def@0x225c0e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fadminwindowpopulate` | modulo_funcao | M+0xa51d0; S=0x101d6d6c; sem C | def@0x225c25;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_faligntovector` | runtime_handler | 0x1000b608; [wave16/bbb-1000b608.md](wave16/bbb-1000b608.md) | 1000bedf.c:200;string@0x100df23c;E03 | — |
| `_fambientlight` | runtime_handler | 0x10006826; [wave160/bbb-10006826.md](wave160/bbb-10006826.md) | 1000bedf.c:11;string@0x100e097c;E03 | — |
| `_fanchorfunction` | modulo_funcao | M+0x28620; S=0x1015a1bc; sem C | def@0x225c3f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanchorpaint` | modulo_funcao | M+0x28880; S=0x1015a41c; sem C | def@0x225c54;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanchorprocesswmsg` | modulo_funcao | M+0x286d0; S=0x1015a26c; sem C | def@0x225c66;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanglediff` | modulo_funcao | M+0x2fd0; S=0x10134b6c; sem C | def@0x225c7e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanglescontrolpoints` | modulo_funcao | M+0x2c50; S=0x101347ec; sem C | def@0x225c8e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanglesinterpolate` | modulo_funcao | M+0x3160; S=0x10134cfc; sem C | def@0x225ca8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanglesx` | modulo_funcao | M+0x32d0; S=0x10134e6c; sem C | def@0x225cc0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanglesy` | modulo_funcao | M+0x3300; S=0x10134e9c; sem C | def@0x225cce;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanglesz` | modulo_funcao | M+0x3330; S=0x10134ecc; sem C | def@0x225cdc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanimate` | runtime_handler | 0x1000a170; sem C/tradução exata | 1000bedf.c:202;string@0x100df1e0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fanimategentity` | modulo_funcao | M+0x159e0; S=0x1014757c; sem C | def@0x225cea;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanimating` | runtime_handler | 0x1000a3a3; [wave213/bbb-1000a3a3.md](wave213/bbb-1000a3a3.md) | 1000bedf.c:209;string@0x100df104;E03 | — |
| `_fanimseq` | runtime_handler | 0x1000a343; [wave208/bbb-1000a343.md](wave208/bbb-1000a343.md) | 1000bedf.c:206;string@0x100df140;E03 | — |
| `_fanimtime` | runtime_handler | 0x1000a362; [wave178/bbb-1000a362.md](wave178/bbb-1000a362.md) | 1000bedf.c:207;string@0x100df12c;E03 | — |
| `_fappendbitstream` | modulo_funcao | M+0x1c140; S=0x1014dcdc; sem C | def@0x225cff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fapplygenv` | modulo_funcao | M+0x12fd0; S=0x10144b6c; sem C | def@0x225d15;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fapplylightmap` | modulo_funcao | M+0x32600; S=0x1016419c; sem C | def@0x225d25;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fapptitle` | runtime_handler | 0x1000336f; sem C/tradução exata | 100037f3.c:7;string@0x100de6c4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_farray_delete` | modulo_funcao | M+0x44010; S=0x10175bac; sem C | def@0x225d39;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_get` | modulo_funcao | M+0x43f40; S=0x10175adc; sem C | def@0x225d4c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_insert` | modulo_funcao | M+0x43d00; S=0x1017589c; sem C | def@0x225d5c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_iterateend` | modulo_funcao | M+0x444f0; S=0x1017608c; sem C | def@0x225d6f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_iteratenext` | modulo_funcao | M+0x44360; S=0x10175efc; sem C | def@0x225d86;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_iteratestart` | modulo_funcao | M+0x44240; S=0x10175ddc; sem C | def@0x225d9e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_push` | modulo_funcao | M+0x43a90; S=0x1017562c; sem C | def@0x225db7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_usedmemory` | modulo_funcao | M+0x44160; S=0x10175cfc; sem C | def@0x225dc8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farraysize` | modulo_funcao | M+0x439f0; S=0x1017558c; sem C | def@0x225ddf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fasc` | runtime_handler | 0x1001db77; [wave154/bbb-1001db77.md](wave154/bbb-1001db77.md) | 1001dcab.c:17;string@0x100e24d0;E03 | — |
| `_fastardatafinish` | modulo_funcao | M+0x41430; S=0x10172fcc; sem C | def@0x225def;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastardatainit` | modulo_funcao | M+0x40da0; S=0x1017293c; sem C | def@0x225e05;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarfindpath` | modulo_funcao | M+0x414c0; S=0x1017305c; sem C | def@0x225e19;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastargoalestimate` | modulo_funcao | M+0x41050; S=0x10172bec; sem C | def@0x225e2d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarheappop` | modulo_funcao | M+0x40690; S=0x1017222c; sem C | def@0x225e45;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarheappush` | modulo_funcao | M+0x40300; S=0x10171e9c; sem C | def@0x225e58;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarheapreset` | modulo_funcao | M+0x402d0; S=0x10171e6c; sem C | def@0x225e6c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarheapupdate` | modulo_funcao | M+0x404e0; S=0x1017207c; sem C | def@0x225e81;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarmakepath` | modulo_funcao | M+0x41f60; S=0x10173afc; sem C | def@0x225e97;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarwalkcost` | modulo_funcao | M+0x41240; S=0x10172ddc; sem C | def@0x225eab;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fatan2` | runtime_handler | 0x1001df38; sem C/tradução exata | 1001e08d.c:11;string@0x100e265c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_favataraddaction` | modulo_funcao | M+0x96da0; S=0x101c893c; sem C | def@0x225ebf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimate` | modulo_funcao | M+0xa2cf0; S=0x101d488c; sem C | def@0x225ed5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimating` | modulo_funcao | M+0xa3000; S=0x101d4b9c; sem C | def@0x225ee9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimation` | modulo_funcao | M+0xa31f0; S=0x101d4d8c; sem C | def@0x225eff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimlength` | modulo_funcao | M+0xa33e0; S=0x101d4f7c; sem C | def@0x225f15;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimname` | modulo_funcao | M+0xa35e0; S=0x101d517c; sem C | def@0x225f2c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimseq` | modulo_funcao | M+0xa34b0; S=0x101d504c; sem C | def@0x225f41;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimtime` | modulo_funcao | M+0xa3080; S=0x101d4c1c; sem C | def@0x225f55;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimupdate` | modulo_funcao | M+0xa32a0; S=0x101d4e3c; sem C | def@0x225f6a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarcentergrid` | modulo_funcao | M+0x9ea90; S=0x101d062c; sem C | def@0x225f81;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarclearactions` | modulo_funcao | M+0x97450; S=0x101c8fec; sem C | def@0x225f98;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarcurrentaction` | modulo_funcao | M+0x973e0; S=0x101c8f7c; sem C | def@0x225fb1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatardelaction` | modulo_funcao | M+0x975f0; S=0x101c918c; sem C | def@0x225fcb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarendaction` | modulo_funcao | M+0x970d0; S=0x101c8c6c; sem C | def@0x225fe1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarendactions` | modulo_funcao | M+0x97210; S=0x101c8dac; sem C | def@0x225ff7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarfreeaction` | modulo_funcao | M+0x977c0; S=0x101c935c; sem C | def@0x22600e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarincprofile` | modulo_funcao | M+0xa48e0; S=0x101d647c; sem C | def@0x226025;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarinteractaction` | modulo_funcao | M+0x9db80; S=0x101cf71c; sem C | def@0x22603c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarinteractend` | modulo_funcao | M+0xa0530; S=0x101d20cc; sem C | def@0x226057;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarinteractlinkcheck` | modulo_funcao | M+0x9dd20; S=0x101cf8bc; sem C | def@0x22606f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarinteractloop` | modulo_funcao | M+0x9ec40; S=0x101d07dc; sem C | def@0x22608d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarinteractstart` | modulo_funcao | M+0x9df90; S=0x101cfb2c; sem C | def@0x2260a6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarmodelanim` | modulo_funcao | M+0xa2a60; S=0x101d45fc; sem C | def@0x2260c0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarmodelanimate` | modulo_funcao | M+0xa2920; S=0x101d44bc; sem C | def@0x2260d6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarmodelanimating` | modulo_funcao | M+0xa2a20; S=0x101d45bc; sem C | def@0x2260ef;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarmodelanimation` | modulo_funcao | M+0xa2ab0; S=0x101d464c; sem C | def@0x22610a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarmodelstopanim` | modulo_funcao | M+0xa29c0; S=0x101d455c; sem C | def@0x226125;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarondivespot` | modulo_funcao | M+0xa4a70; S=0x101d660c; sem C | def@0x22613f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarrelationlevel` | modulo_funcao | M+0xa47c0; S=0x101d635c; sem C | def@0x226156;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarsetanimtime` | modulo_funcao | M+0xa3130; S=0x101d4ccc; sem C | def@0x226170;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarstartaction` | modulo_funcao | M+0x96f20; S=0x101c8abc; sem C | def@0x226188;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarstopanim` | modulo_funcao | M+0xa2f70; S=0x101d4b0c; sem C | def@0x2261a0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarupdate` | modulo_funcao | M+0xa40b0; S=0x101d5c4c; sem C | def@0x2261b5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarupdateaction` | modulo_funcao | M+0x97000; S=0x101c8b9c; sem C | def@0x2261c8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataruseaction` | modulo_funcao | M+0x98ce0; S=0x101ca87c; sem C | def@0x2261e1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataruseend` | modulo_funcao | M+0x9d1f0; S=0x101ced8c; sem C | def@0x2261f7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataruselinkcheck` | modulo_funcao | M+0x98e00; S=0x101ca99c; sem C | def@0x22620a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataruseloop` | modulo_funcao | M+0x99210; S=0x101cadac; sem C | def@0x226223;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarusestart` | modulo_funcao | M+0x98e30; S=0x101ca9cc; sem C | def@0x226237;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarwalkaction` | modulo_funcao | M+0x978f0; S=0x101c948c; sem C | def@0x22624c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarwalkend` | modulo_funcao | M+0x98c90; S=0x101ca82c; sem C | def@0x226263;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarwalkloop` | modulo_funcao | M+0x97ee0; S=0x101c9a7c; sem C | def@0x226277;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarwalkstart` | modulo_funcao | M+0x979e0; S=0x101c957c; sem C | def@0x22628c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarwalkstate` | modulo_funcao | M+0x97d40; S=0x101c98dc; sem C | def@0x2262a2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbackbuffer` | runtime_handler | 0x100135e1; sem C/tradução exata | 10015749.c:29;string@0x100e1a14;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fbanksize` | runtime_handler | 0x100177fc; [wave226/bbb-100177fc.md](wave226/bbb-100177fc.md) | 10017bae.c:7;string@0x100e1e74;E03 | — |
| `_fbbgetdir` | modulo_funcao | M+0xc340; S=0x1013dedc; sem C | def@0x2262b8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbbgetfile` | modulo_funcao | M+0xc500; S=0x1013e09c; sem C | def@0x2262c7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbeginlightmap` | modulo_funcao | M+0x32260; S=0x10163dfc; sem C | def@0x2262d7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fblockdivespots` | modulo_funcao | M+0xa4b30; S=0x101d66cc; sem C | def@0x2262eb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbroadcastnetmsg` | modulo_funcao | M+0x8c190; S=0x101bdd2c; sem C | def@0x226300;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbroadcastnetmsgex` | modulo_funcao | M+0x8c2b0; S=0x101bde4c; sem C | def@0x226316;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbrushalpha` | runtime_handler | 0x10006ea7; sem C/tradução exata | 1000bedf.c:39;string@0x100e0620;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fbrushshininess` | runtime_handler | 0x10006ec1; sem C/tradução exata | 1000bedf.c:40;string@0x100e0600;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fbrushtexture` | runtime_handler | 0x10006edb; [wave206/bbb-10006edb.md](wave206/bbb-10006edb.md) | 1000bedf.c:41;string@0x100e05d4;E03 | — |
| `_fbuttonbitmaps` | modulo_funcao | M+0x27680; S=0x1015921c; sem C | def@0x22632e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbuttonbitmapshandle` | modulo_funcao | M+0x27870; S=0x1015940c; sem C | def@0x226342;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbuttongetimage` | modulo_funcao | M+0x27b00; S=0x1015969c; sem C | def@0x22635c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbuttongetstate` | modulo_funcao | M+0x27980; S=0x1015951c; sem C | def@0x226371;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbuttonpaint` | modulo_funcao | M+0x27eb0; S=0x10159a4c; sem C | def@0x226386;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbuttonprocesswmsg` | modulo_funcao | M+0x27bc0; S=0x1015975c; sem C | def@0x226398;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbuttonsetstate` | modulo_funcao | M+0x27a40; S=0x101595dc; sem C | def@0x2263b0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcalldll` | runtime_handler | 0x10017af7; sem C/tradução exata | 10017bae.c:20;string@0x100e1cd4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcameraclscolor` | runtime_handler | 0x10008523; [wave156/bbb-10008523.md](wave156/bbb-10008523.md) | 1000bedf.c:96;string@0x100dff5c;E03 | — |
| `_fcameraclsmode` | runtime_handler | 0x1000855c; sem C/tradução exata | 1000bedf.c:97;string@0x100dff30;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcamerafogcolor` | runtime_handler | 0x100085de; [wave155/bbb-100085de.md](wave155/bbb-100085de.md) | 1000bedf.c:100;string@0x100dfec4;E03 | — |
| `_fcamerafogmode` | runtime_handler | 0x10008617; sem C/tradução exata | 1000bedf.c:102;string@0x100dfe88;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcamerafogrange` | runtime_handler | 0x100085bc; sem C/tradução exata | 1000bedf.c:101;string@0x100dfea4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcamerapick` | runtime_handler | 0x1000898d; [wave35/bbb-1000898d.md](wave35/bbb-1000898d.md) | 1000bedf.c:111;string@0x100dfd98;E03 | — |
| `_fcameraproject` | runtime_handler | 0x1000862f; [wave15/bbb-1000862f.md](wave15/bbb-1000862f.md) | 1000bedf.c:103;string@0x100dfe6c;E03 | — |
| `_fcameraprojmode` | runtime_handler | 0x10008582; sem C/tradução exata | 1000bedf.c:98;string@0x100dff14;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcamerarange` | runtime_handler | 0x10008501; sem C/tradução exata | 1000bedf.c:95;string@0x100dff84;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcameraviewport` | runtime_handler | 0x1000859a; [wave199/bbb-1000859a.md](wave199/bbb-1000859a.md) | 1000bedf.c:99;string@0x100dfeec;E03 | — |
| `_fcamerazoom` | runtime_handler | 0x1000849a; sem C/tradução exata | 1000bedf.c:94;string@0x100dffa0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcaptureworld` | runtime_handler | 0x100068a8; sem C/tradução exata | 1000bedf.c:15;string@0x100e0908;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcdrom_exists` | modulo_funcao | M+0xce980; S=0x1020051c; sem C | def@0x2263c5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchangedir` | runtime_handler | 0x10018942; sem C/tradução exata | 10018bd3.c:15;string@0x100e1f3c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fchannelpan` | runtime_handler | 0x1001181f; sem C/tradução exata | 1001188b.c:19;string@0x100e0bf4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fchannelpitch` | runtime_handler | 0x100117f7; sem C/tradução exata | 1001188b.c:17;string@0x100e0c2c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fchannelplaying` | runtime_handler | 0x10011835; sem C/tradução exata | 1001188b.c:20;string@0x100e0bdc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fchannelvolume` | runtime_handler | 0x10011809; sem C/tradução exata | 1001188b.c:18;string@0x100e0c0c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fchatwndevent` | modulo_funcao | M+0xa6000; S=0x101d7b9c; sem C | def@0x2263d8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchatwndonchat` | modulo_funcao | M+0xa61e0; S=0x101d7d7c; sem C | def@0x2263eb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchildalpha` | modulo_funcao | M+0x17330; S=0x10148ecc; sem C | def@0x2263ff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchildfx` | modulo_funcao | M+0x17280; S=0x10148e1c; sem C | def@0x226410;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchildname` | modulo_funcao | M+0x16f60; S=0x10148afc; sem C | def@0x22641e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchildorder` | modulo_funcao | M+0x17110; S=0x10148cac; sem C | def@0x22642e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchildpickmode` | modulo_funcao | M+0x171c0; S=0x10148d5c; sem C | def@0x22643f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchr` | runtime_handler | 0x1001da7c; [wave153/bbb-1001da7c.md](wave153/bbb-1001da7c.md) | 1001dcab.c:16;string@0x100e24dc;E03 | — |
| `_fclassobjparams` | modulo_funcao | M+0xaec20; S=0x101e07bc; sem C | def@0x226453;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclearsurface` | runtime_handler | 0x10007f9a; sem C/tradução exata | 1000bedf.c:70;string@0x100e0284;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcleartexturefilters` | runtime_handler | 0x10006c67; sem C/tradução exata | 1000bedf.c:33;string@0x100e06f0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fclearuntweened` | modulo_funcao | M+0x16ec0; S=0x10148a5c; sem C | def@0x226468;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientcamerainput` | modulo_funcao | M+0x7f370; S=0x101b0f0c; sem C | def@0x22647d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientcreateballon` | modulo_funcao | M+0x7b830; S=0x101ad3cc; sem C | def@0x226495;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientcreateplayer` | modulo_funcao | M+0x82a50; S=0x101b45ec; sem C | def@0x2264ae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientcreatewaterripple` | modulo_funcao | M+0x7b400; S=0x101acf9c; sem C | def@0x2264c7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientdelplayer` | modulo_funcao | M+0x82dc0; S=0x101b495c; sem C | def@0x2264e5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientdrawreport` | modulo_funcao | M+0x7c370; S=0x101adf0c; sem C | def@0x2264fb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientevent` | modulo_funcao | M+0x80cb0; S=0x101b284c; sem C | def@0x226512;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientfreeballon` | modulo_funcao | M+0x7bf40; S=0x101adadc; sem C | def@0x226524;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientfreewaterripples` | modulo_funcao | M+0x7b780; S=0x101ad31c; sem C | def@0x22653b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientkickplayer` | modulo_funcao | M+0x86580; S=0x101b811c; sem C | def@0x226558;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientlistplayers` | modulo_funcao | M+0x86420; S=0x101b7fbc; sem C | def@0x22656f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientonchangenick` | modulo_funcao | M+0x83090; S=0x101b4c2c; sem C | def@0x226587;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientparsemsg` | modulo_funcao | M+0x83140; S=0x101b4cdc; sem C | def@0x2265a0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientplaneanim` | modulo_funcao | M+0x8a430; S=0x101bbfcc; sem C | def@0x2265b5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientreport` | modulo_funcao | M+0x7bf90; S=0x101adb2c; sem C | def@0x2265cb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendactioninteract` | modulo_funcao | M+0x89560; S=0x101bb0fc; sem C | def@0x2265de;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendactionuse` | modulo_funcao | M+0x89140; S=0x101bacdc; sem C | def@0x2265fd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendactionwalk` | modulo_funcao | M+0x88a60; S=0x101ba5fc; sem C | def@0x226617;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendadjustspeed` | modulo_funcao | M+0x8a3c0; S=0x101bbf5c; sem C | def@0x226632;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendchat` | modulo_funcao | M+0x84fa0; S=0x101b6b3c; sem C | def@0x22664e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendkick` | modulo_funcao | M+0x867c0; S=0x101b835c; sem C | def@0x226663;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendlobbystart` | modulo_funcao | M+0x86860; S=0x101b83fc; sem C | def@0x226678;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendready` | modulo_funcao | M+0x85d00; S=0x101b789c; sem C | def@0x226693;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendselmodel` | modulo_funcao | M+0x85a00; S=0x101b759c; sem C | def@0x2266a9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendvote` | modulo_funcao | M+0x8ae70; S=0x101bca0c; sem C | def@0x2266c2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientshowadminwnd` | modulo_funcao | M+0x7d280; S=0x101aee1c; sem C | def@0x2266d7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientupdateballon` | modulo_funcao | M+0x7bea0; S=0x101ada3c; sem C | def@0x2266f0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientupdatecamera` | modulo_funcao | M+0x7efe0; S=0x101b0b7c; sem C | def@0x226709;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientupdatereport` | modulo_funcao | M+0x7c1c0; S=0x101add5c; sem C | def@0x226722;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientupdatewaterripples` | modulo_funcao | M+0x7b550; S=0x101ad0ec; sem C | def@0x22673b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onaction` | modulo_funcao | M+0x885e0; S=0x101ba17c; sem C | def@0x22675a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onactioninteract` | modulo_funcao | M+0x896a0; S=0x101bb23c; sem C | def@0x22676f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onactionnone` | modulo_funcao | M+0x887d0; S=0x101ba36c; sem C | def@0x22678c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onactionuse` | modulo_funcao | M+0x89250; S=0x101badec; sem C | def@0x2267a5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onactionwalk` | modulo_funcao | M+0x88d30; S=0x101ba8cc; sem C | def@0x2267bd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onchangenick` | modulo_funcao | M+0x85350; S=0x101b6eec; sem C | def@0x2267d6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onchat` | modulo_funcao | M+0x85060; S=0x101b6bfc; sem C | def@0x2267ef;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onjoina` | modulo_funcao | M+0x837c0; S=0x101b535c; sem C | def@0x226802;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onlobbystart` | modulo_funcao | M+0x868b0; S=0x101b844c; sem C | def@0x226816;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onmodifyamount` | modulo_funcao | M+0x899a0; S=0x101bb53c; sem C | def@0x22682f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onmodifyneed` | modulo_funcao | M+0x89ec0; S=0x101bba5c; sem C | def@0x22684a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onmodifyrelation` | modulo_funcao | M+0x8a100; S=0x101bbc9c; sem C | def@0x226863;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onqueryplayersa` | modulo_funcao | M+0x84a60; S=0x101b65fc; sem C | def@0x226880;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onquit` | modulo_funcao | M+0x83ef0; S=0x101b5a8c; sem C | def@0x22689c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onready` | modulo_funcao | M+0x85f40; S=0x101b7adc; sem C | def@0x2268af;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onselmodel` | modulo_funcao | M+0x85aa0; S=0x101b763c; sem C | def@0x2268c3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onsetwinner` | modulo_funcao | M+0x8a990; S=0x101bc52c; sem C | def@0x2268da;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_ontaskstart` | modulo_funcao | M+0x8a5b0; S=0x101bc14c; sem C | def@0x2268f2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclockpaint` | modulo_funcao | M+0x320c0; S=0x10163c5c; sem C | def@0x22690a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclockprocesswmsg` | modulo_funcao | M+0x32010; S=0x10163bac; sem C | def@0x22691b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclosecddoor` | modulo_funcao | M+0xa410; S=0x1013bfac; sem C | def@0x226932;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclosefile` | runtime_handler | 0x100186d3; [wave213/bbb-100186d3.md](wave213/bbb-100186d3.md) | 10018bd3.c:8;string@0x100e1fc0;E03 | — |
| `_fclosemovie` | runtime_handler | 0x10013c2d; sem C/tradução exata | 10015749.c:75;string@0x100e15a8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fclosepopmenu` | modulo_funcao | M+0xb2da0; S=0x101e493c; sem C | def@0x226944;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclosetcpserver` | runtime_handler | 0x1001a56d; [wave206/bbb-1001a56d.md](wave206/bbb-1001a56d.md) | 1001a713.c:20;string@0x100e20f8;E03 | — |
| `_fclosetcpstream` | runtime_handler | 0x1001a450; [wave213/bbb-1001a450.md](wave213/bbb-1001a450.md) | 1001a713.c:18;string@0x100e212c;E03 | — |
| `_fcloseudpstream` | runtime_handler | 0x10019f90; [wave213/bbb-10019f90.md](wave213/bbb-10019f90.md) | 1001a713.c:9;string@0x100e223c;E03 | — |
| `_fcls` | runtime_handler | 0x10013925; sem C/tradução exata | 10015749.c:57;string@0x100e1794;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fclscolor` | runtime_handler | 0x10013897; sem C/tradução exata | 10015749.c:55;string@0x100e17a8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcollisionnx` | runtime_handler | 0x1000b02f; [wave199/bbb-1000b02f.md](wave199/bbb-1000b02f.md) | 1000bedf.c:186;string@0x100df480;E03 | — |
| `_fcollisionny` | runtime_handler | 0x1000b055; [wave200/bbb-1000b055.md](wave200/bbb-1000b055.md) | 1000bedf.c:187;string@0x100df45c;E03 | — |
| `_fcollisionnz` | runtime_handler | 0x1000b07b; [wave199/bbb-1000b07b.md](wave199/bbb-1000b07b.md) | 1000bedf.c:188;string@0x100df438;E03 | — |
| `_fcollisions` | runtime_handler | 0x1000686e; sem C/tradução exata | 1000bedf.c:13;string@0x100e0934;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcolor` | runtime_handler | 0x10013817; sem C/tradução exata | 10015749.c:50;string@0x100e17f4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcolorapply` | modulo_funcao | M+0x1f300; S=0x10150e9c; sem C | def@0x226957;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcolorset` | modulo_funcao | M+0x1f360; S=0x10150efc; sem C | def@0x226968;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcommandline` | runtime_handler | 0x10003524; [wave118/bbb-10003524.md](wave118/bbb-10003524.md) | 100037f3.c:12;string@0x100de66c;E03 | — |
| `_fconnectclient` | modulo_funcao | M+0x7c7b0; S=0x101ae34c; sem C | def@0x226977;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcopybank` | runtime_handler | 0x100178e0; [wave179/bbb-100178e0.md](wave179/bbb-100178e0.md) | 10017bae.c:9;string@0x100e1e20;E03 | — |
| `_fcopyentity` | runtime_handler | 0x10009d80; sem C/tradução exata | 1000bedf.c:155;string@0x100df848;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcopyimage` | runtime_handler | 0x10013d57; [wave34/bbb-10013d57.md](wave34/bbb-10013d57.md) | 10015749.c:77;string@0x100e1580;E03 | — |
| `_fcopyimageex` | modulo_funcao | M+0x1e810; S=0x101503ac; sem C | def@0x22698b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcopyrect` | runtime_handler | 0x10013a0b; [wave154/bbb-10013a0b.md](wave154/bbb-10013a0b.md) | 10015749.c:63;string@0x100e16bc;E03 | — |
| `_fcopyxform` | modulo_funcao | M+0x7c20; S=0x101397bc; sem C | def@0x22699d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcos` | runtime_handler | 0x1001dec5; sem C/tradução exata | 1001e08d.c:6;string@0x100e26a8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcountchildren` | runtime_handler | 0x10009f7a; sem C/tradução exata | 1000bedf.c:211;string@0x100df0c8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcountcollisions` | runtime_handler | 0x1000af30; sem C/tradução exata | 1000bedf.c:182;string@0x100df510;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcountgfxdrivers` | runtime_handler | 0x100123f1; sem C/tradução exata | 10015749.c:5;string@0x100e1c40;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcounthostips` | runtime_handler | 0x10019dfd; [wave103/bbb-10019dfd.md](wave103/bbb-10019dfd.md) | 1001a713.c:6;string@0x100e2284;E03 | — |
| `_fcountsurfaces` | runtime_handler | 0x10007e5c; sem C/tradução exata | 1000bedf.c:66;string@0x100e0310;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcounttriangles` | runtime_handler | 0x10008185; sem C/tradução exata | 1000bedf.c:79;string@0x100e0148;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcountvertices` | runtime_handler | 0x1000817c; sem C/tradução exata | 1000bedf.c:78;string@0x100e0160;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcrateastarheap` | modulo_funcao | M+0x40200; S=0x10171d9c; sem C | def@0x2269ad;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateaccentmap` | modulo_funcao | M+0x12d0; S=0x10132e6c; sem C | def@0x2269c2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateadminwindow` | modulo_funcao | M+0xa4cb0; S=0x101d684c; sem C | def@0x2269d8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateanchor` | modulo_funcao | M+0x284e0; S=0x1015a07c; sem C | def@0x2269f0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateangles` | modulo_funcao | M+0x2b90; S=0x1013472c; sem C | def@0x226a03;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatearray` | modulo_funcao | M+0x43760; S=0x101752fc; sem C | def@0x226a16;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateastardata` | modulo_funcao | M+0x40b10; S=0x101726ac; sem C | def@0x226a28;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateavatar` | modulo_funcao | M+0xa3a00; S=0x101d559c; sem C | def@0x226a3e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatebank` | runtime_handler | 0x1001774c; [wave136/bbb-1001774c.md](wave136/bbb-1001774c.md) | 10017bae.c:5;string@0x100e1e94;E03 | — |
| `_fcreatebitstream` | modulo_funcao | M+0x1bc90; S=0x1014d82c; sem C | def@0x226a51;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatebrush` | runtime_handler | 0x10006c9b; [wave90/bbb-10006c9b.md](wave90/bbb-10006c9b.md) | 1000bedf.c:35;string@0x100e069c;E03 | — |
| `_fcreatebutton` | modulo_funcao | M+0x27560; S=0x101590fc; sem C | def@0x226a67;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatecamera` | runtime_handler | 0x10008419; [wave103/bbb-10008419.md](wave103/bbb-10008419.md) | 1000bedf.c:93;string@0x100dffb8;E03 | — |
| `_fcreatecensorarea` | modulo_funcao | M+0x7a9e0; S=0x101ac57c; sem C | def@0x226a7a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatechatwnd` | modulo_funcao | M+0xa56d0; S=0x101d726c; sem C | def@0x226a91;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateclient` | modulo_funcao | M+0x7c620; S=0x101ae1bc; sem C | def@0x226aa5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateclock` | modulo_funcao | M+0x31b40; S=0x101636dc; sem C | def@0x226ab8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatecolor` | modulo_funcao | M+0x1f240; S=0x10150ddc; sem C | def@0x226aca;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatecreditswindow` | modulo_funcao | M+0xc85c0; S=0x101fa15c; sem C | def@0x226adc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatecube` | runtime_handler | 0x10007346; sem C/tradução exata | 1000bedf.c:48;string@0x100e0528;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreateemitter` | modulo_funcao | M+0x4ac0; S=0x1013665c; sem C | def@0x226af6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateemitterfromdata` | modulo_funcao | M+0xaecd0; S=0x101e086c; sem C | def@0x226b0a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateface` | modulo_funcao | M+0x8b00; S=0x1013a69c; sem C | def@0x226b26;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateflex` | modulo_funcao | M+0x3360; S=0x10134efc; sem C | def@0x226b37;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateflexface` | modulo_funcao | M+0x3620; S=0x101351bc; sem C | def@0x226b48;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategame` | modulo_funcao | M+0x6db10; S=0x1019f6ac; sem C | def@0x226b5d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategameconsole` | modulo_funcao | M+0x8c400; S=0x101bdf9c; sem C | def@0x226b6e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategameconsolewindow` | modulo_funcao | M+0x8ef40; S=0x101c0adc; sem C | def@0x226b86;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategridxform` | modulo_funcao | M+0x3ea40; S=0x101705dc; sem C | def@0x226ba4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategridxformfromdata` | modulo_funcao | M+0x6e7c0; S=0x101a035c; sem C | def@0x226bba;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategui` | modulo_funcao | M+0x1fd40; S=0x101518dc; sem C | def@0x226bd8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateguisounds` | modulo_funcao | M+0x6b4c0; S=0x1019d05c; sem C | def@0x226be8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatehud` | modulo_funcao | M+0x48550; S=0x1017a0ec; sem C | def@0x226bfe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateimage` | runtime_handler | 0x10013f4e; [wave45/bbb-10013f4e.md](wave45/bbb-10013f4e.md) | 10015749.c:78;string@0x100e155c;E03 | — |
| `_fcreateinfoclient` | modulo_funcao | M+0x52750; S=0x101842ec; sem C | def@0x226c0e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateinfoserver` | modulo_funcao | M+0x522d0; S=0x10183e6c; sem C | def@0x226c25;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateinterfacewnd` | modulo_funcao | M+0xa6ac0; S=0x101d865c; sem C | def@0x226c3c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatejoinwindow` | modulo_funcao | M+0xbd0b0; S=0x101eec4c; sem C | def@0x226c55;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatekeycfg` | modulo_funcao | M+0x19a0; S=0x1013353c; sem C | def@0x226c6c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelanwindow` | modulo_funcao | M+0xb8230; S=0x101e9dcc; sem C | def@0x226c7f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelight` | runtime_handler | 0x10008fd5; sem C/tradução exata | 1000bedf.c:122;string@0x100dfcf4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreateline` | modulo_funcao | M+0x3e2d0; S=0x1016fe6c; sem C | def@0x226c95;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelist` | modulo_funcao | M+0x44580; S=0x1017611c; sem C | def@0x226ca6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelistener` | runtime_handler | 0x10009c85; sem C/tradução exata | 1000bedf.c:153;string@0x100df87c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreatelmlight` | modulo_funcao | M+0x32450; S=0x10163fec; sem C | def@0x226cb7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelobby` | modulo_funcao | M+0x90520; S=0x101c20bc; sem C | def@0x226ccb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelog` | modulo_funcao | M+0x1dce0; S=0x1014f87c; sem C | def@0x226cdd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateloginwindow` | modulo_funcao | M+0xb89e0; S=0x101ea57c; sem C | def@0x226ced;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateluvs` | modulo_funcao | M+0x38830; S=0x1016a3cc; sem C | def@0x226d05;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatemainwindow` | modulo_funcao | M+0xb2f10; S=0x101e4aac; sem C | def@0x226d16;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatemesh` | runtime_handler | 0x10006f33; sem C/tradução exata | 1000bedf.c:47;string@0x100e0540;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreatemirror` | runtime_handler | 0x100093cd; sem C/tradução exata | 1000bedf.c:141;string@0x100dfa88;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreatemultiwindow` | modulo_funcao | M+0xb7ab0; S=0x101e964c; sem C | def@0x226d2d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatenet` | modulo_funcao | M+0x8bf60; S=0x101bdafc; sem C | def@0x226d45;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatenetconnection` | modulo_funcao | M+0x1b8a0; S=0x1014d43c; sem C | def@0x226d55;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatenetmsg` | modulo_funcao | M+0x8c0c0; S=0x101bdc5c; sem C | def@0x226d6f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatenetserver` | modulo_funcao | M+0x19900; S=0x1014b49c; sem C | def@0x226d82;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateoptionsdata` | modulo_funcao | M+0xc5470; S=0x101f700c; sem C | def@0x226d98;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateoptionswindow` | modulo_funcao | M+0xc3840; S=0x101f53dc; sem C | def@0x226db0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatepivot` | runtime_handler | 0x10009145; sem C/tradução exata | 1000bedf.c:126;string@0x100dfc74;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreateplane` | runtime_handler | 0x1000941b; [wave90/bbb-1000941b.md](wave90/bbb-1000941b.md) | 1000bedf.c:142;string@0x100dfa64;E03 | — |
| `_fcreateplayer` | modulo_funcao | M+0x8aec0; S=0x101bca5c; sem C | def@0x226dca;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatepopemailwindow` | modulo_funcao | M+0xbc5a0; S=0x101ee13c; sem C | def@0x226ddd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatepophostwindow` | modulo_funcao | M+0xba8a0; S=0x101ec43c; sem C | def@0x226df8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateprogressbar` | modulo_funcao | M+0x29df0; S=0x1015b98c; sem C | def@0x226e12;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatequickhelp` | modulo_funcao | M+0xac2b0; S=0x101dde4c; sem C | def@0x226e2a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreaterect` | modulo_funcao | M+0x1edf0; S=0x1015098c; sem C | def@0x226e40;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateregwindow` | modulo_funcao | M+0xc0870; S=0x101f240c; sem C | def@0x226e51;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatescrollbar` | modulo_funcao | M+0x2aff0; S=0x1015cb8c; sem C | def@0x226e67;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateserver` | modulo_funcao | M+0x6ef50; S=0x101a0aec; sem C | def@0x226e7d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatesortqueue` | modulo_funcao | M+0x47d40; S=0x101798dc; sem C | def@0x226e90;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatesphere` | runtime_handler | 0x10007394; [wave100/bbb-10007394.md](wave100/bbb-10007394.md) | 1000bedf.c:49;string@0x100e0504;E03 | — |
| `_fcreatesprite` | runtime_handler | 0x10009193; [wave134/bbb-10009193.md](wave134/bbb-10009193.md) | 1000bedf.c:127;string@0x100dfc5c;E03 | — |
| `_fcreatespwindow` | modulo_funcao | M+0xb42a0; S=0x101e5e3c; sem C | def@0x226ea6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatestack` | modulo_funcao | M+0x43290; S=0x10174e2c; sem C | def@0x226ebb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatestatic` | modulo_funcao | M+0x314d0; S=0x1016306c; sem C | def@0x226ecd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatesurface` | runtime_handler | 0x10007f24; sem C/tradução exata | 1000bedf.c:68;string@0x100e02d4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreatetable` | modulo_funcao | M+0x2cdb0; S=0x1015e94c; sem C | def@0x226ee0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatetaskslobby` | modulo_funcao | M+0x6a100; S=0x1019bc9c; sem C | def@0x226ef2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatetcpserver` | runtime_handler | 0x1001a4c3; [wave52/bbb-1001a4c3.md](wave52/bbb-1001a4c3.md) | 1001a713.c:19;string@0x100e2114;E03 | — |
| `_fcreatetextinput` | modulo_funcao | M+0x28930; S=0x1015a4cc; sem C | def@0x226f09;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatetexture` | runtime_handler | 0x10006a5b; [wave59/bbb-10006a5b.md](wave59/bbb-10006a5b.md) | 1000bedf.c:21;string@0x100e0868;E03 | — |
| `_fcreatetooltip` | modulo_funcao | M+0x1f3e0; S=0x10150f7c; sem C | def@0x226f1f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatettimer` | modulo_funcao | M+0xa5e0; S=0x1013c17c; sem C | def@0x226f33;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateudpstream` | runtime_handler | 0x10019ee5; [wave53/bbb-10019ee5.md](wave53/bbb-10019ee5.md) | 1001a713.c:8;string@0x100e2258;E03 | — |
| `_fcreatewall` | modulo_funcao | M+0x6bf10; S=0x1019daac; sem C | def@0x226f46;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatewindow` | modulo_funcao | M+0x24490; S=0x1015602c; sem C | def@0x226f57;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatewindowskin` | modulo_funcao | M+0x23960; S=0x101554fc; sem C | def@0x226f6a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatewmessage` | modulo_funcao | M+0x23700; S=0x1015529c; sem C | def@0x226f81;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreditswindowevent` | modulo_funcao | M+0xc8900; S=0x101fa49c; sem C | def@0x226f96;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcurrentdate` | runtime_handler | 0x1001dbd9; [wave147/bbb-1001dbd9.md](wave147/bbb-1001dbd9.md) | 1001dcab.c:21;string@0x100e249c;E03 | — |
| `_fcurrentdir` | runtime_handler | 0x100188d5; [wave117/bbb-100188d5.md](wave117/bbb-100188d5.md) | 10018bd3.c:14;string@0x100e1f4c;E03 | — |
| `_fcurrenttime` | runtime_handler | 0x1001dc42; [wave147/bbb-1001dc42.md](wave147/bbb-1001dc42.md) | 1001dcab.c:22;string@0x100e248c;E03 | — |
| `_fcurveangle` | modulo_funcao | M+0x2cc0; S=0x1013485c; sem C | def@0x226faf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcurvevalue` | modulo_funcao | M+0x7dd0; S=0x1013996c; sem C | def@0x226fc0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdampvalue` | modulo_funcao | M+0x7ed0; S=0x10139a6c; sem C | def@0x226fd1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilechangenode` | modulo_funcao | M+0x3de80; S=0x1016fa1c; sem C | def@0x226fe1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilechecksum` | modulo_funcao | M+0x3cf20; S=0x1016eabc; sem C | def@0x226ffa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilecreatenode` | modulo_funcao | M+0x3c040; S=0x1016dbdc; sem C | def@0x227011;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilefreenode` | modulo_funcao | M+0x3d230; S=0x1016edcc; sem C | def@0x22702a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilelist` | modulo_funcao | M+0x3db50; S=0x1016f6ec; sem C | def@0x227041;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilenextnode` | modulo_funcao | M+0x3dc50; S=0x1016f7ec; sem C | def@0x227054;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilenodechecksum` | modulo_funcao | M+0x3ccf0; S=0x1016e88c; sem C | def@0x22706b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilequery` | modulo_funcao | M+0x3d540; S=0x1016f0dc; sem C | def@0x227086;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilequerynode` | modulo_funcao | M+0x3dc80; S=0x1016f81c; sem C | def@0x22709a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilequeryvalue` | modulo_funcao | M+0x3dd50; S=0x1016f8ec; sem C | def@0x2270b2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilereadbinarynode` | modulo_funcao | M+0x3bda0; S=0x1016d93c; sem C | def@0x2270cb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilereadnode` | modulo_funcao | M+0x3b580; S=0x1016d11c; sem C | def@0x2270e8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilesavebinarynode` | modulo_funcao | M+0x3c8a0; S=0x1016e43c; sem C | def@0x2270ff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilesavenode` | modulo_funcao | M+0x3c320; S=0x1016debc; sem C | def@0x22711c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdebuglog` | runtime_handler | 0x10003768; [wave185/bbb-10003768.md](wave185/bbb-10003768.md) | 100037f3.c:19;string@0x100de5e0;E03 | — |
| `_fdelay` | runtime_handler | 0x100034f0; [wave229/bbb-100034f0.md](wave229/bbb-100034f0.md) | 100037f3.c:10;string@0x100de688;E03 | — |
| `_fdeletefile` | runtime_handler | 0x10018b67; sem C/tradução exata | 10018bd3.c:21;string@0x100e1ed8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fdeletepass` | modulo_funcao | M+0xcaac0; S=0x101fc65c; sem C | def@0x227133;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdeleteplayer` | modulo_funcao | M+0x8b260; S=0x101bcdfc; sem C | def@0x227144;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdeliverynetmsg` | modulo_funcao | M+0x8c110; S=0x101bdcac; sem C | def@0x227157;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdisablegameconsole` | modulo_funcao | M+0x8c5d0; S=0x101be16c; sem C | def@0x22716c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdisplaybbox` | modulo_funcao | M+0x1d980; S=0x1014f51c; sem C | def@0x227185;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdisplaygridmap` | modulo_funcao | M+0x42d80; S=0x1017491c; sem C | def@0x227197;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllblitzsysinitialise` | modulo_funcao | M+0x53870; S=0x1018540c; sem C | def@0x2271ac;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllbrowseforfolder` | modulo_funcao | M+0x56fc0; S=0x10188b5c; sem C | def@0x2271c8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllchoosecolor` | modulo_funcao | M+0x557b0; S=0x1018734c; sem C | def@0x2271e1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllchoosefont` | modulo_funcao | M+0x56050; S=0x10187bec; sem C | def@0x2271f6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcombinergn` | modulo_funcao | M+0x57a10; S=0x101895ac; sem C | def@0x22720a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcrc32bank` | modulo_funcao | M+0x56bc0; S=0x1018875c; sem C | def@0x22721e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcrc32file` | modulo_funcao | M+0x56c50; S=0x101887ec; sem C | def@0x227231;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreatecolorbank` | modulo_funcao | M+0x55990; S=0x1018752c; sem C | def@0x227244;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreateellipticrgn` | modulo_funcao | M+0x57b50; S=0x101896ec; sem C | def@0x22725d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreatefontbank` | modulo_funcao | M+0x56a50; S=0x101885ec; sem C | def@0x227278;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreatepolygonrgn` | modulo_funcao | M+0x58060; S=0x10189bfc; sem C | def@0x227290;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreatepolygonvertexarray` | modulo_funcao | M+0x58190; S=0x10189d2c; sem C | def@0x2272aa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreaterectrgn` | modulo_funcao | M+0x57c90; S=0x1018982c; sem C | def@0x2272cc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreateroundrectrgn` | modulo_funcao | M+0x57dd0; S=0x1018996c; sem C | def@0x2272e3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdlldeleteobject` | modulo_funcao | M+0x583b0; S=0x10189f4c; sem C | def@0x2272ff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdlldesktopdepth` | modulo_funcao | M+0x57380; S=0x10188f1c; sem C | def@0x227315;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdlldesktopdevicecaps` | modulo_funcao | M+0x57210; S=0x10188dac; sem C | def@0x22732b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdlldesktopheight` | modulo_funcao | M+0x57340; S=0x10188edc; sem C | def@0x227346;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdlldesktopwidth` | modulo_funcao | M+0x57300; S=0x10188e9c; sem C | def@0x22735d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllemptyclipboard` | modulo_funcao | M+0x55ee0; S=0x10187a7c; sem C | def@0x227373;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllequalrgn` | modulo_funcao | M+0x57f50; S=0x10189aec; sem C | def@0x22738b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllezgetclipboardtext` | modulo_funcao | M+0x56000; S=0x10187b9c; sem C | def@0x22739d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllfindblitzruntimehwnd` | modulo_funcao | M+0x573c0; S=0x10188f5c; sem C | def@0x2273b9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllfindwindow` | modulo_funcao | M+0x54490; S=0x1018602c; sem C | def@0x2273d7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllfreecolorbank` | modulo_funcao | M+0x559d0; S=0x1018756c; sem C | def@0x2273eb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllfreefontbank` | modulo_funcao | M+0x56a90; S=0x1018862c; sem C | def@0x227402;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllfreepolygonvertexarray` | modulo_funcao | M+0x58250; S=0x10189dec; sem C | def@0x227418;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetbankcolor` | modulo_funcao | M+0x55aa0; S=0x1018763c; sem C | def@0x227438;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetclientareaheight` | modulo_funcao | M+0x58770; S=0x1018a30c; sem C | def@0x22744e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetclientareawidth` | modulo_funcao | M+0x58680; S=0x1018a21c; sem C | def@0x22746b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetclientareax` | modulo_funcao | M+0x584a0; S=0x1018a03c; sem C | def@0x227487;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetclientareay` | modulo_funcao | M+0x58590; S=0x1018a12c; sem C | def@0x22749f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetclipboardtext` | modulo_funcao | M+0x55d50; S=0x101878ec; sem C | def@0x2274b7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetclipboardtextdatasize` | modulo_funcao | M+0x55f70; S=0x10187b0c; sem C | def@0x2274d1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetcolorblue` | modulo_funcao | M+0x55be0; S=0x1018777c; sem C | def@0x2274f3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetcolorgreen` | modulo_funcao | M+0x55bb0; S=0x1018774c; sem C | def@0x227509;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetcolorred` | modulo_funcao | M+0x55b80; S=0x1018771c; sem C | def@0x227520;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetfontattribute` | modulo_funcao | M+0x56170; S=0x10187d0c; sem C | def@0x227535;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetopenfilename` | modulo_funcao | M+0x54d80; S=0x1018691c; sem C | def@0x22754f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetprivateprofilestring` | modulo_funcao | M+0x53ca0; S=0x1018583c; sem C | def@0x227568;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetsavefilename` | modulo_funcao | M+0x55130; S=0x10186ccc; sem C | def@0x227589;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetspecialfolder` | modulo_funcao | M+0x554e0; S=0x1018707c; sem C | def@0x2275a2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetvolumeinfo` | modulo_funcao | M+0x56d90; S=0x1018892c; sem C | def@0x2275bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetwindowheight` | modulo_funcao | M+0x54b80; S=0x1018671c; sem C | def@0x2275d3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetwindowthreadprocessid` | modulo_funcao | M+0x576d0; S=0x1018926c; sem C | def@0x2275ec;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetwindowwidth` | modulo_funcao | M+0x54a90; S=0x1018662c; sem C | def@0x22760e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetwindowx` | modulo_funcao | M+0x548b0; S=0x1018644c; sem C | def@0x227626;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetwindowy` | modulo_funcao | M+0x549a0; S=0x1018653c; sem C | def@0x22763a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdlllastchoosecoloursucceeded` | modulo_funcao | M+0x558e0; S=0x1018747c; sem C | def@0x22764e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllmessagebeep` | modulo_funcao | M+0x54390; S=0x10185f2c; sem C | def@0x227671;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllmessagebox` | modulo_funcao | M+0x54130; S=0x10185ccc; sem C | def@0x227686;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllpackcolor` | modulo_funcao | M+0x55b10; S=0x101876ac; sem C | def@0x22769a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllpositionwindow` | modulo_funcao | M+0x545f0; S=0x1018618c; sem C | def@0x2276ad;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllpostmessage` | modulo_funcao | M+0x55670; S=0x1018720c; sem C | def@0x2276c5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllreleasecapture` | modulo_funcao | M+0x57900; S=0x1018949c; sem C | def@0x2276da;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsendmessage` | modulo_funcao | M+0x577c0; S=0x1018935c; sem C | def@0x2276f2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetbankcolor` | modulo_funcao | M+0x55a10; S=0x101875ac; sem C | def@0x227707;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetclipboardtext` | modulo_funcao | M+0x55c10; S=0x101877ac; sem C | def@0x22771d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetfontattribute` | modulo_funcao | M+0x56550; S=0x101880ec; sem C | def@0x227737;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetpolygonvertexpoint` | modulo_funcao | M+0x581d0; S=0x10189d6c; sem C | def@0x227751;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetwindowpos` | modulo_funcao | M+0x54720; S=0x101862bc; sem C | def@0x227770;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetwindowrgn` | modulo_funcao | M+0x58280; S=0x10189e1c; sem C | def@0x227786;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetwindowzorder` | modulo_funcao | M+0x56ae0; S=0x1018867c; sem C | def@0x22779c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllshowwindow` | modulo_funcao | M+0x54c70; S=0x1018680c; sem C | def@0x2277b5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsimplechoosecolor` | modulo_funcao | M+0x55910; S=0x101874ac; sem C | def@0x2277c9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsystemmovewindow` | modulo_funcao | M+0x57990; S=0x1018952c; sem C | def@0x2277e4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllwriteprivateprofilestring` | modulo_funcao | M+0x53900; S=0x1018549c; sem C | def@0x2277fe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdottedip` | runtime_handler | 0x1001a088; [wave28/bbb-1001a088.md](wave28/bbb-1001a088.md) | 1001a713.c:5;string@0x100e229c;E03 | — |
| `_fdrawblock` | runtime_handler | 0x10014541; [wave154/bbb-10014541.md](wave154/bbb-10014541.md) | 10015749.c:85;string@0x100e1480;E03 | — |
| `_fdrawcensorareas` | modulo_funcao | M+0x7ace0; S=0x101ac87c; sem C | def@0x227821;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdrawclient` | modulo_funcao | M+0x80260; S=0x101b1dfc; sem C | def@0x227837;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdrawgame` | modulo_funcao | M+0x6ed30; S=0x101a08cc; sem C | def@0x227848;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdrawgridmap` | modulo_funcao | M+0x3f170; S=0x10170d0c; sem C | def@0x227857;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdrawhud` | modulo_funcao | M+0x487f0; S=0x1017a38c; sem C | def@0x227869;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdrawimage` | runtime_handler | 0x100144fc; [wave157/bbb-100144fc.md](wave157/bbb-100144fc.md) | 10015749.c:84;string@0x100e149c;E03 | — |
| `_fdrawmenus` | modulo_funcao | M+0xc8a90; S=0x101fa62c; sem C | def@0x227877;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdrawmovie` | runtime_handler | 0x10013bbe; [wave132/bbb-10013bbe.md](wave132/bbb-10013bbe.md) | 10015749.c:71;string@0x100e15f8;E03 | — |
| `_fdwordhi` | modulo_funcao | M+0x23900; S=0x1015549c; sem C | def@0x227887;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdwordlo` | modulo_funcao | M+0x238d0; S=0x1015546c; sem C | def@0x227895;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femitsound` | runtime_handler | 0x10009d2b; [wave159/bbb-10009d2b.md](wave159/bbb-10009d2b.md) | 1000bedf.c:154;string@0x100df864;E03 | — |
| `_femittergetnumparticles` | modulo_funcao | M+0x74d0; S=0x1013906c; sem C | def@0x2278a3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittergetparent` | modulo_funcao | M+0x7570; S=0x1013910c; sem C | def@0x2278c0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittergetparticledef` | modulo_funcao | M+0x7430; S=0x10138fcc; sem C | def@0x2278d7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittergetrate` | modulo_funcao | M+0x7490; S=0x1013902c; sem C | def@0x2278f3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittergetstate` | modulo_funcao | M+0x7680; S=0x1013921c; sem C | def@0x227908;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femitterpause` | modulo_funcao | M+0x75f0; S=0x1013918c; sem C | def@0x22791e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femitterplay` | modulo_funcao | M+0x75a0; S=0x1013913c; sem C | def@0x227931;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetautovelocity` | modulo_funcao | M+0x7920; S=0x101394bc; sem C | def@0x227943;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetglobalspeed` | modulo_funcao | M+0x78b0; S=0x1013944c; sem C | def@0x227960;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetparent` | modulo_funcao | M+0x7500; S=0x1013909c; sem C | def@0x22797c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetposoffset` | modulo_funcao | M+0x76b0; S=0x1013924c; sem C | def@0x227993;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetrate` | modulo_funcao | M+0x7460; S=0x10138ffc; sem C | def@0x2279ad;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetseek` | modulo_funcao | M+0x7950; S=0x101394ec; sem C | def@0x2279c2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetspeedoffset` | modulo_funcao | M+0x7770; S=0x1013930c; sem C | def@0x2279d7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetvelocity` | modulo_funcao | M+0x7830; S=0x101393cc; sem C | def@0x2279f3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femitterstop` | modulo_funcao | M+0x7620; S=0x101391bc; sem C | def@0x227a0c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fenablegameconsole` | modulo_funcao | M+0x8c550; S=0x101be0ec; sem C | def@0x227a1e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fend` | runtime_handler | 0x10003327; [wave213/bbb-10003327.md](wave213/bbb-10003327.md) | 100037f3.c:5;string@0x100de6ec;E03 | — |
| `_fendgame` | modulo_funcao | M+0x2b30; S=0x101346cc; sem C | def@0x227a36;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fendgraphics` | runtime_handler | 0x100133d9; [wave98/bbb-100133d9.md](wave98/bbb-100133d9.md) | 10015749.c:22;string@0x100e1ac0;E03 | — |
| `_fendlightmap` | modulo_funcao | M+0x32350; S=0x10163eec; sem C | def@0x227a44;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityalpha` | runtime_handler | 0x1000a42f; [wave220/bbb-1000a42f.md](wave220/bbb-1000a42f.md) | 1000bedf.c:216;string@0x100df03c;E03 | — |
| `_fentityalphaut` | modulo_funcao | M+0x16770; S=0x1014830c; sem C | def@0x227a56;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityblend` | runtime_handler | 0x1000a48f; [wave220/bbb-1000a48f.md](wave220/bbb-1000a48f.md) | 1000bedf.c:219;string@0x100defcc;E03 | — |
| `_fentitybox` | runtime_handler | 0x1000ae86; [wave119/bbb-1000ae86.md](wave119/bbb-1000ae86.md) | 1000bedf.c:179;string@0x100df578;E03 | — |
| `_fentityclass` | modulo_funcao | M+0xaea60; S=0x101e05fc; sem C | def@0x227a6a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentitycollided` | runtime_handler | 0x1000aef2; [wave149/bbb-1000aef2.md](wave149/bbb-1000aef2.md) | 1000bedf.c:181;string@0x100df528;E03 | — |
| `_fentitycolor` | runtime_handler | 0x1000a3f4; [wave154/bbb-1000a3f4.md](wave154/bbb-1000a3f4.md) | 1000bedf.c:215;string@0x100df058;E03 | — |
| `_fentitydistance` | runtime_handler | 0x1000b139; sem C/tradução exata | 1000bedf.c:180;string@0x100df544;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityfx` | runtime_handler | 0x1000a4a8; [wave220/bbb-1000a4a8.md](wave220/bbb-1000a4a8.md) | 1000bedf.c:220;string@0x100defb8;E03 | — |
| `_fentityid` | modulo_funcao | M+0xaeb60; S=0x101e06fc; sem C | def@0x227a7c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityinview` | runtime_handler | 0x10008cbc; [wave33/bbb-10008cbc.md](wave33/bbb-10008cbc.md) | 1000bedf.c:107;string@0x100dfe2c;E03 | — |
| `_fentityname` | runtime_handler | 0x1000b949; [wave111/bbb-1000b949.md](wave111/bbb-1000b949.md) | 1000bedf.c:227;string@0x100def14;E03 | — |
| `_fentityorder` | runtime_handler | 0x1000a4ea; [wave220/bbb-1000a4ea.md](wave220/bbb-1000a4ea.md) | 1000bedf.c:222;string@0x100def7c;E03 | — |
| `_fentityparent` | runtime_handler | 0x10009ebc; [wave54/bbb-10009ebc.md](wave54/bbb-10009ebc.md) | 1000bedf.c:210;string@0x100df0e0;E03 | — |
| `_fentitypickmode` | runtime_handler | 0x1000ae04; [wave177/bbb-1000ae04.md](wave177/bbb-1000ae04.md) | 1000bedf.c:175;string@0x100df5ec;E03 | — |
| `_fentitypitch` | runtime_handler | 0x1000a570; [wave158/bbb-1000a570.md](wave158/bbb-1000a570.md) | 1000bedf.c:159;string@0x100df7d4;E03 | — |
| `_fentityradius` | runtime_handler | 0x1000ae6c; sem C/tradução exata | 1000bedf.c:178;string@0x100df5a4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityrallypoint` | modulo_funcao | M+0xad030; S=0x101debcc; sem C | def@0x227a8b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityroll` | runtime_handler | 0x1000a6ad; [wave151/bbb-1000a6ad.md](wave151/bbb-1000a6ad.md) | 1000bedf.c:161;string@0x100df79c;E03 | — |
| `_fentityshininess` | runtime_handler | 0x1000a44a; [wave220/bbb-1000a44a.md](wave220/bbb-1000a44a.md) | 1000bedf.c:217;string@0x100df018;E03 | — |
| `_fentitytexture` | runtime_handler | 0x1000a465; [wave201/bbb-1000a465.md](wave201/bbb-1000a465.md) | 1000bedf.c:218;string@0x100defe8;E03 | — |
| `_fentitytype` | runtime_handler | 0x1000ad3d; [wave170/bbb-1000ad3d.md](wave170/bbb-1000ad3d.md) | 1000bedf.c:174;string@0x100df61c;E03 | — |
| `_fentityvisible` | runtime_handler | 0x10008c38; sem C/tradução exata | 1000bedf.c:108;string@0x100dfe04;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityx` | runtime_handler | 0x1000a502; sem C/tradução exata | 1000bedf.c:156;string@0x100df82c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityxscale` | modulo_funcao | M+0x91b0; S=0x1013ad4c; sem C | def@0x227aa2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityy` | runtime_handler | 0x1000a526; sem C/tradução exata | 1000bedf.c:157;string@0x100df810;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityyaw` | runtime_handler | 0x1000a64a; [wave156/bbb-1000a64a.md](wave156/bbb-1000a64a.md) | 1000bedf.c:160;string@0x100df7b8;E03 | — |
| `_fentityyscale` | modulo_funcao | M+0x92d0; S=0x1013ae6c; sem C | def@0x227ab5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityz` | runtime_handler | 0x1000a54b; sem C/tradução exata | 1000bedf.c:158;string@0x100df7f4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityzscale` | modulo_funcao | M+0x93f0; S=0x1013af8c; sem C | def@0x227ac8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_feof` | runtime_handler | 0x1001c732; sem C/tradução exata | 1001cb2d.c:5;string@0x100e2428;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fexecfile` | runtime_handler | 0x10003459; sem C/tradução exata | 100037f3.c:9;string@0x100de698;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fextractanimseq` | runtime_handler | 0x1000a281; [wave158/bbb-1000a281.md](wave158/bbb-1000a281.md) | 1000bedf.c:205;string@0x100df150;E03 | — |
| `_ffilepos` | runtime_handler | 0x10018746; [wave214/bbb-10018746.md](wave214/bbb-10018746.md) | 10018bd3.c:9;string@0x100e1fa8;E03 | — |
| `_ffilesize` | runtime_handler | 0x10018a36; [wave136/bbb-10018a36.md](wave136/bbb-10018a36.md) | 10018bd3.c:18;string@0x100e1f0c;E03 | — |
| `_ffiletype` | runtime_handler | 0x100189b1; [wave111/bbb-100189b1.md](wave111/bbb-100189b1.md) | 10018bd3.c:19;string@0x100e1efc;E03 | — |
| `_ffinalize_duck_shot` | modulo_funcao | M+0x5efa0; S=0x10190b3c; sem C | def@0x227adb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffinalize_forca` | modulo_funcao | M+0x60a90; S=0x1019262c; sem C | def@0x227af4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffinalize_guess` | modulo_funcao | M+0x63f80; S=0x10195b1c; sem C | def@0x227b09;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffinalize_math` | modulo_funcao | M+0x66840; S=0x101983dc; sem C | def@0x227b1e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffinalize_memoria` | modulo_funcao | M+0x68000; S=0x10199b9c; sem C | def@0x227b32;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffinalize_puzzle` | modulo_funcao | M+0x69ff0; S=0x1019bb8c; sem C | def@0x227b49;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffinalizeprova` | modulo_funcao | M+0x5b9d0; S=0x1018d56c; sem C | def@0x227b5f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindavatarmodel` | modulo_funcao | M+0xa2b10; S=0x101d46ac; sem C | def@0x227b73;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindchild` | runtime_handler | 0x10009ffa; sem C/tradução exata | 1000bedf.c:213;string@0x100df098;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffindentitybyclass` | modulo_funcao | M+0xae5e0; S=0x101e017c; sem C | def@0x227b89;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindgentity` | modulo_funcao | M+0x14120; S=0x10145cbc; sem C | def@0x227ba1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindgentitybyent` | modulo_funcao | M+0x14280; S=0x10145e1c; sem C | def@0x227bb3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindgentitybyid` | modulo_funcao | M+0x14370; S=0x10145f0c; sem C | def@0x227bca;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindgmesh` | modulo_funcao | M+0x13fd0; S=0x10145b6c; sem C | def@0x227be0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindplayerbyconnection` | modulo_funcao | M+0x8b700; S=0x101bd29c; sem C | def@0x227bf0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindplayerbyid` | modulo_funcao | M+0x8b4d0; S=0x101bd06c; sem C | def@0x227c0d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindplayerbymodel` | modulo_funcao | M+0x8b5c0; S=0x101bd15c; sem C | def@0x227c22;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindplayerbyname` | modulo_funcao | M+0x8b320; S=0x101bcebc; sem C | def@0x227c3a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindsurffingerprint` | modulo_funcao | M+0x38dd0; S=0x1016a96c; sem C | def@0x227c51;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindvert` | modulo_funcao | M+0x3a6e0; S=0x1016c27c; sem C | def@0x227c6b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffitmesh` | runtime_handler | 0x10007a8b; [wave43/bbb-10007a8b.md](wave43/bbb-10007a8b.md) | 1000bedf.c:56;string@0x100e0408;E03 | — |
| `_fflexupdate` | modulo_funcao | M+0x33c0; S=0x10134f5c; sem C | def@0x227c7a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fflip` | runtime_handler | 0x1001378d; [wave184/bbb-1001378d.md](wave184/bbb-1001378d.md) | 10015749.c:32;string@0x100e19e8;E03 | — |
| `_fflipmesh` | runtime_handler | 0x10007cdf; sem C/tradução exata | 1000bedf.c:57;string@0x100e03f8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffloatstring` | modulo_funcao | M+0xc6f0; S=0x1013e28c; sem C | def@0x227c8b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffloor` | runtime_handler | 0x1001df6a; sem C/tradução exata | 1001e08d.c:13;string@0x100e2640;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fflushkeys` | runtime_handler | 0x10011b56; sem C/tradução exata | 10012124.c:9;string@0x100e0f8c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fflushmouse` | runtime_handler | 0x10011c46; sem C/tradução exata | 10012124.c:21;string@0x100e0eec;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffontheight` | runtime_handler | 0x10013aed; sem C/tradução exata | 10015749.c:67;string@0x100e1658;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffontwidth` | runtime_handler | 0x10013ae2; sem C/tradução exata | 10015749.c:66;string@0x100e1664;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fformat` | modulo_funcao | M+0xc960; S=0x1013e4fc; sem C | def@0x227c9d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeaccentmap` | modulo_funcao | M+0x1970; S=0x1013350c; sem C | def@0x227caa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeadminwindow` | modulo_funcao | M+0xa5680; S=0x101d721c; sem C | def@0x227cbe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeanchor` | modulo_funcao | M+0x288f0; S=0x1015a48c; sem C | def@0x227cd4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeangles` | modulo_funcao | M+0x2c20; S=0x101347bc; sem C | def@0x227ce5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreearray` | modulo_funcao | M+0x43900; S=0x1017549c; sem C | def@0x227cf6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeastardata` | modulo_funcao | M+0x41450; S=0x10172fec; sem C | def@0x227d06;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeastarheap` | modulo_funcao | M+0x40ac0; S=0x1017265c; sem C | def@0x227d1a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeavatar` | modulo_funcao | M+0xa3fc0; S=0x101d5b5c; sem C | def@0x227d2e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeavatardata` | modulo_funcao | M+0xa36e0; S=0x101d527c; sem C | def@0x227d3f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreebank` | runtime_handler | 0x100177cd; [wave188/bbb-100177cd.md](wave188/bbb-100177cd.md) | 10017bae.c:6;string@0x100e1e84;E03 | — |
| `_ffreebitstream` | modulo_funcao | M+0x1bf50; S=0x1014daec; sem C | def@0x227d54;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreebrush` | runtime_handler | 0x10006ded; [wave194/bbb-10006ded.md](wave194/bbb-10006ded.md) | 1000bedf.c:37;string@0x100e0658;E03 | — |
| `_ffreebutton` | modulo_funcao | M+0x28410; S=0x10159fac; sem C | def@0x227d68;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreecensorarea` | modulo_funcao | M+0x7b3b0; S=0x101acf4c; sem C | def@0x227d79;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreechatwnd` | modulo_funcao | M+0xa5fa0; S=0x101d7b3c; sem C | def@0x227d8e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeclient` | modulo_funcao | M+0x7c880; S=0x101ae41c; sem C | def@0x227da0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeclock` | modulo_funcao | M+0x32190; S=0x10163d2c; sem C | def@0x227db1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreecolor` | modulo_funcao | M+0x1f3b0; S=0x10150f4c; sem C | def@0x227dc1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreecreditswindow` | modulo_funcao | M+0xc8a40; S=0x101fa5dc; sem C | def@0x227dd1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreedatafile` | modulo_funcao | M+0x3d4f0; S=0x1016f08c; sem C | def@0x227de9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeemitter` | modulo_funcao | M+0x7180; S=0x10138d1c; sem C | def@0x227dfc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeentity` | runtime_handler | 0x10009dcb; [wave213/bbb-10009dcb.md](wave213/bbb-10009dcb.md) | 1000bedf.c:225;string@0x100def40;E03 | — |
| `_ffreefont` | runtime_handler | 0x10013aae; [wave202/bbb-10013aae.md](wave202/bbb-10013aae.md) | 10015749.c:65;string@0x100e1670;E03 | — |
| `_ffreegame` | modulo_funcao | M+0x6edb0; S=0x101a094c; sem C | def@0x227e0e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegameconsole` | modulo_funcao | M+0x8c7d0; S=0x101be36c; sem C | def@0x227e1d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeglworld` | modulo_funcao | M+0xf880; S=0x1014141c; sem C | def@0x227e33;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeglworldentitites` | modulo_funcao | M+0xf990; S=0x1014152c; sem C | def@0x227e45;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegridmap` | modulo_funcao | M+0x40160; S=0x10171cfc; sem C | def@0x227e60;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegridpath` | modulo_funcao | M+0x42c50; S=0x101747ec; sem C | def@0x227e72;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegridxform` | modulo_funcao | M+0x3ebb0; S=0x1017074c; sem C | def@0x227e85;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegsound` | modulo_funcao | M+0x18de0; S=0x1014a97c; sem C | def@0x227e99;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegui` | modulo_funcao | M+0x23100; S=0x10154c9c; sem C | def@0x227eaa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeguisounds` | modulo_funcao | M+0x6be60; S=0x1019d9fc; sem C | def@0x227eb8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreehud` | modulo_funcao | M+0x48890; S=0x1017a42c; sem C | def@0x227ecc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeimage` | runtime_handler | 0x100142f9; [wave113/bbb-100142f9.md](wave113/bbb-100142f9.md) | 10015749.c:80;string@0x100e1514;E03 | — |
| `_ffreeimageex` | modulo_funcao | M+0x1ece0; S=0x1015087c; sem C | def@0x227eda;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeinfoclient` | modulo_funcao | M+0x533e0; S=0x10184f7c; sem C | def@0x227eec;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeinfoserver` | modulo_funcao | M+0x52680; S=0x1018421c; sem C | def@0x227f01;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeinterfacewnd` | modulo_funcao | M+0xaa730; S=0x101dc2cc; sem C | def@0x227f16;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreejoinwindow` | modulo_funcao | M+0xc0800; S=0x101f239c; sem C | def@0x227f2d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreekeycfg` | modulo_funcao | M+0x1b20; S=0x101336bc; sem C | def@0x227f42;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreelanguagefile` | modulo_funcao | M+0x179a0; S=0x1014953c; sem C | def@0x227f53;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreelanwindow` | modulo_funcao | M+0xb8990; S=0x101ea52c; sem C | def@0x227f6a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeline` | modulo_funcao | M+0x3e4b0; S=0x1017004c; sem C | def@0x227f7e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreelist` | modulo_funcao | M+0x44720; S=0x101762bc; sem C | def@0x227f8d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreelobby` | modulo_funcao | M+0x96ca0; S=0x101c883c; sem C | def@0x227f9c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeloddata` | modulo_funcao | M+0x4a060; S=0x1017bbfc; sem C | def@0x227fac;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreelog` | modulo_funcao | M+0x1e4e0; S=0x1015007c; sem C | def@0x227fbe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeloginwindow` | modulo_funcao | M+0xba850; S=0x101ec3ec; sem C | def@0x227fcc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreemainwindow` | modulo_funcao | M+0xb4250; S=0x101e5dec; sem C | def@0x227fe2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreemultiwindow` | modulo_funcao | M+0xb81e0; S=0x101e9d7c; sem C | def@0x227ff7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreenet` | modulo_funcao | M+0x8bfc0; S=0x101bdb5c; sem C | def@0x22800d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreenetconnection` | modulo_funcao | M+0x1b020; S=0x1014cbbc; sem C | def@0x22801b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreenetserver` | modulo_funcao | M+0x1a0c0; S=0x1014bc5c; sem C | def@0x228033;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeoptionswindow` | modulo_funcao | M+0xc8570; S=0x101fa10c; sem C | def@0x228047;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeparticles` | modulo_funcao | M+0x7af0; S=0x1013968c; sem C | def@0x22805f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreepopemailwindow` | modulo_funcao | M+0xbd060; S=0x101eebfc; sem C | def@0x228073;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreepophostwindow` | modulo_funcao | M+0xbc550; S=0x101ee0ec; sem C | def@0x22808c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreepopmenuparams` | modulo_funcao | M+0xb0760; S=0x101e22fc; sem C | def@0x2280a4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreepopupwindow` | modulo_funcao | M+0x90370; S=0x101c1f0c; sem C | def@0x2280bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeprogressbar` | modulo_funcao | M+0x2aed0; S=0x1015ca6c; sem C | def@0x2280d2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreequickhelp` | modulo_funcao | M+0xac410; S=0x101ddfac; sem C | def@0x2280e8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreerect` | modulo_funcao | M+0x1f210; S=0x10150dac; sem C | def@0x2280fc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeregwindow` | modulo_funcao | M+0xc37f0; S=0x101f538c; sem C | def@0x22810b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreescrollbar` | modulo_funcao | M+0x2cc20; S=0x1015e7bc; sem C | def@0x22811f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeserver` | modulo_funcao | M+0x6f3d0; S=0x101a0f6c; sem C | def@0x228133;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreesortqueue` | modulo_funcao | M+0x484a0; S=0x1017a03c; sem C | def@0x228144;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreesound` | runtime_handler | 0x10011647; sem C/tradução exata | 1001188b.c:6;string@0x100e0d28;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffreespwindow` | modulo_funcao | M+0xb7a60; S=0x101e95fc; sem C | def@0x228158;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreestack` | modulo_funcao | M+0x43390; S=0x10174f2c; sem C | def@0x22816b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreestatic` | modulo_funcao | M+0x31ab0; S=0x1016364c; sem C | def@0x22817b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreetable` | modulo_funcao | M+0x313d0; S=0x10162f6c; sem C | def@0x22818c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreetaskslobbywindow` | modulo_funcao | M+0x6b460; S=0x1019cffc; sem C | def@0x22819c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreetextinput` | modulo_funcao | M+0x29d90; S=0x1015b92c; sem C | def@0x2281b7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreetexture` | runtime_handler | 0x10006af8; [wave193/bbb-10006af8.md](wave193/bbb-10006af8.md) | 1000bedf.c:24;string@0x100e0800;E03 | — |
| `_ffreetooltip` | modulo_funcao | M+0x1fcc0; S=0x1015185c; sem C | def@0x2281cb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreettimer` | modulo_funcao | M+0xa810; S=0x1013c3ac; sem C | def@0x2281dd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreewallwnd` | modulo_funcao | M+0x6dad0; S=0x1019f66c; sem C | def@0x2281ee;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreewindow` | modulo_funcao | M+0x272e0; S=0x10158e7c; sem C | def@0x228200;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreewindowskin` | modulo_funcao | M+0x23d70; S=0x1015590c; sem C | def@0x228211;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreewmessage` | modulo_funcao | M+0x23930; S=0x101554cc; sem C | def@0x228226;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeworldparams` | modulo_funcao | M+0xacf60; S=0x101deafc; sem C | def@0x228239;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffrontbuffer` | runtime_handler | 0x100135d6; [wave234/bbb-100135d6.md](wave234/bbb-100135d6.md) | 10015749.c:28;string@0x100e1a20;E03 | — |
| `_fgameconsoleevent` | modulo_funcao | M+0x8c630; S=0x101be1cc; sem C | def@0x22824f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgameconsoleexecute` | modulo_funcao | M+0x8ca70; S=0x101be60c; sem C | def@0x228266;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgameconsoleprint` | modulo_funcao | M+0x8c820; S=0x101be3bc; sem C | def@0x22827f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgameevent` | modulo_funcao | M+0x6e3e0; S=0x1019ff7c; sem C | def@0x228296;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgameonchangenick` | modulo_funcao | M+0x6e590; S=0x101a012c; sem C | def@0x2282a6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgameonkick` | modulo_funcao | M+0x6e700; S=0x101a029c; sem C | def@0x2282bd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgameonplayers` | modulo_funcao | M+0x6e650; S=0x101a01ec; sem C | def@0x2282ce;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgamesetfps` | modulo_funcao | M+0x2a20; S=0x101345bc; sem C | def@0x2282e2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_banhelp` | modulo_funcao | M+0x8eef0; S=0x101c0a8c; sem C | def@0x2282f3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_creategamehelp` | modulo_funcao | M+0x8ec70; S=0x101c080c; sem C | def@0x228304;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_disconnecthelp` | modulo_funcao | M+0x8ed60; S=0x101c08fc; sem C | def@0x22831c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_exechelp` | modulo_funcao | M+0x8ee00; S=0x101c099c; sem C | def@0x228334;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_joingamehelp` | modulo_funcao | M+0x8ecc0; S=0x101c085c; sem C | def@0x228346;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_kickhelp` | modulo_funcao | M+0x8eea0; S=0x101c0a3c; sem C | def@0x22835c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_namehelp` | modulo_funcao | M+0x8edb0; S=0x101c094c; sem C | def@0x22836e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_playershelp` | modulo_funcao | M+0x8ee50; S=0x101c09ec; sem C | def@0x228380;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_quithelp` | modulo_funcao | M+0x8ed10; S=0x101c08ac; sem C | def@0x228395;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgchannelpan` | modulo_funcao | M+0x196c0; S=0x1014b25c; sem C | def@0x2283a7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgchannelpitch` | modulo_funcao | M+0x194c0; S=0x1014b05c; sem C | def@0x2283b9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgchannelplaying` | modulo_funcao | M+0x19850; S=0x1014b3ec; sem C | def@0x2283cd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgchannelpriority` | modulo_funcao | M+0x197a0; S=0x1014b33c; sem C | def@0x2283e3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgchannelrelpitch` | modulo_funcao | M+0x195b0; S=0x1014b14c; sem C | def@0x2283fa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgchannelvolume` | modulo_funcao | M+0x19340; S=0x1014aedc; sem C | def@0x228411;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgenmasehandshake` | modulo_funcao | M+0xc8b60; S=0x101fa6fc; sem C | def@0x228426;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgenmasehandshakebyfile` | modulo_funcao | M+0xc90f0; S=0x101fac8c; sem C | def@0x22843d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgenmaselogin` | modulo_funcao | M+0xc9470; S=0x101fb00c; sem C | def@0x22845a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentitygetfield` | modulo_funcao | M+0x151d0; S=0x10146d6c; sem C | def@0x22846d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentitygetfields` | modulo_funcao | M+0x15170; S=0x10146d0c; sem C | def@0x228483;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentitygetfieldvalue` | modulo_funcao | M+0x15330; S=0x10146ecc; sem C | def@0x22849a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentitynextfield` | modulo_funcao | M+0x151a0; S=0x10146d3c; sem C | def@0x2284b5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentitysetparent` | modulo_funcao | M+0x14ed0; S=0x10146a6c; sem C | def@0x2284cc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentitysettime` | modulo_funcao | M+0x14460; S=0x10145ffc; sem C | def@0x2284e3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentityspheretest` | modulo_funcao | M+0x15a90; S=0x1014762c; sem C | def@0x2284f8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetavatarbyentity` | modulo_funcao | M+0xa3d90; S=0x101d592c; sem C | def@0x228510;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetavatarbypelvis` | modulo_funcao | M+0xa3c90; S=0x101d582c; sem C | def@0x228528;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetavatarbypos` | modulo_funcao | M+0xa3e90; S=0x101d5a2c; sem C | def@0x228540;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetavatarmodel` | modulo_funcao | M+0xa2c30; S=0x101d47cc; sem C | def@0x228555;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetavgfps` | modulo_funcao | M+0x29a0; S=0x1013453c; sem C | def@0x22856a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetbitstreambank` | modulo_funcao | M+0x1c070; S=0x1014dc0c; sem C | def@0x22857a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetbitstreamsize` | modulo_funcao | M+0x1bfe0; S=0x1014db7c; sem C | def@0x228591;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetbitstreamtrail` | modulo_funcao | M+0x1c040; S=0x1014dbdc; sem C | def@0x2285a8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetbspheregentity` | modulo_funcao | M+0x16060; S=0x10147bfc; sem C | def@0x2285c0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetchild` | runtime_handler | 0x10009f91; [wave114/bbb-10009f91.md](wave114/bbb-10009f91.md) | 1000bedf.c:212;string@0x100df0b0;E03 | — |
| `_fgetcurfps` | modulo_funcao | M+0x29e0; S=0x1013457c; sem C | def@0x2285d8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetkey` | runtime_handler | 0x10011ae9; sem C/tradução exata | 10012124.c:7;string@0x100e0fa4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgetkeyex` | modulo_funcao | M+0x1c90; S=0x1013382c; sem C | def@0x2285e8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetkeyex2` | modulo_funcao | M+0x1fd0; S=0x10133b6c; sem C | def@0x2285f7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetmaseemail` | modulo_funcao | M+0xc9f70; S=0x101fbb0c; sem C | def@0x228607;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetmasepack` | modulo_funcao | M+0xc9bb0; S=0x101fb74c; sem C | def@0x22861a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetmasepackopen` | modulo_funcao | M+0xc9d00; S=0x101fb89c; sem C | def@0x22862c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetmatelement` | runtime_handler | 0x1000a889; [wave164/bbb-1000a889.md](wave164/bbb-1000a889.md) | 1000bedf.c:162;string@0x100df778;E03 | — |
| `_fgetparent` | runtime_handler | 0x1000ae46; sem C/tradução exata | 1000bedf.c:176;string@0x100df5d8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgetparsedstring` | modulo_funcao | M+0xddc0; S=0x1013f95c; sem C | def@0x228642;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetparsedstringcount` | modulo_funcao | M+0xdd90; S=0x1013f92c; sem C | def@0x228658;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetphrase` | modulo_funcao | M+0x60bf0; S=0x1019278c; sem C | def@0x228673;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetrelativepath` | modulo_funcao | M+0xde10; S=0x1013f9ac; sem C | def@0x228683;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetseqfilename` | modulo_funcao | M+0x8d10; S=0x1013a8ac; sem C | def@0x228699;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetsurface` | runtime_handler | 0x10007e82; [wave104/bbb-10007e82.md](wave104/bbb-10007e82.md) | 1000bedf.c:67;string@0x100e02f0;E03 | — |
| `_fgettime` | modulo_funcao | M+0x5b2b0; S=0x1018ce4c; sem C | def@0x2286ae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgettrianglenormal` | modulo_funcao | M+0x38530; S=0x1016a0cc; sem C | def@0x2286bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetuniqueplayername` | modulo_funcao | M+0x8b800; S=0x101bd39c; sem C | def@0x2286d4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgfxdrivername` | runtime_handler | 0x100123fc; [wave111/bbb-100123fc.md](wave111/bbb-100123fc.md) | 10015749.c:6;string@0x100e1c28;E03 | — |
| `_fgfxmodeexists` | runtime_handler | 0x10012626; sem C/tradução exata | 10015749.c:9;string@0x100e1be0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fglruntimeerror` | modulo_funcao | M+0x7b90; S=0x1013972c; sem C | def@0x2286ee;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwbeginchunk` | modulo_funcao | M+0xf1e0; S=0x10140d7c; sem C | def@0x228703;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwchunksize` | modulo_funcao | M+0xefa0; S=0x10140b3c; sem C | def@0x228717;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwcreateface` | modulo_funcao | M+0x12c40; S=0x101447dc; sem C | def@0x22872a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwendchunk` | modulo_funcao | M+0xf2e0; S=0x10140e7c; sem C | def@0x22873e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwexitchunk` | modulo_funcao | M+0xef50; S=0x10140aec; sem C | def@0x228750;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglworldfreeentity` | modulo_funcao | M+0xfb70; S=0x1014170c; sem C | def@0x228763;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglworldgetgentities` | modulo_funcao | M+0x15110; S=0x10146cac; sem C | def@0x22877b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglworldnextgentity` | modulo_funcao | M+0x15140; S=0x10146cdc; sem C | def@0x228795;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglworldskyboxanim` | modulo_funcao | M+0xfdf0; S=0x1014198c; sem C | def@0x2287ae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglworldupdate` | modulo_funcao | M+0x154d0; S=0x1014706c; sem C | def@0x2287c6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwreadbyte` | modulo_funcao | M+0xec30; S=0x101407cc; sem C | def@0x2287da;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwreadchunk` | modulo_funcao | M+0xedf0; S=0x1014098c; sem C | def@0x2287ec;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwreadfloat` | modulo_funcao | M+0xecb0; S=0x1014084c; sem C | def@0x2287ff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwreadint` | modulo_funcao | M+0xec70; S=0x1014080c; sem C | def@0x228812;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwreadstring` | modulo_funcao | M+0xecf0; S=0x1014088c; sem C | def@0x228823;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwsetfile` | modulo_funcao | M+0xec00; S=0x1014079c; sem C | def@0x228837;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwwritebyte` | modulo_funcao | M+0xf000; S=0x10140b9c; sem C | def@0x228848;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwwritefloat` | modulo_funcao | M+0xf080; S=0x10140c1c; sem C | def@0x22885b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwwriteint` | modulo_funcao | M+0xf040; S=0x10140bdc; sem C | def@0x22886f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwwritestring` | modulo_funcao | M+0xf0c0; S=0x10140c5c; sem C | def@0x228881;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgmusicvolume` | modulo_funcao | M+0x19110; S=0x1014acac; sem C | def@0x228896;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgrabimage` | runtime_handler | 0x1001444a; [wave132/bbb-1001444a.md](wave132/bbb-1001444a.md) | 10015749.c:82;string@0x100e14d4;E03 | — |
| `_fgraphics` | runtime_handler | 0x100131e5; [wave115/bbb-100131e5.md](wave115/bbb-100131e5.md) | 10015749.c:20;string@0x100e1af4;E03 | — |
| `_fgraphics3d` | runtime_handler | 0x1001335b; [wave100/bbb-1001335b.md](wave100/bbb-1001335b.md) | 10015749.c:21;string@0x100e1acc;E03 | — |
| `_fgraphicsheight` | runtime_handler | 0x100137d1; sem C/tradução exata | 10015749.c:34;string@0x100e19c8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgraphicswidth` | runtime_handler | 0x100137c6; sem C/tradução exata | 10015749.c:33;string@0x100e19d8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgriddistance` | modulo_funcao | M+0x3e960; S=0x101704fc; sem C | def@0x2288a9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridmapfindfreeneigh` | modulo_funcao | M+0x3fa30; S=0x101715cc; sem C | def@0x2288bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridmapread` | modulo_funcao | M+0x3f6c0; S=0x1017125c; sem C | def@0x2288d7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridmapwalkable` | modulo_funcao | M+0x3fd50; S=0x101718ec; sem C | def@0x2288e9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridmapwalkablefast` | modulo_funcao | M+0x3f780; S=0x1017131c; sem C | def@0x2288ff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridmapwrite` | modulo_funcao | M+0x3f720; S=0x101712bc; sem C | def@0x228919;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridpathaddwaypoint` | modulo_funcao | M+0x422a0; S=0x10173e3c; sem C | def@0x22892c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridpathappendwaypoint` | modulo_funcao | M+0x42410; S=0x10173fac; sem C | def@0x228946;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridpathclamp` | modulo_funcao | M+0x42790; S=0x1017432c; sem C | def@0x228963;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridpathpointonpath` | modulo_funcao | M+0x428f0; S=0x1017448c; sem C | def@0x228977;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridpathtransform` | modulo_funcao | M+0x42620; S=0x101741bc; sem C | def@0x228991;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridxformcrop` | modulo_funcao | M+0x3eb50; S=0x101706ec; sem C | def@0x2289a9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridxformtransformpoint` | modulo_funcao | M+0x3e4e0; S=0x1017007c; sem C | def@0x2289bd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgsoundgroupoff` | modulo_funcao | M+0x18600; S=0x1014a19c; sem C | def@0x2289db;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgsoundgroupon` | modulo_funcao | M+0x18780; S=0x1014a31c; sem C | def@0x2289f0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgsoundgroupvolume` | modulo_funcao | M+0x183e0; S=0x10149f7c; sem C | def@0x228a04;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguicreatetimer` | modulo_funcao | M+0x234b0; S=0x1015504c; sem C | def@0x228a1c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguidraw` | modulo_funcao | M+0x22fa0; S=0x10154b3c; sem C | def@0x228a31;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguifocusedwindow` | modulo_funcao | M+0x204b0; S=0x1015204c; sem C | def@0x228a3f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguifreetimer` | modulo_funcao | M+0x236d0; S=0x1015526c; sem C | def@0x228a56;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguigetalignmentx` | modulo_funcao | M+0x22260; S=0x10153dfc; sem C | def@0x228a69;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguigetalignmenty` | modulo_funcao | M+0x22300; S=0x10153e9c; sem C | def@0x228a80;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguigetdefaultskin` | modulo_funcao | M+0x230d0; S=0x10154c6c; sem C | def@0x228a97;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguiloadpointer` | modulo_funcao | M+0x20300; S=0x10151e9c; sem C | def@0x228aaf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguimeasurestring` | modulo_funcao | M+0x21070; S=0x10152c0c; sem C | def@0x228ac4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguimouseoverwindow` | modulo_funcao | M+0x204e0; S=0x1015207c; sem C | def@0x228adb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguipopevent` | modulo_funcao | M+0x233d0; S=0x10154f6c; sem C | def@0x228af4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguiprinttext` | modulo_funcao | M+0x20740; S=0x101522dc; sem C | def@0x228b06;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguipushevent` | modulo_funcao | M+0x23290; S=0x10154e2c; sem C | def@0x228b19;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguiresize` | modulo_funcao | M+0x20140; S=0x10151cdc; sem C | def@0x228b2c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguirootwindow` | modulo_funcao | M+0x20480; S=0x1015201c; sem C | def@0x228b3c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguiscaleimage` | modulo_funcao | M+0x201a0; S=0x10151d3c; sem C | def@0x228b50;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguisetfont` | modulo_funcao | M+0x206d0; S=0x1015226c; sem C | def@0x228b64;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguisetpointer` | modulo_funcao | M+0x20410; S=0x10151fac; sem C | def@0x228b75;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguisetupfont` | modulo_funcao | M+0x205b0; S=0x1015214c; sem C | def@0x228b89;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguisoundsevent` | modulo_funcao | M+0x6b6b0; S=0x1019d24c; sem C | def@0x228b9c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguistringheight` | modulo_funcao | M+0x217b0; S=0x1015334c; sem C | def@0x228bb1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguistringwidth` | modulo_funcao | M+0x21780; S=0x1015331c; sem C | def@0x228bc7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguitimerdisable` | modulo_funcao | M+0x235b0; S=0x1015514c; sem C | def@0x228bdc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguitimerenable` | modulo_funcao | M+0x235e0; S=0x1015517c; sem C | def@0x228bf2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguitimerexpired` | modulo_funcao | M+0x23610; S=0x101551ac; sem C | def@0x228c07;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguitimerreset` | modulo_funcao | M+0x23680; S=0x1015521c; sem C | def@0x228c1d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguitooltipsetup` | modulo_funcao | M+0x20510; S=0x101520ac; sem C | def@0x228c31;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguiupdate` | modulo_funcao | M+0x223a0; S=0x10153f3c; sem C | def@0x228c47;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguiwraptext` | modulo_funcao | M+0x217e0; S=0x1015337c; sem C | def@0x228c57;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhaltgchannel` | modulo_funcao | M+0x17c30; S=0x101497cc; sem C | def@0x228c69;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhandleimage` | runtime_handler | 0x100147a4; sem C/tradução exata | 10015749.c:91;string@0x100e1378;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fhandlesprite` | runtime_handler | 0x10009393; sem C/tradução exata | 1000bedf.c:131;string@0x100dfbc8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fhex` | runtime_handler | 0x1001dac4; [wave101/bbb-1001dac4.md](wave101/bbb-1001dac4.md) | 1001dcab.c:19;string@0x100e24b8;E03 | — |
| `_fhidecensorarea` | modulo_funcao | M+0x7acb0; S=0x101ac84c; sem C | def@0x228c7c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhideentity` | runtime_handler | 0x10009e92; sem C/tradução exata | 1000bedf.c:223;string@0x100def68;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fhideentityut` | modulo_funcao | M+0x16900; S=0x1014849c; sem C | def@0x228c91;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhideloadwindow` | modulo_funcao | M+0x8f380; S=0x101c0f1c; sem C | def@0x228ca4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhostip` | runtime_handler | 0x10019e88; [wave137/bbb-10019e88.md](wave137/bbb-10019e88.md) | 1001a713.c:7;string@0x100e2270;E03 | — |
| `_fhudcopysprite` | modulo_funcao | M+0x499b0; S=0x1017b54c; sem C | def@0x228cb9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudcreatesprite` | modulo_funcao | M+0x49770; S=0x1017b30c; sem C | def@0x228ccd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudfreesprite` | modulo_funcao | M+0x49a10; S=0x1017b5ac; sem C | def@0x228ce3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudhandlesprite` | modulo_funcao | M+0x49130; S=0x1017accc; sem C | def@0x228cf7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudhidesprite` | modulo_funcao | M+0x48f60; S=0x1017aafc; sem C | def@0x228d0d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudloadsprite` | modulo_funcao | M+0x493f0; S=0x1017af8c; sem C | def@0x228d21;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudpositionsprite` | modulo_funcao | M+0x49050; S=0x1017abec; sem C | def@0x228d35;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudresizesprite` | modulo_funcao | M+0x48900; S=0x1017a49c; sem C | def@0x228d4d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudrotatesprite` | modulo_funcao | M+0x48e80; S=0x1017aa1c; sem C | def@0x228d63;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudscalesprite` | modulo_funcao | M+0x489b0; S=0x1017a54c; sem C | def@0x228d79;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudshowsprite` | modulo_funcao | M+0x48f90; S=0x1017ab2c; sem C | def@0x228d8e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspritealpha` | modulo_funcao | M+0x48fc0; S=0x1017ab5c; sem C | def@0x228da2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspritecolor` | modulo_funcao | M+0x49000; S=0x1017ab9c; sem C | def@0x228db7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspriteheight` | modulo_funcao | M+0x48d30; S=0x1017a8cc; sem C | def@0x228dcc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspriteorder` | modulo_funcao | M+0x48f20; S=0x1017aabc; sem C | def@0x228de2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspritewidth` | modulo_funcao | M+0x48c00; S=0x1017a79c; sem C | def@0x228df7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspritexhandle` | modulo_funcao | M+0x49310; S=0x1017aeac; sem C | def@0x228e0c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspriteyhandle` | modulo_funcao | M+0x49380; S=0x1017af1c; sem C | def@0x228e23;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudturnsprite` | modulo_funcao | M+0x48ed0; S=0x1017aa6c; sem C | def@0x228e3a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fimagebuffer` | runtime_handler | 0x100144e0; [wave218/bbb-100144e0.md](wave218/bbb-100144e0.md) | 10015749.c:83;string@0x100e14b8;E03 | — |
| `_fimageheight` | runtime_handler | 0x10014859; [wave227/bbb-10014859.md](wave227/bbb-10014859.md) | 10015749.c:95;string@0x100e1328;E03 | — |
| `_fimagewidth` | runtime_handler | 0x1001483e; [wave227/bbb-1001483e.md](wave227/bbb-1001483e.md) | 10015749.c:94;string@0x100e133c;E03 | — |
| `_finfoclientaddquery` | modulo_funcao | M+0x52a20; S=0x101845bc; sem C | def@0x228e4e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientclosequery` | modulo_funcao | M+0x53390; S=0x10184f2c; sem C | def@0x228e67;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientfindserver` | modulo_funcao | M+0x53790; S=0x1018532c; sem C | def@0x228e82;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientmeasureping` | modulo_funcao | M+0x536f0; S=0x1018528c; sem C | def@0x228e9d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientqueryinternet` | modulo_funcao | M+0x52950; S=0x101844ec; sem C | def@0x228eb9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientquerylan` | modulo_funcao | M+0x52820; S=0x101843bc; sem C | def@0x228ed7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientsendquery` | modulo_funcao | M+0x53620; S=0x101851bc; sem C | def@0x228ef0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientsendquerylan` | modulo_funcao | M+0x534c0; S=0x1018505c; sem C | def@0x228f0a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fini_createkey` | modulo_funcao | M+0xc230; S=0x1013ddcc; sem C | def@0x228f27;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fini_createsection` | modulo_funcao | M+0xc120; S=0x1013dcbc; sem C | def@0x228f3b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fini_filetostring` | modulo_funcao | M+0xbf40; S=0x1013dadc; sem C | def@0x228f53;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitialize_duck_shot` | modulo_funcao | M+0x5bc50; S=0x1018d7ec; sem C | def@0x228f6a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitialize_forca` | modulo_funcao | M+0x5f160; S=0x10190cfc; sem C | def@0x228f85;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitialize_guess` | modulo_funcao | M+0x626a0; S=0x1019423c; sem C | def@0x228f9c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitialize_math` | modulo_funcao | M+0x64040; S=0x10195bdc; sem C | def@0x228fb3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitialize_memoria` | modulo_funcao | M+0x66900; S=0x1019849c; sem C | def@0x228fc9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitialize_puzzle` | modulo_funcao | M+0x680f0; S=0x10199c8c; sem C | def@0x228fe2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitializeprova` | modulo_funcao | M+0x58bd0; S=0x1018a76c; sem C | def@0x228ffa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitializesoundsys` | modulo_funcao | M+0x17cf0; S=0x1014988c; sem C | def@0x229010;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finstr` | runtime_handler | 0x1001d64a; [wave100/bbb-1001d64a.md](wave100/bbb-1001d64a.md) | 1001dcab.c:9;string@0x100e255c;E03 | — |
| `_finstrrev` | modulo_funcao | M+0xe3b0; S=0x1013ff4c; sem C | def@0x229029;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fint_swapendian` | modulo_funcao | M+0x8f00; S=0x1013aa9c; sem C | def@0x229038;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacehide` | modulo_funcao | M+0xaa610; S=0x101dc1ac; sem C | def@0x22904d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacemodifyneed` | modulo_funcao | M+0xa66a0; S=0x101d823c; sem C | def@0x229061;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacemodifyrelation` | modulo_funcao | M+0xa66f0; S=0x101d828c; sem C | def@0x22907b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacesettime` | modulo_funcao | M+0xaba40; S=0x101dd5dc; sem C | def@0x229099;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfaceshow` | modulo_funcao | M+0xaa6a0; S=0x101dc23c; sem C | def@0x2290b0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacewndevent` | modulo_funcao | M+0xaa840; S=0x101dc3dc; sem C | def@0x2290c4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacewndpopulaterelations` | modulo_funcao | M+0xa6780; S=0x101d831c; sem C | def@0x2290dc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fiscd_inserted` | modulo_funcao | M+0xcec90; S=0x1020082c; sem C | def@0x229100;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fisentuntween` | modulo_funcao | M+0x16d40; S=0x101488dc; sem C | def@0x229114;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fjoingame` | modulo_funcao | M+0x6e000; S=0x1019fb9c; sem C | def@0x229127;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fjoinwindowevent` | modulo_funcao | M+0xbe2c0; S=0x101efe5c; sem C | def@0x229136;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fkeydown` | runtime_handler | 0x10011ac6; sem C/tradução exata | 10012124.c:5;string@0x100e0fb8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fkeydownex` | modulo_funcao | M+0x1c50; S=0x101337ec; sem C | def@0x22914c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fkeyhit` | runtime_handler | 0x10011ad9; sem C/tradução exata | 10012124.c:6;string@0x100e0fac;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fkeyhitex` | modulo_funcao | M+0x1be0; S=0x1013377c; sem C | def@0x22915c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fkeyupex` | modulo_funcao | M+0x1b70; S=0x1013370c; sem C | def@0x22916b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flanwindowevent` | modulo_funcao | M+0xb8700; S=0x101ea29c; sem C | def@0x229179;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fleft` | runtime_handler | 0x1001d4c1; [wave112/bbb-1001d4c1.md](wave112/bbb-1001d4c1.md) | 1001dcab.c:6;string@0x100e25a4;E03 | — |
| `_flen` | runtime_handler | 0x1001dbb9; [wave210/bbb-1001dbb9.md](wave210/bbb-1001dbb9.md) | 1001dcab.c:18;string@0x100e24c4;E03 | — |
| `_flightcolor` | runtime_handler | 0x10009026; [wave157/bbb-10009026.md](wave157/bbb-10009026.md) | 1000bedf.c:123;string@0x100dfcd4;E03 | — |
| `_flightconeangles` | runtime_handler | 0x100090c6; [wave134/bbb-100090c6.md](wave134/bbb-100090c6.md) | 1000bedf.c:125;string@0x100dfc8c;E03 | — |
| `_flightmapmesh` | modulo_funcao | M+0x32940; S=0x101644dc; sem C | def@0x22918e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flightmapparams` | modulo_funcao | M+0x32300; S=0x10163e9c; sem C | def@0x2291a1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flightmapterrain` | modulo_funcao | M+0x33de0; S=0x1016597c; sem C | def@0x2291b6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flightrange` | runtime_handler | 0x100090ac; sem C/tradução exata | 1000bedf.c:124;string@0x100dfcbc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fline` | runtime_handler | 0x10013944; sem C/tradução exata | 10015749.c:61;string@0x100e1734;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_flinepick` | runtime_handler | 0x10008b7a; [wave101/bbb-10008b7a.md](wave101/bbb-10008b7a.md) | 1000bedf.c:110;string@0x100dfdc4;E03 | — |
| `_flist_addindex` | modulo_funcao | M+0x46d70; S=0x1017890c; sem C | def@0x2291cc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_changekey` | modulo_funcao | M+0x46570; S=0x1017810c; sem C | def@0x2291e0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_clear` | modulo_funcao | M+0x448f0; S=0x1017648c; sem C | def@0x2291f5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_delete` | modulo_funcao | M+0x466b0; S=0x1017824c; sem C | def@0x229206;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_delindex` | modulo_funcao | M+0x47560; S=0x101790fc; sem C | def@0x229218;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_findkey` | modulo_funcao | M+0x45f40; S=0x10177adc; sem C | def@0x22922c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_get` | modulo_funcao | M+0x45d10; S=0x101778ac; sem C | def@0x22923f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_getback` | modulo_funcao | M+0x45960; S=0x101774fc; sem C | def@0x22924e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_getbykey` | modulo_funcao | M+0x45e00; S=0x1017799c; sem C | def@0x229261;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_getfront` | modulo_funcao | M+0x455b0; S=0x1017714c; sem C | def@0x229275;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_hashstring` | modulo_funcao | M+0x47620; S=0x101791bc; sem C | def@0x229289;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_insertafter` | modulo_funcao | M+0x452e0; S=0x10176e7c; sem C | def@0x22929f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_insertbefore` | modulo_funcao | M+0x44fb0; S=0x10176b4c; sem C | def@0x2292b6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_iterateend` | modulo_funcao | M+0x46ce0; S=0x1017887c; sem C | def@0x2292ce;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_iteratenext` | modulo_funcao | M+0x46ba0; S=0x1017873c; sem C | def@0x2292e4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_iteratestart` | modulo_funcao | M+0x46a70; S=0x1017860c; sem C | def@0x2292fb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_key` | modulo_funcao | M+0x463c0; S=0x10177f5c; sem C | def@0x229313;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_popback` | modulo_funcao | M+0x45a70; S=0x1017760c; sem C | def@0x229322;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_popfront` | modulo_funcao | M+0x456c0; S=0x1017725c; sem C | def@0x229335;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_pushback` | modulo_funcao | M+0x44d10; S=0x101768ac; sem C | def@0x229349;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_pushfront` | modulo_funcao | M+0x44a70; S=0x1017660c; sem C | def@0x22935d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_usedmemory` | modulo_funcao | M+0x46990; S=0x1017852c; sem C | def@0x229372;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_valuestring` | modulo_funcao | M+0x47c20; S=0x101797bc; sem C | def@0x229388;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmblurimage` | modulo_funcao | M+0x381b0; S=0x10169d4c; sem C | def@0x22939f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmexample` | modulo_funcao | M+0x3a9e0; S=0x1016c57c; sem C | def@0x2293b1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmimagealike` | modulo_funcao | M+0x358d0; S=0x1016746c; sem C | def@0x2293c1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmlightprocess` | modulo_funcao | M+0x37dc0; S=0x1016995c; sem C | def@0x2293d4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmlightsurface` | modulo_funcao | M+0x37240; S=0x10168ddc; sem C | def@0x2293e9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmpacker_fittexsize` | modulo_funcao | M+0x34f10; S=0x10166aac; sem C | def@0x2293fe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmpacker_insert` | modulo_funcao | M+0x351c0; S=0x10166d5c; sem C | def@0x229418;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmpacker_pack` | modulo_funcao | M+0x347a0; S=0x1016633c; sem C | def@0x22942e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmsetupsurface` | modulo_funcao | M+0x35b80; S=0x1016771c; sem C | def@0x229442;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fload3dsound` | runtime_handler | 0x10011849; sem C/tradução exata | 1001188b.c:21;string@0x100e0bc4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_floadanimimage` | runtime_handler | 0x10014051; [wave18/bbb-10014051.md](wave18/bbb-10014051.md) | 10015749.c:79;string@0x100e1524;E03 | — |
| `_floadanimimageex` | modulo_funcao | M+0x1e9c0; S=0x1015055c; sem C | def@0x229457;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadanimmesh` | runtime_handler | 0x100072ec; sem C/tradução exata | 1000bedf.c:45;string@0x100e0574;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_floadanimtexture` | runtime_handler | 0x100069a3; [wave53/bbb-100069a3.md](wave53/bbb-100069a3.md) | 1000bedf.c:23;string@0x100e0814;E03 | — |
| `_floadavatardata` | modulo_funcao | M+0xa07a0; S=0x101d233c; sem C | def@0x22946d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadbinarydatafile` | modulo_funcao | M+0x3bb20; S=0x1016d6bc; sem C | def@0x229482;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadbrush` | runtime_handler | 0x10006d17; [wave60/bbb-10006d17.md](wave60/bbb-10006d17.md) | 1000bedf.c:36;string@0x100e0668;E03 | — |
| `_floaddatafile` | modulo_funcao | M+0x3b370; S=0x1016cf0c; sem C | def@0x22949b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadfont` | runtime_handler | 0x10013a5c; [wave175/bbb-10013a5c.md](wave175/bbb-10013a5c.md) | 10015749.c:64;string@0x100e1680;E03 | — |
| `_floadglm` | modulo_funcao | M+0x3900; S=0x1013549c; sem C | def@0x2294ae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadglworld` | modulo_funcao | M+0xf3a0; S=0x10140f3c; sem C | def@0x2294bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadgridmapfromimage` | modulo_funcao | M+0x3ee40; S=0x101709dc; sem C | def@0x2294ce;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadgridmapfromraw` | modulo_funcao | M+0x3ebe0; S=0x1017077c; sem C | def@0x2294e9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadgsound` | modulo_funcao | M+0x18850; S=0x1014a3ec; sem C | def@0x229502;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadimage` | runtime_handler | 0x10013c3d; [wave46/bbb-10013c3d.md](wave46/bbb-10013c3d.md) | 10015749.c:76;string@0x100e1594;E03 | — |
| `_floadimageex` | modulo_funcao | M+0x1e550; S=0x101500ec; sem C | def@0x229513;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadlanguagefile` | modulo_funcao | M+0x173e0; S=0x10148f7c; sem C | def@0x229525;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadlightmap` | modulo_funcao | M+0x327a0; S=0x1016433c; sem C | def@0x22953c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadloddata` | modulo_funcao | M+0x49a40; S=0x1017b5dc; sem C | def@0x22954f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadluvs` | modulo_funcao | M+0x38a90; S=0x1016a62c; sem C | def@0x229561;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadmesh` | runtime_handler | 0x1000708b; sem C/tradução exata | 1000bedf.c:44;string@0x100e0590;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_floadpass` | modulo_funcao | M+0xca680; S=0x101fc21c; sem C | def@0x229570;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadpopmenuparams` | modulo_funcao | M+0xafbf0; S=0x101e178c; sem C | def@0x22957f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadskybox` | modulo_funcao | M+0x7f60; S=0x10139afc; sem C | def@0x229597;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadsound` | runtime_handler | 0x100115b9; sem C/tradução exata | 1001188b.c:5;string@0x100e0d38;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_floadsprite` | runtime_handler | 0x100091ee; [wave55/bbb-100091ee.md](wave55/bbb-100091ee.md) | 1000bedf.c:128;string@0x100dfc30;E03 | — |
| `_floadterrain` | runtime_handler | 0x10009824; [wave22/bbb-10009824.md](wave22/bbb-10009824.md) | 1000bedf.c:144;string@0x100dfa18;E03 | — |
| `_floadtexture` | runtime_handler | 0x10006909; [wave91/bbb-10006909.md](wave91/bbb-10006909.md) | 1000bedf.c:22;string@0x100e084c;E03 | — |
| `_floadworldparams` | modulo_funcao | M+0xac450; S=0x101ddfec; sem C | def@0x2295a8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbydone` | modulo_funcao | M+0x96190; S=0x101c7d2c; sem C | def@0x2295be;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbydraw` | modulo_funcao | M+0x931c0; S=0x101c4d5c; sem C | def@0x2295ce;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyevent` | modulo_funcao | M+0x93250; S=0x101c4dec; sem C | def@0x2295de;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyfocusmodel` | modulo_funcao | M+0x929a0; S=0x101c453c; sem C | def@0x2295ef;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonchange` | modulo_funcao | M+0x94200; S=0x101c5d9c; sem C | def@0x229605;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonchangenick` | modulo_funcao | M+0x94610; S=0x101c61ac; sem C | def@0x229619;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonchat` | modulo_funcao | M+0x95240; S=0x101c6ddc; sem C | def@0x229631;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonjoin` | modulo_funcao | M+0x94830; S=0x101c63cc; sem C | def@0x229643;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonquit` | modulo_funcao | M+0x94b00; S=0x101c669c; sem C | def@0x229655;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonready` | modulo_funcao | M+0x96640; S=0x101c81dc; sem C | def@0x229667;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonselmodel` | modulo_funcao | M+0x95700; S=0x101c729c; sem C | def@0x22967a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyselmodel` | modulo_funcao | M+0x95d90; S=0x101c792c; sem C | def@0x229690;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbysysmsg` | modulo_funcao | M+0x95030; S=0x101c6bcc; sem C | def@0x2296a4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyupdate` | modulo_funcao | M+0x92cd0; S=0x101c486c; sem C | def@0x2296b6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flockbuffer` | runtime_handler | 0x100135ec; [wave222/bbb-100135ec.md](wave222/bbb-100135ec.md) | 10015749.c:40;string@0x100e1948;E03 | — |
| `_flodexample` | modulo_funcao | M+0x4a640; S=0x1017c1dc; sem C | def@0x2296c8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floginwindowevent` | modulo_funcao | M+0xb9690; S=0x101eb22c; sem C | def@0x2296d9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flogprint` | modulo_funcao | M+0x1e1d0; S=0x1014fd6c; sem C | def@0x2296f0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flogsetreportmask` | modulo_funcao | M+0x1e1a0; S=0x1014fd3c; sem C | def@0x2296ff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floopgsound` | modulo_funcao | M+0x18d10; S=0x1014a8ac; sem C | def@0x229716;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floopsound` | runtime_handler | 0x10011657; sem C/tradução exata | 1001188b.c:7;string@0x100e0d18;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_flower` | runtime_handler | 0x1001d7f7; sem C/tradução exata | 1001dcab.c:12;string@0x100e2520;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmainwindowevent` | modulo_funcao | M+0xb3700; S=0x101e529c; sem C | def@0x229727;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmakedword` | modulo_funcao | M+0x23880; S=0x1015541c; sem C | def@0x22973d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmakeguid8` | modulo_funcao | M+0x16180; S=0x10147d1c; sem C | def@0x22974d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmakeword` | modulo_funcao | M+0x237e0; S=0x1015537c; sem C | def@0x22975d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_clientcommand` | modulo_funcao | M+0x4e0a0; S=0x1017fc3c; sem C | def@0x22976c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_clientserver_common` | modulo_funcao | M+0x4d230; S=0x1017edcc; sem C | def@0x229785;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_connect` | modulo_funcao | M+0x4b5e0; S=0x1017d17c; sem C | def@0x2297a4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_connectasclient` | modulo_funcao | M+0x4cc20; S=0x1017e7bc; sem C | def@0x2297b7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_connectasserver` | modulo_funcao | M+0x4c9b0; S=0x1017e54c; sem C | def@0x2297d2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_disconnect` | modulo_funcao | M+0x4c250; S=0x1017ddec; sem C | def@0x2297ed;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_int_readheader` | modulo_funcao | M+0x4e900; S=0x1018049c; sem C | def@0x229803;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_int_readstring` | modulo_funcao | M+0x4e740; S=0x101802dc; sem C | def@0x22981d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_int_sendint` | modulo_funcao | M+0x4e4d0; S=0x1018006c; sem C | def@0x229837;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_int_sendstr` | modulo_funcao | M+0x4e650; S=0x101801ec; sem C | def@0x22984e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_int_updatefile` | modulo_funcao | M+0x4ea30; S=0x101805cc; sem C | def@0x229865;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_int_writestr` | modulo_funcao | M+0x4e550; S=0x101800ec; sem C | def@0x22987f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_register` | modulo_funcao | M+0x4c330; S=0x1017decc; sem C | def@0x229897;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_requestpassword` | modulo_funcao | M+0x4cde0; S=0x1017e97c; sem C | def@0x2298ab;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_servercommand` | modulo_funcao | M+0x4d5b0; S=0x1017f14c; sem C | def@0x2298c6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_serverlistcreate` | modulo_funcao | M+0x4d900; S=0x1017f49c; sem C | def@0x2298df;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_serverlistfree` | modulo_funcao | M+0x4e030; S=0x1017fbcc; sem C | def@0x2298fb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_serverlistprepare` | modulo_funcao | M+0x4dab0; S=0x1017f64c; sem C | def@0x229915;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_serverlistupdate` | modulo_funcao | M+0x4dc00; S=0x1017f79c; sem C | def@0x229932;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmaskimage` | runtime_handler | 0x1001475d; [wave166/bbb-1001475d.md](wave166/bbb-1001475d.md) | 10015749.c:90;string@0x100e1390;E03 | — |
| `_fmd5` | modulo_funcao | M+0x504b0; S=0x1018204c; sem C | def@0x22994e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_f` | modulo_funcao | M+0x51e50; S=0x101839ec; sem C | def@0x229958;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_ff` | modulo_funcao | M+0x51f30; S=0x10183acc; sem C | def@0x229964;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_g` | modulo_funcao | M+0x51e90; S=0x10183a2c; sem C | def@0x229971;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_gg` | modulo_funcao | M+0x51fb0; S=0x10183b4c; sem C | def@0x22997d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_h` | modulo_funcao | M+0x51ed0; S=0x10183a6c; sem C | def@0x22998a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_hh` | modulo_funcao | M+0x52030; S=0x10183bcc; sem C | def@0x229996;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_i` | modulo_funcao | M+0x51f00; S=0x10183a9c; sem C | def@0x2299a3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_ii` | modulo_funcao | M+0x520b0; S=0x10183c4c; sem C | def@0x2299af;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmenu_videocard_charge` | modulo_funcao | M+0xc8430; S=0x101f9fcc; sem C | def@0x2299bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmid` | runtime_handler | 0x1001d6dc; [wave56/bbb-1001d6dc.md](wave56/bbb-1001d6dc.md) | 1001dcab.c:10;string@0x100e2540;E03 | — |
| `_fmillisecs` | runtime_handler | 0x10003519; sem C/tradução exata | 100037f3.c:11;string@0x100de67c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmousedown` | runtime_handler | 0x10011b61; sem C/tradução exata | 10012124.c:10;string@0x100e0f78;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmousehit` | runtime_handler | 0x10011b74; sem C/tradução exata | 10012124.c:11;string@0x100e0f64;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmousex` | runtime_handler | 0x10011bd4; [wave232/bbb-10011bd4.md](wave232/bbb-10011bd4.md) | 10012124.c:15;string@0x100e0f38;E03 | — |
| `_fmousexspeed` | runtime_handler | 0x10011c10; sem C/tradução exata | 10012124.c:18;string@0x100e0f18;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmousey` | runtime_handler | 0x10011be6; [wave232/bbb-10011be6.md](wave232/bbb-10011be6.md) | 10012124.c:16;string@0x100e0f30;E03 | — |
| `_fmouseyspeed` | runtime_handler | 0x10011c22; sem C/tradução exata | 10012124.c:19;string@0x100e0f08;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmousezspeed` | runtime_handler | 0x10011c34; sem C/tradução exata | 10012124.c:20;string@0x100e0ef8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmovecensorarea` | modulo_funcao | M+0x7ab30; S=0x101ac6cc; sem C | def@0x2299d8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmoveentity` | runtime_handler | 0x1000b1a1; [wave106/bbb-1000b1a1.md](wave106/bbb-1000b1a1.md) | 1000bedf.c:193;string@0x100df378;E03 | — |
| `_fmovemouse` | runtime_handler | 0x10011c51; sem C/tradução exata | 10012124.c:22;string@0x100e0edc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmovieplaying` | runtime_handler | 0x10013c25; sem C/tradução exata | 10015749.c:74;string@0x100e15bc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmovieprepare` | modulo_funcao | M+0xa900; S=0x1013c49c; sem C | def@0x2299ed;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmovieshow` | modulo_funcao | M+0xa970; S=0x1013c50c; sem C | def@0x229a00;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmsg` | modulo_funcao | M+0x17830; S=0x101493cc; sem C | def@0x229a10;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmultiwindowevent` | modulo_funcao | M+0xb7f70; S=0x101e9b0c; sem C | def@0x229a1a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnameentity` | runtime_handler | 0x1000b91c; sem C/tradução exata | 1000bedf.c:226;string@0x100def28;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fnetconnectionclose` | modulo_funcao | M+0x1afe0; S=0x1014cb7c; sem C | def@0x229a31;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectionconnect` | modulo_funcao | M+0x1ba00; S=0x1014d59c; sem C | def@0x229a4a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectionflush` | modulo_funcao | M+0x1aaa0; S=0x1014c63c; sem C | def@0x229a65;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectiongetip` | modulo_funcao | M+0x1a220; S=0x1014bdbc; sem C | def@0x229a7e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectiongetrcvdbank` | modulo_funcao | M+0x1af00; S=0x1014ca9c; sem C | def@0x229a97;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectiongetrcvdsize` | modulo_funcao | M+0x1af70; S=0x1014cb0c; sem C | def@0x229ab6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectionisonline` | modulo_funcao | M+0x1b380; S=0x1014cf1c; sem C | def@0x229ad5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectionreceive` | modulo_funcao | M+0x1ad10; S=0x1014c8ac; sem C | def@0x229af1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectionsend` | modulo_funcao | M+0x1b600; S=0x1014d19c; sem C | def@0x229b0c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectionupdate` | modulo_funcao | M+0x1a260; S=0x1014bdfc; sem C | def@0x229b24;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserveravgrecvspeed` | modulo_funcao | M+0x19b30; S=0x1014b6cc; sem C | def@0x229b3e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserveravgsendspeed` | modulo_funcao | M+0x19a20; S=0x1014b5bc; sem C | def@0x229b5a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserverbanip` | modulo_funcao | M+0x1baf0; S=0x1014d68c; sem C | def@0x229b76;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserverisipbanned` | modulo_funcao | M+0x1bc10; S=0x1014d7ac; sem C | def@0x229b8b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserverremoveconnection` | modulo_funcao | M+0x19f00; S=0x1014ba9c; sem C | def@0x229ba5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserverunbanip` | modulo_funcao | M+0x1bb80; S=0x1014d71c; sem C | def@0x229bc5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserverupdate` | modulo_funcao | M+0x19c40; S=0x1014b7dc; sem C | def@0x229bdc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetwindowdelpacket` | modulo_funcao | M+0x1b3d0; S=0x1014cf6c; sem C | def@0x229bf2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnextbit` | modulo_funcao | M+0x1d340; S=0x1014eedc; sem C | def@0x229c0b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fopenbitstream` | modulo_funcao | M+0x1bdb0; S=0x1014d94c; sem C | def@0x229c19;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fopencddoor` | modulo_funcao | M+0xa240; S=0x1013bddc; sem C | def@0x229c2d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fopenfile` | runtime_handler | 0x100186c5; sem C/tradução exata | 10018bd3.c:5;string@0x100e2000;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fopenmovie` | runtime_handler | 0x10013b91; sem C/tradução exata | 10015749.c:70;string@0x100e161c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fopenpopmenu` | modulo_funcao | M+0xb0820; S=0x101e23bc; sem C | def@0x229c3e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fopentcpstream` | runtime_handler | 0x1001a2fe; [wave35/bbb-1001a2fe.md](wave35/bbb-1001a2fe.md) | 1001a713.c:17;string@0x100e2148;E03 | — |
| `_foptionswindowevent` | modulo_funcao | M+0xc6850; S=0x101f83ec; sem C | def@0x229c50;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_forigin` | runtime_handler | 0x100137e7; sem C/tradução exata | 10015749.c:48;string@0x100e1828;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_foutbank` | modulo_funcao | M+0x58b10; S=0x1018a6ac; sem C | def@0x229c69;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpaint_duck_shot` | modulo_funcao | M+0x5e620; S=0x101901bc; sem C | def@0x229c77;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparseentity` | modulo_funcao | M+0xadd60; S=0x101df8fc; sem C | def@0x229c8d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparsestring` | modulo_funcao | M+0xdaa0; S=0x1013f63c; sem C | def@0x229c9f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefalphas` | modulo_funcao | M+0x4980; S=0x1013651c; sem C | def@0x229cb1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefbounce` | modulo_funcao | M+0x4a30; S=0x101365cc; sem C | def@0x229cc9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefchaos` | modulo_funcao | M+0x4a00; S=0x1013659c; sem C | def@0x229ce1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefcolors` | modulo_funcao | M+0x4840; S=0x101363dc; sem C | def@0x229cf8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefdamping` | modulo_funcao | M+0x49d0; S=0x1013656c; sem C | def@0x229d10;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefentity` | modulo_funcao | M+0x4770; S=0x1013630c; sem C | def@0x229d29;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledeflifes` | modulo_funcao | M+0x4930; S=0x101364cc; sem C | def@0x229d41;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefrotate` | modulo_funcao | M+0x4a90; S=0x1013662c; sem C | def@0x229d58;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefsizes` | modulo_funcao | M+0x47a0; S=0x1013633c; sem C | def@0x229d70;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefstrech` | modulo_funcao | M+0x4a60; S=0x101365fc; sem C | def@0x229d87;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpathexample` | modulo_funcao | M+0x42df0; S=0x1017498c; sem C | def@0x229d9f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpausechannel` | runtime_handler | 0x100117d7; sem C/tradução exata | 1001188b.c:15;string@0x100e0c60;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpausegchannel` | modulo_funcao | M+0x19270; S=0x1014ae0c; sem C | def@0x229db1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpeekbyte` | runtime_handler | 0x1001797c; [wave220/bbb-1001797c.md](wave220/bbb-1001797c.md) | 10017bae.c:10;string@0x100e1e08;E03 | — |
| `_fpeekfloat` | runtime_handler | 0x100179d5; [wave219/bbb-100179d5.md](wave219/bbb-100179d5.md) | 10017bae.c:13;string@0x100e1dc0;E03 | — |
| `_fpeekint` | runtime_handler | 0x100179b7; [wave219/bbb-100179b7.md](wave219/bbb-100179b7.md) | 10017bae.c:12;string@0x100e1dd8;E03 | — |
| `_fpeekstring` | modulo_funcao | M+0x58980; S=0x1018a51c; sem C | def@0x229dc5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpickedny` | runtime_handler | 0x10008fac; sem C/tradução exata | 1000bedf.c:116;string@0x100dfd5c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpickedx` | runtime_handler | 0x10008f90; sem C/tradução exata | 1000bedf.c:112;string@0x100dfd8c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpickedy` | runtime_handler | 0x10008f97; sem C/tradução exata | 1000bedf.c:113;string@0x100dfd80;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpickedz` | runtime_handler | 0x10008f9e; sem C/tradução exata | 1000bedf.c:114;string@0x100dfd74;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fplayerneedpos` | modulo_funcao | M+0x8b1f0; S=0x101bcd8c; sem C | def@0x229dd6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fplayerneedsorder` | modulo_funcao | M+0x8b010; S=0x101bcbac; sem C | def@0x229dea;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fplaygmusic` | modulo_funcao | M+0x18f70; S=0x1014ab0c; sem C | def@0x229e01;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fplaygsound` | modulo_funcao | M+0x18a40; S=0x1014a5dc; sem C | def@0x229e12;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fplaymusic` | runtime_handler | 0x10011720; sem C/tradução exata | 1001188b.c:12;string@0x100e0ca8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fplaysound` | runtime_handler | 0x10011703; [wave214/bbb-10011703.md](wave214/bbb-10011703.md) | 1001188b.c:11;string@0x100e0cbc;E03 | — |
| `_fpointentity` | runtime_handler | 0x1000b578; [wave99/bbb-1000b578.md](wave99/bbb-1000b578.md) | 1000bedf.c:199;string@0x100df278;E03 | — |
| `_fpointinrect` | modulo_funcao | M+0x1ef80; S=0x10150b1c; sem C | def@0x229e23;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpokebyte` | runtime_handler | 0x100179f3; [wave217/bbb-100179f3.md](wave217/bbb-100179f3.md) | 10017bae.c:14;string@0x100e1da4;E03 | — |
| `_fpokefloat` | runtime_handler | 0x10017a52; [wave217/bbb-10017a52.md](wave217/bbb-10017a52.md) | 10017bae.c:17;string@0x100e1d50;E03 | — |
| `_fpokeint` | runtime_handler | 0x10017a33; [wave217/bbb-10017a33.md](wave217/bbb-10017a33.md) | 10017bae.c:16;string@0x100e1d6c;E03 | — |
| `_fpokestring` | modulo_funcao | M+0x58860; S=0x1018a3fc; sem C | def@0x229e35;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpopemailwindowevent` | modulo_funcao | M+0xbcbc0; S=0x101ee75c; sem C | def@0x229e46;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpophostwindowevent` | modulo_funcao | M+0xbb450; S=0x101ecfec; sem C | def@0x229e60;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpopmenuevent` | modulo_funcao | M+0xb1b40; S=0x101e36dc; sem C | def@0x229e79;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpopmenuexecuteaction` | modulo_funcao | M+0xb1d50; S=0x101e38ec; sem C | def@0x229e8c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpopupwindowevent` | modulo_funcao | M+0x90010; S=0x101c1bac; sem C | def@0x229ea7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpositionentity` | runtime_handler | 0x1000b472; [wave139/bbb-1000b472.md](wave139/bbb-1000b472.md) | 1000bedf.c:196;string@0x100df2fc;E03 | — |
| `_fpositionentityut` | modulo_funcao | M+0x16370; S=0x10147f0c; sem C | def@0x229ebe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpositionmesh` | runtime_handler | 0x10007a18; [wave147/bbb-10007a18.md](wave147/bbb-10007a18.md) | 1000bedf.c:55;string@0x100e0438;E03 | — |
| `_fpositiontexture` | runtime_handler | 0x10006bf1; sem C/tradução exata | 1000bedf.c:29;string@0x100e0754;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fprint` | runtime_handler | 0x10014e1c; sem C/tradução exata | 10015749.c:109;string@0x100e1130;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fprocessuntweened` | modulo_funcao | M+0x169c0; S=0x1014855c; sem C | def@0x229ed5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbarbitmaps` | modulo_funcao | M+0x29f40; S=0x1015badc; sem C | def@0x229eec;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbargetmaxvalue` | modulo_funcao | M+0x2a480; S=0x1015c01c; sem C | def@0x229f05;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbargetpercent` | modulo_funcao | M+0x2a540; S=0x1015c0dc; sem C | def@0x229f22;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbargetvalue` | modulo_funcao | M+0x2a300; S=0x1015be9c; sem C | def@0x229f3e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbarpaint` | modulo_funcao | M+0x2a910; S=0x1015c4ac; sem C | def@0x229f58;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbarprocesswmsg` | modulo_funcao | M+0x2a620; S=0x1015c1bc; sem C | def@0x229f6f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbarsetmaxvalue` | modulo_funcao | M+0x2a3c0; S=0x1015bf5c; sem C | def@0x229f8c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbarsetvalue` | modulo_funcao | M+0x2a1b0; S=0x1015bd4c; sem C | def@0x229fa9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprojectedx` | runtime_handler | 0x10008978; sem C/tradução exata | 1000bedf.c:104;string@0x100dfe60;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fprojectedy` | runtime_handler | 0x1000897f; sem C/tradução exata | 1000bedf.c:105;string@0x100dfe54;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fprovablinkingtext` | modulo_funcao | M+0x5bad0; S=0x1018d66c; sem C | def@0x229fc3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprovapaint` | modulo_funcao | M+0x5b610; S=0x1018d1ac; sem C | def@0x229fdb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprovashowmsg` | modulo_funcao | M+0x58eb0; S=0x1018aa4c; sem C | def@0x229fec;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprovatimer` | modulo_funcao | M+0x5b7a0; S=0x1018d33c; sem C | def@0x229fff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fqueuefreegame` | modulo_funcao | M+0x6eee0; S=0x101a0a7c; sem C | def@0x22a010;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frand` | runtime_handler | 0x1001e030; [wave213/bbb-1001e030.md](wave213/bbb-1001e030.md) | 1001e08d.c:19;string@0x100e25ec;E03 | — |
| `_freadavail` | runtime_handler | 0x1001c750; sem C/tradução exata | 1001cb2d.c:6;string@0x100e2414;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freadbitbool` | modulo_funcao | M+0x1c560; S=0x1014e0fc; sem C | def@0x22a024;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbitfixed` | modulo_funcao | M+0x1d010; S=0x1014ebac; sem C | def@0x22a036;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbitfloat` | modulo_funcao | M+0x1cec0; S=0x1014ea5c; sem C | def@0x22a049;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbitint` | modulo_funcao | M+0x1c8d0; S=0x1014e46c; sem C | def@0x22a05c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbitstream` | modulo_funcao | M+0x1bec0; S=0x1014da5c; sem C | def@0x22a06d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbitstring` | modulo_funcao | M+0x1d1d0; S=0x1014ed6c; sem C | def@0x22a081;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbituint` | modulo_funcao | M+0x1ccb0; S=0x1014e84c; sem C | def@0x22a095;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbyte` | runtime_handler | 0x1001c76e; [wave198/bbb-1001c76e.md](wave198/bbb-1001c76e.md) | 1001cb2d.c:7;string@0x100e2400;E03 | — |
| `_freadbytes` | runtime_handler | 0x10017a71; [wave189/bbb-10017a71.md](wave189/bbb-10017a71.md) | 10017bae.c:18;string@0x100e1d2c;E03 | — |
| `_freadbytestring` | modulo_funcao | M+0x8fa0; S=0x1013ab3c; sem C | def@0x22a0a7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadencriptedstring` | modulo_funcao | M+0x3d0b0; S=0x1016ec4c; sem C | def@0x22a0bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadfile` | runtime_handler | 0x10018516; sem C/tradução exata | 10018bd3.c:6;string@0x100e1fec;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freadfloat` | runtime_handler | 0x1001c7f8; [wave195/bbb-1001c7f8.md](wave195/bbb-1001c7f8.md) | 1001cb2d.c:10;string@0x100e23c8;E03 | — |
| `_freadglwchunks` | modulo_funcao | M+0xff90; S=0x10141b2c; sem C | def@0x22a0d6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadglwentity` | modulo_funcao | M+0x117c0; S=0x1014335c; sem C | def@0x22a0ea;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadglwframe` | modulo_funcao | M+0x12e50; S=0x101449ec; sem C | def@0x22a0fe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadglwmesh` | modulo_funcao | M+0x10d20; S=0x101428bc; sem C | def@0x22a111;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadimageinfo` | modulo_funcao | M+0x9510; S=0x1013b0ac; sem C | def@0x22a123;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadinivalue` | modulo_funcao | M+0xab10; S=0x1013c6ac; sem C | def@0x22a137;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadint` | runtime_handler | 0x1001c7ca; [wave196/bbb-1001c7ca.md](wave196/bbb-1001c7ca.md) | 1001cb2d.c:9;string@0x100e23dc;E03 | — |
| `_freadline` | runtime_handler | 0x1001c8e9; [wave104/bbb-1001c8e9.md](wave104/bbb-1001c8e9.md) | 1001cb2d.c:12;string@0x100e23a0;E03 | — |
| `_freadnetmsgtype` | modulo_funcao | M+0x8c080; S=0x101bdc1c; sem C | def@0x22a14a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadpixel` | runtime_handler | 0x1001362e; [wave214/bbb-1001362e.md](wave214/bbb-1001362e.md) | 10015749.c:42;string@0x100e1918;E03 | — |
| `_freadpixelfast` | runtime_handler | 0x10013685; sem C/tradução exata | 10015749.c:44;string@0x100e18dc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freadshort` | runtime_handler | 0x1001c79c; [wave197/bbb-1001c79c.md](wave197/bbb-1001c79c.md) | 1001cb2d.c:8;string@0x100e23ec;E03 | — |
| `_freadstring` | runtime_handler | 0x1001c827; [wave55/bbb-1001c827.md](wave55/bbb-1001c827.md) | 1001cb2d.c:11;string@0x100e23b4;E03 | — |
| `_frect` | runtime_handler | 0x10013960; [wave206/bbb-10013960.md](wave206/bbb-10013960.md) | 10015749.c:59;string@0x100e1768;E03 | — |
| `_frectaddrect` | modulo_funcao | M+0x1f090; S=0x10150c2c; sem C | def@0x22a15f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frectcenterx` | modulo_funcao | M+0x1f010; S=0x10150bac; sem C | def@0x22a171;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frectcentery` | modulo_funcao | M+0x1f050; S=0x10150bec; sem C | def@0x22a183;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frectoverlap` | modulo_funcao | M+0x1eec0; S=0x10150a5c; sem C | def@0x22a195;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frectsoverlap` | runtime_handler | 0x10014958; [wave169/bbb-10014958.md](wave169/bbb-10014958.md) | 10015749.c:105;string@0x100e11dc;E03 | — |
| `_frecvudpmsg` | runtime_handler | 0x1001a003; sem C/tradução exata | 1001a713.c:11;string@0x100e21f8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fregisterscankeyascii` | modulo_funcao | M+0x1250; S=0x10132dec; sem C | def@0x22a1a7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fregwindowevent` | modulo_funcao | M+0xc1500; S=0x101f309c; sem C | def@0x22a1c2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freleaseguid8` | modulo_funcao | M+0x162b0; S=0x10147e4c; sem C | def@0x22a1d7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freleasepopups` | modulo_funcao | M+0x8fed0; S=0x101c1a6c; sem C | def@0x22a1ea;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fremoveentuntween` | modulo_funcao | M+0x16e00; S=0x1014899c; sem C | def@0x22a1fe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frenderworld` | runtime_handler | 0x100068b8; sem C/tradução exata | 1000bedf.c:16;string@0x100e08f4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freplace` | runtime_handler | 0x1001d5bc; [wave100/bbb-1001d5bc.md](wave100/bbb-1001d5bc.md) | 1001dcab.c:8;string@0x100e2578;E03 | — |
| `_fresetentity` | runtime_handler | 0x1000ad2a; sem C/tradução exata | 1000bedf.c:173;string@0x100df64c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fresizebank` | runtime_handler | 0x10017858; sem C/tradução exata | 10017bae.c:8;string@0x100e1e5c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fresizecensorarea` | modulo_funcao | M+0x7ab70; S=0x101ac70c; sem C | def@0x22a215;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frestorebitstream` | modulo_funcao | M+0x1c0a0; S=0x1014dc3c; sem C | def@0x22a22c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fresumegame` | modulo_funcao | M+0x2aa0; S=0x1013463c; sem C | def@0x22a243;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fright` | runtime_handler | 0x1001d538; [wave100/bbb-1001d538.md](wave100/bbb-1001d538.md) | 1001dcab.c:7;string@0x100e2590;E03 | — |
| `_frnd` | runtime_handler | 0x1001dfbf; sem C/tradução exata | 1001e08d.c:18;string@0x100e25fc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_frotateentity` | runtime_handler | 0x1000b516; [wave117/bbb-1000b516.md](wave117/bbb-1000b516.md) | 1000bedf.c:198;string@0x100df29c;E03 | — |
| `_frotateentityut` | modulo_funcao | M+0x16570; S=0x1014810c; sem C | def@0x22a254;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frotateleft` | modulo_funcao | M+0x52130; S=0x10183ccc; sem C | def@0x22a269;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frotatesprite` | runtime_handler | 0x100092b7; sem C/tradução exata | 1000bedf.c:129;string@0x100dfc14;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_frotatetexture` | runtime_handler | 0x10006bcf; sem C/tradução exata | 1000bedf.c:28;string@0x100e0780;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_frset` | runtime_handler | 0x1001d9c1; [wave56/bbb-1001d9c1.md](wave56/bbb-1001d9c1.md) | 1001dcab.c:15;string@0x100e24e8;E03 | — |
| `_frunbbb` | modulo_funcao | M+0xcf3d0; S=0x10200f6c; sem C | def@0x22a27a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frungame` | modulo_funcao | M+0x2310; S=0x10133eac; sem C | def@0x22a287;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fruntimeerror` | runtime_handler | 0x100033ad; [wave88/bbb-100033ad.md](wave88/bbb-100033ad.md) | 100037f3.c:8;string@0x100de6ac;E03 | — |
| `_fruntimestats` | runtime_handler | 0x10004e2f; [wave17/bbb-10004e2f.md](wave17/bbb-10004e2f.md) | 1000501e.c:54;string@0x100de90c;E03 | — |
| `_fsavebinarydatafile` | modulo_funcao | M+0x3cb50; S=0x1016e6ec; sem C | def@0x22a295;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsavebuffer` | runtime_handler | 0x10012fa2; [wave117/bbb-10012fa2.md](wave117/bbb-10012fa2.md) | 10015749.c:39;string@0x100e195c;E03 | — |
| `_fsavedatafile` | modulo_funcao | M+0x3c730; S=0x1016e2cc; sem C | def@0x22a2ae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsaveimage` | runtime_handler | 0x100143b9; [wave105/bbb-100143b9.md](wave105/bbb-100143b9.md) | 10015749.c:81;string@0x100e14f0;E03 | — |
| `_fsavelightmap` | modulo_funcao | M+0x326a0; S=0x1016423c; sem C | def@0x22a2c1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsavepass` | modulo_funcao | M+0xca400; S=0x101fbf9c; sem C | def@0x22a2d4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscaleentity` | runtime_handler | 0x1000b4c4; [wave139/bbb-1000b4c4.md](wave139/bbb-1000b4c4.md) | 1000bedf.c:197;string@0x100df2c8;E03 | — |
| `_fscaleentityut` | modulo_funcao | M+0x16670; S=0x1014820c; sem C | def@0x22a2e3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscaleimage` | runtime_handler | 0x10014ac6; sem C/tradução exata | 10015749.c:98;string@0x100e12e0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fscalemesh` | runtime_handler | 0x1000764f; [wave57/bbb-1000764f.md](wave57/bbb-1000764f.md) | 1000bedf.c:53;string@0x100e0470;E03 | — |
| `_fscalesprite` | runtime_handler | 0x10009371; sem C/tradução exata | 1000bedf.c:130;string@0x100dfbf0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fscaletexture` | runtime_handler | 0x10006ba9; sem C/tradução exata | 1000bedf.c:27;string@0x100e079c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fscr_createkeylist` | modulo_funcao | M+0x4f3a0; S=0x10180f3c; sem C | def@0x22a2f7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_decode` | modulo_funcao | M+0x4ffd0; S=0x10181b6c; sem C | def@0x22a30f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_encode` | modulo_funcao | M+0x4f900; S=0x1018149c; sem C | def@0x22a320;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_packip` | modulo_funcao | M+0x4ed90; S=0x1018092c; sem C | def@0x22a331;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_removechar` | modulo_funcao | M+0x4fd90; S=0x1018192c; sem C | def@0x22a342;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_reversestring` | modulo_funcao | M+0x4f760; S=0x101812fc; sem C | def@0x22a357;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_shift` | modulo_funcao | M+0x4f550; S=0x101810ec; sem C | def@0x22a36f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_strtoword` | modulo_funcao | M+0x4ec90; S=0x1018082c; sem C | def@0x22a37f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_unpackip` | modulo_funcao | M+0x4f110; S=0x10180cac; sem C | def@0x22a393;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_wordtostr` | modulo_funcao | M+0x4ec00; S=0x1018079c; sem C | def@0x22a3a6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbarbitmaps` | modulo_funcao | M+0x2b670; S=0x1015d20c; sem C | def@0x22a3ba;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbarbuttonbitmap` | modulo_funcao | M+0x2bb80; S=0x1015d71c; sem C | def@0x22a3d1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbardrawthumb` | modulo_funcao | M+0x2c810; S=0x1015e3ac; sem C | def@0x22a3ed;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbargetcurvalue` | modulo_funcao | M+0x2b5b0; S=0x1015d14c; sem C | def@0x22a406;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbargetmaxvalue` | modulo_funcao | M+0x2b3c0; S=0x1015cf5c; sem C | def@0x22a421;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbarpaint` | modulo_funcao | M+0x2c460; S=0x1015dffc; sem C | def@0x22a43c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbarprocesswmsg` | modulo_funcao | M+0x2bea0; S=0x1015da3c; sem C | def@0x22a451;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbarsetcurvalue` | modulo_funcao | M+0x2b480; S=0x1015d01c; sem C | def@0x22a46c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbarsetmaxvalue` | modulo_funcao | M+0x2b2c0; S=0x1015ce5c; sem C | def@0x22a487;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrolltext_finalize` | modulo_funcao | M+0x4b570; S=0x1017d10c; sem C | def@0x22a4a2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrolltext_initialize` | modulo_funcao | M+0x4afa0; S=0x1017cb3c; sem C | def@0x22a4bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrolltext_update` | modulo_funcao | M+0x4b1f0; S=0x1017cd8c; sem C | def@0x22a4d8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fseedrnd` | runtime_handler | 0x1001e05e; [wave219/bbb-1001e05e.md](wave219/bbb-1001e05e.md) | 1001e08d.c:20;string@0x100e25dc;E03 | — |
| `_fseekfile` | runtime_handler | 0x1001876b; [wave205/bbb-1001876b.md](wave205/bbb-1001876b.md) | 10018bd3.c:10;string@0x100e1f8c;E03 | — |
| `_fsendudpmsg` | runtime_handler | 0x1001a016; sem C/tradução exata | 1001a713.c:10;string@0x100e2210;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fserializebitstream` | modulo_funcao | M+0x1c3e0; S=0x1014df7c; sem C | def@0x22a4f0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveraddplayer` | modulo_funcao | M+0x71300; S=0x101a2e9c; sem C | def@0x22a509;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveradjustclock` | modulo_funcao | M+0x7a0e0; S=0x101abc7c; sem C | def@0x22a51f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravataractioninteract` | modulo_funcao | M+0x76490; S=0x101a802c; sem C | def@0x22a537;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravataractionnone` | modulo_funcao | M+0x79180; S=0x101aad1c; sem C | def@0x22a558;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravataractionuse` | modulo_funcao | M+0x75af0; S=0x101a768c; sem C | def@0x22a575;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarinteracting` | modulo_funcao | M+0xce050; S=0x101ffbec; sem C | def@0x22a591;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarongridpos` | modulo_funcao | M+0xce7e0; S=0x1020037c; sem C | def@0x22a5af;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarsendinteractaction` | modulo_funcao | M+0x77210; S=0x101a8dac; sem C | def@0x22a5cb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarsenduseaction` | modulo_funcao | M+0x76210; S=0x101a7dac; sem C | def@0x22a5f0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarusing` | modulo_funcao | M+0xce3d0; S=0x101fff6c; sem C | def@0x22a610;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarwalk` | modulo_funcao | M+0x78dc0; S=0x101aa95c; sem C | def@0x22a628;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarwalkaction` | modulo_funcao | M+0x78770; S=0x101aa30c; sem C | def@0x22a63f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarwalkstate` | modulo_funcao | M+0x78b40; S=0x101aa6dc; sem C | def@0x22a65c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbotfindwill` | modulo_funcao | M+0xcce20; S=0x101fe9bc; sem C | def@0x22a678;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbotinteraction` | modulo_funcao | M+0xcba90; S=0x101fd62c; sem C | def@0x22a690;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbotperformwill` | modulo_funcao | M+0xcb790; S=0x101fd32c; sem C | def@0x22a6ab;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbotrandomwill` | modulo_funcao | M+0xcd4b0; S=0x101ff04c; sem C | def@0x22a6c6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbotsgamestart` | modulo_funcao | M+0xcaff0; S=0x101fcb8c; sem C | def@0x22a6e0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbotstaskstart` | modulo_funcao | M+0xcb100; S=0x101fcc9c; sem C | def@0x22a6fa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbottryexecutewill` | modulo_funcao | M+0xcbbf0; S=0x101fd78c; sem C | def@0x22a714;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fservercheckready` | modulo_funcao | M+0x77360; S=0x101a8efc; sem C | def@0x22a732;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fservercreatebot` | modulo_funcao | M+0xcabb0; S=0x101fc74c; sem C | def@0x22a749;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fservercreatebots` | modulo_funcao | M+0xcab40; S=0x101fc6dc; sem C | def@0x22a75f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverdelplayer` | modulo_funcao | M+0x71ad0; S=0x101a366c; sem C | def@0x22a776;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverfindnearestavatar` | modulo_funcao | M+0xcd670; S=0x101ff20c; sem C | def@0x22a78c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverfindnearestobject` | modulo_funcao | M+0xcdae0; S=0x101ff67c; sem C | def@0x22a7aa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fservermodifyavatarneed` | modulo_funcao | M+0x79490; S=0x101ab02c; sem C | def@0x22a7c8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fservermodifyavatarrelation` | modulo_funcao | M+0x79bc0; S=0x101ab75c; sem C | def@0x22a7e5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverparsemsg` | modulo_funcao | M+0x721b0; S=0x101a3d4c; sem C | def@0x22a806;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverplayergamestart` | modulo_funcao | M+0x74920; S=0x101a64bc; sem C | def@0x22a81b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverplayerlobbydone` | modulo_funcao | M+0x744e0; S=0x101a607c; sem C | def@0x22a837;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverplayerselmodel` | modulo_funcao | M+0x73a40; S=0x101a55dc; sem C | def@0x22a853;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverplayertaskdone` | modulo_funcao | M+0x74d70; S=0x101a690c; sem C | def@0x22a86e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverplayertaskstart` | modulo_funcao | M+0x74b30; S=0x101a66cc; sem C | def@0x22a889;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverprocessbot` | modulo_funcao | M+0xcb2d0; S=0x101fce6c; sem C | def@0x22a8a5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverprocessbots` | modulo_funcao | M+0xcaee0; S=0x101fca7c; sem C | def@0x22a8bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverreportclient` | modulo_funcao | M+0x7a470; S=0x101ac00c; sem C | def@0x22a8d4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserversendamountmodify` | modulo_funcao | M+0x793b0; S=0x101aaf4c; sem C | def@0x22a8ed;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserversendmodifyneed` | modulo_funcao | M+0x79a90; S=0x101ab62c; sem C | def@0x22a90a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserversendmodifyrelation` | modulo_funcao | M+0x79f70; S=0x101abb0c; sem C | def@0x22a925;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserversendwinner` | modulo_funcao | M+0x7a5b0; S=0x101ac14c; sem C | def@0x22a944;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverstarttask` | modulo_funcao | M+0x7a2a0; S=0x101abe3c; sem C | def@0x22a95b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverstartwall` | modulo_funcao | M+0x7a630; S=0x101ac1cc; sem C | def@0x22a971;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsetanimtime` | runtime_handler | 0x1000a11e; [wave149/bbb-1000a11e.md](wave149/bbb-1000a11e.md) | 1000bedf.c:201;string@0x100df218;E03 | — |
| `_fsetbuffer` | runtime_handler | 0x1001280c; [wave158/bbb-1001280c.md](wave158/bbb-1001280c.md) | 10015749.c:36;string@0x100e19a4;E03 | — |
| `_fsetclock` | modulo_funcao | M+0x31ce0; S=0x1016387c; sem C | def@0x22a987;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsetfont` | runtime_handler | 0x100138bb; [wave221/bbb-100138bb.md](wave221/bbb-100138bb.md) | 10015749.c:56;string@0x100e1798;E03 | — |
| `_fsetgamespeed` | modulo_funcao | M+0x2b60; S=0x101346fc; sem C | def@0x22a996;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsetgamma` | runtime_handler | 0x100134a6; sem C/tradução exata | 10015749.c:23;string@0x100e1a7c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fsetgammaintensity` | modulo_funcao | M+0xa840; S=0x1013c3dc; sem C | def@0x22a9a9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsetgfxdriver` | runtime_handler | 0x100124cc; [wave218/bbb-100124cc.md](wave218/bbb-100124cc.md) | 10015749.c:7;string@0x100e1c14;E03 | — |
| `_fsetlodlevel` | modulo_funcao | M+0x4a0c0; S=0x1017bc5c; sem C | def@0x22a9c1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsetupbbox` | modulo_funcao | M+0x1d3d0; S=0x1014ef6c; sem C | def@0x22a9d3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsformat` | modulo_funcao | M+0xe780; S=0x1014031c; sem C | def@0x22a9e3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshort_swapendian` | modulo_funcao | M+0x8f60; S=0x1013aafc; sem C | def@0x22a9f1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshowcensorarea` | modulo_funcao | M+0x7ac80; S=0x101ac81c; sem C | def@0x22aa08;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshowentity` | runtime_handler | 0x10009ea7; sem C/tradução exata | 1000bedf.c:224;string@0x100def54;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fshowentitybyclass` | modulo_funcao | M+0xae740; S=0x101e02dc; sem C | def@0x22aa1d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshowentityut` | modulo_funcao | M+0x16840; S=0x101483dc; sem C | def@0x22aa35;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshowloadwindow` | modulo_funcao | M+0x8f240; S=0x101c0ddc; sem C | def@0x22aa48;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshowpopupwindow` | modulo_funcao | M+0x8f400; S=0x101c0f9c; sem C | def@0x22aa5d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsin` | runtime_handler | 0x1001deae; sem C/tradução exata | 1001e08d.c:5;string@0x100e26b8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fsortqueue_pop` | modulo_funcao | M+0x480f0; S=0x10179c8c; sem C | def@0x22aa73;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsortqueue_push` | modulo_funcao | M+0x47e50; S=0x101799ec; sem C | def@0x22aa87;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsoundsysoff` | modulo_funcao | M+0x182b0; S=0x10149e4c; sem C | def@0x22aa9c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsoundsyson` | modulo_funcao | M+0x18390; S=0x10149f2c; sem C | def@0x22aaae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsoundsysvolume` | modulo_funcao | M+0x180e0; S=0x10149c7c; sem C | def@0x22aabf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fspawnnewparticle` | modulo_funcao | M+0x6650; S=0x101381ec; sem C | def@0x22aad4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fspriteviewmode` | runtime_handler | 0x100093b5; sem C/tradução exata | 1000bedf.c:132;string@0x100dfba8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fspwindowevent` | modulo_funcao | M+0xb58e0; S=0x101e747c; sem C | def@0x22aaeb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsqr` | runtime_handler | 0x1001df59; sem C/tradução exata | 1001e08d.c:12;string@0x100e2650;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fsrvmsg_onaction` | modulo_funcao | M+0x75430; S=0x101a6fcc; sem C | def@0x22aaff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onactioninteract` | modulo_funcao | M+0x76330; S=0x101a7ecc; sem C | def@0x22ab15;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onactionuse` | modulo_funcao | M+0x75960; S=0x101a74fc; sem C | def@0x22ab33;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onactionwalk` | modulo_funcao | M+0x755d0; S=0x101a716c; sem C | def@0x22ab4c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onadjustspeed` | modulo_funcao | M+0x7a180; S=0x101abd1c; sem C | def@0x22ab66;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onchangenick` | modulo_funcao | M+0x734d0; S=0x101a506c; sem C | def@0x22ab81;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onchat` | modulo_funcao | M+0x73230; S=0x101a4dcc; sem C | def@0x22ab9b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onjoin` | modulo_funcao | M+0x72460; S=0x101a3ffc; sem C | def@0x22abaf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onkick` | modulo_funcao | M+0x74ff0; S=0x101a6b8c; sem C | def@0x22abc3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onlobbystart` | modulo_funcao | M+0x75250; S=0x101a6dec; sem C | def@0x22abd7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onqueryplayers` | modulo_funcao | M+0x72bb0; S=0x101a474c; sem C | def@0x22abf1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onquit` | modulo_funcao | M+0x72ad0; S=0x101a466c; sem C | def@0x22ac0d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onready` | modulo_funcao | M+0x740f0; S=0x101a5c8c; sem C | def@0x22ac21;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onselmodel` | modulo_funcao | M+0x73870; S=0x101a540c; sem C | def@0x22ac36;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onstagegamestart` | modulo_funcao | M+0x748c0; S=0x101a645c; sem C | def@0x22ac4e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onstagelobbydone` | modulo_funcao | M+0x742d0; S=0x101a5e6c; sem C | def@0x22ac6c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onstagetaskdone` | modulo_funcao | M+0x74ce0; S=0x101a687c; sem C | def@0x22ac8a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onstagetaskstart` | modulo_funcao | M+0x74ad0; S=0x101a666c; sem C | def@0x22aca7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstack_pop` | modulo_funcao | M+0x435b0; S=0x1017514c; sem C | def@0x22acc5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstack_push` | modulo_funcao | M+0x43440; S=0x10174fdc; sem C | def@0x22acd5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstack_usedmemory` | modulo_funcao | M+0x436c0; S=0x1017525c; sem C | def@0x22ace6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstartgchannel` | modulo_funcao | M+0x179f0; S=0x1014958c; sem C | def@0x22acfd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstaticalignment` | modulo_funcao | M+0x31650; S=0x101631ec; sem C | def@0x22ad11;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstaticpaint` | modulo_funcao | M+0x317d0; S=0x1016336c; sem C | def@0x22ad27;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstaticprocesswmsg` | modulo_funcao | M+0x31720; S=0x101632bc; sem C | def@0x22ad39;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstop` | runtime_handler | 0x1000333d; sem C/tradução exata | 100037f3.c:6;string@0x100de6e4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fstopchannel` | runtime_handler | 0x100117c9; sem C/tradução exata | 1001188b.c:14;string@0x100e0c78;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fstopgchannel` | modulo_funcao | M+0x191b0; S=0x1014ad4c; sem C | def@0x22ad51;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstopgmusic` | modulo_funcao | M+0x190a0; S=0x1014ac3c; sem C | def@0x22ad64;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstring` | runtime_handler | 0x1001d44c; sem C/tradução exata | 1001dcab.c:5;string@0x100e25b8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fstringheight` | runtime_handler | 0x10013b6d; [wave219/bbb-10013b6d.md](wave219/bbb-10013b6d.md) | 10015749.c:69;string@0x100e162c;E03 | — |
| `_fstringwidth` | runtime_handler | 0x10013af8; [wave136/bbb-10013af8.md](wave136/bbb-10013af8.md) | 10015749.c:68;string@0x100e1644;E03 | — |
| `_fsurfacefingerprint` | modulo_funcao | M+0x38e90; S=0x1016aa2c; sem C | def@0x22ad75;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableaddcolumn` | modulo_funcao | M+0x2dd20; S=0x1015f8bc; sem C | def@0x22ad8e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableaddrow` | modulo_funcao | M+0x2dfb0; S=0x1015fb4c; sem C | def@0x22ada3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableclearrows` | modulo_funcao | M+0x2e940; S=0x101604dc; sem C | def@0x22adb5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablecolumnfitcontents` | modulo_funcao | M+0x2f3f0; S=0x10160f8c; sem C | def@0x22adca;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablecolumnsfitcontents` | modulo_funcao | M+0x2f2f0; S=0x10160e8c; sem C | def@0x22ade7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftabledeleterow` | modulo_funcao | M+0x2e620; S=0x101601bc; sem C | def@0x22ae05;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftabledrawcell` | modulo_funcao | M+0x31080; S=0x10162c1c; sem C | def@0x22ae1a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablegetcellimg` | modulo_funcao | M+0x2f1d0; S=0x10160d6c; sem C | def@0x22ae2e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablegetcelltext` | modulo_funcao | M+0x2f070; S=0x10160c0c; sem C | def@0x22ae44;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablegetselrow` | modulo_funcao | M+0x2efb0; S=0x10160b4c; sem C | def@0x22ae5b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableinsertrowafter` | modulo_funcao | M+0x2e310; S=0x1015feac; sem C | def@0x22ae70;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableloadbitmaps` | modulo_funcao | M+0x2d250; S=0x1015edec; sem C | def@0x22ae8a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablepaint` | modulo_funcao | M+0x30450; S=0x10161fec; sem C | def@0x22aea1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableprocesswmsg` | modulo_funcao | M+0x2fb80; S=0x1016171c; sem C | def@0x22aeb2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablerowatpoint` | modulo_funcao | M+0x30090; S=0x10161c2c; sem C | def@0x22aec9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablerowfitcontents` | modulo_funcao | M+0x2f8a0; S=0x1016143c; sem C | def@0x22aedf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablerowsfitcontents` | modulo_funcao | M+0x2f720; S=0x101612bc; sem C | def@0x22aef9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablescrollbarbitmaps` | modulo_funcao | M+0x2d530; S=0x1015f0cc; sem C | def@0x22af14;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablescrollbarbuttonbitmaps` | modulo_funcao | M+0x2dac0; S=0x1015f65c; sem C | def@0x22af30;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablesetcelldata` | modulo_funcao | M+0x2eb50; S=0x101606ec; sem C | def@0x22af52;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablesetcolumnalign` | modulo_funcao | M+0x2eec0; S=0x10160a5c; sem C | def@0x22af69;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablesetcolumnwidth` | modulo_funcao | M+0x2ece0; S=0x1016087c; sem C | def@0x22af83;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablesetrowheight` | modulo_funcao | M+0x2edb0; S=0x1016094c; sem C | def@0x22af9d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablesetupheader` | modulo_funcao | M+0x2dc30; S=0x1015f7cc; sem C | def@0x22afb5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableupdateselection` | modulo_funcao | M+0x2ff30; S=0x10161acc; sem C | def@0x22afcc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftaskslobbyevent` | modulo_funcao | M+0x6b110; S=0x1019ccac; sem C | def@0x22afe7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftaskslobbyonchat` | modulo_funcao | M+0x6ac90; S=0x1019c82c; sem C | def@0x22affd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftaskslobbyontaskdone` | modulo_funcao | M+0x6a8e0; S=0x1019c47c; sem C | def@0x22b014;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftcpstreamip` | runtime_handler | 0x1001a643; sem C/tradução exata | 1001a713.c:22;string@0x100e20c4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftcpstreamport` | runtime_handler | 0x1001a656; sem C/tradução exata | 1001a713.c:23;string@0x100e20a8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftcptimeouts` | runtime_handler | 0x1001a669; sem C/tradução exata | 1001a713.c:24;string@0x100e2080;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fterraindetail` | runtime_handler | 0x100099e0; sem C/tradução exata | 1000bedf.c:145;string@0x100df9ec;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fterrainheight` | runtime_handler | 0x10009c3e; sem C/tradução exata | 1000bedf.c:151;string@0x100df904;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fterrainshading` | runtime_handler | 0x10009a4e; sem C/tradução exata | 1000bedf.c:146;string@0x100df9cc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fterrainsize` | runtime_handler | 0x10009c2b; sem C/tradução exata | 1000bedf.c:150;string@0x100df930;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftestdatafile` | modulo_funcao | M+0x3e050; S=0x1016fbec; sem C | def@0x22b02f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftestsoundsys` | modulo_funcao | M+0x17f00; S=0x10149a9c; sem C | def@0x22b042;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftext` | runtime_handler | 0x100139a8; [wave154/bbb-100139a8.md](wave154/bbb-100139a8.md) | 10015749.c:62;string@0x100e1710;E03 | — |
| `_ftextinputgettext` | modulo_funcao | M+0x28d30; S=0x1015a8cc; sem C | def@0x22b055;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputpaint` | modulo_funcao | M+0x29850; S=0x1015b3ec; sem C | def@0x22b06c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputprocesswmsg` | modulo_funcao | M+0x28fe0; S=0x1015ab7c; sem C | def@0x22b081;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputsetcharset` | modulo_funcao | M+0x28c30; S=0x1015a7cc; sem C | def@0x22b09c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputsetmaskchar` | modulo_funcao | M+0x28b40; S=0x1015a6dc; sem C | def@0x22b0b6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputsetmaxchars` | modulo_funcao | M+0x28f20; S=0x1015aabc; sem C | def@0x22b0d1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputsettext` | modulo_funcao | M+0x28e20; S=0x1015a9bc; sem C | def@0x22b0ec;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextureblend` | runtime_handler | 0x10006b79; sem C/tradução exata | 1000bedf.c:25;string@0x100e07e4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftexturebuffer` | runtime_handler | 0x10006c4f; sem C/tradução exata | 1000bedf.c:32;string@0x100e0704;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftexturecoords` | runtime_handler | 0x10006b91; sem C/tradução exata | 1000bedf.c:26;string@0x100e07c4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftexturefilter` | runtime_handler | 0x10006c71; sem C/tradução exata | 1000bedf.c:34;string@0x100e06c4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftformedx` | runtime_handler | 0x1000aba7; sem C/tradução exata | 1000bedf.c:166;string@0x100df6e8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftformedy` | runtime_handler | 0x1000abae; sem C/tradução exata | 1000bedf.c:167;string@0x100df6dc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftformedz` | runtime_handler | 0x1000abb5; sem C/tradução exata | 1000bedf.c:168;string@0x100df6d0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftformfilter` | runtime_handler | 0x10014bd7; sem C/tradução exata | 10015749.c:102;string@0x100e1278;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftformnormal` | runtime_handler | 0x1000a9f4; [wave57/bbb-1000a9f4.md](wave57/bbb-1000a9f4.md) | 1000bedf.c:165;string@0x100df6f4;E03 | — |
| `_ftformpoint` | runtime_handler | 0x1000a8c2; [wave59/bbb-1000a8c2.md](wave59/bbb-1000a8c2.md) | 1000bedf.c:163;string@0x100df74c;E03 | — |
| `_ftformvector` | runtime_handler | 0x1000a95b; [wave58/bbb-1000a95b.md](wave58/bbb-1000a95b.md) | 1000bedf.c:164;string@0x100df720;E03 | — |
| `_ftileimage` | runtime_handler | 0x10014587; [wave208/bbb-10014587.md](wave208/bbb-10014587.md) | 10015749.c:86;string@0x100e1460;E03 | — |
| `_ftooltipdraw` | modulo_funcao | M+0x1f740; S=0x101512dc; sem C | def@0x22b103;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftooltipsetup` | modulo_funcao | M+0x1f490; S=0x1015102c; sem C | def@0x22b115;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftooltipupdate` | modulo_funcao | M+0x1f5a0; S=0x1015113c; sem C | def@0x22b128;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftranslateentity` | runtime_handler | 0x1000b400; [wave118/bbb-1000b400.md](wave118/bbb-1000b400.md) | 1000bedf.c:195;string@0x100df324;E03 | — |
| `_ftranslateentityut` | modulo_funcao | M+0x16470; S=0x1014800c; sem C | def@0x22b13c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftrianglenormalx` | modulo_funcao | M+0x387a0; S=0x1016a33c; sem C | def@0x22b154;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftrianglenormaly` | modulo_funcao | M+0x387d0; S=0x1016a36c; sem C | def@0x22b16a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftrianglenormalz` | modulo_funcao | M+0x38800; S=0x1016a39c; sem C | def@0x22b180;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftrianglevertex` | runtime_handler | 0x10008400; sem C/tradução exata | 1000bedf.c:92;string@0x100dffd0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftrim` | modulo_funcao | M+0xd540; S=0x1013f0dc; sem C | def@0x22b196;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftrisrendered` | runtime_handler | 0x100068f7; sem C/tradução exata | 1000bedf.c:19;string@0x100e08a8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fttimerdisable` | modulo_funcao | M+0xa6c0; S=0x1013c25c; sem C | def@0x22b1a1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fttimerenable` | modulo_funcao | M+0xa6f0; S=0x1013c28c; sem C | def@0x22b1b5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fttimerexpired` | modulo_funcao | M+0xa750; S=0x1013c2ec; sem C | def@0x22b1c8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fttimerinterval` | modulo_funcao | M+0xa720; S=0x1013c2bc; sem C | def@0x22b1dc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fttimerreset` | modulo_funcao | M+0xa7c0; S=0x1013c35c; sem C | def@0x22b1f1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fturnentity` | runtime_handler | 0x1000b358; [wave92/bbb-1000b358.md](wave92/bbb-1000b358.md) | 1000bedf.c:194;string@0x100df34c;E03 | — |
| `_fudpmsgport` | runtime_handler | 0x1001a06b; sem C/tradução exata | 1001a713.c:15;string@0x100e2194;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_funblockdivespots` | modulo_funcao | M+0xa4c10; S=0x101d67ac; sem C | def@0x22b203;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_funlockbuffer` | runtime_handler | 0x1001360d; [wave222/bbb-1001360d.md](wave222/bbb-1001360d.md) | 10015749.c:41;string@0x100e1930;E03 | — |
| `_funweld` | modulo_funcao | M+0x39080; S=0x1016ac1c; sem C | def@0x22b21a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdate_duck_shot` | modulo_funcao | M+0x5c9d0; S=0x1018e56c; sem C | def@0x22b227;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdate_forca` | modulo_funcao | M+0x5f490; S=0x1019102c; sem C | def@0x22b23e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdate_guess` | modulo_funcao | M+0x629b0; S=0x1019454c; sem C | def@0x22b251;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdate_math` | modulo_funcao | M+0x641f0; S=0x10195d8c; sem C | def@0x22b264;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdate_memoria` | modulo_funcao | M+0x66fb0; S=0x10198b4c; sem C | def@0x22b276;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdate_puzzle` | modulo_funcao | M+0x68c60; S=0x1019a7fc; sem C | def@0x22b28b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateapp` | modulo_funcao | M+0xd0590; S=0x1020212c; sem C | def@0x22b29f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateappnotween` | modulo_funcao | M+0xd0550; S=0x102020ec; sem C | def@0x22b2af;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdatebbox` | modulo_funcao | M+0x1d4c0; S=0x1014f05c; sem C | def@0x22b2c6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateclient` | modulo_funcao | M+0x7d310; S=0x101aeeac; sem C | def@0x22b2d7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateemitternotween` | modulo_funcao | M+0x5190; S=0x10136d2c; sem C | def@0x22b2ea;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateemittertween` | modulo_funcao | M+0x5280; S=0x10136e1c; sem C | def@0x22b305;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdategame` | modulo_funcao | M+0x6e490; S=0x101a002c; sem C | def@0x22b31e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdategamma` | runtime_handler | 0x10013543; sem C/tradução exata | 10015749.c:24;string@0x100e1a64;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fupdategentity` | modulo_funcao | M+0x156e0; S=0x1014727c; sem C | def@0x22b32f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateinfoclient` | modulo_funcao | M+0x52b80; S=0x1018471c; sem C | def@0x22b343;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateinfoserver` | modulo_funcao | M+0x523d0; S=0x10183f6c; sem C | def@0x22b35a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdatekeycfg` | modulo_funcao | M+0x1a80; S=0x1013361c; sem C | def@0x22b371;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdatenormals` | runtime_handler | 0x10007d77; sem C/tradução exata | 1000bedf.c:60;string@0x100e03ac;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fupdateparticlesnotween` | modulo_funcao | M+0x7990; S=0x1013952c; sem C | def@0x22b384;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateparticlestween` | modulo_funcao | M+0x7a40; S=0x101395dc; sem C | def@0x22b3a1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdatepopmenu` | modulo_funcao | M+0xb10b0; S=0x101e2c4c; sem C | def@0x22b3bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdatescreen` | modulo_funcao | M+0xd0950; S=0x102024ec; sem C | def@0x22b3d0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateserver` | modulo_funcao | M+0x6f7d0; S=0x101a136c; sem C | def@0x22b3e3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdatesoundssys` | modulo_funcao | M+0x17fb0; S=0x10149b4c; sem C | def@0x22b3f6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateworld` | runtime_handler | 0x1000688f; sem C/tradução exata | 1000bedf.c:14;string@0x100e0918;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fupper` | runtime_handler | 0x1001d790; sem C/tradução exata | 1001dcab.c:11;string@0x100e2530;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fval` | modulo_funcao | M+0xcdb0; S=0x1013e94c; sem C | def@0x22b40c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fvertexcoords` | runtime_handler | 0x100080cb; [wave170/bbb-100080cb.md](wave170/bbb-100080cb.md) | 1000bedf.c:74;string@0x100e01fc;E03 | — |
| `_fvertextexcoords` | runtime_handler | 0x10008150; [wave166/bbb-10008150.md](wave166/bbb-10008150.md) | 1000bedf.c:77;string@0x100e0178;E03 | — |
| `_fvertexu` | runtime_handler | 0x1000830f; [wave208/bbb-1000830f.md](wave208/bbb-1000830f.md) | 1000bedf.c:89;string@0x100e0040;E03 | — |
| `_fvertexv` | runtime_handler | 0x100083bc; [wave208/bbb-100083bc.md](wave208/bbb-100083bc.md) | 1000bedf.c:90;string@0x100e001c;E03 | — |
| `_fvertexx` | runtime_handler | 0x1000818e; [wave217/bbb-1000818e.md](wave217/bbb-1000818e.md) | 1000bedf.c:80;string@0x100e0130;E03 | — |
| `_fvertexy` | runtime_handler | 0x100081fd; [wave217/bbb-100081fd.md](wave217/bbb-100081fd.md) | 1000bedf.c:81;string@0x100e0118;E03 | — |
| `_fvertexz` | runtime_handler | 0x1000821d; [wave217/bbb-1000821d.md](wave217/bbb-1000821d.md) | 1000bedf.c:82;string@0x100e0100;E03 | — |
| `_fviewport` | runtime_handler | 0x100137fb; sem C/tradução exata | 10015749.c:49;string@0x100e180c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwallwndevent` | modulo_funcao | M+0x6ce90; S=0x1019ea2c; sem C | def@0x22b416;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwallwndonvote` | modulo_funcao | M+0x6d1a0; S=0x1019ed3c; sem C | def@0x22b429;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwallwndonwinner` | modulo_funcao | M+0x6d920; S=0x1019f4bc; sem C | def@0x22b43d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fweld` | modulo_funcao | M+0x39a70; S=0x1016b60c; sem C | def@0x22b453;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowapplyorigin` | modulo_funcao | M+0x26fc0; S=0x10158b5c; sem C | def@0x22b45e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowapplyviewport` | modulo_funcao | M+0x26ee0; S=0x10158a7c; sem C | def@0x22b476;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowatpoint` | modulo_funcao | M+0x24b30; S=0x101566cc; sem C | def@0x22b490;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowbackdropimg` | modulo_funcao | M+0x24a50; S=0x101565ec; sem C | def@0x22b4a4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowcaption` | modulo_funcao | M+0x248b0; S=0x1015644c; sem C | def@0x22b4bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowcheckclass` | modulo_funcao | M+0x27290; S=0x10158e2c; sem C | def@0x22b4d0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowdraw` | modulo_funcao | M+0x27100; S=0x10158c9c; sem C | def@0x22b4e7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowflags` | modulo_funcao | M+0x24d60; S=0x101568fc; sem C | def@0x22b4f8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowgetcontrol` | modulo_funcao | M+0x25340; S=0x10156edc; sem C | def@0x22b50a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowhide` | modulo_funcao | M+0x24d90; S=0x1015692c; sem C | def@0x22b521;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowlock` | modulo_funcao | M+0x24e10; S=0x101569ac; sem C | def@0x22b532;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowmove` | modulo_funcao | M+0x268d0; S=0x1015846c; sem C | def@0x22b543;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowmoveback` | modulo_funcao | M+0x25820; S=0x101573bc; sem C | def@0x22b554;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowmovefront` | modulo_funcao | M+0x253f0; S=0x10156f8c; sem C | def@0x22b569;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowpaintborderline` | modulo_funcao | M+0x262f0; S=0x10157e8c; sem C | def@0x22b57f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowpaintframe` | modulo_funcao | M+0x264a0; S=0x1015803c; sem C | def@0x22b59b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowpostmessage` | modulo_funcao | M+0x261c0; S=0x10157d5c; sem C | def@0x22b5b2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowprocesswmsg` | modulo_funcao | M+0x25bd0; S=0x1015776c; sem C | def@0x22b5ca;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowredirectfree` | modulo_funcao | M+0x24210; S=0x10155dac; sem C | def@0x22b5e2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowredirectpaint` | modulo_funcao | M+0x24060; S=0x10155bfc; sem C | def@0x22b5fb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowredirectwmsg` | modulo_funcao | M+0x23e80; S=0x10155a1c; sem C | def@0x22b615;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowrescale` | modulo_funcao | M+0x243a0; S=0x10155f3c; sem C | def@0x22b62e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowresize` | modulo_funcao | M+0x26990; S=0x1015852c; sem C | def@0x22b642;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowsendtoback` | modulo_funcao | M+0x253b0; S=0x10156f4c; sem C | def@0x22b655;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowsendtofront` | modulo_funcao | M+0x25370; S=0x10156f0c; sem C | def@0x22b66c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowsetcontrol` | modulo_funcao | M+0x25300; S=0x10156e9c; sem C | def@0x22b684;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowsetfocus` | modulo_funcao | M+0x26090; S=0x10157c2c; sem C | def@0x22b69b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowsetparent` | modulo_funcao | M+0x24f10; S=0x10156aac; sem C | def@0x22b6b0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowshow` | modulo_funcao | M+0x24dd0; S=0x1015696c; sem C | def@0x22b6c6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowshowmodal` | modulo_funcao | M+0x24e90; S=0x10156a2c; sem C | def@0x22b6d7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowskin` | modulo_funcao | M+0x249d0; S=0x1015656c; sem C | def@0x22b6ed;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowskinborder` | modulo_funcao | M+0x23d40; S=0x101558dc; sem C | def@0x22b6fe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowskinref` | modulo_funcao | M+0x23c90; S=0x1015582c; sem C | def@0x22b715;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowskinunref` | modulo_funcao | M+0x23cd0; S=0x1015586c; sem C | def@0x22b729;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowtooltip` | modulo_funcao | M+0x24940; S=0x101564dc; sem C | def@0x22b73f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowunlock` | modulo_funcao | M+0x24e50; S=0x101569ec; sem C | def@0x22b753;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowupdate` | modulo_funcao | M+0x25ef0; S=0x10157a8c; sem C | def@0x22b766;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowupdatescrrc` | modulo_funcao | M+0x26bc0; S=0x1015875c; sem C | def@0x22b779;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwireframe` | runtime_handler | 0x1000680c; sem C/tradução exata | 1000bedf.c:10;string@0x100e0998;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwordhi` | modulo_funcao | M+0x23850; S=0x101553ec; sem C | def@0x22b791;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwordlistpick` | modulo_funcao | M+0xcf0d0; S=0x10200c6c; sem C | def@0x22b79e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwordlo` | modulo_funcao | M+0x23820; S=0x101553bc; sem C | def@0x22b7b1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwordtohex` | modulo_funcao | M+0x52170; S=0x10183d0c; sem C | def@0x22b7be;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fworldfree` | modulo_funcao | M+0xadc00; S=0x101df79c; sem C | def@0x22b7ce;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fworldparse` | modulo_funcao | M+0xadaf0; S=0x101df68c; sem C | def@0x22b7de;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwrapvalue` | modulo_funcao | M+0x7e30; S=0x101399cc; sem C | def@0x22b7ef;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebitbool` | modulo_funcao | M+0x1c440; S=0x1014dfdc; sem C | def@0x22b7ff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebitfixed` | modulo_funcao | M+0x1cf70; S=0x1014eb0c; sem C | def@0x22b812;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebitfloat` | modulo_funcao | M+0x1ce20; S=0x1014e9bc; sem C | def@0x22b826;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebitint` | modulo_funcao | M+0x1c660; S=0x1014e1fc; sem C | def@0x22b83a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebitstring` | modulo_funcao | M+0x1d0b0; S=0x1014ec4c; sem C | def@0x22b84c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebituint` | modulo_funcao | M+0x1cae0; S=0x1014e67c; sem C | def@0x22b861;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebyte` | runtime_handler | 0x1001c964; sem C/tradução exata | 1001cb2d.c:13;string@0x100e2388;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwritebytes` | runtime_handler | 0x10017ab4; [wave188/bbb-10017ab4.md](wave188/bbb-10017ab4.md) | 10017bae.c:19;string@0x100e1d08;E03 | — |
| `_fwriteencriptedstring` | modulo_funcao | M+0x3cf60; S=0x1016eafc; sem C | def@0x22b874;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritefile` | runtime_handler | 0x100186b7; sem C/tradução exata | 10018bd3.c:7;string@0x100e1fd8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwritefloat` | runtime_handler | 0x1001c9ae; sem C/tradução exata | 1001cb2d.c:16;string@0x100e2344;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwriteinivalue` | modulo_funcao | M+0xb280; S=0x1013ce1c; sem C | def@0x22b88f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwriteint` | runtime_handler | 0x1001c9ae; sem C/tradução exata | 1001cb2d.c:15;string@0x100e235c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwriteline` | runtime_handler | 0x1001ca2f; sem C/tradução exata | 1001cb2d.c:18;string@0x100e2310;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwritenetmsgtype` | modulo_funcao | M+0x8c040; S=0x101bdbdc; sem C | def@0x22b8a3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritepixelfast` | runtime_handler | 0x100136aa; sem C/tradução exata | 10015749.c:45;string@0x100e18b8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwriteplayerinfo` | modulo_funcao | M+0x72f30; S=0x101a4acc; sem C | def@0x22b8b9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwriteshort` | runtime_handler | 0x1001c989; sem C/tradução exata | 1001cb2d.c:14;string@0x100e2370;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwritestring` | runtime_handler | 0x1001c9d3; [wave140/bbb-1001c9d3.md](wave140/bbb-1001c9d3.md) | 1001cb2d.c:17;string@0x100e2328;E03 | — |
| `_l_2stored_scrolltext_data` | modulo_dado_ou_rotulo | M+0xe63; S=0x101329ff; sem C | def@0x22b8cf;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_l_328fini` | modulo_dado_ou_rotulo | M+0xd49d; S=0x1013f039; sem C | def@0x22b8ee;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_l_328skip` | modulo_dado_ou_rotulo | M+0xd468; S=0x1013f004; sem C | def@0x22b8fd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tastardata` | modulo_dado_ou_rotulo | M+0xd231c; S=0x10203eb8; sem C | def@0x22b90c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tastarheap` | modulo_dado_ou_rotulo | M+0xd22e4; S=0x10203e80; sem C | def@0x22b91c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tastarnode` | modulo_dado_ou_rotulo | M+0xd2294; S=0x10203e30; sem C | def@0x22b92c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tbitstream` | modulo_dado_ou_rotulo | M+0xd16b8; S=0x10203254; sem C | def@0x22b93c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgameskeleton` | modulo_dado_ou_rotulo | M+0xd0d70; S=0x1020290c; sem C | def@0x22b94c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgentfield` | modulo_dado_ou_rotulo | M+0xd1114; S=0x10202cb0; sem C | def@0x22b95f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgentframe` | modulo_dado_ou_rotulo | M+0xd1150; S=0x10202cec; sem C | def@0x22b96f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgentity` | modulo_dado_ou_rotulo | M+0xd11b8; S=0x10202d54; sem C | def@0x22b97f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgentusr` | modulo_dado_ou_rotulo | M+0xd3928; S=0x102054c4; sem C | def@0x22b98d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgenv` | modulo_dado_ou_rotulo | M+0xd1260; S=0x10202dfc; sem C | def@0x22b99b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tglworld` | modulo_dado_ou_rotulo | M+0xd12dc; S=0x10202e78; sem C | def@0x22b9a6;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgmesh` | modulo_dado_ou_rotulo | M+0xd10cc; S=0x10202c68; sem C | def@0x22b9b4;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tguid16` | modulo_dado_ou_rotulo | M+0xd1358; S=0x10202ef4; sem C | def@0x22b9c0;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tguid32` | modulo_dado_ou_rotulo | M+0xd138c; S=0x10202f28; sem C | def@0x22b9cd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tguid8` | modulo_dado_ou_rotulo | M+0xd1324; S=0x10202ec0; sem C | def@0x22b9da;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlimage` | modulo_dado_ou_rotulo | M+0xd1748; S=0x102032e4; sem C | def@0x22b9e6;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmimgnode` | modulo_dado_ou_rotulo | M+0xd1fc8; S=0x10203b64; sem C | def@0x22b9f3;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmlight` | modulo_dado_ou_rotulo | M+0xd2058; S=0x10203bf4; sem C | def@0x22ba03;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmparams` | modulo_dado_ou_rotulo | M+0xd2010; S=0x10203bac; sem C | def@0x22ba11;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmsortedsurface` | modulo_dado_ou_rotulo | M+0xd1f88; S=0x10203b24; sem C | def@0x22ba20;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmsurface` | modulo_dado_ou_rotulo | M+0xd1ef4; S=0x10203a90; sem C | def@0x22ba36;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmtriangle` | modulo_dado_ou_rotulo | M+0xd1e74; S=0x10203a10; sem C | def@0x22ba46;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tnetconnection` | modulo_dado_ou_rotulo | M+0xd15e4; S=0x10203180; sem C | def@0x22ba57;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tnetpacket` | modulo_dado_ou_rotulo | M+0xd1560; S=0x102030fc; sem C | def@0x22ba6b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tnetserver` | modulo_dado_ou_rotulo | M+0xd1674; S=0x10203210; sem C | def@0x22ba7b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tnetwindow` | modulo_dado_ou_rotulo | M+0xd15a8; S=0x10203144; sem C | def@0x22ba8b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tsound` | modulo_dado_ou_rotulo | M+0xd14d8; S=0x10203074; sem C | def@0x22ba9b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tsoundchannel` | modulo_dado_ou_rotulo | M+0xd151c; S=0x102030b8; sem C | def@0x22baa7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tsoundgroup` | modulo_dado_ou_rotulo | M+0xd1440; S=0x10202fdc; sem C | def@0x22baba;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tsoundparams` | modulo_dado_ou_rotulo | M+0xd1484; S=0x10203020; sem C | def@0x22bacb;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttaccentmap` | modulo_dado_ou_rotulo | M+0xd0cc0; S=0x1020285c; sem C | def@0x22badd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttackedserverinfo` | modulo_dado_ou_rotulo | M+0xd2840; S=0x102043dc; sem C | def@0x22baee;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttadminwindow` | modulo_dado_ou_rotulo | M+0xd355c; S=0x102050f8; sem C | def@0x22bb05;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttanchor` | modulo_dado_ou_rotulo | M+0xd1af8; S=0x10203694; sem C | def@0x22bb18;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttangles` | modulo_dado_ou_rotulo | M+0xd0e00; S=0x1020299c; sem C | def@0x22bb26;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttarray` | modulo_dado_ou_rotulo | M+0xd244c; S=0x10203fe8; sem C | def@0x22bb34;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttarrayiterator` | modulo_dado_ou_rotulo | M+0xd2494; S=0x10204030; sem C | def@0x22bb41;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttavatar` | modulo_dado_ou_rotulo | M+0xd34ac; S=0x10205048; sem C | def@0x22bb56;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttavataraction` | modulo_dado_ou_rotulo | M+0xd333c; S=0x10204ed8; sem C | def@0x22bb64;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttavataranim` | modulo_dado_ou_rotulo | M+0xd33c4; S=0x10204f60; sem C | def@0x22bb78;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttavatarmodel` | modulo_dado_ou_rotulo | M+0xd341c; S=0x10204fb8; sem C | def@0x22bb8a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttballon` | modulo_dado_ou_rotulo | M+0xd2e78; S=0x10204a14; sem C | def@0x22bb9d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttbutton` | modulo_dado_ou_rotulo | M+0xd1abc; S=0x10203658; sem C | def@0x22bbab;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttcensorarea` | modulo_dado_ou_rotulo | M+0xd2de0; S=0x1020497c; sem C | def@0x22bbb9;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttchatwnd` | modulo_dado_ou_rotulo | M+0xd35a4; S=0x10205140; sem C | def@0x22bbcb;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttclient` | modulo_dado_ou_rotulo | M+0xd2f04; S=0x10204aa0; sem C | def@0x22bbda;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttclock` | modulo_dado_ou_rotulo | M+0xd1dd4; S=0x10203970; sem C | def@0x22bbe8;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttcolor` | modulo_dado_ou_rotulo | M+0xd17c4; S=0x10203360; sem C | def@0x22bbf5;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttcreditsmenu` | modulo_dado_ou_rotulo | M+0xd3f1c; S=0x10205ab8; sem C | def@0x22bc02;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttdatafile` | modulo_dado_ou_rotulo | M+0xd217c; S=0x10203d18; sem C | def@0x22bc15;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttdatanode` | modulo_dado_ou_rotulo | M+0xd2138; S=0x10203cd4; sem C | def@0x22bc25;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttemitter` | modulo_dado_ou_rotulo | M+0xd0fc8; S=0x10202b64; sem C | def@0x22bc35;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame` | modulo_dado_ou_rotulo | M+0xd2d14; S=0x102048b0; sem C | def@0x22bc44;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_duckshot` | modulo_dado_ou_rotulo | M+0xd2944; S=0x102044e0; sem C | def@0x22bc50;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_duckshot_shots` | modulo_dado_ou_rotulo | M+0xd29d4; S=0x10204570; sem C | def@0x22bc65;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_forca` | modulo_dado_ou_rotulo | M+0xd2a08; S=0x102045a4; sem C | def@0x22bc80;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_forca_letters` | modulo_dado_ou_rotulo | M+0xd2a68; S=0x10204604; sem C | def@0x22bc92;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_guess` | modulo_dado_ou_rotulo | M+0xd2ab0; S=0x1020464c; sem C | def@0x22bcac;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_math` | modulo_dado_ou_rotulo | M+0xd2b04; S=0x102046a0; sem C | def@0x22bcbe;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_memoria` | modulo_dado_ou_rotulo | M+0xd2b70; S=0x1020470c; sem C | def@0x22bccf;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_puzzle` | modulo_dado_ou_rotulo | M+0xd2bb8; S=0x10204754; sem C | def@0x22bce3;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgameconsole` | modulo_dado_ou_rotulo | M+0xd30d4; S=0x10204c70; sem C | def@0x22bcf6;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgamesounds` | modulo_dado_ou_rotulo | M+0xd32dc; S=0x10204e78; sem C | def@0x22bd09;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgridmap` | modulo_dado_ou_rotulo | M+0xd2248; S=0x10203de4; sem C | def@0x22bd1b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgridpath` | modulo_dado_ou_rotulo | M+0xd23d0; S=0x10203f6c; sem C | def@0x22bd2a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgridwaypoint` | modulo_dado_ou_rotulo | M+0xd2388; S=0x10203f24; sem C | def@0x22bd3a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgridxform` | modulo_dado_ou_rotulo | M+0xd21f0; S=0x10203d8c; sem C | def@0x22bd4e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgui` | modulo_dado_ou_rotulo | M+0xd1874; S=0x10203410; sem C | def@0x22bd5f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttguievent` | modulo_dado_ou_rotulo | M+0xd18f0; S=0x1020348c; sem C | def@0x22bd6a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttguisounds` | modulo_dado_ou_rotulo | M+0xd2c54; S=0x102047f0; sem C | def@0x22bd7a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttguitimer` | modulo_dado_ou_rotulo | M+0xd1934; S=0x102034d0; sem C | def@0x22bd8b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tthud` | modulo_dado_ou_rotulo | M+0xd25d8; S=0x10204174; sem C | def@0x22bd9b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttimageinfo` | modulo_dado_ou_rotulo | M+0xd1050; S=0x10202bec; sem C | def@0x22bda6;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttinfoclient` | modulo_dado_ou_rotulo | M+0xd2880; S=0x1020441c; sem C | def@0x22bdb7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttinfoserver` | modulo_dado_ou_rotulo | M+0xd2788; S=0x10204324; sem C | def@0x22bdc9;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttinterfacewnd` | modulo_dado_ou_rotulo | M+0xd36ac; S=0x10205248; sem C | def@0x22bddb;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttjoinmulti` | modulo_dado_ou_rotulo | M+0xd3d44; S=0x102058e0; sem C | def@0x22bdef;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttkeycfg` | modulo_dado_ou_rotulo | M+0xd0d18; S=0x102028b4; sem C | def@0x22be00;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlangfile` | modulo_dado_ou_rotulo | M+0xd140c; S=0x10202fa8; sem C | def@0x22be0e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlanmenu` | modulo_dado_ou_rotulo | M+0xd3c10; S=0x102057ac; sem C | def@0x22be1e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttline` | modulo_dado_ou_rotulo | M+0xd21b4; S=0x10203d50; sem C | def@0x22be2d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlist` | modulo_dado_ou_rotulo | M+0xd2514; S=0x102040b0; sem C | def@0x22be39;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlistiterator` | modulo_dado_ou_rotulo | M+0xd2560; S=0x102040fc; sem C | def@0x22be45;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlistnode` | modulo_dado_ou_rotulo | M+0xd24cc; S=0x10204068; sem C | def@0x22be59;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlobby` | modulo_dado_ou_rotulo | M+0xd31f8; S=0x10204d94; sem C | def@0x22be69;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttloddata` | modulo_dado_ou_rotulo | M+0xd2620; S=0x102041bc; sem C | def@0x22be76;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlog` | modulo_dado_ou_rotulo | M+0xd1700; S=0x1020329c; sem C | def@0x22be85;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttloginmulti` | modulo_dado_ou_rotulo | M+0xd3c50; S=0x102057ec; sem C | def@0x22be90;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttmaseclient` | modulo_dado_ou_rotulo | M+0xd26e0; S=0x1020427c; sem C | def@0x22bea2;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttmaselist` | modulo_dado_ou_rotulo | M+0xd274c; S=0x102042e8; sem C | def@0x22beb4;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttmenuswindow` | modulo_dado_ou_rotulo | M+0xd3ac8; S=0x10205664; sem C | def@0x22bec4;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttmultimenu` | modulo_dado_ou_rotulo | M+0xd3bd0; S=0x1020576c; sem C | def@0x22bed7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttobjectactionparams` | modulo_dado_ou_rotulo | M+0xd3808; S=0x102053a4; sem C | def@0x22bee8;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttobjectparams` | modulo_dado_ou_rotulo | M+0xd3850; S=0x102053ec; sem C | def@0x22bf02;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttobjectslot` | modulo_dado_ou_rotulo | M+0xd37b0; S=0x1020534c; sem C | def@0x22bf16;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttoptionsmenu` | modulo_dado_ou_rotulo | M+0xd3e4c; S=0x102059e8; sem C | def@0x22bf28;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttoptionsvideo` | modulo_dado_ou_rotulo | M+0xd3ee4; S=0x10205a80; sem C | def@0x22bf3b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttparticle` | modulo_dado_ou_rotulo | M+0xd0f68; S=0x10202b04; sem C | def@0x22bf4f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttparticle_color` | modulo_dado_ou_rotulo | M+0xd0e74; S=0x10202a10; sem C | def@0x22bf5f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttparticle_def` | modulo_dado_ou_rotulo | M+0xd0f10; S=0x10202aac; sem C | def@0x22bf75;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttparticle_range` | modulo_dado_ou_rotulo | M+0xd0e3c; S=0x102029d8; sem C | def@0x22bf89;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttparticle_vector` | modulo_dado_ou_rotulo | M+0xd0eb0; S=0x10202a4c; sem C | def@0x22bf9f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttplayer` | modulo_dado_ou_rotulo | M+0xd3050; S=0x10204bec; sem C | def@0x22bfb6;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopemail` | modulo_dado_ou_rotulo | M+0xd3cf4; S=0x10205890; sem C | def@0x22bfc4;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpophost` | modulo_dado_ou_rotulo | M+0xd3ca0; S=0x1020583c; sem C | def@0x22bfd4;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopmenu` | modulo_dado_ou_rotulo | M+0xd3a58; S=0x102055f4; sem C | def@0x22bfe3;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopmenuparams` | modulo_dado_ou_rotulo | M+0xd3980; S=0x1020551c; sem C | def@0x22bff2;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopmenutype` | modulo_dado_ou_rotulo | M+0xd39e8; S=0x10205584; sem C | def@0x22c007;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopspass` | modulo_dado_ou_rotulo | M+0xd3dbc; S=0x10205958; sem C | def@0x22c01a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopupqueue` | modulo_dado_ou_rotulo | M+0xd3188; S=0x10204d24; sem C | def@0x22c02a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopupwindow` | modulo_dado_ou_rotulo | M+0xd313c; S=0x10204cd8; sem C | def@0x22c03c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttprogressbar` | modulo_dado_ou_rotulo | M+0xd1b8c; S=0x10203728; sem C | def@0x22c04f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttprovas` | modulo_dado_ou_rotulo | M+0xd28d0; S=0x1020446c; sem C | def@0x22c062;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttquickhelp` | modulo_dado_ou_rotulo | M+0xd377c; S=0x10205318; sem C | def@0x22c070;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttrallypoint` | modulo_dado_ou_rotulo | M+0xd38c4; S=0x10205460; sem C | def@0x22c081;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttrect` | modulo_dado_ou_rotulo | M+0xd1784; S=0x10203320; sem C | def@0x22c093;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttregmulti` | modulo_dado_ou_rotulo | M+0xd3dfc; S=0x10205998; sem C | def@0x22c09f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttreportline` | modulo_dado_ou_rotulo | M+0xd300c; S=0x10204ba8; sem C | def@0x22c0af;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttris` | modulo_dado_ou_rotulo | M+0xd20b0; S=0x10203c4c; sem C | def@0x22c0c1;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttscrollbar` | modulo_dado_ou_rotulo | M+0xd1be0; S=0x1020377c; sem C | def@0x22c0cc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttscrollsets` | modulo_dado_ou_rotulo | M+0xd26a0; S=0x1020423c; sem C | def@0x22c0dd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttscrolltext` | modulo_dado_ou_rotulo | M+0xd2668; S=0x10204204; sem C | def@0x22c0ef;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttserver` | modulo_dado_ou_rotulo | M+0xd2d5c; S=0x102048f8; sem C | def@0x22c101;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttserverinfo` | modulo_dado_ou_rotulo | M+0xd27dc; S=0x10204378; sem C | def@0x22c10f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttsinglemenu` | modulo_dado_ou_rotulo | M+0xd3b5c; S=0x102056f8; sem C | def@0x22c121;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttsortqueue` | modulo_dado_ou_rotulo | M+0xd2598; S=0x10204134; sem C | def@0x22c133;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttstack` | modulo_dado_ou_rotulo | M+0xd240c; S=0x10203fa8; sem C | def@0x22c144;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttstatic` | modulo_dado_ou_rotulo | M+0xd1d9c; S=0x10203938; sem C | def@0x22c151;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttable` | modulo_dado_ou_rotulo | M+0xd1d30; S=0x102038cc; sem C | def@0x22c15f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttablecell` | modulo_dado_ou_rotulo | M+0xd1c28; S=0x102037c4; sem C | def@0x22c16c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttablecol` | modulo_dado_ou_rotulo | M+0xd1cb0; S=0x1020384c; sem C | def@0x22c17d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttablerow` | modulo_dado_ou_rotulo | M+0xd1c6c; S=0x10203808; sem C | def@0x22c18d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttaskslobby` | modulo_dado_ou_rotulo | M+0xd2c00; S=0x1020479c; sem C | def@0x22c19d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttextinput` | modulo_dado_ou_rotulo | M+0xd1b2c; S=0x102036c8; sem C | def@0x22c1af;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttimer` | modulo_dado_ou_rotulo | M+0xd1090; S=0x10202c2c; sem C | def@0x22c1c0;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttooltip` | modulo_dado_ou_rotulo | M+0xd180c; S=0x102033a8; sem C | def@0x22c1cd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttwall` | modulo_dado_ou_rotulo | M+0xd2cb8; S=0x10204854; sem C | def@0x22c1dc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttwaterripple` | modulo_dado_ou_rotulo | M+0xd2e34; S=0x102049d0; sem C | def@0x22c1e8;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttwindow` | modulo_dado_ou_rotulo | M+0xd1a24; S=0x102035c0; sem C | def@0x22c1fb;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttwindowskin` | modulo_dado_ou_rotulo | M+0xd19cc; S=0x10203568; sem C | def@0x22c209;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttwmessage` | modulo_dado_ou_rotulo | M+0xd1974; S=0x10203510; sem C | def@0x22c21b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttworldparams` | modulo_dado_ou_rotulo | M+0xd3890; S=0x1020542c; sem C | def@0x22c22b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tuntweenparams` | modulo_dado_ou_rotulo | M+0xd13c0; S=0x10202f5c; sem C | def@0x22c23e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vanglesix` | modulo_dado_ou_rotulo | M+0xd09e4; S=0x10202580; sem C | def@0x22c252;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vanglesiy` | modulo_dado_ou_rotulo | M+0xd09e8; S=0x10202584; sem C | def@0x22c261;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vanglesiz` | modulo_dado_ou_rotulo | M+0xd09ec; S=0x10202588; sem C | def@0x22c270;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vbchoosecolorfailedflaga101b6` | modulo_dado_ou_rotulo | M+0xd0b88; S=0x10202724; sem C | def@0x22c27f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vcharset_full` | modulo_dado_ou_rotulo | M+0xd0a8c; S=0x10202628; sem C | def@0x22c2a2;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vcharset_specialfull` | modulo_dado_ou_rotulo | M+0xd0a68; S=0x10202604; sem C | def@0x22c2b5;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vcurguid16` | modulo_dado_ou_rotulo | M+0xd0a30; S=0x102025cc; sem C | def@0x22c2cf;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vcurguid32` | modulo_dado_ou_rotulo | M+0xd0a34; S=0x102025d0; sem C | def@0x22c2df;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vcurguid8` | modulo_dado_ou_rotulo | M+0xd0a2c; S=0x102025c8; sem C | def@0x22c2ef;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vfim_de_prova` | modulo_dado_ou_rotulo | M+0xd0c04; S=0x102027a0; sem C | def@0x22c2fe;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxent` | modulo_dado_ou_rotulo | M+0xd0a40; S=0x102025dc; sem C | def@0x22c311;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxsx` | modulo_dado_ou_rotulo | M+0xd0a50; S=0x102025ec; sem C | def@0x22c321;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxsy` | modulo_dado_ou_rotulo | M+0xd0a54; S=0x102025f0; sem C | def@0x22c330;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxsz` | modulo_dado_ou_rotulo | M+0xd0a58; S=0x102025f4; sem C | def@0x22c33f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxx` | modulo_dado_ou_rotulo | M+0xd0a44; S=0x102025e0; sem C | def@0x22c34e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxy` | modulo_dado_ou_rotulo | M+0xd0a48; S=0x102025e4; sem C | def@0x22c35c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxz` | modulo_dado_ou_rotulo | M+0xd0a4c; S=0x102025e8; sem C | def@0x22c36a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_catsprite` | modulo_dado_ou_rotulo | M+0xd0c18; S=0x102027b4; sem C | def@0x22c378;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_clientlogin` | modulo_dado_ou_rotulo | M+0xd0c90; S=0x1020282c; sem C | def@0x22c38a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_clientpass` | modulo_dado_ou_rotulo | M+0xd0c98; S=0x10202834; sem C | def@0x22c39e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_curtestmenu` | modulo_dado_ou_rotulo | M+0xd0c0c; S=0x102027a8; sem C | def@0x22c3b1;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_datafile` | modulo_dado_ou_rotulo | M+0xd0cac; S=0x10202848; sem C | def@0x22c3c5;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_divespotsx` | modulo_dado_ou_rotulo | M+0xd0c48; S=0x102027e4; sem C | def@0x22c3d6;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_divespotsy` | modulo_dado_ou_rotulo | M+0xd0c58; S=0x102027f4; sem C | def@0x22c3e9;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_drive_letter` | modulo_dado_ou_rotulo | M+0xd0ca4; S=0x10202840; sem C | def@0x22c3fc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_fdeltatime` | modulo_dado_ou_rotulo | M+0xd09dc; S=0x10202578; sem C | def@0x22c411;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_game` | modulo_dado_ou_rotulo | M+0xd0c00; S=0x1020279c; sem C | def@0x22c424;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_gameconsole` | modulo_dado_ou_rotulo | M+0xd0c14; S=0x102027b0; sem C | def@0x22c431;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_gameskeleton` | modulo_dado_ou_rotulo | M+0xd09d8; S=0x10202574; sem C | def@0x22c445;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_gamesounds` | modulo_dado_ou_rotulo | M+0xd0c38; S=0x102027d4; sem C | def@0x22c45a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_got_piece` | modulo_dado_ou_rotulo | M+0xd0bd8; S=0x10202774; sem C | def@0x22c46d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_gridmapcolors` | modulo_dado_ou_rotulo | M+0xd0b2c; S=0x102026c8; sem C | def@0x22c47f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_gui` | modulo_dado_ou_rotulo | M+0xd0a5c; S=0x102025f8; sem C | def@0x22c495;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_guisounds` | modulo_dado_ou_rotulo | M+0xd0bf8; S=0x10202794; sem C | def@0x22c4a1;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_guistrheight` | modulo_dado_ou_rotulo | M+0xd0a64; S=0x10202600; sem C | def@0x22c4b3;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_guistrwidth` | modulo_dado_ou_rotulo | M+0xd0a60; S=0x102025fc; sem C | def@0x22c4c8;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_himode` | modulo_dado_ou_rotulo | M+0xd0cb0; S=0x1020284c; sem C | def@0x22c4dc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_hud` | modulo_dado_ou_rotulo | M+0xd0b30; S=0x102026cc; sem C | def@0x22c4eb;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_ideltatime` | modulo_dado_ou_rotulo | M+0xd09e0; S=0x1020257c; sem C | def@0x22c4f7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_infoclient` | modulo_dado_ou_rotulo | M+0xd0b68; S=0x10202704; sem C | def@0x22c50a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_infoserver` | modulo_dado_ou_rotulo | M+0xd0b64; S=0x10202700; sem C | def@0x22c51d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_langfile` | modulo_dado_ou_rotulo | M+0xd0a38; S=0x102025d4; sem C | def@0x22c530;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_lastpickedavatar` | modulo_dado_ou_rotulo | M+0xd0c08; S=0x102027a4; sem C | def@0x22c541;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_lmparams` | modulo_dado_ou_rotulo | M+0xd0b00; S=0x1020269c; sem C | def@0x22c55a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_loadwindow` | modulo_dado_ou_rotulo | M+0xd0c2c; S=0x102027c8; sem C | def@0x22c56b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_maseclient` | modulo_dado_ou_rotulo | M+0xd0b3c; S=0x102026d8; sem C | def@0x22c57e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_maselist` | modulo_dado_ou_rotulo | M+0xd0b40; S=0x102026dc; sem C | def@0x22c591;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_menuactivewnd` | modulo_dado_ou_rotulo | M+0xd0c8c; S=0x10202828; sem C | def@0x22c5a2;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_needupdate` | modulo_dado_ou_rotulo | M+0xd0ca0; S=0x1020283c; sem C | def@0x22c5b8;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_numdivespots` | modulo_dado_ou_rotulo | M+0xd0c6c; S=0x10202808; sem C | def@0x22c5cb;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_olddiveval` | modulo_dado_ou_rotulo | M+0xd0c68; S=0x10202804; sem C | def@0x22c5e0;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_otempmeshes` | modulo_dado_ou_rotulo | M+0xd0a04; S=0x102025a0; sem C | def@0x22c5f3;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_popmenu` | modulo_dado_ou_rotulo | M+0xd0c84; S=0x10202820; sem C | def@0x22c607;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_popmenuparams` | modulo_dado_ou_rotulo | M+0xd0c80; S=0x1020281c; sem C | def@0x22c617;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_popupwindow` | modulo_dado_ou_rotulo | M+0xd0c30; S=0x102027cc; sem C | def@0x22c62d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_popupwindowresult` | modulo_dado_ou_rotulo | M+0xd0c34; S=0x102027d0; sem C | def@0x22c641;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_scrolltext` | modulo_dado_ou_rotulo | M+0xd0b34; S=0x102026d0; sem C | def@0x22c65b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_scrolltimer` | modulo_dado_ou_rotulo | M+0xd0b38; S=0x102026d4; sem C | def@0x22c66e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_sound` | modulo_dado_ou_rotulo | M+0xd0a3c; S=0x102025d8; sem C | def@0x22c682;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_taskslobby` | modulo_dado_ou_rotulo | M+0xd0bf0; S=0x1020278c; sem C | def@0x22c690;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tduckshot` | modulo_dado_ou_rotulo | M+0xd0b9c; S=0x10202738; sem C | def@0x22c6a3;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tduckshot_shots` | modulo_dado_ou_rotulo | M+0xd0ba0; S=0x1020273c; sem C | def@0x22c6b5;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tforca` | modulo_dado_ou_rotulo | M+0xd0bac; S=0x10202748; sem C | def@0x22c6cd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tforca_letter` | modulo_dado_ou_rotulo | M+0xd0bb0; S=0x1020274c; sem C | def@0x22c6dc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tguess` | modulo_dado_ou_rotulo | M+0xd0bb4; S=0x10202750; sem C | def@0x22c6f2;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tmath` | modulo_dado_ou_rotulo | M+0xd0bb8; S=0x10202754; sem C | def@0x22c701;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tmemoria` | modulo_dado_ou_rotulo | M+0xd0bbc; S=0x10202758; sem C | def@0x22c70f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tmenuswindow` | modulo_dado_ou_rotulo | M+0xd0c88; S=0x10202824; sem C | def@0x22c720;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tprovas` | modulo_dado_ou_rotulo | M+0xd0b98; S=0x10202734; sem C | def@0x22c735;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tpuzzle` | modulo_dado_ou_rotulo | M+0xd0bd4; S=0x10202770; sem C | def@0x22c745;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_trinormalx` | modulo_dado_ou_rotulo | M+0xd0b04; S=0x102026a0; sem C | def@0x22c755;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_trinormaly` | modulo_dado_ou_rotulo | M+0xd0b08; S=0x102026a4; sem C | def@0x22c768;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_trinormalz` | modulo_dado_ou_rotulo | M+0xd0b0c; S=0x102026a8; sem C | def@0x22c77b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_wall` | modulo_dado_ou_rotulo | M+0xd0bfc; S=0x10202798; sem C | def@0x22c78e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_worldparams` | modulo_dado_ou_rotulo | M+0xd0c7c; S=0x10202818; sem C | def@0x22c79b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_wstream` | modulo_dado_ou_rotulo | M+0xd0c10; S=0x102027ac; sem C | def@0x22c7af;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vgcurgent` | modulo_dado_ou_rotulo | M+0xd0a20; S=0x102025bc; sem C | def@0x22c7bf;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vgcurgentid` | modulo_dado_ou_rotulo | M+0xd0a28; S=0x102025c4; sem C | def@0x22c7ce;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vgcurglworld` | modulo_dado_ou_rotulo | M+0xd0a24; S=0x102025c0; sem C | def@0x22c7df;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vglw_file` | modulo_dado_ou_rotulo | M+0xd0a18; S=0x102025b4; sem C | def@0x22c7f1;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vglw_tos` | modulo_dado_ou_rotulo | M+0xd0a1c; S=0x102025b8; sem C | def@0x22c800;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vgnumparsed` | modulo_dado_ou_rotulo | M+0xd0a00; S=0x1020259c; sem C | def@0x22c80e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_viblitzsyslasterrornumbera101b6` | modulo_dado_ou_rotulo | M+0xd0b8c; S=0x10202728; sem C | def@0x22c81f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vl_screen` | modulo_dado_ou_rotulo | M+0xd0ba8; S=0x10202744; sem C | def@0x22c844;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vplayersmode` | modulo_dado_ou_rotulo | M+0xd0bf4; S=0x10202790; sem C | def@0x22c853;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vprofile_initialunused` | modulo_dado_ou_rotulo | M+0xd0c78; S=0x10202814; sem C | def@0x22c865;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vprofile_initialvalue` | modulo_dado_ou_rotulo | M+0xd0c70; S=0x1020280c; sem C | def@0x22c881;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vprofile_maxsum` | modulo_dado_ou_rotulo | M+0xd0c74; S=0x10202810; sem C | def@0x22c89c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vsblitzsysdllnamea101b6` | modulo_dado_ou_rotulo | M+0xd0b6c; S=0x10202708; sem C | def@0x22c8b1;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vsblitzsysdllversiona101b6` | modulo_dado_ou_rotulo | M+0xd0b7c; S=0x10202718; sem C | def@0x22c8ce;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vsblitzsyslasterrordescriptiona101b6` | modulo_dado_ou_rotulo | M+0xd0b90; S=0x1020272c; sem C | def@0x22c8ee;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vshot` | modulo_dado_ou_rotulo | M+0xd0ba4; S=0x10202740; sem C | def@0x22c918;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |

### CAS

| Símbolo | Origem/domínio | Corpo / endereço | Evidência | Lacuna |
| --- | --- | --- | --- | --- |
| `__DATA` | modulo_dado_ou_rotulo | M+0xeaae8; S=0x10257e84; sem C | def@0x27580d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `__LIBS` | modulo_dado_ou_rotulo | M+0xeaae4; S=0x10257e80; sem C | def@0x275818;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `__MAIN` | modulo_dado_ou_rotulo | M+0x0; S=0x1016d39c; sem C | def@0x275823;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `__bbAbs` | runtime_handler | 0x100069f0; sem C/tradução exata | 10006fa0.c:47;string@0x1010d94c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbDimArray` | runtime_handler | 0x100055d0; sem C/tradução exata | 10006fa0.c:19;string@0x1010dae0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbFAbs` | runtime_handler | 0x10006a30; sem C/tradução exata | 10006fa0.c:50;string@0x1010d934;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbFMod` | runtime_handler | 0x10006aa0; sem C/tradução exata | 10006fa0.c:52;string@0x1010d924;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbFPow` | runtime_handler | 0x10006ab0; sem C/tradução exata | 10006fa0.c:53;string@0x1010d91c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbFSgn` | runtime_handler | 0x10006a50; sem C/tradução exata | 10006fa0.c:51;string@0x1010d92c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbFltType` | runtime_dado | 0x1012acc8; sem C/tradução exata | 10006fa0.c:6;string@0x1010db94;E03 | dado_sem_corpo |
| `__bbIntType` | runtime_dado | 0x1012accc; sem C/tradução exata | 10006fa0.c:5;string@0x1010dba0;E03 | dado_sem_corpo |
| `__bbLoadLibs` | runtime_handler | 0x10008fd0; [wave18/cas-10008fd0.md](wave18/cas-10008fd0.md) | 100093c0.c:5;string@0x1010dc14;E03 | — |
| `__bbMod` | runtime_handler | 0x10006a20; sem C/tradução exata | 10006fa0.c:49;string@0x1010d93c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjCompare` | runtime_handler | 0x10005bb0; sem C/tradução exata | 10006fa0.c:30;string@0x1010da38;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjDelete` | runtime_handler | 0x10005790; [wave18/cas-10005790.md](wave18/cas-10005790.md) | 10006fa0.c:26;string@0x1010da78;E03 | — |
| `__bbObjDeleteEach` | runtime_handler | 0x10005ae0; sem C/tradução exata | 10006fa0.c:27;string@0x1010da64;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjEachFirst` | runtime_handler | 0x10005d30; sem C/tradução exata | 10006fa0.c:37;string@0x1010d9d8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjEachNext` | runtime_handler | 0x10005db0; [wave60/cas-10005db0.md](wave60/cas-10005db0.md) | 10006fa0.c:38;string@0x1010d9c8;E03 | — |
| `__bbObjFirst` | runtime_handler | 0x10005c50; sem C/tradução exata | 10006fa0.c:33;string@0x1010da14;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjFromHandle` | runtime_handler | 0x10006460; sem C/tradução exata | 10006fa0.c:41;string@0x1010d998;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjInsBefore` | runtime_handler | 0x10005cb0; sem C/tradução exata | 10006fa0.c:35;string@0x1010d9f8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjLast` | runtime_handler | 0x10005c80; sem C/tradução exata | 10006fa0.c:34;string@0x1010da08;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjNew` | runtime_handler | 0x10005680; sem C/tradução exata | 10006fa0.c:25;string@0x1010da88;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjNext` | runtime_handler | 0x10005bf0; sem C/tradução exata | 10006fa0.c:31;string@0x1010da2c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjPrev` | runtime_handler | 0x10005c20; sem C/tradução exata | 10006fa0.c:32;string@0x1010da20;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjRelease` | runtime_handler | 0x10005b10; sem C/tradução exata | 10006fa0.c:28;string@0x1010da54;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbObjStore` | runtime_handler | 0x10005b50; [wave99/cas-10005b50.md](wave99/cas-10005b50.md) | 10006fa0.c:29;string@0x1010da48;E03 | — |
| `__bbObjToHandle` | runtime_handler | 0x10006380; sem C/tradução exata | 10006fa0.c:40;string@0x1010d9ac;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbReadStr` | runtime_handler | 0x100066a0; [wave14/cas-100066a0.md](wave14/cas-100066a0.md) | 10006fa0.c:46;string@0x1010d954;E03 | — |
| `__bbRestore` | runtime_handler | 0x10006500; sem C/tradução exata | 10006fa0.c:43;string@0x1010d97c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbSgn` | runtime_handler | 0x10006a00; sem C/tradução exata | 10006fa0.c:48;string@0x1010d944;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbStrCompare` | runtime_handler | 0x10004dc0; [wave23/cas-10004dc0.md](wave23/cas-10004dc0.md) | 10006fa0.c:12;string@0x1010db44;E03 | — |
| `__bbStrConcat` | runtime_handler | 0x10004cc0; sem C/tradução exata | 10006fa0.c:13;string@0x1010db34;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbStrConst` | runtime_handler | 0x100051b0; [wave16/cas-100051b0.md](wave16/cas-100051b0.md) | 10006fa0.c:18;string@0x1010daec;E03 | — |
| `__bbStrFromFloat` | runtime_handler | 0x10005080; [wave15/cas-10005080.md](wave15/cas-10005080.md) | 10006fa0.c:17;string@0x1010daf8;E03 | — |
| `__bbStrFromInt` | runtime_handler | 0x10004ef0; [wave15/cas-10004ef0.md](wave15/cas-10004ef0.md) | 10006fa0.c:15;string@0x1010db18;E03 | — |
| `__bbStrLoad` | runtime_handler | 0x10004a70; sem C/tradução exata | 10006fa0.c:9;string@0x1010db70;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbStrRelease` | runtime_handler | 0x10004c10; [wave154/cas-10004c10.md](wave154/cas-10004c10.md) | 10006fa0.c:10;string@0x1010db60;E03 | — |
| `__bbStrStore` | runtime_handler | 0x10004c60; sem C/tradução exata | 10006fa0.c:11;string@0x1010db54;E03 | L02-H:handler_sem_exportacao_C_exata |
| `__bbStrToFloat` | runtime_handler | 0x10005020; [wave137/cas-10005020.md](wave137/cas-10005020.md) | 10006fa0.c:16;string@0x1010db08;E03 | — |
| `__bbStrToInt` | runtime_handler | 0x10004e90; [wave138/cas-10004e90.md](wave138/cas-10004e90.md) | 10006fa0.c:14;string@0x1010db28;E03 | — |
| `__bbStrType` | runtime_dado | 0x1012acc4; sem C/tradução exata | 10006fa0.c:7;string@0x1010db88;E03 | dado_sem_corpo |
| `__bbUndimArray` | runtime_handler | 0x100054e0; [wave23/cas-100054e0.md](wave23/cas-100054e0.md) | 10006fa0.c:20;string@0x1010dad0;E03 | — |
| `__bbVecAlloc` | runtime_handler | 0x10005380; [wave149/cas-10005380.md](wave149/cas-10005380.md) | 10006fa0.c:22;string@0x1010dab0;E03 | — |
| `__bbVecFree` | runtime_handler | 0x100053c0; sem C/tradução exata | 10006fa0.c:23;string@0x1010daa4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_aagame_memoria_pieces` | modulo_dado_ou_rotulo | M+0xddcac; S=0x1024b048; sem C | def@0x27582e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_aagame_puzzles_pieces` | modulo_dado_ou_rotulo | M+0xddcc8; S=0x1024b064; sem C | def@0x275849;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_aasciitoscancode` | modulo_dado_ou_rotulo | M+0xdda90; S=0x1024ae2c; sem C | def@0x275864;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_adkeylist` | modulo_dado_ou_rotulo | M+0xddc60; S=0x1024affc; sem C | def@0x27587a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_agcargs` | modulo_dado_ou_rotulo | M+0xddd0c; S=0x1024b0a8; sem C | def@0x275889;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_aglw_stack` | modulo_dado_ou_rotulo | M+0xddaf4; S=0x1024ae90; sem C | def@0x275896;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_agparsedstr` | modulo_dado_ou_rotulo | M+0xddadc; S=0x1024ae78; sem C | def@0x2758a6;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_amd5_x` | modulo_dado_ou_rotulo | M+0xddc70; S=0x1024b00c; sem C | def@0x2758b7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_anumpadscancodes` | modulo_dado_ou_rotulo | M+0xddaa0; S=0x1024ae3c; sem C | def@0x2758c3;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ascancodetoascii` | modulo_dado_ou_rotulo | M+0xdda7c; S=0x1024ae18; sem C | def@0x2758d9;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_atxv` | modulo_dado_ou_rotulo | M+0xddc00; S=0x1024af9c; sem C | def@0x2758ef;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_faccentmapisaccent` | modulo_funcao | M+0x1770; S=0x1016eb0c; sem C | def@0x2758f9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_faccentmapresult` | modulo_funcao | M+0x1850; S=0x1016ebec; sem C | def@0x275911;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_faccepttcpstream` | runtime_handler | 0x10032f70; sem C/tradução exata | 10033540.c:21;string@0x101112dc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_facos` | runtime_handler | 0x10038930; sem C/tradução exata | 10038b90.c:9;string@0x10111880;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_faddlmentity` | modulo_funcao | M+0x36550; S=0x101a38ec; sem C | def@0x275927;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_faddtriangle` | runtime_handler | 0x1000ea40; sem C/tradução exata | 1001aca0.c:81;string@0x1010f35c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_faddvertex` | runtime_handler | 0x1000e980; [wave90/cas-1000e980.md](wave90/cas-1000e980.md) | 1001aca0.c:80;string@0x1010f37c;E03 | — |
| `_fadminwindowevent` | modulo_funcao | M+0xb0040; S=0x1021d3dc; sem C | def@0x275939;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fadminwindowpopulate` | modulo_funcao | M+0xafe40; S=0x1021d1dc; sem C | def@0x275950;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_faligntovector` | runtime_handler | 0x100198a0; sem C/tradução exata | 1001aca0.c:209;string@0x1010e348;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fambientlight` | runtime_handler | 0x10009de0; sem C/tradução exata | 1001aca0.c:13;string@0x1010fb5c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fanchorfunction` | modulo_funcao | M+0x2c700; S=0x10199a9c; sem C | def@0x27596a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanchorpaint` | modulo_funcao | M+0x2c920; S=0x10199cbc; sem C | def@0x27597f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanchorprocesswmsg` | modulo_funcao | M+0x2c7a0; S=0x10199b3c; sem C | def@0x275991;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanglediff` | modulo_funcao | M+0x30a0; S=0x1017043c; sem C | def@0x2759a9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanglescontrolpoints` | modulo_funcao | M+0x2d30; S=0x101700cc; sem C | def@0x2759b9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanglesinterpolate` | modulo_funcao | M+0x3220; S=0x101705bc; sem C | def@0x2759d3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanglesx` | modulo_funcao | M+0x3380; S=0x1017071c; sem C | def@0x2759eb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanglesy` | modulo_funcao | M+0x33b0; S=0x1017074c; sem C | def@0x2759f9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanglesz` | modulo_funcao | M+0x33e0; S=0x1017077c; sem C | def@0x275a07;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanimate` | runtime_handler | 0x10015430; sem C/tradução exata | 1001aca0.c:211;string@0x1010e2ec;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fanimategentity` | modulo_funcao | M+0x17540; S=0x101848dc; sem C | def@0x275a15;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fanimating` | runtime_handler | 0x10015be0; sem C/tradução exata | 1001aca0.c:218;string@0x1010e210;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fanimseq` | runtime_handler | 0x10015940; sem C/tradução exata | 1001aca0.c:215;string@0x1010e24c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fanimtime` | runtime_handler | 0x10015a20; sem C/tradução exata | 1001aca0.c:216;string@0x1010e238;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fappendbitstream` | modulo_funcao | M+0x20cf0; S=0x1018e08c; sem C | def@0x275a2a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fapplygenv` | modulo_funcao | M+0x14db0; S=0x1018214c; sem C | def@0x275a40;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fapplylightmap` | modulo_funcao | M+0x36c00; S=0x101a3f9c; sem C | def@0x275a50;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fapptitle` | runtime_handler | 0x100033a0; sem C/tradução exata | 10003a30.c:7;string@0x1010d6c4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_farray_delete` | modulo_funcao | M+0x49920; S=0x101b6cbc; sem C | def@0x275a64;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_get` | modulo_funcao | M+0x49860; S=0x101b6bfc; sem C | def@0x275a77;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_insert` | modulo_funcao | M+0x49650; S=0x101b69ec; sem C | def@0x275a87;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_iterateend` | modulo_funcao | M+0x49e40; S=0x101b71dc; sem C | def@0x275a9a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_iteratenext` | modulo_funcao | M+0x49cd0; S=0x101b706c; sem C | def@0x275ab1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_iteratestart` | modulo_funcao | M+0x49b20; S=0x101b6ebc; sem C | def@0x275ac9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_push` | modulo_funcao | M+0x49400; S=0x101b679c; sem C | def@0x275ae2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farray_usedmemory` | modulo_funcao | M+0x49a50; S=0x101b6dec; sem C | def@0x275af3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_farraysize` | modulo_funcao | M+0x49370; S=0x101b670c; sem C | def@0x275b0a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fasc` | runtime_handler | 0x100383d0; [wave59/cas-100383d0.md](wave59/cas-100383d0.md) | 10038600.c:17;string@0x101116d0;E03 | — |
| `_fastardatafinish` | modulo_funcao | M+0x47090; S=0x101b442c; sem C | def@0x275b1a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastardatainit` | modulo_funcao | M+0x46a60; S=0x101b3dfc; sem C | def@0x275b30;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarfindpath` | modulo_funcao | M+0x47130; S=0x101b44cc; sem C | def@0x275b44;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastargoalestimate` | modulo_funcao | M+0x46cd0; S=0x101b406c; sem C | def@0x275b58;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarheappop` | modulo_funcao | M+0x46400; S=0x101b379c; sem C | def@0x275b70;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarheappush` | modulo_funcao | M+0x460d0; S=0x101b346c; sem C | def@0x275b83;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarheapreset` | modulo_funcao | M+0x460a0; S=0x101b343c; sem C | def@0x275b97;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarheapupdate` | modulo_funcao | M+0x46280; S=0x101b361c; sem C | def@0x275bac;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarmakepath` | modulo_funcao | M+0x47b20; S=0x101b4ebc; sem C | def@0x275bc2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fastarwalkcost` | modulo_funcao | M+0x46eb0; S=0x101b424c; sem C | def@0x275bd6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fatan2` | runtime_handler | 0x10038970; sem C/tradução exata | 10038b90.c:11;string@0x1011185c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_favataraddaction` | modulo_funcao | M+0xa0fd0; S=0x1020e36c; sem C | def@0x275bea;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimate` | modulo_funcao | M+0xad3d0; S=0x1021a76c; sem C | def@0x275c00;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimating` | modulo_funcao | M+0xad6a0; S=0x1021aa3c; sem C | def@0x275c14;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimation` | modulo_funcao | M+0xad870; S=0x1021ac0c; sem C | def@0x275c2a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimlength` | modulo_funcao | M+0xada50; S=0x1021adec; sem C | def@0x275c40;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimname` | modulo_funcao | M+0xadc20; S=0x1021afbc; sem C | def@0x275c57;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimseq` | modulo_funcao | M+0xadb10; S=0x1021aeac; sem C | def@0x275c6c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimtime` | modulo_funcao | M+0xad710; S=0x1021aaac; sem C | def@0x275c80;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataranimupdate` | modulo_funcao | M+0xad910; S=0x1021acac; sem C | def@0x275c95;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarcentergrid` | modulo_funcao | M+0xae620; S=0x1021b9bc; sem C | def@0x275cac;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarclearactions` | modulo_funcao | M+0xa1630; S=0x1020e9cc; sem C | def@0x275cc3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarcurrentaction` | modulo_funcao | M+0xa15c0; S=0x1020e95c; sem C | def@0x275cdc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatardelaction` | modulo_funcao | M+0xa17b0; S=0x1020eb4c; sem C | def@0x275cf6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarendaction` | modulo_funcao | M+0xa12d0; S=0x1020e66c; sem C | def@0x275d0c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarendactions` | modulo_funcao | M+0xa1410; S=0x1020e7ac; sem C | def@0x275d22;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarfreeaction` | modulo_funcao | M+0xa1950; S=0x1020ecec; sem C | def@0x275d39;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarincprofile` | modulo_funcao | M+0xaf190; S=0x1021c52c; sem C | def@0x275d50;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarinteractaction` | modulo_funcao | M+0xa8690; S=0x10215a2c; sem C | def@0x275d67;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarinteractend` | modulo_funcao | M+0xaaf20; S=0x102182bc; sem C | def@0x275d82;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarinteractlinkcheck` | modulo_funcao | M+0xa8810; S=0x10215bac; sem C | def@0x275d9a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarinteractloop` | modulo_funcao | M+0xa9620; S=0x102169bc; sem C | def@0x275db8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarinteractstart` | modulo_funcao | M+0xa8a60; S=0x10215dfc; sem C | def@0x275dd1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarmodelanim` | modulo_funcao | M+0xad190; S=0x1021a52c; sem C | def@0x275deb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarmodelanimate` | modulo_funcao | M+0xad060; S=0x1021a3fc; sem C | def@0x275e01;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarmodelanimating` | modulo_funcao | M+0xad150; S=0x1021a4ec; sem C | def@0x275e1a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarmodelanimation` | modulo_funcao | M+0xad1d0; S=0x1021a56c; sem C | def@0x275e35;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarmodelstopanim` | modulo_funcao | M+0xad0f0; S=0x1021a48c; sem C | def@0x275e50;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarondivespot` | modulo_funcao | M+0xaf320; S=0x1021c6bc; sem C | def@0x275e6a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarrelationlevel` | modulo_funcao | M+0xaf080; S=0x1021c41c; sem C | def@0x275e81;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarsetanimtime` | modulo_funcao | M+0xad7c0; S=0x1021ab5c; sem C | def@0x275e9b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarstartaction` | modulo_funcao | M+0xa1140; S=0x1020e4dc; sem C | def@0x275eb3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarstopanim` | modulo_funcao | M+0xad610; S=0x1021a9ac; sem C | def@0x275ecb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarupdate` | modulo_funcao | M+0xae7c0; S=0x1021bb5c; sem C | def@0x275ee0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarupdateaction` | modulo_funcao | M+0xa1210; S=0x1020e5ac; sem C | def@0x275ef3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataruseaction` | modulo_funcao | M+0xa2e40; S=0x102101dc; sem C | def@0x275f0c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataruseend` | modulo_funcao | M+0xa7c50; S=0x10214fec; sem C | def@0x275f22;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataruselinkcheck` | modulo_funcao | M+0xa2f50; S=0x102102ec; sem C | def@0x275f35;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favataruseloop` | modulo_funcao | M+0xa3340; S=0x102106dc; sem C | def@0x275f4e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarusestart` | modulo_funcao | M+0xa2f80; S=0x1021031c; sem C | def@0x275f62;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarwalkaction` | modulo_funcao | M+0xa1a50; S=0x1020edec; sem C | def@0x275f77;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarwalkend` | modulo_funcao | M+0xa2de0; S=0x1021017c; sem C | def@0x275f8e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarwalkloop` | modulo_funcao | M+0xa1ff0; S=0x1020f38c; sem C | def@0x275fa2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarwalkstart` | modulo_funcao | M+0xa1b30; S=0x1020eecc; sem C | def@0x275fb7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_favatarwalkstate` | modulo_funcao | M+0xa1e80; S=0x1020f21c; sem C | def@0x275fcd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbackbuffer` | runtime_handler | 0x10025740; sem C/tradução exata | 10029e60.c:29;string@0x10110c14;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fbanksize` | runtime_handler | 0x1002d530; sem C/tradução exata | 1002e4a0.c:7;string@0x10111074;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fbbgetdir` | modulo_funcao | M+0xdfd0; S=0x1017b36c; sem C | def@0x275fe3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbbgetfile` | modulo_funcao | M+0xe140; S=0x1017b4dc; sem C | def@0x275ff2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbeginlightmap` | modulo_funcao | M+0x36680; S=0x101a3a1c; sem C | def@0x276002;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fblendtexturemultiply` | modulo_funcao | M+0x36ed0; S=0x101a426c; sem C | def@0x276016;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fblockdivespots` | modulo_funcao | M+0xaf3e0; S=0x1021c77c; sem C | def@0x276031;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbroadcastnetmsg` | modulo_funcao | M+0x93a90; S=0x10200e2c; sem C | def@0x276046;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbroadcastnetmsgex` | modulo_funcao | M+0x93b90; S=0x10200f2c; sem C | def@0x27605c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbrushalpha` | runtime_handler | 0x1000b4f0; sem C/tradução exata | 1001aca0.c:44;string@0x1010f7b0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fbrushshininess` | runtime_handler | 0x1000b590; sem C/tradução exata | 1001aca0.c:45;string@0x1010f790;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fbrushtexture` | runtime_handler | 0x1000b630; sem C/tradução exata | 1001aca0.c:46;string@0x1010f764;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fbuttonbitmaps` | modulo_funcao | M+0x2b860; S=0x10198bfc; sem C | def@0x276074;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbuttonbitmapshandle` | modulo_funcao | M+0x2ba30; S=0x10198dcc; sem C | def@0x276088;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbuttongetimage` | modulo_funcao | M+0x2bc90; S=0x1019902c; sem C | def@0x2760a2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbuttongetstate` | modulo_funcao | M+0x2bb30; S=0x10198ecc; sem C | def@0x2760b7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbuttonpaint` | modulo_funcao | M+0x2c010; S=0x101993ac; sem C | def@0x2760cc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbuttonprocesswmsg` | modulo_funcao | M+0x2bd40; S=0x101990dc; sem C | def@0x2760de;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fbuttonsetstate` | modulo_funcao | M+0x2bbe0; S=0x10198f7c; sem C | def@0x2760f6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcalldll` | runtime_handler | 0x1002e1b0; sem C/tradução exata | 1002e4a0.c:20;string@0x10110ed4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcameraclscolor` | runtime_handler | 0x1000fa50; sem C/tradução exata | 1001aca0.c:105;string@0x1010f074;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcameraclsmode` | runtime_handler | 0x1000fb50; sem C/tradução exata | 1001aca0.c:106;string@0x1010f048;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcamerafogcolor` | runtime_handler | 0x1000ff00; sem C/tradução exata | 1001aca0.c:109;string@0x1010efdc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcamerafogmode` | runtime_handler | 0x10010000; sem C/tradução exata | 1001aca0.c:111;string@0x1010efa0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcamerafogrange` | runtime_handler | 0x1000fe10; sem C/tradução exata | 1001aca0.c:110;string@0x1010efbc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcamerapick` | runtime_handler | 0x100105b0; sem C/tradução exata | 1001aca0.c:120;string@0x1010eeb0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcameraproject` | runtime_handler | 0x100100e0; sem C/tradução exata | 1001aca0.c:112;string@0x1010ef84;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcameraprojmode` | runtime_handler | 0x1000fc40; sem C/tradução exata | 1001aca0.c:107;string@0x1010f02c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcamerarange` | runtime_handler | 0x1000f960; sem C/tradução exata | 1001aca0.c:104;string@0x1010f09c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcameraviewport` | runtime_handler | 0x1000fd20; sem C/tradução exata | 1001aca0.c:108;string@0x1010f004;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcamerazoom` | runtime_handler | 0x1000f880; sem C/tradução exata | 1001aca0.c:103;string@0x1010f0b8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcaptureworld` | runtime_handler | 0x10009f70; sem C/tradução exata | 1001aca0.c:17;string@0x1010fae8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcdrom_exists` | modulo_funcao | M+0x5cd80; S=0x101ca11c; sem C | def@0x27610b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fceil` | runtime_handler | 0x100389c0; sem C/tradução exata | 10038b90.c:14;string@0x10111834;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fchangedir` | runtime_handler | 0x1002f7f0; sem C/tradução exata | 1002fd20.c:15;string@0x1011113c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fchannelpan` | runtime_handler | 0x10022800; sem C/tradução exata | 100228a0.c:19;string@0x1010fdf4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fchannelpitch` | runtime_handler | 0x100227c0; sem C/tradução exata | 100228a0.c:17;string@0x1010fe2c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fchannelplaying` | runtime_handler | 0x10022820; sem C/tradução exata | 100228a0.c:20;string@0x1010fddc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fchannelvolume` | runtime_handler | 0x100227e0; sem C/tradução exata | 100228a0.c:18;string@0x1010fe0c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fchatwndevent` | modulo_funcao | M+0xb0b40; S=0x1021dedc; sem C | def@0x27611e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchatwndonchat` | modulo_funcao | M+0xb0cf0; S=0x1021e08c; sem C | def@0x276131;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchildalpha` | modulo_funcao | M+0x1c1c0; S=0x1018955c; sem C | def@0x276145;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchildfx` | modulo_funcao | M+0x1c120; S=0x101894bc; sem C | def@0x276156;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchildname` | modulo_funcao | M+0x1be50; S=0x101891ec; sem C | def@0x276164;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchildorder` | modulo_funcao | M+0x1bfd0; S=0x1018936c; sem C | def@0x276174;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchildpickmode` | modulo_funcao | M+0x1c070; S=0x1018940c; sem C | def@0x276185;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fchr` | runtime_handler | 0x100381e0; [wave51/cas-100381e0.md](wave51/cas-100381e0.md) | 10038600.c:16;string@0x101116dc;E03 | — |
| `_fclassobjparams` | modulo_funcao | M+0xb99d0; S=0x10226d6c; sem C | def@0x276199;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclearsurface` | runtime_handler | 0x1000e8d0; sem C/tradução exata | 1001aca0.c:78;string@0x1010f3c0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcleartexturefilters` | runtime_handler | 0x1000aed0; sem C/tradução exata | 1001aca0.c:38;string@0x1010f880;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fclearuntweened` | modulo_funcao | M+0x1bdc0; S=0x1018915c; sem C | def@0x2761ae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientavatarlod` | modulo_funcao | M+0x86550; S=0x101f38ec; sem C | def@0x2761c3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientcamerainput` | modulo_funcao | M+0x86ca0; S=0x101f403c; sem C | def@0x2761d9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientcreateballon` | modulo_funcao | M+0x82ef0; S=0x101f028c; sem C | def@0x2761f1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientcreateplayer` | modulo_funcao | M+0x8a1f0; S=0x101f758c; sem C | def@0x27620a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientcreatewaterripple` | modulo_funcao | M+0x82ae0; S=0x101efe7c; sem C | def@0x276223;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientdelplayer` | modulo_funcao | M+0x8a4f0; S=0x101f788c; sem C | def@0x276241;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientdrawreport` | modulo_funcao | M+0x83950; S=0x101f0cec; sem C | def@0x276257;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientendcurrenttask` | modulo_funcao | M+0x91dd0; S=0x101ff16c; sem C | def@0x27626e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientevent` | modulo_funcao | M+0x88740; S=0x101f5adc; sem C | def@0x276289;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientfreeballon` | modulo_funcao | M+0x83550; S=0x101f08ec; sem C | def@0x27629b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientfreewaterripples` | modulo_funcao | M+0x82e40; S=0x101f01dc; sem C | def@0x2762b2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientkickplayer` | modulo_funcao | M+0x8d910; S=0x101facac; sem C | def@0x2762cf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientlistplayers` | modulo_funcao | M+0x8d7e0; S=0x101fab7c; sem C | def@0x2762e6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientonchangenick` | modulo_funcao | M+0x8a780; S=0x101f7b1c; sem C | def@0x2762fe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientparsemsg` | modulo_funcao | M+0x8a820; S=0x101f7bbc; sem C | def@0x276317;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientplaneanim` | modulo_funcao | M+0x913f0; S=0x101fe78c; sem C | def@0x27632c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientreport` | modulo_funcao | M+0x835a0; S=0x101f093c; sem C | def@0x276342;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendactioninteract` | modulo_funcao | M+0x90630; S=0x101fd9cc; sem C | def@0x276355;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendactionuse` | modulo_funcao | M+0x90250; S=0x101fd5ec; sem C | def@0x276374;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendactionwalk` | modulo_funcao | M+0x8fbe0; S=0x101fcf7c; sem C | def@0x27638e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendadjustspeed` | modulo_funcao | M+0x91360; S=0x101fe6fc; sem C | def@0x2763a9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendchat` | modulo_funcao | M+0x8c630; S=0x101f99cc; sem C | def@0x2763c5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendkick` | modulo_funcao | M+0x8db00; S=0x101fae9c; sem C | def@0x2763da;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendlobbystart` | modulo_funcao | M+0x8db90; S=0x101faf2c; sem C | def@0x2763ef;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendready` | modulo_funcao | M+0x8d1e0; S=0x101fa57c; sem C | def@0x27640a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendselmodel` | modulo_funcao | M+0x8cf50; S=0x101fa2ec; sem C | def@0x276420;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientsendvote` | modulo_funcao | M+0x927f0; S=0x101ffb8c; sem C | def@0x276439;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientshowadminwnd` | modulo_funcao | M+0x84820; S=0x101f1bbc; sem C | def@0x27644e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientstopbot` | modulo_funcao | M+0x92840; S=0x101ffbdc; sem C | def@0x276467;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientupdateballon` | modulo_funcao | M+0x834b0; S=0x101f084c; sem C | def@0x27647b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientupdatecamera` | modulo_funcao | M+0x86930; S=0x101f3ccc; sem C | def@0x276494;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientupdatereport` | modulo_funcao | M+0x837b0; S=0x101f0b4c; sem C | def@0x2764ad;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclientupdatewaterripples` | modulo_funcao | M+0x82c20; S=0x101effbc; sem C | def@0x2764c6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onaction` | modulo_funcao | M+0x8f7c0; S=0x101fcb5c; sem C | def@0x2764e5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onactioninteract` | modulo_funcao | M+0x90770; S=0x101fdb0c; sem C | def@0x2764fa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onactionnone` | modulo_funcao | M+0x8f980; S=0x101fcd1c; sem C | def@0x276517;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onactionuse` | modulo_funcao | M+0x90360; S=0x101fd6fc; sem C | def@0x276530;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onactionwalk` | modulo_funcao | M+0x8fea0; S=0x101fd23c; sem C | def@0x276548;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onchangenick` | modulo_funcao | M+0x8c970; S=0x101f9d0c; sem C | def@0x276561;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onchat` | modulo_funcao | M+0x8c6e0; S=0x101f9a7c; sem C | def@0x27657a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_oninetvote` | modulo_funcao | M+0x928c0; S=0x101ffc5c; sem C | def@0x27658d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onjoina` | modulo_funcao | M+0x8b0e0; S=0x101f847c; sem C | def@0x2765a4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onlobbystart` | modulo_funcao | M+0x8dbe0; S=0x101faf7c; sem C | def@0x2765b8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onmodifyamount` | modulo_funcao | M+0x90a50; S=0x101fddec; sem C | def@0x2765d1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onmodifyneed` | modulo_funcao | M+0x90ec0; S=0x101fe25c; sem C | def@0x2765ec;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onmodifyrelation` | modulo_funcao | M+0x910d0; S=0x101fe46c; sem C | def@0x276605;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onqueryplayersa` | modulo_funcao | M+0x8c170; S=0x101f950c; sem C | def@0x276622;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onquit` | modulo_funcao | M+0x8b710; S=0x101f8aac; sem C | def@0x27663e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onready` | modulo_funcao | M+0x8d3c0; S=0x101fa75c; sem C | def@0x276651;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onselmodel` | modulo_funcao | M+0x8cfe0; S=0x101fa37c; sem C | def@0x276665;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onsetloser` | modulo_funcao | M+0x92700; S=0x101ffa9c; sem C | def@0x27667c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_onsetwinner` | modulo_funcao | M+0x91f20; S=0x101ff2bc; sem C | def@0x276693;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclmsg_ontaskstart` | modulo_funcao | M+0x91560; S=0x101fe8fc; sem C | def@0x2766ab;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclockpaint` | modulo_funcao | M+0x363d0; S=0x101a376c; sem C | def@0x2766c3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclockprocesswmsg` | modulo_funcao | M+0x36330; S=0x101a36cc; sem C | def@0x2766d4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclosecddoor` | modulo_funcao | M+0x9d80; S=0x1017711c; sem C | def@0x2766eb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclosefile` | runtime_handler | 0x1002f3c0; sem C/tradução exata | 1002fd20.c:8;string@0x101111c0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fclosemovie` | runtime_handler | 0x100261f0; sem C/tradução exata | 10029e60.c:75;string@0x101107a8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fclosepopmenu` | modulo_funcao | M+0xbd600; S=0x1022a99c; sem C | def@0x2766fd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fclosetcpserver` | runtime_handler | 0x10032e60; sem C/tradução exata | 10033540.c:20;string@0x101112f8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fclosetcpstream` | runtime_handler | 0x10032a90; sem C/tradução exata | 10033540.c:18;string@0x1011132c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcloseudpstream` | runtime_handler | 0x10031e90; sem C/tradução exata | 10033540.c:9;string@0x1011143c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcls` | runtime_handler | 0x10025cd0; sem C/tradução exata | 10029e60.c:57;string@0x10110994;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fclscolor` | runtime_handler | 0x10025c40; sem C/tradução exata | 10029e60.c:55;string@0x101109a8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcollisionnx` | runtime_handler | 0x10018460; sem C/tradução exata | 1001aca0.c:195;string@0x1010e58c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcollisionny` | runtime_handler | 0x10018550; sem C/tradução exata | 1001aca0.c:196;string@0x1010e568;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcollisionnz` | runtime_handler | 0x10018640; sem C/tradução exata | 1001aca0.c:197;string@0x1010e544;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcollisions` | runtime_handler | 0x10009eb0; sem C/tradução exata | 1001aca0.c:15;string@0x1010fb14;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcolor` | runtime_handler | 0x10025b80; sem C/tradução exata | 10029e60.c:50;string@0x101109f4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcolorapply` | modulo_funcao | M+0x23ad0; S=0x10190e6c; sem C | def@0x276710;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcolorset` | modulo_funcao | M+0x23b30; S=0x10190ecc; sem C | def@0x276721;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcommandline` | runtime_handler | 0x10003600; [wave98/cas-10003600.md](wave98/cas-10003600.md) | 10003a30.c:12;string@0x1010d66c;E03 | — |
| `_fconnectclient` | modulo_funcao | M+0x83d30; S=0x101f10cc; sem C | def@0x276730;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcopybank` | runtime_handler | 0x1002d6f0; sem C/tradução exata | 1002e4a0.c:9;string@0x10111020;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcopyentity` | runtime_handler | 0x100145e0; sem C/tradução exata | 1001aca0.c:164;string@0x1010e960;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcopyimage` | runtime_handler | 0x100263e0; [wave34/cas-100263e0.md](wave34/cas-100263e0.md) | 10029e60.c:77;string@0x10110780;E03 | — |
| `_fcopyimageex` | modulo_funcao | M+0x23090; S=0x1019042c; sem C | def@0x276744;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcopymesh` | runtime_handler | 0x1000ca70; sem C/tradução exata | 1001aca0.c:58;string@0x1010f608;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcopyrect` | runtime_handler | 0x10025e10; sem C/tradução exata | 10029e60.c:63;string@0x101108bc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcopyxform` | modulo_funcao | M+0x7950; S=0x10174cec; sem C | def@0x276756;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcos` | runtime_handler | 0x100388e0; sem C/tradução exata | 10038b90.c:6;string@0x101118a8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcountchildren` | runtime_handler | 0x10014dd0; sem C/tradução exata | 1001aca0.c:220;string@0x1010e1d4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcountcollisions` | runtime_handler | 0x100180a0; sem C/tradução exata | 1001aca0.c:191;string@0x1010e61c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcountgfxdrivers` | runtime_handler | 0x10023930; sem C/tradução exata | 10029e60.c:5;string@0x10110e40;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcounthostips` | runtime_handler | 0x10031b10; sem C/tradução exata | 10033540.c:6;string@0x10111484;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcountsurfaces` | runtime_handler | 0x1000e0f0; sem C/tradução exata | 1001aca0.c:72;string@0x1010f480;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcounttriangles` | runtime_handler | 0x1000ecf0; sem C/tradução exata | 1001aca0.c:87;string@0x1010f27c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcountvertices` | runtime_handler | 0x1000ecd0; sem C/tradução exata | 1001aca0.c:86;string@0x1010f294;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcrateastarheap` | modulo_funcao | M+0x45fe0; S=0x101b337c; sem C | def@0x276766;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateaccentmap` | modulo_funcao | M+0x1460; S=0x1016e7fc; sem C | def@0x27677b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateadminwindow` | modulo_funcao | M+0xaf550; S=0x1021c8ec; sem C | def@0x276791;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateanchor` | modulo_funcao | M+0x2c5e0; S=0x1019997c; sem C | def@0x2767a9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateangles` | modulo_funcao | M+0x2c80; S=0x1017001c; sem C | def@0x2767bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatearray` | modulo_funcao | M+0x49120; S=0x101b64bc; sem C | def@0x2767cf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateastardata` | modulo_funcao | M+0x46800; S=0x101b3b9c; sem C | def@0x2767e1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateavatar` | modulo_funcao | M+0xadfe0; S=0x1021b37c; sem C | def@0x2767f7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatebank` | runtime_handler | 0x1002d2c0; [wave23/cas-1002d2c0.md](wave23/cas-1002d2c0.md) | 1002e4a0.c:5;string@0x10111094;E03 | — |
| `_fcreatebitstream` | modulo_funcao | M+0x20880; S=0x1018dc1c; sem C | def@0x27680a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatebrush` | runtime_handler | 0x1000af90; sem C/tradução exata | 1001aca0.c:40;string@0x1010f82c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreatebutton` | modulo_funcao | M+0x2b760; S=0x10198afc; sem C | def@0x276820;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatecamera` | runtime_handler | 0x1000f6b0; [wave22/cas-1000f6b0.md](wave22/cas-1000f6b0.md) | 1001aca0.c:102;string@0x1010f0d0;E03 | — |
| `_fcreatecensorarea` | modulo_funcao | M+0x82120; S=0x101ef4bc; sem C | def@0x276833;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatechatwnd` | modulo_funcao | M+0xb02d0; S=0x1021d66c; sem C | def@0x27684a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateclient` | modulo_funcao | M+0x83bc0; S=0x101f0f5c; sem C | def@0x27685e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateclock` | modulo_funcao | M+0x35ea0; S=0x101a323c; sem C | def@0x276871;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatecolor` | modulo_funcao | M+0x23a20; S=0x10190dbc; sem C | def@0x276883;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatecreditswindow` | modulo_funcao | M+0xd39f0; S=0x10240d8c; sem C | def@0x276895;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatecube` | runtime_handler | 0x1000c3a0; [wave23/cas-1000c3a0.md](wave23/cas-1000c3a0.md) | 1001aca0.c:54;string@0x1010f698;E03 | — |
| `_fcreatedir` | runtime_handler | 0x1002f820; sem C/tradução exata | 1002fd20.c:16;string@0x1011112c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreateemitter` | modulo_funcao | M+0x4960; S=0x10171cfc; sem C | def@0x2768af;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateemitterfromdata` | modulo_funcao | M+0xb9a70; S=0x10226e0c; sem C | def@0x2768c3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateface` | modulo_funcao | M+0x87b0; S=0x10175b4c; sem C | def@0x2768df;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateflex` | modulo_funcao | M+0x3410; S=0x101707ac; sem C | def@0x2768f0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateflexface` | modulo_funcao | M+0x36a0; S=0x10170a3c; sem C | def@0x276901;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategame` | modulo_funcao | M+0x70020; S=0x101dd3bc; sem C | def@0x276916;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategameconsole` | modulo_funcao | M+0x93cb0; S=0x1020104c; sem C | def@0x276927;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategameconsolewindow` | modulo_funcao | M+0x96240; S=0x102035dc; sem C | def@0x27693f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategamewon` | modulo_funcao | M+0xdaf60; S=0x102482fc; sem C | def@0x27695d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategridxform` | modulo_funcao | M+0x44970; S=0x101b1d0c; sem C | def@0x276971;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategridxformfromdata` | modulo_funcao | M+0x70c00; S=0x101ddf9c; sem C | def@0x276987;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreategui` | modulo_funcao | M+0x244d0; S=0x1019186c; sem C | def@0x2769a5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateguisounds` | modulo_funcao | M+0x6bb30; S=0x101d8ecc; sem C | def@0x2769b5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatehud` | modulo_funcao | M+0x4dcd0; S=0x101bb06c; sem C | def@0x2769cb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateimage` | runtime_handler | 0x10026650; [wave40/cas-10026650.md](wave40/cas-10026650.md) | 10029e60.c:78;string@0x1011075c;E03 | — |
| `_fcreateinfoclient` | modulo_funcao | M+0x5ba60; S=0x101c8dfc; sem C | def@0x2769db;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateinfoserver` | modulo_funcao | M+0x5b610; S=0x101c89ac; sem C | def@0x2769f2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateinterfacewnd` | modulo_funcao | M+0xb2300; S=0x1021f69c; sem C | def@0x276a09;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatejoinwindow` | modulo_funcao | M+0xc9540; S=0x102368dc; sem C | def@0x276a22;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatekeycfg` | modulo_funcao | M+0x1a50; S=0x1016edec; sem C | def@0x276a39;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelanwindow` | modulo_funcao | M+0xc57f0; S=0x10232b8c; sem C | def@0x276a4c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelight` | runtime_handler | 0x10011480; [wave23/cas-10011480.md](wave23/cas-10011480.md) | 1001aca0.c:131;string@0x1010ee0c;E03 | — |
| `_fcreateline` | modulo_funcao | M+0x44250; S=0x101b15ec; sem C | def@0x276a62;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelist` | modulo_funcao | M+0x49ec0; S=0x101b725c; sem C | def@0x276a73;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelistener` | runtime_handler | 0x10014300; sem C/tradução exata | 1001aca0.c:162;string@0x1010e994;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreatelmlight` | modulo_funcao | M+0x36880; S=0x101a3c1c; sem C | def@0x276a84;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelmlight2` | modulo_funcao | M+0x36a30; S=0x101a3dcc; sem C | def@0x276a98;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelobby` | modulo_funcao | M+0x97c90; S=0x1020502c; sem C | def@0x276aad;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatelog` | modulo_funcao | M+0x226a0; S=0x1018fa3c; sem C | def@0x276abf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateluvs` | modulo_funcao | M+0x3e8a0; S=0x101abc3c; sem C | def@0x276acf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatemainwindow` | modulo_funcao | M+0xbd760; S=0x1022aafc; sem C | def@0x276ae0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatemesh` | runtime_handler | 0x1000ba60; [wave23/cas-1000ba60.md](wave23/cas-1000ba60.md) | 1001aca0.c:53;string@0x1010f6b0;E03 | — |
| `_fcreatemirror` | runtime_handler | 0x10012320; [wave23/cas-10012320.md](wave23/cas-10012320.md) | 1001aca0.c:150;string@0x1010eba0;E03 | — |
| `_fcreatemultiwindow` | modulo_funcao | M+0xc4e80; S=0x1023221c; sem C | def@0x276af7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatenet` | modulo_funcao | M+0x93880; S=0x10200c1c; sem C | def@0x276b0f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatenetconnection` | modulo_funcao | M+0x204c0; S=0x1018d85c; sem C | def@0x276b1f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatenetmsg` | modulo_funcao | M+0x939d0; S=0x10200d6c; sem C | def@0x276b39;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatenetserver` | modulo_funcao | M+0x1e750; S=0x1018baec; sem C | def@0x276b4c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateoptionsdata` | modulo_funcao | M+0xd0c60; S=0x1023dffc; sem C | def@0x276b62;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateoptionswindow` | modulo_funcao | M+0xce0b0; S=0x1023b44c; sem C | def@0x276b7a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatepivot` | runtime_handler | 0x10011970; [wave23/cas-10011970.md](wave23/cas-10011970.md) | 1001aca0.c:135;string@0x1010ed8c;E03 | — |
| `_fcreateplane` | runtime_handler | 0x100124c0; sem C/tradução exata | 1001aca0.c:151;string@0x1010eb7c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreateplayer` | modulo_funcao | M+0x92ad0; S=0x101ffe6c; sem C | def@0x276b94;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatepophostwindow` | modulo_funcao | M+0xc6200; S=0x1023359c; sem C | def@0x276ba7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatepopipwindow` | modulo_funcao | M+0xc8390; S=0x1023572c; sem C | def@0x276bc1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateprogressbar` | modulo_funcao | M+0x2e610; S=0x1019b9ac; sem C | def@0x276bd9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatepvs` | modulo_funcao | M+0x17c60; S=0x10184ffc; sem C | def@0x276bf1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatequickhelp` | modulo_funcao | M+0xb7300; S=0x1022469c; sem C | def@0x276c01;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreaterect` | modulo_funcao | M+0x235e0; S=0x1019097c; sem C | def@0x276c17;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateregwindow` | modulo_funcao | M+0xccf20; S=0x1023a2bc; sem C | def@0x276c28;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatescrollbar` | modulo_funcao | M+0x2f6f0; S=0x1019ca8c; sem C | def@0x276c3e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateserver` | modulo_funcao | M+0x751a0; S=0x101e253c; sem C | def@0x276c54;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatesortqueue` | modulo_funcao | M+0x4d550; S=0x101ba8ec; sem C | def@0x276c67;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatesphere` | runtime_handler | 0x1000c530; sem C/tradução exata | 1001aca0.c:55;string@0x1010f674;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreatesprite` | runtime_handler | 0x10011b10; [wave23/cas-10011b10.md](wave23/cas-10011b10.md) | 1001aca0.c:136;string@0x1010ed74;E03 | — |
| `_fcreatespwindow` | modulo_funcao | M+0xbeda0; S=0x1022c13c; sem C | def@0x276c7d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatestack` | modulo_funcao | M+0x48cc0; S=0x101b605c; sem C | def@0x276c92;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatestatic` | modulo_funcao | M+0x358d0; S=0x101a2c6c; sem C | def@0x276ca4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatesurface` | runtime_handler | 0x1000e430; [wave40/cas-1000e430.md](wave40/cas-1000e430.md) | 1001aca0.c:74;string@0x1010f444;E03 | — |
| `_fcreatetable` | modulo_funcao | M+0x31320; S=0x1019e6bc; sem C | def@0x276cb7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatetaskslobby` | modulo_funcao | M+0x6a6a0; S=0x101d7a3c; sem C | def@0x276cc9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatetcpserver` | runtime_handler | 0x10032bf0; sem C/tradução exata | 10033540.c:19;string@0x10111314;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreatetextinput` | modulo_funcao | M+0x2c9d0; S=0x10199d6c; sem C | def@0x276ce0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatetexture` | runtime_handler | 0x1000a460; [wave16/cas-1000a460.md](wave16/cas-1000a460.md) | 1001aca0.c:23;string@0x1010fa48;E03 | — |
| `_fcreatetooltip` | modulo_funcao | M+0x23bb0; S=0x10190f4c; sem C | def@0x276cf6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatettimer` | modulo_funcao | M+0x9f10; S=0x101772ac; sem C | def@0x276d0a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreateudpstream` | runtime_handler | 0x10031c40; sem C/tradução exata | 10033540.c:8;string@0x10111458;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fcreatewall` | modulo_funcao | M+0x6c4a0; S=0x101d983c; sem C | def@0x276d1d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatewindow` | modulo_funcao | M+0x28770; S=0x10195b0c; sem C | def@0x276d2e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatewindowskin` | modulo_funcao | M+0x27ce0; S=0x1019507c; sem C | def@0x276d41;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreatewmessage` | modulo_funcao | M+0x27a90; S=0x10194e2c; sem C | def@0x276d58;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcreditswindowevent` | modulo_funcao | M+0xd3dd0; S=0x1024116c; sem C | def@0x276d6d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcurrentdate` | runtime_handler | 0x100384c0; [wave125/cas-100384c0.md](wave125/cas-100384c0.md) | 10038600.c:21;string@0x1011169c;E03 | — |
| `_fcurrentdir` | runtime_handler | 0x1002f740; [wave98/cas-1002f740.md](wave98/cas-1002f740.md) | 1002fd20.c:14;string@0x1011114c;E03 | — |
| `_fcurrenttime` | runtime_handler | 0x10038560; [wave125/cas-10038560.md](wave125/cas-10038560.md) | 10038600.c:22;string@0x1011168c;E03 | — |
| `_fcurveangle` | modulo_funcao | M+0x2da0; S=0x1017013c; sem C | def@0x276d86;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fcurvevalue` | modulo_funcao | M+0x7ad0; S=0x10174e6c; sem C | def@0x276d97;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdampvalue` | modulo_funcao | M+0x7bd0; S=0x10174f6c; sem C | def@0x276da8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilechangenode` | modulo_funcao | M+0x43e90; S=0x101b122c; sem C | def@0x276db8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilechecksum` | modulo_funcao | M+0x43140; S=0x101b04dc; sem C | def@0x276dd1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilecreatenode` | modulo_funcao | M+0x42480; S=0x101af81c; sem C | def@0x276de8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilefreenode` | modulo_funcao | M+0x433d0; S=0x101b076c; sem C | def@0x276e01;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilelist` | modulo_funcao | M+0x43bb0; S=0x101b0f4c; sem C | def@0x276e18;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilenextnode` | modulo_funcao | M+0x43c90; S=0x101b102c; sem C | def@0x276e2b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilenodechecksum` | modulo_funcao | M+0x42f70; S=0x101b030c; sem C | def@0x276e42;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilequery` | modulo_funcao | M+0x436a0; S=0x101b0a3c; sem C | def@0x276e5d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilequerynode` | modulo_funcao | M+0x43cc0; S=0x101b105c; sem C | def@0x276e71;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilequeryvalue` | modulo_funcao | M+0x43d80; S=0x101b111c; sem C | def@0x276e89;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilereadbinarynode` | modulo_funcao | M+0x42240; S=0x101af5dc; sem C | def@0x276ea2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilereadnode` | modulo_funcao | M+0x41b50; S=0x101aeeec; sem C | def@0x276ebf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilesavebinarynode` | modulo_funcao | M+0x42bb0; S=0x101aff4c; sem C | def@0x276ed6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdatafilesavenode` | modulo_funcao | M+0x42720; S=0x101afabc; sem C | def@0x276ef3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdebuglog` | runtime_handler | 0x10003980; [wave180/cas-10003980.md](wave180/cas-10003980.md) | 10003a30.c:19;string@0x1010d5e0;E03 | — |
| `_fdelay` | runtime_handler | 0x100035c0; sem C/tradução exata | 10003a30.c:10;string@0x1010d688;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fdeletefile` | runtime_handler | 0x1002fb20; sem C/tradução exata | 1002fd20.c:21;string@0x101110d8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fdeletepass` | modulo_funcao | M+0xd5a30; S=0x10242dcc; sem C | def@0x276f0a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdeleteplayer` | modulo_funcao | M+0x92e50; S=0x102001ec; sem C | def@0x276f1b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdeliverynetmsg` | modulo_funcao | M+0x93a20; S=0x10200dbc; sem C | def@0x276f2e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdisablegameconsole` | modulo_funcao | M+0x93e80; S=0x1020121c; sem C | def@0x276f43;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdisplaybbox` | modulo_funcao | M+0x223f0; S=0x1018f78c; sem C | def@0x276f5c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdisplaygridmap` | modulo_funcao | M+0x48820; S=0x101b5bbc; sem C | def@0x276f6e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllblitzsysinitialise` | modulo_funcao | M+0x50490; S=0x101bd82c; sem C | def@0x276f83;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllbrowseforfolder` | modulo_funcao | M+0x534c0; S=0x101c085c; sem C | def@0x276f9f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllchoosecolor` | modulo_funcao | M+0x51fb0; S=0x101bf34c; sem C | def@0x276fb8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllchoosefont` | modulo_funcao | M+0x52780; S=0x101bfb1c; sem C | def@0x276fcd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcombinergn` | modulo_funcao | M+0x53da0; S=0x101c113c; sem C | def@0x276fe1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcrc32bank` | modulo_funcao | M+0x53140; S=0x101c04dc; sem C | def@0x276ff5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcrc32file` | modulo_funcao | M+0x531c0; S=0x101c055c; sem C | def@0x277008;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreatecolorbank` | modulo_funcao | M+0x52170; S=0x101bf50c; sem C | def@0x27701b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreateellipticrgn` | modulo_funcao | M+0x53ee0; S=0x101c127c; sem C | def@0x277034;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreatefontbank` | modulo_funcao | M+0x52ff0; S=0x101c038c; sem C | def@0x27704f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreatepolygonrgn` | modulo_funcao | M+0x543e0; S=0x101c177c; sem C | def@0x277067;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreatepolygonvertexarray` | modulo_funcao | M+0x544f0; S=0x101c188c; sem C | def@0x277081;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreaterectrgn` | modulo_funcao | M+0x54020; S=0x101c13bc; sem C | def@0x2770a3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllcreateroundrectrgn` | modulo_funcao | M+0x54160; S=0x101c14fc; sem C | def@0x2770ba;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdlldeleteobject` | modulo_funcao | M+0x54700; S=0x101c1a9c; sem C | def@0x2770d6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdlldesktopdepth` | modulo_funcao | M+0x53800; S=0x101c0b9c; sem C | def@0x2770ec;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdlldesktopdevicecaps` | modulo_funcao | M+0x536d0; S=0x101c0a6c; sem C | def@0x277102;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdlldesktopheight` | modulo_funcao | M+0x537d0; S=0x101c0b6c; sem C | def@0x27711d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdlldesktopwidth` | modulo_funcao | M+0x537a0; S=0x101c0b3c; sem C | def@0x277134;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllemptyclipboard` | modulo_funcao | M+0x52640; S=0x101bf9dc; sem C | def@0x27714a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllequalrgn` | modulo_funcao | M+0x542e0; S=0x101c167c; sem C | def@0x277162;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllezgetclipboardtext` | modulo_funcao | M+0x52740; S=0x101bfadc; sem C | def@0x277174;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllfindblitzruntimehwnd` | modulo_funcao | M+0x53830; S=0x101c0bcc; sem C | def@0x277190;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllfindwindow` | modulo_funcao | M+0x50ec0; S=0x101be25c; sem C | def@0x2771ae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllfreecolorbank` | modulo_funcao | M+0x521a0; S=0x101bf53c; sem C | def@0x2771c2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllfreefontbank` | modulo_funcao | M+0x53020; S=0x101c03bc; sem C | def@0x2771d9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllfreepolygonvertexarray` | modulo_funcao | M+0x545b0; S=0x101c194c; sem C | def@0x2771ef;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetbankcolor` | modulo_funcao | M+0x52260; S=0x101bf5fc; sem C | def@0x27720f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetclientareaheight` | modulo_funcao | M+0x54a50; S=0x101c1dec; sem C | def@0x277225;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetclientareawidth` | modulo_funcao | M+0x54980; S=0x101c1d1c; sem C | def@0x277242;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetclientareax` | modulo_funcao | M+0x547e0; S=0x101c1b7c; sem C | def@0x27725e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetclientareay` | modulo_funcao | M+0x548b0; S=0x101c1c4c; sem C | def@0x277276;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetclipboardtext` | modulo_funcao | M+0x524e0; S=0x101bf87c; sem C | def@0x27728e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetclipboardtextdatasize` | modulo_funcao | M+0x526c0; S=0x101bfa5c; sem C | def@0x2772a8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetcolorblue` | modulo_funcao | M+0x523a0; S=0x101bf73c; sem C | def@0x2772ca;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetcolorgreen` | modulo_funcao | M+0x52370; S=0x101bf70c; sem C | def@0x2772e0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetcolorred` | modulo_funcao | M+0x52340; S=0x101bf6dc; sem C | def@0x2772f7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetfontattribute` | modulo_funcao | M+0x52890; S=0x101bfc2c; sem C | def@0x27730c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetopenfilename` | modulo_funcao | M+0x516d0; S=0x101bea6c; sem C | def@0x277326;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetprivateprofilestring` | modulo_funcao | M+0x50810; S=0x101bdbac; sem C | def@0x27733f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetsavefilename` | modulo_funcao | M+0x519f0; S=0x101bed8c; sem C | def@0x277360;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetspecialfolder` | modulo_funcao | M+0x51d10; S=0x101bf0ac; sem C | def@0x277379;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetvolumeinfo` | modulo_funcao | M+0x532d0; S=0x101c066c; sem C | def@0x277393;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetwindowheight` | modulo_funcao | M+0x51500; S=0x101be89c; sem C | def@0x2773aa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetwindowthreadprocessid` | modulo_funcao | M+0x53a90; S=0x101c0e2c; sem C | def@0x2773c3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetwindowwidth` | modulo_funcao | M+0x51430; S=0x101be7cc; sem C | def@0x2773e5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetwindowx` | modulo_funcao | M+0x51290; S=0x101be62c; sem C | def@0x2773fd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllgetwindowy` | modulo_funcao | M+0x51360; S=0x101be6fc; sem C | def@0x277411;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdlllastchoosecoloursucceeded` | modulo_funcao | M+0x520c0; S=0x101bf45c; sem C | def@0x277425;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllmessagebeep` | modulo_funcao | M+0x50de0; S=0x101be17c; sem C | def@0x277448;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllmessagebox` | modulo_funcao | M+0x50be0; S=0x101bdf7c; sem C | def@0x27745d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllpackcolor` | modulo_funcao | M+0x522d0; S=0x101bf66c; sem C | def@0x277471;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllpositionwindow` | modulo_funcao | M+0x50fe0; S=0x101be37c; sem C | def@0x277484;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllpostmessage` | modulo_funcao | M+0x51e70; S=0x101bf20c; sem C | def@0x27749c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllreleasecapture` | modulo_funcao | M+0x53ca0; S=0x101c103c; sem C | def@0x2774b1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsendmessage` | modulo_funcao | M+0x53b60; S=0x101c0efc; sem C | def@0x2774c9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetbankcolor` | modulo_funcao | M+0x521e0; S=0x101bf57c; sem C | def@0x2774de;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetclipboardtext` | modulo_funcao | M+0x523d0; S=0x101bf76c; sem C | def@0x2774f4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetfontattribute` | modulo_funcao | M+0x52bd0; S=0x101bff6c; sem C | def@0x27750e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetpolygonvertexpoint` | modulo_funcao | M+0x54530; S=0x101c18cc; sem C | def@0x277528;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetwindowpos` | modulo_funcao | M+0x51100; S=0x101be49c; sem C | def@0x277547;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetwindowrgn` | modulo_funcao | M+0x545e0; S=0x101c197c; sem C | def@0x27755d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsetwindowzorder` | modulo_funcao | M+0x53070; S=0x101c040c; sem C | def@0x277573;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllshowwindow` | modulo_funcao | M+0x515d0; S=0x101be96c; sem C | def@0x27758c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsimplechoosecolor` | modulo_funcao | M+0x520f0; S=0x101bf48c; sem C | def@0x2775a0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllsystemmovewindow` | modulo_funcao | M+0x53d20; S=0x101c10bc; sem C | def@0x2775bb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdllwriteprivateprofilestring` | modulo_funcao | M+0x50510; S=0x101bd8ac; sem C | def@0x2775d5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdottedip` | runtime_handler | 0x10032450; [wave35/cas-10032450.md](wave35/cas-10032450.md) | 10033540.c:5;string@0x1011149c;E03 | — |
| `_fdrawblock` | runtime_handler | 0x10027250; sem C/tradução exata | 10029e60.c:85;string@0x10110680;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fdrawcensorareas` | modulo_funcao | M+0x82410; S=0x101ef7ac; sem C | def@0x2775f8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdrawclient` | modulo_funcao | M+0x87b50; S=0x101f4eec; sem C | def@0x27760e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdrawgame` | modulo_funcao | M+0x71090; S=0x101de42c; sem C | def@0x27761f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdrawgridmap` | modulo_funcao | M+0x45010; S=0x101b23ac; sem C | def@0x27762e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdrawhud` | modulo_funcao | M+0x4df60; S=0x101bb2fc; sem C | def@0x277640;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdrawimage` | runtime_handler | 0x10027140; sem C/tradução exata | 10029e60.c:84;string@0x1011069c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fdrawmenus` | modulo_funcao | M+0xd3f50; S=0x102412ec; sem C | def@0x27764e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdrawmovie` | runtime_handler | 0x10026150; sem C/tradução exata | 10029e60.c:71;string@0x101107f8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fdwordhi` | modulo_funcao | M+0x27c80; S=0x1019501c; sem C | def@0x27765e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fdwordlo` | modulo_funcao | M+0x27c50; S=0x10194fec; sem C | def@0x27766c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femitsound` | runtime_handler | 0x100144d0; sem C/tradução exata | 1001aca0.c:163;string@0x1010e97c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_femittergetnumparticles` | modulo_funcao | M+0x7240; S=0x101745dc; sem C | def@0x27767a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittergetparent` | modulo_funcao | M+0x72e0; S=0x1017467c; sem C | def@0x277697;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittergetparticledef` | modulo_funcao | M+0x71a0; S=0x1017453c; sem C | def@0x2776ae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittergetrate` | modulo_funcao | M+0x7200; S=0x1017459c; sem C | def@0x2776ca;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittergetstate` | modulo_funcao | M+0x73f0; S=0x1017478c; sem C | def@0x2776df;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femitterpause` | modulo_funcao | M+0x7360; S=0x101746fc; sem C | def@0x2776f5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femitterplay` | modulo_funcao | M+0x7310; S=0x101746ac; sem C | def@0x277708;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetautovelocity` | modulo_funcao | M+0x7690; S=0x10174a2c; sem C | def@0x27771a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetglobalspeed` | modulo_funcao | M+0x7620; S=0x101749bc; sem C | def@0x277737;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetparent` | modulo_funcao | M+0x7270; S=0x1017460c; sem C | def@0x277753;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetposoffset` | modulo_funcao | M+0x7420; S=0x101747bc; sem C | def@0x27776a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetrate` | modulo_funcao | M+0x71d0; S=0x1017456c; sem C | def@0x277784;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetseek` | modulo_funcao | M+0x76c0; S=0x10174a5c; sem C | def@0x277799;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetspeedoffset` | modulo_funcao | M+0x74e0; S=0x1017487c; sem C | def@0x2777ae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femittersetvelocity` | modulo_funcao | M+0x75a0; S=0x1017493c; sem C | def@0x2777ca;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_femitterstop` | modulo_funcao | M+0x7390; S=0x1017472c; sem C | def@0x2777e3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fenablegameconsole` | modulo_funcao | M+0x93e00; S=0x1020119c; sem C | def@0x2777f5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fend` | runtime_handler | 0x10003340; sem C/tradução exata | 10003a30.c:5;string@0x1010d6ec;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fendgame` | modulo_funcao | M+0x2c20; S=0x1016ffbc; sem C | def@0x27780d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fendgraphics` | runtime_handler | 0x10025380; sem C/tradução exata | 10029e60.c:22;string@0x10110cc0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fendlightmap` | modulo_funcao | M+0x36780; S=0x101a3b1c; sem C | def@0x27781b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityalpha` | runtime_handler | 0x10015f10; sem C/tradução exata | 1001aca0.c:225;string@0x1010e148;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityalphaut` | modulo_funcao | M+0x1b700; S=0x10188a9c; sem C | def@0x27782d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityblend` | runtime_handler | 0x10016230; sem C/tradução exata | 1001aca0.c:228;string@0x1010e0d8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentitybox` | runtime_handler | 0x10017e30; sem C/tradução exata | 1001aca0.c:188;string@0x1010e684;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityclass` | runtime_handler | 0x10019fc0; [wave17/cas-10019fc0.md](wave17/cas-10019fc0.md) | 1001aca0.c:237;string@0x1010e00c;E03 | — |
| `_fentityclasstype` | modulo_funcao | M+0xb9840; S=0x10226bdc; sem C | def@0x277841;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentitycollided` | runtime_handler | 0x10017fa0; sem C/tradução exata | 1001aca0.c:190;string@0x1010e634;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentitycolor` | runtime_handler | 0x10015e10; sem C/tradução exata | 1001aca0.c:224;string@0x1010e164;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentitydistance` | runtime_handler | 0x10018b00; sem C/tradução exata | 1001aca0.c:189;string@0x1010e650;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityfx` | runtime_handler | 0x10016310; sem C/tradução exata | 1001aca0.c:229;string@0x1010e0c4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityid` | modulo_funcao | M+0xb9920; S=0x10226cbc; sem C | def@0x277857;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityinview` | runtime_handler | 0x10010d80; sem C/tradução exata | 1001aca0.c:116;string@0x1010ef44;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityname` | runtime_handler | 0x10019e90; [wave50/cas-10019e90.md](wave50/cas-10019e90.md) | 1001aca0.c:236;string@0x1010e020;E03 | — |
| `_fentityorder` | runtime_handler | 0x100164d0; sem C/tradução exata | 1001aca0.c:231;string@0x1010e088;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityparent` | runtime_handler | 0x10014c20; sem C/tradução exata | 1001aca0.c:219;string@0x1010e1ec;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentitypickmode` | runtime_handler | 0x10017ad0; sem C/tradução exata | 1001aca0.c:184;string@0x1010e704;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentitypitch` | runtime_handler | 0x100167d0; sem C/tradução exata | 1001aca0.c:168;string@0x1010e8ec;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityradius` | runtime_handler | 0x10017d30; sem C/tradução exata | 1001aca0.c:187;string@0x1010e6b0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityrallypoint` | modulo_funcao | M+0xb8000; S=0x1022539c; sem C | def@0x277866;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityroll` | runtime_handler | 0x100169d0; sem C/tradução exata | 1001aca0.c:170;string@0x1010e8b4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityserialize` | modulo_funcao | M+0xc760; S=0x10179afc; sem C | def@0x27787d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityshininess` | runtime_handler | 0x10015ff0; sem C/tradução exata | 1001aca0.c:226;string@0x1010e124;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentitytexture` | runtime_handler | 0x100160d0; sem C/tradução exata | 1001aca0.c:227;string@0x1010e0f4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentitytype` | runtime_handler | 0x10017930; sem C/tradução exata | 1001aca0.c:183;string@0x1010e734;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityunserialize` | modulo_funcao | M+0xc980; S=0x10179d1c; sem C | def@0x277893;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityvisible` | runtime_handler | 0x10010be0; sem C/tradução exata | 1001aca0.c:117;string@0x1010ef1c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityx` | runtime_handler | 0x100165c0; sem C/tradução exata | 1001aca0.c:165;string@0x1010e944;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityxscale` | modulo_funcao | M+0x8dd0; S=0x1017616c; sem C | def@0x2778ab;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityy` | runtime_handler | 0x10016670; sem C/tradução exata | 1001aca0.c:166;string@0x1010e928;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityyaw` | runtime_handler | 0x100168e0; sem C/tradução exata | 1001aca0.c:169;string@0x1010e8d0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityyscale` | modulo_funcao | M+0x8ed0; S=0x1017626c; sem C | def@0x2778be;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fentityz` | runtime_handler | 0x10016720; sem C/tradução exata | 1001aca0.c:167;string@0x1010e90c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fentityzscale` | modulo_funcao | M+0x8fd0; S=0x1017636c; sem C | def@0x2778d1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_feof` | runtime_handler | 0x10035d50; sem C/tradução exata | 10036aa0.c:5;string@0x10111628;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fexecfile` | runtime_handler | 0x100034f0; [wave61/cas-100034f0.md](wave61/cas-100034f0.md) | 10003a30.c:9;string@0x1010d698;E03 | — |
| `_fextractanimseq` | runtime_handler | 0x100156e0; sem C/tradução exata | 1001aca0.c:214;string@0x1010e25c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffilepos` | runtime_handler | 0x1002f520; sem C/tradução exata | 1002fd20.c:9;string@0x101111a8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffilesize` | runtime_handler | 0x1002f940; [wave94/cas-1002f940.md](wave94/cas-1002f940.md) | 1002fd20.c:18;string@0x1011110c;E03 | — |
| `_ffiletype` | runtime_handler | 0x1002f880; [wave90/cas-1002f880.md](wave90/cas-1002f880.md) | 1002fd20.c:19;string@0x101110fc;E03 | — |
| `_ffinalize_duck_shot` | modulo_funcao | M+0x62c10; S=0x101cffac; sem C | def@0x2778e4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffinalize_forca` | modulo_funcao | M+0x64510; S=0x101d18ac; sem C | def@0x2778fd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffinalize_guess` | modulo_funcao | M+0x673d0; S=0x101d476c; sem C | def@0x277912;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffinalize_memoria` | modulo_funcao | M+0x68910; S=0x101d5cac; sem C | def@0x277927;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffinalize_puzzle` | modulo_funcao | M+0x6a570; S=0x101d790c; sem C | def@0x27793e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffinalizeprova` | modulo_funcao | M+0x5fa00; S=0x101ccd9c; sem C | def@0x277954;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindavatarmodel` | modulo_funcao | M+0xad220; S=0x1021a5bc; sem C | def@0x277968;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindchild` | runtime_handler | 0x10014f50; sem C/tradução exata | 1001aca0.c:222;string@0x1010e1a4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffindentitybyclass` | modulo_funcao | M+0xb9440; S=0x102267dc; sem C | def@0x27797e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindgentity` | modulo_funcao | M+0x15cc0; S=0x1018305c; sem C | def@0x277996;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindgentitybyent` | modulo_funcao | M+0x15df0; S=0x1018318c; sem C | def@0x2779a8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindgentitybyid` | modulo_funcao | M+0x15ed0; S=0x1018326c; sem C | def@0x2779bf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindgmesh` | modulo_funcao | M+0x15ba0; S=0x10182f3c; sem C | def@0x2779d5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindplayerbyconnection` | modulo_funcao | M+0x93200; S=0x1020059c; sem C | def@0x2779e5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindplayerbyid` | modulo_funcao | M+0x93010; S=0x102003ac; sem C | def@0x277a02;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindplayerbymodel` | modulo_funcao | M+0x930e0; S=0x1020047c; sem C | def@0x277a17;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindplayerbyname` | modulo_funcao | M+0x92ef0; S=0x1020028c; sem C | def@0x277a2f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindsurffingerprint` | modulo_funcao | M+0x3ee60; S=0x101ac1fc; sem C | def@0x277a46;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffindvert` | modulo_funcao | M+0x40630; S=0x101ad9cc; sem C | def@0x277a60;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffitmesh` | runtime_handler | 0x1000d390; sem C/tradução exata | 1001aca0.c:62;string@0x1010f578;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fflexupdate` | modulo_funcao | M+0x3470; S=0x1017080c; sem C | def@0x277a6f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fflip` | runtime_handler | 0x10025a60; sem C/tradução exata | 10029e60.c:32;string@0x10110be8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fflipmesh` | runtime_handler | 0x1000d700; sem C/tradução exata | 1001aca0.c:63;string@0x1010f568;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffloatstring` | modulo_funcao | M+0xe2e0; S=0x1017b67c; sem C | def@0x277a80;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffloor` | runtime_handler | 0x100389a0; sem C/tradução exata | 10038b90.c:13;string@0x10111840;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fflushkeys` | runtime_handler | 0x10022dc0; sem C/tradução exata | 10023580.c:9;string@0x1011018c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fflushmouse` | runtime_handler | 0x10022f70; sem C/tradução exata | 10023580.c:21;string@0x101100ec;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffontheight` | runtime_handler | 0x10026030; sem C/tradução exata | 10029e60.c:67;string@0x10110858;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffontwidth` | runtime_handler | 0x10026020; sem C/tradução exata | 10029e60.c:66;string@0x10110864;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fformat` | modulo_funcao | M+0xe4e0; S=0x1017b87c; sem C | def@0x277a92;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeaccentmap` | modulo_funcao | M+0x1a20; S=0x1016edbc; sem C | def@0x277a9f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeadminwindow` | modulo_funcao | M+0xb0280; S=0x1021d61c; sem C | def@0x277ab3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeanchor` | modulo_funcao | M+0x2c990; S=0x10199d2c; sem C | def@0x277ac9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeangles` | modulo_funcao | M+0x2d00; S=0x1017009c; sem C | def@0x277ada;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreearray` | modulo_funcao | M+0x492a0; S=0x101b663c; sem C | def@0x277aeb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeastardata` | modulo_funcao | M+0x470b0; S=0x101b444c; sem C | def@0x277afb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeastarheap` | modulo_funcao | M+0x467b0; S=0x101b3b4c; sem C | def@0x277b0f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeavatar` | modulo_funcao | M+0xae540; S=0x1021b8dc; sem C | def@0x277b23;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeavatardata` | modulo_funcao | M+0xadd00; S=0x1021b09c; sem C | def@0x277b34;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreebank` | runtime_handler | 0x1002d410; sem C/tradução exata | 1002e4a0.c:6;string@0x10111084;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffreebitstream` | modulo_funcao | M+0x20af0; S=0x1018de8c; sem C | def@0x277b49;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreebrush` | runtime_handler | 0x1000b300; sem C/tradução exata | 1001aca0.c:42;string@0x1010f7e8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffreebutton` | modulo_funcao | M+0x2c530; S=0x101998cc; sem C | def@0x277b5d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreecensorarea` | modulo_funcao | M+0x82a90; S=0x101efe2c; sem C | def@0x277b6e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreechatwnd` | modulo_funcao | M+0xb0ad0; S=0x1021de6c; sem C | def@0x277b83;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeclient` | modulo_funcao | M+0x83df0; S=0x101f118c; sem C | def@0x277b95;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeclock` | modulo_funcao | M+0x364a0; S=0x101a383c; sem C | def@0x277ba6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreecolor` | modulo_funcao | M+0x23b80; S=0x10190f1c; sem C | def@0x277bb6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreecreditswindow` | modulo_funcao | M+0xd3f00; S=0x1024129c; sem C | def@0x277bc6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreedatafile` | modulo_funcao | M+0x43650; S=0x101b09ec; sem C | def@0x277bde;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeemitter` | modulo_funcao | M+0x6eb0; S=0x1017424c; sem C | def@0x277bf1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeentity` | runtime_handler | 0x100147d0; sem C/tradução exata | 1001aca0.c:234;string@0x1010e04c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffreefont` | runtime_handler | 0x10025f50; sem C/tradução exata | 10029e60.c:65;string@0x10110870;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffreegame` | modulo_funcao | M+0x71100; S=0x101de49c; sem C | def@0x277c03;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegameconsole` | modulo_funcao | M+0x94010; S=0x102013ac; sem C | def@0x277c12;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegamewonwnd` | modulo_funcao | M+0xdbec0; S=0x1024925c; sem C | def@0x277c28;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeglworld` | modulo_funcao | M+0x11230; S=0x1017e5cc; sem C | def@0x277c3d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeglworldentitites` | modulo_funcao | M+0x11390; S=0x1017e72c; sem C | def@0x277c4f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegridmap` | modulo_funcao | M+0x45f50; S=0x101b32ec; sem C | def@0x277c6a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegridpath` | modulo_funcao | M+0x48710; S=0x101b5aac; sem C | def@0x277c7c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegridxform` | modulo_funcao | M+0x44ad0; S=0x101b1e6c; sem C | def@0x277c8f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegsound` | modulo_funcao | M+0x1dba0; S=0x1018af3c; sem C | def@0x277ca3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreegui` | modulo_funcao | M+0x274e0; S=0x1019487c; sem C | def@0x277cb4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeguisounds` | modulo_funcao | M+0x6c400; S=0x101d979c; sem C | def@0x277cc2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreehud` | modulo_funcao | M+0x4e010; S=0x101bb3ac; sem C | def@0x277cd6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeimage` | runtime_handler | 0x10026b80; [wave14/cas-10026b80.md](wave14/cas-10026b80.md) | 10029e60.c:80;string@0x10110714;E03 | — |
| `_ffreeimageex` | modulo_funcao | M+0x234e0; S=0x1019087c; sem C | def@0x277ce4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeinfoclient` | modulo_funcao | M+0x5c5f0; S=0x101c998c; sem C | def@0x277cf6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeinfoserver` | modulo_funcao | M+0x5b990; S=0x101c8d2c; sem C | def@0x277d0b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeinterfacewnd` | modulo_funcao | M+0xb5540; S=0x102228dc; sem C | def@0x277d20;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreejoinwindow` | modulo_funcao | M+0xcceb0; S=0x1023a24c; sem C | def@0x277d37;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreekeycfg` | modulo_funcao | M+0x1bc0; S=0x1016ef5c; sem C | def@0x277d4c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreelanguagefile` | modulo_funcao | M+0x1c740; S=0x10189adc; sem C | def@0x277d5d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreelanwindow` | modulo_funcao | M+0xc61b0; S=0x1023354c; sem C | def@0x277d74;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeline` | modulo_funcao | M+0x44410; S=0x101b17ac; sem C | def@0x277d88;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreelist` | modulo_funcao | M+0x49ff0; S=0x101b738c; sem C | def@0x277d97;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreelobby` | modulo_funcao | M+0xa0ed0; S=0x1020e26c; sem C | def@0x277da6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeloddata` | modulo_funcao | M+0x4f6c0; S=0x101bca5c; sem C | def@0x277db6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreelog` | modulo_funcao | M+0x22d60; S=0x101900fc; sem C | def@0x277dc8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreemainwindow` | modulo_funcao | M+0xbed50; S=0x1022c0ec; sem C | def@0x277dd6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreemultiwindow` | modulo_funcao | M+0xc57a0; S=0x10232b3c; sem C | def@0x277deb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreenet` | modulo_funcao | M+0x938e0; S=0x10200c7c; sem C | def@0x277e01;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreenetconnection` | modulo_funcao | M+0x1fd00; S=0x1018d09c; sem C | def@0x277e0f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreenetserver` | modulo_funcao | M+0x1ee60; S=0x1018c1fc; sem C | def@0x277e27;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeoptionswindow` | modulo_funcao | M+0xd39a0; S=0x10240d3c; sem C | def@0x277e3b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeparticles` | modulo_funcao | M+0x7840; S=0x10174bdc; sem C | def@0x277e53;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreepophostwindow` | modulo_funcao | M+0xc8340; S=0x102356dc; sem C | def@0x277e67;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreepopipwindow` | modulo_funcao | M+0xc94f0; S=0x1023688c; sem C | def@0x277e7f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreepopmenuparams` | modulo_funcao | M+0xbb0e0; S=0x1022847c; sem C | def@0x277e95;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreepopupwindow` | modulo_funcao | M+0x97af0; S=0x10204e8c; sem C | def@0x277ead;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeprogressbar` | modulo_funcao | M+0x2f5f0; S=0x1019c98c; sem C | def@0x277ec3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreepvs` | modulo_funcao | M+0x1aac0; S=0x10187e5c; sem C | def@0x277ed9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreequickhelp` | modulo_funcao | M+0xb7520; S=0x102248bc; sem C | def@0x277ee7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreerandomnames` | modulo_funcao | M+0xdabc0; S=0x10247f5c; sem C | def@0x277efb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreerect` | modulo_funcao | M+0x239f0; S=0x10190d8c; sem C | def@0x277f11;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeregwindow` | modulo_funcao | M+0xce060; S=0x1023b3fc; sem C | def@0x277f20;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreescrollbar` | modulo_funcao | M+0x311b0; S=0x1019e54c; sem C | def@0x277f34;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeserver` | modulo_funcao | M+0x755d0; S=0x101e296c; sem C | def@0x277f48;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreesortqueue` | modulo_funcao | M+0x4dc30; S=0x101bafcc; sem C | def@0x277f59;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreesound` | runtime_handler | 0x10022470; sem C/tradução exata | 100228a0.c:6;string@0x1010ff28;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffreespwindow` | modulo_funcao | M+0xc4e30; S=0x102321cc; sem C | def@0x277f6d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreestack` | modulo_funcao | M+0x48da0; S=0x101b613c; sem C | def@0x277f80;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreestatic` | modulo_funcao | M+0x35e20; S=0x101a31bc; sem C | def@0x277f90;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreetable` | modulo_funcao | M+0x357e0; S=0x101a2b7c; sem C | def@0x277fa1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreetaskslobbywindow` | modulo_funcao | M+0x6bad0; S=0x101d8e6c; sem C | def@0x277fb1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreetextinput` | modulo_funcao | M+0x2e4d0; S=0x1019b86c; sem C | def@0x277fcc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreetexture` | runtime_handler | 0x1000a5d0; sem C/tradução exata | 1001aca0.c:26;string@0x1010f9e0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ffreetooltip` | modulo_funcao | M+0x24440; S=0x101917dc; sem C | def@0x277fe0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreettimer` | modulo_funcao | M+0xa140; S=0x101774dc; sem C | def@0x277ff2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreewallwnd` | modulo_funcao | M+0x6fef0; S=0x101dd28c; sem C | def@0x278003;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreewindow` | modulo_funcao | M+0x2b500; S=0x1019889c; sem C | def@0x278015;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreewindowskin` | modulo_funcao | M+0x280c0; S=0x1019545c; sem C | def@0x278026;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreewmessage` | modulo_funcao | M+0x27cb0; S=0x1019504c; sem C | def@0x27803b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffreeworldparams` | modulo_funcao | M+0xb7f10; S=0x102252ac; sem C | def@0x27804e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ffrontbuffer` | runtime_handler | 0x10025730; sem C/tradução exata | 10029e60.c:28;string@0x10110c20;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgameconsoleevent` | modulo_funcao | M+0x93ed0; S=0x1020126c; sem C | def@0x278064;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgameconsoleexecute` | modulo_funcao | M+0x94260; S=0x102015fc; sem C | def@0x27807b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgameconsoleprint` | modulo_funcao | M+0x94060; S=0x102013fc; sem C | def@0x278094;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgameevent` | modulo_funcao | M+0x70820; S=0x101ddbbc; sem C | def@0x2780ab;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgameonchangenick` | modulo_funcao | M+0x70a00; S=0x101ddd9c; sem C | def@0x2780bb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgameonkick` | modulo_funcao | M+0x70b50; S=0x101ddeec; sem C | def@0x2780d2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgameonplayers` | modulo_funcao | M+0x70ab0; S=0x101dde4c; sem C | def@0x2780e3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgamesetfps` | modulo_funcao | M+0x2b10; S=0x1016feac; sem C | def@0x2780f7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgamewonwndevent` | modulo_funcao | M+0xdb8e0; S=0x10248c7c; sem C | def@0x278108;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_banhelp` | modulo_funcao | M+0x96200; S=0x1020359c; sem C | def@0x27811e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_creategamehelp` | modulo_funcao | M+0x96000; S=0x1020339c; sem C | def@0x27812f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_disconnecthelp` | modulo_funcao | M+0x960c0; S=0x1020345c; sem C | def@0x278147;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_exechelp` | modulo_funcao | M+0x96140; S=0x102034dc; sem C | def@0x27815f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_joingamehelp` | modulo_funcao | M+0x96040; S=0x102033dc; sem C | def@0x278171;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_kickhelp` | modulo_funcao | M+0x961c0; S=0x1020355c; sem C | def@0x278187;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_namehelp` | modulo_funcao | M+0x96100; S=0x1020349c; sem C | def@0x278199;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_playershelp` | modulo_funcao | M+0x96180; S=0x1020351c; sem C | def@0x2781ab;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgc_quithelp` | modulo_funcao | M+0x96080; S=0x1020341c; sem C | def@0x2781c0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgchannelpan` | modulo_funcao | M+0x1e520; S=0x1018b8bc; sem C | def@0x2781d2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgchannelpitch` | modulo_funcao | M+0x1e340; S=0x1018b6dc; sem C | def@0x2781e4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgchannelplaying` | modulo_funcao | M+0x1e6a0; S=0x1018ba3c; sem C | def@0x2781f8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgchannelpriority` | modulo_funcao | M+0x1e5f0; S=0x1018b98c; sem C | def@0x27820e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgchannelrelpitch` | modulo_funcao | M+0x1e420; S=0x1018b7bc; sem C | def@0x278225;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgchannelvolume` | modulo_funcao | M+0x1e1d0; S=0x1018b56c; sem C | def@0x27823c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgenmasehandshake` | modulo_funcao | M+0xd4010; S=0x102413ac; sem C | def@0x278251;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgenmasehandshakebyfile` | modulo_funcao | M+0xd44c0; S=0x1024185c; sem C | def@0x278268;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgenmaselogin` | modulo_funcao | M+0xd4720; S=0x10241abc; sem C | def@0x278285;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentitygetfield` | modulo_funcao | M+0x16d70; S=0x1018410c; sem C | def@0x278298;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentitygetfields` | modulo_funcao | M+0x16d10; S=0x101840ac; sem C | def@0x2782ae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentitygetfieldvalue` | modulo_funcao | M+0x16ea0; S=0x1018423c; sem C | def@0x2782c5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentitynextfield` | modulo_funcao | M+0x16d40; S=0x101840dc; sem C | def@0x2782e0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentityserialize` | modulo_funcao | M+0x1ae40; S=0x101881dc; sem C | def@0x2782f7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentityserializepointer` | modulo_funcao | M+0x1ab10; S=0x10187eac; sem C | def@0x27830e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentitysetparent` | modulo_funcao | M+0x16aa0; S=0x10183e3c; sem C | def@0x27832c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentitysettime` | modulo_funcao | M+0x15fb0; S=0x1018334c; sem C | def@0x278343;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentityspheretest` | modulo_funcao | M+0x175f0; S=0x1018498c; sem C | def@0x278358;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentityunserialize` | modulo_funcao | M+0x1afb0; S=0x1018834c; sem C | def@0x278370;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgentityunserializepointer` | modulo_funcao | M+0x1ab90; S=0x10187f2c; sem C | def@0x278389;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetavatarbyentity` | modulo_funcao | M+0xae340; S=0x1021b6dc; sem C | def@0x2783a9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetavatarbypelvis` | modulo_funcao | M+0xae260; S=0x1021b5fc; sem C | def@0x2783c1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetavatarbypos` | modulo_funcao | M+0xae420; S=0x1021b7bc; sem C | def@0x2783d9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetavatarmodel` | modulo_funcao | M+0xad320; S=0x1021a6bc; sem C | def@0x2783ee;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetavgfps` | modulo_funcao | M+0x2a90; S=0x1016fe2c; sem C | def@0x278403;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetbitstreambank` | modulo_funcao | M+0x20c20; S=0x1018dfbc; sem C | def@0x278413;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetbitstreamsize` | modulo_funcao | M+0x20b80; S=0x1018df1c; sem C | def@0x27842a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetbitstreamtrail` | modulo_funcao | M+0x20be0; S=0x1018df7c; sem C | def@0x278441;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetblue` | modulo_funcao | M+0xc080; S=0x1017941c; sem C | def@0x278459;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetbrushtexture` | runtime_handler | 0x1000b760; [wave17/cas-1000b760.md](wave17/cas-1000b760.md) | 1001aca0.c:47;string@0x1010f744;E03 | — |
| `_fgetbspheregentity` | modulo_funcao | M+0x17b60; S=0x10184efc; sem C | def@0x278467;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetchild` | runtime_handler | 0x10014e90; sem C/tradução exata | 1001aca0.c:221;string@0x1010e1bc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgetcurfps` | modulo_funcao | M+0x2ad0; S=0x1016fe6c; sem C | def@0x27847f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetgreen` | modulo_funcao | M+0xc050; S=0x101793ec; sem C | def@0x27848f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetkey` | runtime_handler | 0x10022d30; sem C/tradução exata | 10023580.c:7;string@0x101101a4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgetkeyex` | modulo_funcao | M+0x1d30; S=0x1016f0cc; sem C | def@0x27849e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetkeyex2` | modulo_funcao | M+0x2070; S=0x1016f40c; sem C | def@0x2784ad;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetmaseemail` | modulo_funcao | M+0xd50b0; S=0x1024244c; sem C | def@0x2784bd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetmasepack` | modulo_funcao | M+0xd4d40; S=0x102420dc; sem C | def@0x2784d0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetmasepackopen` | modulo_funcao | M+0xd4e70; S=0x1024220c; sem C | def@0x2784e2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetmatelement` | runtime_handler | 0x10016b80; sem C/tradução exata | 1001aca0.c:171;string@0x1010e890;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgetparent` | runtime_handler | 0x10017bb0; sem C/tradução exata | 1001aca0.c:185;string@0x1010e6f0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgetparsedstring` | modulo_funcao | M+0xf650; S=0x1017c9ec; sem C | def@0x2784f8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetparsedstringcount` | modulo_funcao | M+0xf620; S=0x1017c9bc; sem C | def@0x27850e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetphrase` | modulo_funcao | M+0x646b0; S=0x101d1a4c; sem C | def@0x278529;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetred` | modulo_funcao | M+0xc020; S=0x101793bc; sem C | def@0x278539;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetrelativepath` | modulo_funcao | M+0xf6a0; S=0x1017ca3c; sem C | def@0x278546;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetseqfilename` | modulo_funcao | M+0x89d0; S=0x10175d6c; sem C | def@0x27855c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetsurface` | runtime_handler | 0x1000e1e0; sem C/tradução exata | 1001aca0.c:73;string@0x1010f460;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgetsurfacebrush` | runtime_handler | 0x1000e5e0; [wave56/cas-1000e5e0.md](wave56/cas-1000e5e0.md) | 1001aca0.c:75;string@0x1010f428;E03 | — |
| `_fgettexcolor` | modulo_funcao | M+0xa470; S=0x1017780c; sem C | def@0x278571;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgettime` | modulo_funcao | M+0x5f170; S=0x101cc50c; sem C | def@0x278583;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgettrianglearea` | modulo_funcao | M+0x3e3d0; S=0x101ab76c; sem C | def@0x278591;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgettrianglenormal` | modulo_funcao | M+0x3e5a0; S=0x101ab93c; sem C | def@0x2785a7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgetuniqueplayername` | modulo_funcao | M+0x932f0; S=0x1020068c; sem C | def@0x2785bf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgfxdrivername` | runtime_handler | 0x10023940; sem C/tradução exata | 10029e60.c:6;string@0x10110e28;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgfxmode3dexists` | runtime_handler | 0x10023f30; sem C/tradução exata | 10029e60.c:17;string@0x10110d38;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fglruntimeerror` | modulo_funcao | M+0x78d0; S=0x10174c6c; sem C | def@0x2785d9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwbeginchunk` | modulo_funcao | M+0x10750; S=0x1017daec; sem C | def@0x2785ee;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwchunksize` | modulo_funcao | M+0x10540; S=0x1017d8dc; sem C | def@0x278602;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwcreateface` | modulo_funcao | M+0x14a20; S=0x10181dbc; sem C | def@0x278615;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwendchunk` | modulo_funcao | M+0x10830; S=0x1017dbcc; sem C | def@0x278629;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwexitchunk` | modulo_funcao | M+0x104f0; S=0x1017d88c; sem C | def@0x27863b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglworldfreeentity` | modulo_funcao | M+0x11550; S=0x1017e8ec; sem C | def@0x27864e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglworldgetgentities` | modulo_funcao | M+0x16cb0; S=0x1018404c; sem C | def@0x278666;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglworldnextgentity` | modulo_funcao | M+0x16ce0; S=0x1018407c; sem C | def@0x278680;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglworldreset` | modulo_funcao | M+0x10da0; S=0x1017e13c; sem C | def@0x278699;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglworldskyboxanim` | modulo_funcao | M+0x117f0; S=0x1017eb8c; sem C | def@0x2786ac;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglworldupdate` | modulo_funcao | M+0x17000; S=0x1018439c; sem C | def@0x2786c4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwreadbyte` | modulo_funcao | M+0x10230; S=0x1017d5cc; sem C | def@0x2786d8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwreadchunk` | modulo_funcao | M+0x103c0; S=0x1017d75c; sem C | def@0x2786ea;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwreadfloat` | modulo_funcao | M+0x102b0; S=0x1017d64c; sem C | def@0x2786fd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwreadint` | modulo_funcao | M+0x10270; S=0x1017d60c; sem C | def@0x278710;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwreadstring` | modulo_funcao | M+0x102f0; S=0x1017d68c; sem C | def@0x278721;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwsetfile` | modulo_funcao | M+0x10200; S=0x1017d59c; sem C | def@0x278735;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwwritebyte` | modulo_funcao | M+0x105a0; S=0x1017d93c; sem C | def@0x278746;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwwritefloat` | modulo_funcao | M+0x10620; S=0x1017d9bc; sem C | def@0x278759;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwwriteint` | modulo_funcao | M+0x105e0; S=0x1017d97c; sem C | def@0x27876d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fglwwritestring` | modulo_funcao | M+0x10660; S=0x1017d9fc; sem C | def@0x27877f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgmusicvolume` | modulo_funcao | M+0x1dfc0; S=0x1018b35c; sem C | def@0x278794;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgrabimage` | runtime_handler | 0x10026f00; sem C/tradução exata | 10029e60.c:82;string@0x101106d4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgraphics` | runtime_handler | 0x10024ed0; sem C/tradução exata | 10029e60.c:20;string@0x10110cf4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgraphics3d` | runtime_handler | 0x10025110; [wave11/cas-10025110.md](wave11/cas-10025110.md) | 10029e60.c:21;string@0x10110ccc;E03 | — |
| `_fgraphicsheight` | runtime_handler | 0x10025b10; sem C/tradução exata | 10029e60.c:34;string@0x10110bc8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgraphicswidth` | runtime_handler | 0x10025b00; sem C/tradução exata | 10029e60.c:33;string@0x10110bd8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fgriddistance` | modulo_funcao | M+0x448b0; S=0x101b1c4c; sem C | def@0x2787a7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridmapfindfreeneigh` | modulo_funcao | M+0x45860; S=0x101b2bfc; sem C | def@0x2787ba;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridmapread` | modulo_funcao | M+0x45530; S=0x101b28cc; sem C | def@0x2787d5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridmapwalkable` | modulo_funcao | M+0x45b80; S=0x101b2f1c; sem C | def@0x2787e7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridmapwalkablefast` | modulo_funcao | M+0x455e0; S=0x101b297c; sem C | def@0x2787fd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridmapwrite` | modulo_funcao | M+0x45580; S=0x101b291c; sem C | def@0x278817;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridpathaddwaypoint` | modulo_funcao | M+0x47e20; S=0x101b51bc; sem C | def@0x27882a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridpathappendwaypoint` | modulo_funcao | M+0x47f70; S=0x101b530c; sem C | def@0x278844;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridpathclamp` | modulo_funcao | M+0x482a0; S=0x101b563c; sem C | def@0x278861;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridpathpointonpath` | modulo_funcao | M+0x483e0; S=0x101b577c; sem C | def@0x278875;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridpathtransform` | modulo_funcao | M+0x48140; S=0x101b54dc; sem C | def@0x27888f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridxformcrop` | modulo_funcao | M+0x44a70; S=0x101b1e0c; sem C | def@0x2788a7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgridxformtransformpoint` | modulo_funcao | M+0x44440; S=0x101b17dc; sem C | def@0x2788bb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgsoundgroupoff` | modulo_funcao | M+0x1d300; S=0x1018a69c; sem C | def@0x2788d9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgsoundgroupon` | modulo_funcao | M+0x1d460; S=0x1018a7fc; sem C | def@0x2788ee;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fgsoundgroupvolume` | modulo_funcao | M+0x1d110; S=0x1018a4ac; sem C | def@0x278902;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguicreatetimer` | modulo_funcao | M+0x27850; S=0x10194bec; sem C | def@0x27891a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguidraw` | modulo_funcao | M+0x27360; S=0x101946fc; sem C | def@0x27892f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguifocusedwindow` | modulo_funcao | M+0x24c50; S=0x10191fec; sem C | def@0x27893d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguifreetimer` | modulo_funcao | M+0x27a60; S=0x10194dfc; sem C | def@0x278954;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguigetalignmentx` | modulo_funcao | M+0x26690; S=0x10193a2c; sem C | def@0x278967;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguigetalignmenty` | modulo_funcao | M+0x26730; S=0x10193acc; sem C | def@0x27897e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguigetdefaultskin` | modulo_funcao | M+0x274b0; S=0x1019484c; sem C | def@0x278995;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguihidepointer` | modulo_funcao | M+0x248b0; S=0x10191c4c; sem C | def@0x2789ad;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguiloadpointer` | modulo_funcao | M+0x24ab0; S=0x10191e4c; sem C | def@0x2789c2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguimeasurestring` | modulo_funcao | M+0x25790; S=0x10192b2c; sem C | def@0x2789d7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguimouseoverwindow` | modulo_funcao | M+0x24c80; S=0x1019201c; sem C | def@0x2789ee;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguipopevent` | modulo_funcao | M+0x27790; S=0x10194b2c; sem C | def@0x278a07;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguiprinttext` | modulo_funcao | M+0x24ed0; S=0x1019226c; sem C | def@0x278a19;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguipushevent` | modulo_funcao | M+0x27670; S=0x10194a0c; sem C | def@0x278a2c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguiresize` | modulo_funcao | M+0x24910; S=0x10191cac; sem C | def@0x278a3f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguirootwindow` | modulo_funcao | M+0x24c20; S=0x10191fbc; sem C | def@0x278a4f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguiscaleimage` | modulo_funcao | M+0x24970; S=0x10191d0c; sem C | def@0x278a63;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguisetfont` | modulo_funcao | M+0x24e60; S=0x101921fc; sem C | def@0x278a77;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguisetpointer` | modulo_funcao | M+0x24bb0; S=0x10191f4c; sem C | def@0x278a88;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguisetupfont` | modulo_funcao | M+0x24d50; S=0x101920ec; sem C | def@0x278a9c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguishowpointer` | modulo_funcao | M+0x248e0; S=0x10191c7c; sem C | def@0x278aaf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguisoundsevent` | modulo_funcao | M+0x6bcf0; S=0x101d908c; sem C | def@0x278ac4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguistringheight` | modulo_funcao | M+0x25da0; S=0x1019313c; sem C | def@0x278ad9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguistringwidth` | modulo_funcao | M+0x25d70; S=0x1019310c; sem C | def@0x278aef;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguitimerdisable` | modulo_funcao | M+0x27930; S=0x10194ccc; sem C | def@0x278b04;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguitimerenable` | modulo_funcao | M+0x27960; S=0x10194cfc; sem C | def@0x278b1a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguitimerexpired` | modulo_funcao | M+0x27990; S=0x10194d2c; sem C | def@0x278b2f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguitimerreset` | modulo_funcao | M+0x27a10; S=0x10194dac; sem C | def@0x278b45;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguitooltipsetup` | modulo_funcao | M+0x24cb0; S=0x1019204c; sem C | def@0x278b59;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguiupdate` | modulo_funcao | M+0x267d0; S=0x10193b6c; sem C | def@0x278b6f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fguiwraptext` | modulo_funcao | M+0x25dd0; S=0x1019316c; sem C | def@0x278b7f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhaltgchannel` | modulo_funcao | M+0x1c9b0; S=0x10189d4c; sem C | def@0x278b91;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhandleimage` | runtime_handler | 0x100279b0; sem C/tradução exata | 10029e60.c:91;string@0x10110578;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fhandlesprite` | runtime_handler | 0x10012100; sem C/tradução exata | 1001aca0.c:140;string@0x1010ece0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fhex` | runtime_handler | 0x100382c0; sem C/tradução exata | 10038600.c:19;string@0x101116b8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fhidecensorarea` | modulo_funcao | M+0x823e0; S=0x101ef77c; sem C | def@0x278ba4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhideentity` | runtime_handler | 0x10014ad0; sem C/tradução exata | 1001aca0.c:232;string@0x1010e074;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fhideentityut` | modulo_funcao | M+0x1b870; S=0x10188c0c; sem C | def@0x278bb9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhideloadwindow` | modulo_funcao | M+0x96610; S=0x102039ac; sem C | def@0x278bcc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhostip` | runtime_handler | 0x10031bd0; sem C/tradução exata | 10033540.c:7;string@0x10111470;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fhsvtorgb` | modulo_funcao | M+0xc0b0; S=0x1017944c; sem C | def@0x278be1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudcopysprite` | modulo_funcao | M+0x4f0f0; S=0x101bc48c; sem C | def@0x278bf0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudcreatesprite` | modulo_funcao | M+0x4ee90; S=0x101bc22c; sem C | def@0x278c04;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudfreesprite` | modulo_funcao | M+0x4f150; S=0x101bc4ec; sem C | def@0x278c1a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudhandlesprite` | modulo_funcao | M+0x4e840; S=0x101bbbdc; sem C | def@0x278c2e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudhidesprite` | modulo_funcao | M+0x4e670; S=0x101bba0c; sem C | def@0x278c44;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudloadsprite` | modulo_funcao | M+0x4eb00; S=0x101bbe9c; sem C | def@0x278c58;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudpositionsprite` | modulo_funcao | M+0x4e750; S=0x101bbaec; sem C | def@0x278c6c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudresizesprite` | modulo_funcao | M+0x4e080; S=0x101bb41c; sem C | def@0x278c84;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudrotatesprite` | modulo_funcao | M+0x4e590; S=0x101bb92c; sem C | def@0x278c9a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudscalesprite` | modulo_funcao | M+0x4e130; S=0x101bb4cc; sem C | def@0x278cb0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudshowsprite` | modulo_funcao | M+0x4e6a0; S=0x101bba3c; sem C | def@0x278cc5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspritealpha` | modulo_funcao | M+0x4e6d0; S=0x101bba6c; sem C | def@0x278cd9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspritecolor` | modulo_funcao | M+0x4e710; S=0x101bbaac; sem C | def@0x278cee;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspriteheight` | modulo_funcao | M+0x4e460; S=0x101bb7fc; sem C | def@0x278d03;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspriteorder` | modulo_funcao | M+0x4e630; S=0x101bb9cc; sem C | def@0x278d19;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspritewidth` | modulo_funcao | M+0x4e340; S=0x101bb6dc; sem C | def@0x278d2e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspritexhandle` | modulo_funcao | M+0x4ea30; S=0x101bbdcc; sem C | def@0x278d43;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudspriteyhandle` | modulo_funcao | M+0x4eaa0; S=0x101bbe3c; sem C | def@0x278d5a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fhudturnsprite` | modulo_funcao | M+0x4e5e0; S=0x101bb97c; sem C | def@0x278d71;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fimagebuffer` | runtime_handler | 0x10027060; sem C/tradução exata | 10029e60.c:83;string@0x101106b8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fimageheight` | runtime_handler | 0x10027c60; sem C/tradução exata | 10029e60.c:95;string@0x10110528;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fimagewidth` | runtime_handler | 0x10027b80; sem C/tradução exata | 10029e60.c:94;string@0x1011053c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_finfoclientaddquery` | modulo_funcao | M+0x5bcf0; S=0x101c908c; sem C | def@0x278d85;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientclosequery` | modulo_funcao | M+0x5c5a0; S=0x101c993c; sem C | def@0x278d9e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientfindserver` | modulo_funcao | M+0x5c980; S=0x101c9d1c; sem C | def@0x278db9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientmeasureping` | modulo_funcao | M+0x5c8e0; S=0x101c9c7c; sem C | def@0x278dd4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientqueryinternet` | modulo_funcao | M+0x5bc30; S=0x101c8fcc; sem C | def@0x278df0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientquerylan` | modulo_funcao | M+0x5bb10; S=0x101c8eac; sem C | def@0x278e0e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientsendquery` | modulo_funcao | M+0x5c810; S=0x101c9bac; sem C | def@0x278e27;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finfoclientsendquerylan` | modulo_funcao | M+0x5c6d0; S=0x101c9a6c; sem C | def@0x278e41;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fini_createkey` | modulo_funcao | M+0xdef0; S=0x1017b28c; sem C | def@0x278e5e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fini_createsection` | modulo_funcao | M+0xde10; S=0x1017b1ac; sem C | def@0x278e72;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fini_filetostring` | modulo_funcao | M+0xdc80; S=0x1017b01c; sem C | def@0x278e8a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitialize_duck_shot` | modulo_funcao | M+0x5fc80; S=0x101cd01c; sem C | def@0x278ea1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitialize_forca` | modulo_funcao | M+0x62e10; S=0x101d01ac; sem C | def@0x278ebc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitialize_guess` | modulo_funcao | M+0x65e50; S=0x101d31ec; sem C | def@0x278ed3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitialize_memoria` | modulo_funcao | M+0x674c0; S=0x101d485c; sem C | def@0x278eea;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitialize_puzzle` | modulo_funcao | M+0x68a20; S=0x101d5dbc; sem C | def@0x278f03;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitializeprova` | modulo_funcao | M+0x5d030; S=0x101ca3cc; sem C | def@0x278f1b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finitializesoundsys` | modulo_funcao | M+0x1ca70; S=0x10189e0c; sem C | def@0x278f31;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finstr` | runtime_handler | 0x10037960; [wave23/cas-10037960.md](wave23/cas-10037960.md) | 10038600.c:9;string@0x1011175c;E03 | — |
| `_finstrrev` | modulo_funcao | M+0xfb30; S=0x1017cecc; sem C | def@0x278f4a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fint_swapendian` | modulo_funcao | M+0x8b70; S=0x10175f0c; sem C | def@0x278f59;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacehide` | modulo_funcao | M+0xb5420; S=0x102227bc; sem C | def@0x278f6e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacemodifyneed` | modulo_funcao | M+0xb10e0; S=0x1021e47c; sem C | def@0x278f82;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacemodifyrelation` | modulo_funcao | M+0xb1130; S=0x1021e4cc; sem C | def@0x278f9c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacesettime` | modulo_funcao | M+0xb6b10; S=0x10223eac; sem C | def@0x278fba;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfaceshow` | modulo_funcao | M+0xb54c0; S=0x1022285c; sem C | def@0x278fd1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacewndevent` | modulo_funcao | M+0xb5660; S=0x102229fc; sem C | def@0x278fe5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacewndonclock` | modulo_funcao | M+0xb6a60; S=0x10223dfc; sem C | def@0x278ffd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_finterfacewndpopulaterelations` | modulo_funcao | M+0xb1290; S=0x1021e62c; sem C | def@0x279017;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fis_cd_inserted` | modulo_funcao | M+0x5ca50; S=0x101c9dec; sem C | def@0x27903b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fisentuntween` | modulo_funcao | M+0x1bc60; S=0x10188ffc; sem C | def@0x279050;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fjoingame` | modulo_funcao | M+0x704a0; S=0x101dd83c; sem C | def@0x279063;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fjoinwindowevent` | modulo_funcao | M+0xcacd0; S=0x1023806c; sem C | def@0x279072;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fkeydown` | runtime_handler | 0x10022cf0; sem C/tradução exata | 10023580.c:5;string@0x101101b8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fkeydownex` | modulo_funcao | M+0x1cf0; S=0x1016f08c; sem C | def@0x279088;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fkeyframeserializepointer` | modulo_funcao | M+0x1ac00; S=0x10187f9c; sem C | def@0x279098;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fkeyframeunserializepointer` | modulo_funcao | M+0x1acf0; S=0x1018808c; sem C | def@0x2790b7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fkeyhit` | runtime_handler | 0x10022d10; sem C/tradução exata | 10023580.c:6;string@0x101101ac;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fkeyhitex` | modulo_funcao | M+0x1c80; S=0x1016f01c; sem C | def@0x2790d8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fkeyupex` | modulo_funcao | M+0x1c10; S=0x1016efac; sem C | def@0x2790e7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flanwindowevent` | modulo_funcao | M+0xc5f10; S=0x102332ac; sem C | def@0x2790f5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fleft` | runtime_handler | 0x10037690; sem C/tradução exata | 10038600.c:6;string@0x101117a4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_flen` | runtime_handler | 0x10038490; [wave229/cas-10038490.md](wave229/cas-10038490.md) | 10038600.c:18;string@0x101116c4;E03 | — |
| `_flightcolor` | runtime_handler | 0x10011620; sem C/tradução exata | 1001aca0.c:132;string@0x1010edec;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_flightconeangles` | runtime_handler | 0x10011800; sem C/tradução exata | 1001aca0.c:134;string@0x1010eda4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_flightmapmesh` | modulo_funcao | M+0x37580; S=0x101a491c; sem C | def@0x27910a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flightmapparams` | modulo_funcao | M+0x36720; S=0x101a3abc; sem C | def@0x27911d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flightmapterrain` | modulo_funcao | M+0x38990; S=0x101a5d2c; sem C | def@0x279132;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flightrange` | runtime_handler | 0x10011720; sem C/tradução exata | 1001aca0.c:133;string@0x1010edd4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fline` | runtime_handler | 0x10025d00; sem C/tradução exata | 10029e60.c:61;string@0x10110934;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_flinepick` | runtime_handler | 0x10010a00; sem C/tradução exata | 1001aca0.c:119;string@0x1010eedc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_flist_addindex` | modulo_funcao | M+0x4cb50; S=0x101b9eec; sem C | def@0x279148;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_changekey` | modulo_funcao | M+0x4c3f0; S=0x101b978c; sem C | def@0x27915c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_clear` | modulo_funcao | M+0x4a190; S=0x101b752c; sem C | def@0x279171;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_debugdump` | modulo_funcao | M+0x4b910; S=0x101b8cac; sem C | def@0x279182;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_delete` | modulo_funcao | M+0x4c510; S=0x101b98ac; sem C | def@0x279197;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_delindex` | modulo_funcao | M+0x4cec0; S=0x101ba25c; sem C | def@0x2791a9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_findkey` | modulo_funcao | M+0x4b5f0; S=0x101b898c; sem C | def@0x2791bd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_get` | modulo_funcao | M+0x4b400; S=0x101b879c; sem C | def@0x2791d0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_getback` | modulo_funcao | M+0x4b0b0; S=0x101b844c; sem C | def@0x2791df;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_getbykey` | modulo_funcao | M+0x4b4e0; S=0x101b887c; sem C | def@0x2791f2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_getfront` | modulo_funcao | M+0x4ad60; S=0x101b80fc; sem C | def@0x279206;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_hashstring` | modulo_funcao | M+0x4cf80; S=0x101ba31c; sem C | def@0x27921a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_insertafter` | modulo_funcao | M+0x4aac0; S=0x101b7e5c; sem C | def@0x279230;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_insertbefore` | modulo_funcao | M+0x4a7d0; S=0x101b7b6c; sem C | def@0x279247;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_iterateend` | modulo_funcao | M+0x4cad0; S=0x101b9e6c; sem C | def@0x27925f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_iteratenext` | modulo_funcao | M+0x4c9a0; S=0x101b9d3c; sem C | def@0x279275;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_iteratestart` | modulo_funcao | M+0x4c880; S=0x101b9c1c; sem C | def@0x27928c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_key` | modulo_funcao | M+0x4c300; S=0x101b969c; sem C | def@0x2792a4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_popback` | modulo_funcao | M+0x4b1a0; S=0x101b853c; sem C | def@0x2792b3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_popfront` | modulo_funcao | M+0x4ae50; S=0x101b81ec; sem C | def@0x2792c6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_pushback` | modulo_funcao | M+0x4a560; S=0x101b78fc; sem C | def@0x2792da;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_pushfront` | modulo_funcao | M+0x4a2f0; S=0x101b768c; sem C | def@0x2792ee;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flist_usedmemory` | modulo_funcao | M+0x4c7a0; S=0x101b9b3c; sem C | def@0x279303;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmblurimage` | modulo_funcao | M+0x3e060; S=0x101ab3fc; sem C | def@0x279319;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmentityvisible` | modulo_funcao | M+0x36660; S=0x101a39fc; sem C | def@0x27932b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmexample` | modulo_funcao | M+0x408d0; S=0x101adc6c; sem C | def@0x279341;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmimagealike` | modulo_funcao | M+0x3aab0; S=0x101a7e4c; sem C | def@0x279351;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmimagemeasurecontrast` | modulo_funcao | M+0x3ad10; S=0x101a80ac; sem C | def@0x279364;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmlightprocess` | modulo_funcao | M+0x3db20; S=0x101aaebc; sem C | def@0x279381;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmlightsurface` | modulo_funcao | M+0x3c2b0; S=0x101a964c; sem C | def@0x279396;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmpacker_fittexsize` | modulo_funcao | M+0x3a180; S=0x101a751c; sem C | def@0x2793ab;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmpacker_insert` | modulo_funcao | M+0x3a3f0; S=0x101a778c; sem C | def@0x2793c5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmpacker_pack` | modulo_funcao | M+0x39a50; S=0x101a6dec; sem C | def@0x2793db;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flmsetupsurface` | modulo_funcao | M+0x3af90; S=0x101a832c; sem C | def@0x2793ef;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fload3dsound` | runtime_handler | 0x10022840; sem C/tradução exata | 100228a0.c:21;string@0x1010fdc4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_floadanimimage` | runtime_handler | 0x100267f0; [wave21/cas-100267f0.md](wave21/cas-100267f0.md) | 10029e60.c:79;string@0x10110724;E03 | — |
| `_floadanimimageex` | modulo_funcao | M+0x23220; S=0x101905bc; sem C | def@0x279404;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadanimmesh` | runtime_handler | 0x1000c230; sem C/tradução exata | 1001aca0.c:51;string@0x1010f6e4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_floadanimmesh2` | modulo_funcao | M+0xc4d0; S=0x1017986c; sem C | def@0x27941a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadanimtexture` | runtime_handler | 0x1000a230; sem C/tradução exata | 1001aca0.c:25;string@0x1010f9f4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_floadavatardata` | modulo_funcao | M+0xab170; S=0x1021850c; sem C | def@0x27942e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadbinarydatafile` | modulo_funcao | M+0x42010; S=0x101af3ac; sem C | def@0x279443;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadbrush` | runtime_handler | 0x1000b100; sem C/tradução exata | 1001aca0.c:41;string@0x1010f7f8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_floaddatafile` | modulo_funcao | M+0x41980; S=0x101aed1c; sem C | def@0x27945c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadfont` | runtime_handler | 0x10025ef0; sem C/tradução exata | 10029e60.c:64;string@0x10110880;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_floadgame` | modulo_funcao | M+0x72130; S=0x101df4cc; sem C | def@0x27946f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadglm` | modulo_funcao | M+0x3960; S=0x10170cfc; sem C | def@0x27947e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadglworld` | modulo_funcao | M+0x108f0; S=0x1017dc8c; sem C | def@0x27948c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadgridmapfromimage` | modulo_funcao | M+0x44d20; S=0x101b20bc; sem C | def@0x27949e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadgridmapfromraw` | modulo_funcao | M+0x44b00; S=0x101b1e9c; sem C | def@0x2794b9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadgsound` | modulo_funcao | M+0x1d520; S=0x1018a8bc; sem C | def@0x2794d2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadimage` | runtime_handler | 0x10026210; [wave40/cas-10026210.md](wave40/cas-10026210.md) | 10029e60.c:76;string@0x10110794;E03 | — |
| `_floadimageex` | modulo_funcao | M+0x22dc0; S=0x1019015c; sem C | def@0x2794e3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadlanguagefile` | modulo_funcao | M+0x1c260; S=0x101895fc; sem C | def@0x2794f5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadlightmap` | modulo_funcao | M+0x371d0; S=0x101a456c; sem C | def@0x27950c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadloddata` | modulo_funcao | M+0x4f180; S=0x101bc51c; sem C | def@0x27951f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadluvs` | modulo_funcao | M+0x3eb00; S=0x101abe9c; sem C | def@0x279531;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadmesh` | runtime_handler | 0x1000bc70; [wave22/cas-1000bc70.md](wave22/cas-1000bc70.md) | 1001aca0.c:50;string@0x1010f700;E03 | — |
| `_floadmesh2` | modulo_funcao | M+0xc380; S=0x1017971c; sem C | def@0x279540;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadpass` | modulo_funcao | M+0xd56b0; S=0x10242a4c; sem C | def@0x279550;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadpopmenuparams` | modulo_funcao | M+0xba710; S=0x10227aac; sem C | def@0x27955f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadpvs` | modulo_funcao | M+0x19650; S=0x101869ec; sem C | def@0x279577;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadskybox` | modulo_funcao | M+0x7c70; S=0x1017500c; sem C | def@0x279585;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadsound` | runtime_handler | 0x100223a0; sem C/tradução exata | 100228a0.c:5;string@0x1010ff38;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_floadsprite` | runtime_handler | 0x10011cb0; [wave22/cas-10011cb0.md](wave22/cas-10011cb0.md) | 1001aca0.c:137;string@0x1010ed48;E03 | — |
| `_floadterrain` | runtime_handler | 0x100132b0; [wave18/cas-100132b0.md](wave18/cas-100132b0.md) | 1001aca0.c:153;string@0x1010eb30;E03 | — |
| `_floadterrainlightmap` | modulo_funcao | M+0x373a0; S=0x101a473c; sem C | def@0x279596;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floadtexture` | runtime_handler | 0x1000a070; sem C/tradução exata | 1001aca0.c:24;string@0x1010fa2c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_floadworldparams` | modulo_funcao | M+0xb7560; S=0x102248fc; sem C | def@0x2795b0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbydone` | modulo_funcao | M+0xa0560; S=0x1020d8fc; sem C | def@0x2795c6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbydraw` | modulo_funcao | M+0x9d910; S=0x1020acac; sem C | def@0x2795d6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyevent` | modulo_funcao | M+0x9d9a0; S=0x1020ad3c; sem C | def@0x2795e6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyfocusmodel` | modulo_funcao | M+0x9d1a0; S=0x1020a53c; sem C | def@0x2795f7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonchange` | modulo_funcao | M+0x9ea30; S=0x1020bdcc; sem C | def@0x27960d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonchangenick` | modulo_funcao | M+0x9ede0; S=0x1020c17c; sem C | def@0x279621;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonchat` | modulo_funcao | M+0x9f840; S=0x1020cbdc; sem C | def@0x279639;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonjoin` | modulo_funcao | M+0x9efb0; S=0x1020c34c; sem C | def@0x27964b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonquit` | modulo_funcao | M+0x9f220; S=0x1020c5bc; sem C | def@0x27965d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonready` | modulo_funcao | M+0xa0960; S=0x1020dcfc; sem C | def@0x27966f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyonselmodel` | modulo_funcao | M+0x9fc30; S=0x1020cfcc; sem C | def@0x279682;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyselmodel` | modulo_funcao | M+0xa0290; S=0x1020d62c; sem C | def@0x279698;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbysysmsg` | modulo_funcao | M+0x9f670; S=0x1020ca0c; sem C | def@0x2796ac;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flobbyupdate` | modulo_funcao | M+0x9d490; S=0x1020a82c; sem C | def@0x2796be;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flockbuffer` | runtime_handler | 0x10025750; [wave155/cas-10025750.md](wave155/cas-10025750.md) | 10029e60.c:40;string@0x10110b48;E03 | — |
| `_flodexample` | modulo_funcao | M+0x4fc30; S=0x101bcfcc; sem C | def@0x2796d0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flogprint` | modulo_funcao | M+0x22ae0; S=0x1018fe7c; sem C | def@0x2796e1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_flogsetreportmask` | modulo_funcao | M+0x22ab0; S=0x1018fe4c; sem C | def@0x2796f0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floopgsound` | modulo_funcao | M+0x1dae0; S=0x1018ae7c; sem C | def@0x279707;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_floopsound` | runtime_handler | 0x10022490; sem C/tradução exata | 100228a0.c:7;string@0x1010ff18;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_flower` | runtime_handler | 0x10037d00; sem C/tradução exata | 10038600.c:12;string@0x10111720;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmainwindowevent` | modulo_funcao | M+0xbe2e0; S=0x1022b67c; sem C | def@0x279718;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmakedword` | modulo_funcao | M+0x27c00; S=0x10194f9c; sem C | def@0x27972e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmakeguid8` | modulo_funcao | M+0x1b170; S=0x1018850c; sem C | def@0x27973e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmakeword` | modulo_funcao | M+0x27b60; S=0x10194efc; sem C | def@0x27974e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_clientcommand` | modulo_funcao | M+0x57b60; S=0x101c4efc; sem C | def@0x27975d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_clientserver_common` | modulo_funcao | M+0x56c90; S=0x101c402c; sem C | def@0x279776;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_connect` | modulo_funcao | M+0x553d0; S=0x101c276c; sem C | def@0x279795;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_connectasclient` | modulo_funcao | M+0x56740; S=0x101c3adc; sem C | def@0x2797a8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_connectasserver` | modulo_funcao | M+0x56500; S=0x101c389c; sem C | def@0x2797c3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_disconnect` | modulo_funcao | M+0x55eb0; S=0x101c324c; sem C | def@0x2797de;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_int_readheader` | modulo_funcao | M+0x58380; S=0x101c571c; sem C | def@0x2797f4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_int_readstring` | modulo_funcao | M+0x581f0; S=0x101c558c; sem C | def@0x27980e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_int_sendint` | modulo_funcao | M+0x57fb0; S=0x101c534c; sem C | def@0x279828;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_int_sendstr` | modulo_funcao | M+0x58110; S=0x101c54ac; sem C | def@0x27983f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_int_updatefile` | modulo_funcao | M+0x58490; S=0x101c582c; sem C | def@0x279856;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_int_writestr` | modulo_funcao | M+0x58040; S=0x101c53dc; sem C | def@0x279870;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_register` | modulo_funcao | M+0x55f90; S=0x101c332c; sem C | def@0x279888;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_requestpassword` | modulo_funcao | M+0x568e0; S=0x101c3c7c; sem C | def@0x27989c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_servercommand` | modulo_funcao | M+0x56fc0; S=0x101c435c; sem C | def@0x2798b7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_serverlistcreate` | modulo_funcao | M+0x57450; S=0x101c47ec; sem C | def@0x2798d0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_serverlistfree` | modulo_funcao | M+0x57af0; S=0x101c4e8c; sem C | def@0x2798ec;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_serverlistprepare` | modulo_funcao | M+0x575f0; S=0x101c498c; sem C | def@0x279906;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_serverlistupdate` | modulo_funcao | M+0x57730; S=0x101c4acc; sem C | def@0x279923;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmase_serverresetcdkey` | modulo_funcao | M+0x572a0; S=0x101c463c; sem C | def@0x27993f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmaskimage` | runtime_handler | 0x100278d0; sem C/tradução exata | 10029e60.c:90;string@0x10110590;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmd5` | modulo_funcao | M+0x59a60; S=0x101c6dfc; sem C | def@0x27995b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_f` | modulo_funcao | M+0x5b1f0; S=0x101c858c; sem C | def@0x279965;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_ff` | modulo_funcao | M+0x5b2e0; S=0x101c867c; sem C | def@0x279971;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_g` | modulo_funcao | M+0x5b230; S=0x101c85cc; sem C | def@0x27997e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_gg` | modulo_funcao | M+0x5b350; S=0x101c86ec; sem C | def@0x27998a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_h` | modulo_funcao | M+0x5b270; S=0x101c860c; sem C | def@0x279997;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_hh` | modulo_funcao | M+0x5b3c0; S=0x101c875c; sem C | def@0x2799a3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_i` | modulo_funcao | M+0x5b2a0; S=0x101c863c; sem C | def@0x2799b0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmd5_ii` | modulo_funcao | M+0x5b430; S=0x101c87cc; sem C | def@0x2799bc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmenu_videocard_charge` | modulo_funcao | M+0xd3880; S=0x10240c1c; sem C | def@0x2799c9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmeshdepth` | runtime_handler | 0x1000de80; sem C/tradução exata | 1001aca0.c:70;string@0x1010f4b4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmeshheight` | runtime_handler | 0x1000ddb0; sem C/tradução exata | 1001aca0.c:69;string@0x1010f4c4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmeshwidth` | runtime_handler | 0x1000dce0; sem C/tradução exata | 1001aca0.c:68;string@0x1010f4d8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmid` | runtime_handler | 0x10037a90; sem C/tradução exata | 10038600.c:10;string@0x10111740;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmillisecs` | runtime_handler | 0x100035f0; sem C/tradução exata | 10003a30.c:11;string@0x1010d67c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmousedown` | runtime_handler | 0x10022dd0; sem C/tradução exata | 10023580.c:10;string@0x10110178;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmousehit` | runtime_handler | 0x10022df0; sem C/tradução exata | 10023580.c:11;string@0x10110164;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmousex` | runtime_handler | 0x10022e80; sem C/tradução exata | 10023580.c:15;string@0x10110138;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmousexspeed` | runtime_handler | 0x10022ee0; sem C/tradução exata | 10023580.c:18;string@0x10110118;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmousey` | runtime_handler | 0x10022ea0; sem C/tradução exata | 10023580.c:16;string@0x10110130;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmouseyspeed` | runtime_handler | 0x10022f10; sem C/tradução exata | 10023580.c:19;string@0x10110108;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmousezspeed` | runtime_handler | 0x10022f40; sem C/tradução exata | 10023580.c:20;string@0x101100f8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmovecensorarea` | modulo_funcao | M+0x82260; S=0x101ef5fc; sem C | def@0x2799e5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmoveentity` | runtime_handler | 0x10018c70; sem C/tradução exata | 1001aca0.c:202;string@0x1010e484;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmovemouse` | runtime_handler | 0x10022f80; sem C/tradução exata | 10023580.c:22;string@0x101100dc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmovieheight` | runtime_handler | 0x100261d0; sem C/tradução exata | 10029e60.c:73;string@0x101107d0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmovieplaying` | runtime_handler | 0x100261e0; sem C/tradução exata | 10029e60.c:74;string@0x101107bc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmovieprepare` | modulo_funcao | M+0xa230; S=0x101775cc; sem C | def@0x2799fa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmovieshow` | modulo_funcao | M+0xa2a0; S=0x1017763c; sem C | def@0x279a0d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmoviewidth` | runtime_handler | 0x100261c0; sem C/tradução exata | 10029e60.c:72;string@0x101107e4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fmsg` | modulo_funcao | M+0x1c610; S=0x101899ac; sem C | def@0x279a1d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fmultiwindowevent` | modulo_funcao | M+0xc5550; S=0x102328ec; sem C | def@0x279a27;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnameentity` | runtime_handler | 0x10019dd0; sem C/tradução exata | 1001aca0.c:235;string@0x1010e034;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fnetconnectionclose` | modulo_funcao | M+0x1fcc0; S=0x1018d05c; sem C | def@0x279a3e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectionconnect` | modulo_funcao | M+0x20600; S=0x1018d99c; sem C | def@0x279a57;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectionflush` | modulo_funcao | M+0x1f7d0; S=0x1018cb6c; sem C | def@0x279a72;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectiongetip` | modulo_funcao | M+0x1efa0; S=0x1018c33c; sem C | def@0x279a8b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectiongetrcvdbank` | modulo_funcao | M+0x1fbe0; S=0x1018cf7c; sem C | def@0x279aa4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectiongetrcvdsize` | modulo_funcao | M+0x1fc50; S=0x1018cfec; sem C | def@0x279ac3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectionisonline` | modulo_funcao | M+0x20000; S=0x1018d39c; sem C | def@0x279ae2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectionreceive` | modulo_funcao | M+0x1fa10; S=0x1018cdac; sem C | def@0x279afe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectionsend` | modulo_funcao | M+0x20240; S=0x1018d5dc; sem C | def@0x279b19;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetconnectionupdate` | modulo_funcao | M+0x1efe0; S=0x1018c37c; sem C | def@0x279b31;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserveravgrecvspeed` | modulo_funcao | M+0x1e950; S=0x1018bcec; sem C | def@0x279b4b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserveravgsendspeed` | modulo_funcao | M+0x1e860; S=0x1018bbfc; sem C | def@0x279b67;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserverbanip` | modulo_funcao | M+0x206e0; S=0x1018da7c; sem C | def@0x279b83;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserverisipbanned` | modulo_funcao | M+0x20800; S=0x1018db9c; sem C | def@0x279b98;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserverremoveconnection` | modulo_funcao | M+0x1ecd0; S=0x1018c06c; sem C | def@0x279bb2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserverunbanip` | modulo_funcao | M+0x20770; S=0x1018db0c; sem C | def@0x279bd2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetserverupdate` | modulo_funcao | M+0x1ea40; S=0x1018bddc; sem C | def@0x279be9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnetwindowdelpacket` | modulo_funcao | M+0x20050; S=0x1018d3ec; sem C | def@0x279bff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fnextbit` | modulo_funcao | M+0x21e10; S=0x1018f1ac; sem C | def@0x279c18;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fopenbitstream` | modulo_funcao | M+0x20980; S=0x1018dd1c; sem C | def@0x279c26;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fopencddoor` | modulo_funcao | M+0x9bf0; S=0x10176f8c; sem C | def@0x279c3a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fopenfile` | runtime_handler | 0x1002f3b0; sem C/tradução exata | 1002fd20.c:5;string@0x10111200;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fopenmovie` | runtime_handler | 0x10026120; sem C/tradução exata | 10029e60.c:70;string@0x1011081c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fopenpopmenu` | modulo_funcao | M+0xbb1a0; S=0x1022853c; sem C | def@0x279c4b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fopentcpstream` | runtime_handler | 0x100327d0; sem C/tradução exata | 10033540.c:17;string@0x10111348;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_foptionswindowevent` | modulo_funcao | M+0xd1eb0; S=0x1023f24c; sem C | def@0x279c5d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_forigin` | runtime_handler | 0x10025b30; sem C/tradução exata | 10029e60.c:48;string@0x10110a28;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_foutbank` | modulo_funcao | M+0x54d60; S=0x101c20fc; sem C | def@0x279c76;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpaint_duck_shot` | modulo_funcao | M+0x62380; S=0x101cf71c; sem C | def@0x279c84;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpaintmesh` | runtime_handler | 0x1000d7e0; sem C/tradução exata | 1001aca0.c:64;string@0x1010f550;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fparseentity` | modulo_funcao | M+0xb8d10; S=0x102260ac; sem C | def@0x279c9a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparsestring` | modulo_funcao | M+0xf3b0; S=0x1017c74c; sem C | def@0x279cac;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefalphas` | modulo_funcao | M+0x4820; S=0x10171bbc; sem C | def@0x279cbe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefbounce` | modulo_funcao | M+0x48d0; S=0x10171c6c; sem C | def@0x279cd6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefchaos` | modulo_funcao | M+0x48a0; S=0x10171c3c; sem C | def@0x279cee;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefcolors` | modulo_funcao | M+0x46e0; S=0x10171a7c; sem C | def@0x279d05;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefdamping` | modulo_funcao | M+0x4870; S=0x10171c0c; sem C | def@0x279d1d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefentity` | modulo_funcao | M+0x4600; S=0x1017199c; sem C | def@0x279d36;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledeflifes` | modulo_funcao | M+0x47d0; S=0x10171b6c; sem C | def@0x279d4e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefrotate` | modulo_funcao | M+0x4930; S=0x10171ccc; sem C | def@0x279d65;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefsizes` | modulo_funcao | M+0x4630; S=0x101719cc; sem C | def@0x279d7d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fparticledefstrech` | modulo_funcao | M+0x4900; S=0x10171c9c; sem C | def@0x279d94;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpathexample` | modulo_funcao | M+0x48890; S=0x101b5c2c; sem C | def@0x279dac;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpausechannel` | runtime_handler | 0x10022780; sem C/tradução exata | 100228a0.c:15;string@0x1010fe60;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpausegchannel` | modulo_funcao | M+0x1e110; S=0x1018b4ac; sem C | def@0x279dbe;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpeekbyte` | runtime_handler | 0x1002d8b0; sem C/tradução exata | 1002e4a0.c:10;string@0x10111008;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpeekfloat` | runtime_handler | 0x1002db50; sem C/tradução exata | 1002e4a0.c:13;string@0x10110fc0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpeekint` | runtime_handler | 0x1002da70; sem C/tradução exata | 1002e4a0.c:12;string@0x10110fd8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpeekstring` | modulo_funcao | M+0x54c10; S=0x101c1fac; sem C | def@0x279dd2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpickedentity` | runtime_handler | 0x10011450; sem C/tradução exata | 1001aca0.c:128;string@0x1010ee4c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpickednx` | runtime_handler | 0x10011410; sem C/tradução exata | 1001aca0.c:124;string@0x1010ee80;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpickedny` | runtime_handler | 0x10011420; sem C/tradução exata | 1001aca0.c:125;string@0x1010ee74;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpickednz` | runtime_handler | 0x10011430; sem C/tradução exata | 1001aca0.c:126;string@0x1010ee68;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpickedsurface` | runtime_handler | 0x10011460; sem C/tradução exata | 1001aca0.c:129;string@0x1010ee3c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpickedtriangle` | runtime_handler | 0x10011470; sem C/tradução exata | 1001aca0.c:130;string@0x1010ee2c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpickedu` | modulo_funcao | M+0xa540; S=0x101778dc; sem C | def@0x279de3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpickeduvw` | modulo_funcao | M+0xa960; S=0x10177cfc; sem C | def@0x279df1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpickedv` | modulo_funcao | M+0xa6a0; S=0x10177a3c; sem C | def@0x279e01;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpickedw` | modulo_funcao | M+0xa800; S=0x10177b9c; sem C | def@0x279e0f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpickedx` | runtime_handler | 0x100113e0; sem C/tradução exata | 1001aca0.c:121;string@0x1010eea4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpickedy` | runtime_handler | 0x100113f0; sem C/tradução exata | 1001aca0.c:122;string@0x1010ee98;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpickedz` | runtime_handler | 0x10011400; sem C/tradução exata | 1001aca0.c:123;string@0x1010ee8c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fplayerneedpos` | modulo_funcao | M+0x92de0; S=0x1020017c; sem C | def@0x279e1d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fplayerneedsorder` | modulo_funcao | M+0x92c10; S=0x101fffac; sem C | def@0x279e31;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fplaygmusic` | modulo_funcao | M+0x1dd40; S=0x1018b0dc; sem C | def@0x279e48;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fplaygsound` | modulo_funcao | M+0x1d810; S=0x1018abac; sem C | def@0x279e59;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fplaymusic` | runtime_handler | 0x10022670; sem C/tradução exata | 100228a0.c:12;string@0x1010fea8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fplaysound` | runtime_handler | 0x10022610; [wave155/cas-10022610.md](wave155/cas-10022610.md) | 100228a0.c:11;string@0x1010febc;E03 | — |
| `_fpointentity` | runtime_handler | 0x10019720; sem C/tradução exata | 1001aca0.c:208;string@0x1010e384;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpointinrect` | modulo_funcao | M+0x23750; S=0x10190aec; sem C | def@0x279e6a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpokebyte` | runtime_handler | 0x1002dc30; sem C/tradução exata | 1002e4a0.c:14;string@0x10110fa4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpokefloat` | runtime_handler | 0x1002ded0; sem C/tradução exata | 1002e4a0.c:17;string@0x10110f50;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpokeint` | runtime_handler | 0x1002ddf0; sem C/tradução exata | 1002e4a0.c:16;string@0x10110f6c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpokestring` | modulo_funcao | M+0x54b20; S=0x101c1ebc; sem C | def@0x279e7c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpophostwindowevent` | modulo_funcao | M+0xc7460; S=0x102347fc; sem C | def@0x279e8d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpopipwindowevent` | modulo_funcao | M+0xc8f90; S=0x1023632c; sem C | def@0x279ea6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpopmenuevent` | modulo_funcao | M+0xbc410; S=0x102297ac; sem C | def@0x279ebd;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpopmenuexecuteaction` | modulo_funcao | M+0xbc600; S=0x1022999c; sem C | def@0x279ed0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpopupwindowevent` | modulo_funcao | M+0x977e0; S=0x10204b7c; sem C | def@0x279eeb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpositionentity` | runtime_handler | 0x10019430; sem C/tradução exata | 1001aca0.c:205;string@0x1010e408;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpositionentityut` | modulo_funcao | M+0x1b340; S=0x101886dc; sem C | def@0x279f02;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpositionmesh` | runtime_handler | 0x1000d250; sem C/tradução exata | 1001aca0.c:61;string@0x1010f5a8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fpositiontexture` | runtime_handler | 0x1000a980; sem C/tradução exata | 1001aca0.c:31;string@0x1010f934;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fprint` | runtime_handler | 0x10028d90; sem C/tradução exata | 10029e60.c:109;string@0x10110330;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fprocessuntweened` | modulo_funcao | M+0x1b920; S=0x10188cbc; sem C | def@0x279f19;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbarbitmaps` | modulo_funcao | M+0x2e750; S=0x1019baec; sem C | def@0x279f30;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbargetmaxvalue` | modulo_funcao | M+0x2ec20; S=0x1019bfbc; sem C | def@0x279f49;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbargetpercent` | modulo_funcao | M+0x2ecd0; S=0x1019c06c; sem C | def@0x279f66;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbargetvalue` | modulo_funcao | M+0x2eac0; S=0x1019be5c; sem C | def@0x279f82;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbarpaint` | modulo_funcao | M+0x2f060; S=0x1019c3fc; sem C | def@0x279f9c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbarprocesswmsg` | modulo_funcao | M+0x2eda0; S=0x1019c13c; sem C | def@0x279fb3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbarsetmaxvalue` | modulo_funcao | M+0x2eb70; S=0x1019bf0c; sem C | def@0x279fd0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprogressbarsetvalue` | modulo_funcao | M+0x2e980; S=0x1019bd1c; sem C | def@0x279fed;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprojectedx` | runtime_handler | 0x10010580; sem C/tradução exata | 1001aca0.c:113;string@0x1010ef78;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fprojectedy` | runtime_handler | 0x10010590; sem C/tradução exata | 1001aca0.c:114;string@0x1010ef6c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fprovablinkingtext` | modulo_funcao | M+0x5fb20; S=0x101ccebc; sem C | def@0x27a007;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprovapaint` | modulo_funcao | M+0x5f680; S=0x101cca1c; sem C | def@0x27a01f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprovashowmsg` | modulo_funcao | M+0x5d2b0; S=0x101ca64c; sem C | def@0x27a030;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fprovatimer` | modulo_funcao | M+0x5f7f0; S=0x101ccb8c; sem C | def@0x27a043;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpvscreatecells` | modulo_funcao | M+0x19b70; S=0x10186f0c; sem C | def@0x27a054;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpvsdisable` | modulo_funcao | M+0x1aa50; S=0x10187dec; sem C | def@0x27a069;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpvsdisplaystatus` | modulo_funcao | M+0x19110; S=0x101864ac; sem C | def@0x27a07a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpvsenable` | modulo_funcao | M+0x1a9e0; S=0x10187d7c; sem C | def@0x27a091;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpvssave` | modulo_funcao | M+0x1a3d0; S=0x1018776c; sem C | def@0x27a0a1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpvssmooth` | modulo_funcao | M+0x1a590; S=0x1018792c; sem C | def@0x27a0af;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fpvsupdate` | modulo_funcao | M+0x19e40; S=0x101871dc; sem C | def@0x27a0bf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fqueuefreegame` | modulo_funcao | M+0x71340; S=0x101de6dc; sem C | def@0x27a0cf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frand` | runtime_handler | 0x10038ab0; [wave171/cas-10038ab0.md](wave171/cas-10038ab0.md) | 10038b90.c:19;string@0x101117ec;E03 | — |
| `_fray_intersect_triangle` | modulo_funcao | M+0x41260; S=0x101ae5fc; sem C | def@0x27a0e3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadavail` | runtime_handler | 0x10035de0; sem C/tradução exata | 10036aa0.c:6;string@0x10111614;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freadbitbool` | modulo_funcao | M+0x210e0; S=0x1018e47c; sem C | def@0x27a100;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbitfixed` | modulo_funcao | M+0x21b40; S=0x1018eedc; sem C | def@0x27a112;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbitfloat` | modulo_funcao | M+0x21a00; S=0x1018ed9c; sem C | def@0x27a125;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbitint` | modulo_funcao | M+0x21430; S=0x1018e7cc; sem C | def@0x27a138;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbitstream` | modulo_funcao | M+0x20a70; S=0x1018de0c; sem C | def@0x27a149;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbitstring` | modulo_funcao | M+0x21cd0; S=0x1018f06c; sem C | def@0x27a15d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbituint` | modulo_funcao | M+0x217f0; S=0x1018eb8c; sem C | def@0x27a171;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadbyte` | runtime_handler | 0x10035e70; sem C/tradução exata | 10036aa0.c:7;string@0x10111600;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freadbytes` | runtime_handler | 0x1002dfb0; sem C/tradução exata | 1002e4a0.c:18;string@0x10110f2c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freadbytestring` | modulo_funcao | M+0x8c10; S=0x10175fac; sem C | def@0x27a183;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadencriptedstring` | modulo_funcao | M+0x43290; S=0x101b062c; sem C | def@0x27a198;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadfile` | runtime_handler | 0x1002f090; sem C/tradução exata | 1002fd20.c:6;string@0x101111ec;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freadfloat` | runtime_handler | 0x10036080; sem C/tradução exata | 10036aa0.c:10;string@0x101115c8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freadglwchunks` | modulo_funcao | M+0x11980; S=0x1017ed1c; sem C | def@0x27a1b2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadglwentity` | modulo_funcao | M+0x131b0; S=0x1018054c; sem C | def@0x27a1c6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadglwframe` | modulo_funcao | M+0x14c40; S=0x10181fdc; sem C | def@0x27a1da;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadglwmesh` | modulo_funcao | M+0x125f0; S=0x1017f98c; sem C | def@0x27a1ed;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadimageinfo` | modulo_funcao | M+0x90d0; S=0x1017646c; sem C | def@0x27a1ff;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadinivalue` | modulo_funcao | M+0xcba0; S=0x10179f3c; sem C | def@0x27a213;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadint` | runtime_handler | 0x10035fd0; sem C/tradução exata | 10036aa0.c:9;string@0x101115dc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freadline` | runtime_handler | 0x100362f0; sem C/tradução exata | 10036aa0.c:12;string@0x101115a0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freadnetmsgtype` | modulo_funcao | M+0x93990; S=0x10200d2c; sem C | def@0x27a226;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freadpixel` | runtime_handler | 0x10025830; [wave138/cas-10025830.md](wave138/cas-10025830.md) | 10029e60.c:42;string@0x10110b18;E03 | — |
| `_freadpixelfast` | runtime_handler | 0x10025920; sem C/tradução exata | 10029e60.c:44;string@0x10110adc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freadshort` | runtime_handler | 0x10035f20; sem C/tradução exata | 10036aa0.c:8;string@0x101115ec;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freadstring` | runtime_handler | 0x10036130; sem C/tradução exata | 10036aa0.c:11;string@0x101115b4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_frect` | runtime_handler | 0x10025d30; sem C/tradução exata | 10029e60.c:59;string@0x10110968;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_frectaddrect` | modulo_funcao | M+0x23860; S=0x10190bfc; sem C | def@0x27a23b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frectcenterx` | modulo_funcao | M+0x237e0; S=0x10190b7c; sem C | def@0x27a24d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frectcentery` | modulo_funcao | M+0x23820; S=0x10190bbc; sem C | def@0x27a25f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frectoverlap` | modulo_funcao | M+0x236a0; S=0x10190a3c; sem C | def@0x27a271;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frectsoverlap` | runtime_handler | 0x100281f0; sem C/tradução exata | 10029e60.c:105;string@0x101103dc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_frecvudpmsg` | runtime_handler | 0x10031ff0; sem C/tradução exata | 10033540.c:11;string@0x101113f8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fregisterscankeyascii` | modulo_funcao | M+0x13e0; S=0x1016e77c; sem C | def@0x27a283;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fregwindowevent` | modulo_funcao | M+0xcdad0; S=0x1023ae6c; sem C | def@0x27a29e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freleaseguid8` | modulo_funcao | M+0x1b290; S=0x1018862c; sem C | def@0x27a2b3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_freleasepopups` | modulo_funcao | M+0x976c0; S=0x10204a5c; sem C | def@0x27a2c6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fremoveentuntween` | modulo_funcao | M+0x1bd10; S=0x101890ac; sem C | def@0x27a2da;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frenderworld` | runtime_handler | 0x10009fc0; sem C/tradução exata | 1001aca0.c:18;string@0x1010fad4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_freplace` | runtime_handler | 0x10037820; sem C/tradução exata | 10038600.c:8;string@0x10111778;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fresetentity` | runtime_handler | 0x10017850; sem C/tradução exata | 1001aca0.c:182;string@0x1010e764;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fresizebank` | runtime_handler | 0x1002d5c0; sem C/tradução exata | 1002e4a0.c:8;string@0x1011105c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fresizecensorarea` | modulo_funcao | M+0x822a0; S=0x101ef63c; sem C | def@0x27a2f1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fresizeimage` | runtime_handler | 0x10028760; sem C/tradução exata | 10029e60.c:99;string@0x101104c0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_frestorebitstream` | modulo_funcao | M+0x20c50; S=0x1018dfec; sem C | def@0x27a308;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fresumegame` | modulo_funcao | M+0x2b90; S=0x1016ff2c; sem C | def@0x27a31f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frgbtoint` | modulo_funcao | M+0xbfd0; S=0x1017936c; sem C | def@0x27a330;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fright` | runtime_handler | 0x10037750; sem C/tradução exata | 10038600.c:7;string@0x10111790;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_frnd` | runtime_handler | 0x10038a20; sem C/tradução exata | 10038b90.c:18;string@0x101117fc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_frotateentity` | runtime_handler | 0x10019630; sem C/tradução exata | 1001aca0.c:207;string@0x1010e3a8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_frotateentityut` | modulo_funcao | M+0x1b520; S=0x101888bc; sem C | def@0x27a33f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frotateleft` | modulo_funcao | M+0x5b4a0; S=0x101c883c; sem C | def@0x27a354;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frotatesprite` | runtime_handler | 0x10011ee0; sem C/tradução exata | 1001aca0.c:138;string@0x1010ed2c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_frotatetexture` | runtime_handler | 0x1000a8e0; sem C/tradução exata | 1001aca0.c:30;string@0x1010f960;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_frset` | runtime_handler | 0x100380c0; sem C/tradução exata | 10038600.c:15;string@0x101116e8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fruncasa3d` | modulo_funcao | M+0xdc650; S=0x102499ec; sem C | def@0x27a365;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_frungame` | modulo_funcao | M+0x23c0; S=0x1016f75c; sem C | def@0x27a375;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fruntimeerror` | runtime_handler | 0x100033e0; [wave20/cas-100033e0.md](wave20/cas-100033e0.md) | 10003a30.c:8;string@0x1010d6ac;E03 | — |
| `_fsavebinarydatafile` | modulo_funcao | M+0x42e00; S=0x101b019c; sem C | def@0x27a383;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsavebuffer` | runtime_handler | 0x10024a30; sem C/tradução exata | 10029e60.c:39;string@0x10110b5c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fsavedatafile` | modulo_funcao | M+0x42a70; S=0x101afe0c; sem C | def@0x27a39c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsavedgamedesc` | modulo_funcao | M+0x71f70; S=0x101df30c; sem C | def@0x27a3af;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsavegame` | modulo_funcao | M+0x713a0; S=0x101de73c; sem C | def@0x27a3c3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsaveimage` | runtime_handler | 0x10026db0; [wave46/cas-10026db0.md](wave46/cas-10026db0.md) | 10029e60.c:81;string@0x101106f0;E03 | — |
| `_fsavelightmap` | modulo_funcao | M+0x36db0; S=0x101a414c; sem C | def@0x27a3d2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsavepass` | modulo_funcao | M+0xd5490; S=0x1024282c; sem C | def@0x27a3e5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscaleentity` | runtime_handler | 0x10019530; sem C/tradução exata | 1001aca0.c:206;string@0x1010e3d4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fscaleentityut` | modulo_funcao | M+0x1b610; S=0x101889ac; sem C | def@0x27a3f4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscaleimage` | runtime_handler | 0x10028660; sem C/tradução exata | 10029e60.c:98;string@0x101104e0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fscalemesh` | runtime_handler | 0x1000ccc0; sem C/tradução exata | 1001aca0.c:59;string@0x1010f5e0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fscalesprite` | runtime_handler | 0x10011ff0; sem C/tradução exata | 1001aca0.c:139;string@0x1010ed08;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fscaletexture` | runtime_handler | 0x1000a830; sem C/tradução exata | 1001aca0.c:29;string@0x1010f97c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fscr_checkcdkey` | modulo_funcao | M+0xdbf90; S=0x1024932c; sem C | def@0x27a408;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_createkeylist` | modulo_funcao | M+0x58c60; S=0x101c5ffc; sem C | def@0x27a41d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_decode` | modulo_funcao | M+0x59670; S=0x101c6a0c; sem C | def@0x27a435;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_encode` | modulo_funcao | M+0x590e0; S=0x101c647c; sem C | def@0x27a446;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_loadcheckcdkey` | modulo_funcao | M+0xdc490; S=0x1024982c; sem C | def@0x27a457;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_packip` | modulo_funcao | M+0x58760; S=0x101c5afc; sem C | def@0x27a470;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_removechar` | modulo_funcao | M+0x594a0; S=0x101c683c; sem C | def@0x27a481;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_reversestring` | modulo_funcao | M+0x58f80; S=0x101c631c; sem C | def@0x27a496;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_shift` | modulo_funcao | M+0x58dd0; S=0x101c616c; sem C | def@0x27a4ae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_strtoword` | modulo_funcao | M+0x58680; S=0x101c5a1c; sem C | def@0x27a4be;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_unpackip` | modulo_funcao | M+0x58a40; S=0x101c5ddc; sem C | def@0x27a4d2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscr_wordtostr` | modulo_funcao | M+0x58600; S=0x101c599c; sem C | def@0x27a4e5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbarbitmaps` | modulo_funcao | M+0x2fd10; S=0x1019d0ac; sem C | def@0x27a4f9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbarbuttonbitmap` | modulo_funcao | M+0x301d0; S=0x1019d56c; sem C | def@0x27a510;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbardrawthumb` | modulo_funcao | M+0x30dd0; S=0x1019e16c; sem C | def@0x27a52c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbargetcurvalue` | modulo_funcao | M+0x2fc60; S=0x1019cffc; sem C | def@0x27a545;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbargetmaxvalue` | modulo_funcao | M+0x2fa90; S=0x1019ce2c; sem C | def@0x27a560;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbarpaint` | modulo_funcao | M+0x30a40; S=0x1019dddc; sem C | def@0x27a57b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbarprocesswmsg` | modulo_funcao | M+0x304c0; S=0x1019d85c; sem C | def@0x27a590;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbarsetcurvalue` | modulo_funcao | M+0x2fb40; S=0x1019cedc; sem C | def@0x27a5ab;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrollbarsetmaxvalue` | modulo_funcao | M+0x2f9a0; S=0x1019cd3c; sem C | def@0x27a5c6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrolltext_finalize` | modulo_funcao | M+0x55340; S=0x101c26dc; sem C | def@0x27a5e1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrolltext_initialize` | modulo_funcao | M+0x54e10; S=0x101c21ac; sem C | def@0x27a5fb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fscrolltext_update` | modulo_funcao | M+0x55020; S=0x101c23bc; sem C | def@0x27a617;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fseedrnd` | runtime_handler | 0x10038b50; sem C/tradução exata | 10038b90.c:20;string@0x101117dc;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fseekfile` | runtime_handler | 0x1002f550; sem C/tradução exata | 1002fd20.c:10;string@0x1011118c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fsendudpmsg` | runtime_handler | 0x10032080; sem C/tradução exata | 10033540.c:10;string@0x10111410;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fserializebitstream` | modulo_funcao | M+0x20f70; S=0x1018e30c; sem C | def@0x27a62f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveraddplayer` | modulo_funcao | M+0x77670; S=0x101e4a0c; sem C | def@0x27a648;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveradjustclock` | modulo_funcao | M+0x809a0; S=0x101edd3c; sem C | def@0x27a65e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravataractioninteract` | modulo_funcao | M+0x7c2e0; S=0x101e967c; sem C | def@0x27a676;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravataractionnone` | modulo_funcao | M+0x7f5f0; S=0x101ec98c; sem C | def@0x27a697;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravataractionuse` | modulo_funcao | M+0x7b930; S=0x101e8ccc; sem C | def@0x27a6b4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarinteracting` | modulo_funcao | M+0xda300; S=0x1024769c; sem C | def@0x27a6d0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarongridpos` | modulo_funcao | M+0xdaa30; S=0x10247dcc; sem C | def@0x27a6ee;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarsendinteractaction` | modulo_funcao | M+0x7d050; S=0x101ea3ec; sem C | def@0x27a70a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarsenduseaction` | modulo_funcao | M+0x7c060; S=0x101e93fc; sem C | def@0x27a72f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarusing` | modulo_funcao | M+0xda660; S=0x102479fc; sem C | def@0x27a74f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarwalk` | modulo_funcao | M+0x7f250; S=0x101ec5ec; sem C | def@0x27a767;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarwalkaction` | modulo_funcao | M+0x7ec70; S=0x101ec00c; sem C | def@0x27a77e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserveravatarwalkstate` | modulo_funcao | M+0x7efe0; S=0x101ec37c; sem C | def@0x27a79b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbotfindwill` | modulo_funcao | M+0xd9020; S=0x102463bc; sem C | def@0x27a7b7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbotinteraction` | modulo_funcao | M+0xd72f0; S=0x1024468c; sem C | def@0x27a7cf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbotperformwill` | modulo_funcao | M+0xd6cc0; S=0x1024405c; sem C | def@0x27a7ea;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbotrandomwill` | modulo_funcao | M+0xd9750; S=0x10246aec; sem C | def@0x27a805;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbotsgamestart` | modulo_funcao | M+0xd64a0; S=0x1024383c; sem C | def@0x27a81f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbotstaskstart` | modulo_funcao | M+0xd6590; S=0x1024392c; sem C | def@0x27a839;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverbottryexecutewill` | modulo_funcao | M+0xd7470; S=0x1024480c; sem C | def@0x27a853;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fservercheckready` | modulo_funcao | M+0x7d1d0; S=0x101ea56c; sem C | def@0x27a871;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fservercreatebot` | modulo_funcao | M+0xd6030; S=0x102433cc; sem C | def@0x27a888;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fservercreatebots` | modulo_funcao | M+0xd5aa0; S=0x10242e3c; sem C | def@0x27a89e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverdelplayer` | modulo_funcao | M+0x77d80; S=0x101e511c; sem C | def@0x27a8b5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverfindnearestavatar` | modulo_funcao | M+0xd9900; S=0x10246c9c; sem C | def@0x27a8cb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverfindnearestobject` | modulo_funcao | M+0xd9df0; S=0x1024718c; sem C | def@0x27a8e9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fservermodifyavatarneed` | modulo_funcao | M+0x7f8f0; S=0x101ecc8c; sem C | def@0x27a907;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fservermodifyavatarrelation` | modulo_funcao | M+0x80480; S=0x101ed81c; sem C | def@0x27a924;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverparsemsg` | modulo_funcao | M+0x78520; S=0x101e58bc; sem C | def@0x27a945;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverplayergamestart` | modulo_funcao | M+0x7a930; S=0x101e7ccc; sem C | def@0x27a95a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverplayerlobbydone` | modulo_funcao | M+0x7a5c0; S=0x101e795c; sem C | def@0x27a976;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverplayermakebot` | modulo_funcao | M+0x81960; S=0x101eecfc; sem C | def@0x27a992;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverplayermakespectator` | modulo_funcao | M+0x81ac0; S=0x101eee5c; sem C | def@0x27a9ac;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverplayerselmodel` | modulo_funcao | M+0x79c50; S=0x101e6fec; sem C | def@0x27a9cc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverplayertaskdone` | modulo_funcao | M+0x7ad00; S=0x101e809c; sem C | def@0x27a9e7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverplayertaskstart` | modulo_funcao | M+0x7ab00; S=0x101e7e9c; sem C | def@0x27aa02;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverprocessbot` | modulo_funcao | M+0xd67c0; S=0x10243b5c; sem C | def@0x27aa1e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverprocessbots` | modulo_funcao | M+0xd63a0; S=0x1024373c; sem C | def@0x27aa35;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverreportclient` | modulo_funcao | M+0x80d80; S=0x101ee11c; sem C | def@0x27aa4d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserversendamountmodify` | modulo_funcao | M+0x7f810; S=0x101ecbac; sem C | def@0x27aa66;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserversendloser` | modulo_funcao | M+0x80f50; S=0x101ee2ec; sem C | def@0x27aa83;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserversendmodifyneed` | modulo_funcao | M+0x80350; S=0x101ed6ec; sem C | def@0x27aa99;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserversendmodifyrelation` | modulo_funcao | M+0x80830; S=0x101edbcc; sem C | def@0x27aab4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserversendwinner` | modulo_funcao | M+0x80ea0; S=0x101ee23c; sem C | def@0x27aad3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverstarttask` | modulo_funcao | M+0x80ba0; S=0x101edf3c; sem C | def@0x27aaea;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fserverstartwall` | modulo_funcao | M+0x80fd0; S=0x101ee36c; sem C | def@0x27ab00;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fservervoteinternet` | modulo_funcao | M+0x81e50; S=0x101ef1ec; sem C | def@0x27ab16;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsetanimtime` | runtime_handler | 0x10015320; sem C/tradução exata | 1001aca0.c:210;string@0x1010e324;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fsetbuffer` | runtime_handler | 0x10024070; [wave115/cas-10024070.md](wave115/cas-10024070.md) | 10029e60.c:36;string@0x10110ba4;E03 | — |
| `_fsetclock` | modulo_funcao | M+0x36030; S=0x101a33cc; sem C | def@0x27ab2f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsetfont` | runtime_handler | 0x10025c70; sem C/tradução exata | 10029e60.c:56;string@0x10110998;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fsetgamespeed` | modulo_funcao | M+0x2c50; S=0x1016ffec; sem C | def@0x27ab3e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsetgamma` | runtime_handler | 0x100255b0; sem C/tradução exata | 10029e60.c:23;string@0x10110c7c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fsetgammaintensity` | modulo_funcao | M+0xa170; S=0x1017750c; sem C | def@0x27ab51;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsetgfxdriver` | runtime_handler | 0x10023a40; sem C/tradução exata | 10029e60.c:7;string@0x10110e14;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fsetlodlevel` | modulo_funcao | M+0x4f720; S=0x101bcabc; sem C | def@0x27ab69;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsetupbbox` | modulo_funcao | M+0x21ea0; S=0x1018f23c; sem C | def@0x27ab7b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsformat` | modulo_funcao | M+0xfe50; S=0x1017d1ec; sem C | def@0x27ab8b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshort_swapendian` | modulo_funcao | M+0x8bd0; S=0x10175f6c; sem C | def@0x27ab99;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshowcensorarea` | modulo_funcao | M+0x823b0; S=0x101ef74c; sem C | def@0x27abb0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshowendimgs` | modulo_funcao | M+0x71220; S=0x101de5bc; sem C | def@0x27abc5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshowentity` | runtime_handler | 0x10014b70; sem C/tradução exata | 1001aca0.c:233;string@0x1010e060;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fshowentitybyclass` | modulo_funcao | M+0xb9570; S=0x1022690c; sem C | def@0x27abd7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshowentityut` | modulo_funcao | M+0x1b7c0; S=0x10188b5c; sem C | def@0x27abef;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshowloadwindow` | modulo_funcao | M+0x964f0; S=0x1020388c; sem C | def@0x27ac02;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fshowpopupwindow` | modulo_funcao | M+0x96680; S=0x10203a1c; sem C | def@0x27ac17;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsin` | runtime_handler | 0x100388d0; sem C/tradução exata | 10038b90.c:5;string@0x101118b8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fsortqueue_pop` | modulo_funcao | M+0x4d8c0; S=0x101bac5c; sem C | def@0x27ac2d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsortqueue_push` | modulo_funcao | M+0x4d640; S=0x101ba9dc; sem C | def@0x27ac41;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsoundsysoff` | modulo_funcao | M+0x1d000; S=0x1018a39c; sem C | def@0x27ac56;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsoundsyson` | modulo_funcao | M+0x1d0c0; S=0x1018a45c; sem C | def@0x27ac68;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsoundsysvolume` | modulo_funcao | M+0x1ce50; S=0x1018a1ec; sem C | def@0x27ac79;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsoundvolume` | runtime_handler | 0x10022550; sem C/tradução exata | 100228a0.c:9;string@0x1010fee4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fspawnnewparticle` | modulo_funcao | M+0x63f0; S=0x1017378c; sem C | def@0x27ac8e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fspriteviewmode` | runtime_handler | 0x10012210; sem C/tradução exata | 1001aca0.c:141;string@0x1010ecc0;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fspwindowevent` | modulo_funcao | M+0xc2a20; S=0x1022fdbc; sem C | def@0x27aca5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsqr` | runtime_handler | 0x10038990; sem C/tradução exata | 10038b90.c:12;string@0x10111850;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fsrvmsg_onaction` | modulo_funcao | M+0x7b330; S=0x101e86cc; sem C | def@0x27acb9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onactioninteract` | modulo_funcao | M+0x7c1a0; S=0x101e953c; sem C | def@0x27accf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onactionuse` | modulo_funcao | M+0x7b7c0; S=0x101e8b5c; sem C | def@0x27aced;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onactionwalk` | modulo_funcao | M+0x7b4b0; S=0x101e884c; sem C | def@0x27ad06;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onadjustspeed` | modulo_funcao | M+0x80a60; S=0x101eddfc; sem C | def@0x27ad20;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onchangenick` | modulo_funcao | M+0x79780; S=0x101e6b1c; sem C | def@0x27ad3b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onchat` | modulo_funcao | M+0x79530; S=0x101e68cc; sem C | def@0x27ad55;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onjoin` | modulo_funcao | M+0x788f0; S=0x101e5c8c; sem C | def@0x27ad69;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onkick` | modulo_funcao | M+0x7af00; S=0x101e829c; sem C | def@0x27ad7d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onlobbystart` | modulo_funcao | M+0x7b180; S=0x101e851c; sem C | def@0x27ad91;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onqueryplayers` | modulo_funcao | M+0x78f50; S=0x101e62ec; sem C | def@0x27adab;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onquit` | modulo_funcao | M+0x78e80; S=0x101e621c; sem C | def@0x27adc7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onready` | modulo_funcao | M+0x7a290; S=0x101e762c; sem C | def@0x27addb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onselmodel` | modulo_funcao | M+0x79ab0; S=0x101e6e4c; sem C | def@0x27adf0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onstagegamestart` | modulo_funcao | M+0x7a8d0; S=0x101e7c6c; sem C | def@0x27ae08;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onstagelobbydone` | modulo_funcao | M+0x7a450; S=0x101e77ec; sem C | def@0x27ae26;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onstagetaskdone` | modulo_funcao | M+0x7ac70; S=0x101e800c; sem C | def@0x27ae44;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsrvmsg_onstagetaskstart` | modulo_funcao | M+0x7aaa0; S=0x101e7e3c; sem C | def@0x27ae61;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstack_pop` | modulo_funcao | M+0x48fa0; S=0x101b633c; sem C | def@0x27ae7f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstack_push` | modulo_funcao | M+0x48e40; S=0x101b61dc; sem C | def@0x27ae8f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstack_usedmemory` | modulo_funcao | M+0x49090; S=0x101b642c; sem C | def@0x27aea0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstartgchannel` | modulo_funcao | M+0x1c790; S=0x10189b2c; sem C | def@0x27aeb7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstaticalignment` | modulo_funcao | M+0x35a30; S=0x101a2dcc; sem C | def@0x27aecb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstaticpaint` | modulo_funcao | M+0x35b90; S=0x101a2f2c; sem C | def@0x27aee1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstaticprocesswmsg` | modulo_funcao | M+0x35af0; S=0x101a2e8c; sem C | def@0x27aef3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstopchannel` | runtime_handler | 0x10022770; sem C/tradução exata | 100228a0.c:14;string@0x1010fe78;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fstopgchannel` | modulo_funcao | M+0x1e060; S=0x1018b3fc; sem C | def@0x27af0b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstopgmusic` | modulo_funcao | M+0x1df10; S=0x1018b2ac; sem C | def@0x27af1e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fstring` | runtime_handler | 0x10037550; [wave39/cas-10037550.md](wave39/cas-10037550.md) | 10038600.c:5;string@0x101117b8;E03 | — |
| `_fstringheight` | runtime_handler | 0x100260f0; [wave217/cas-100260f0.md](wave217/cas-100260f0.md) | 10029e60.c:69;string@0x1011082c;E03 | — |
| `_fstringwidth` | runtime_handler | 0x10026040; [wave94/cas-10026040.md](wave94/cas-10026040.md) | 10029e60.c:68;string@0x10110844;E03 | — |
| `_fstrippath` | modulo_funcao | M+0x417e0; S=0x101aeb7c; sem C | def@0x27af2f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fsurfacefingerprint` | modulo_funcao | M+0x3ef50; S=0x101ac2ec; sem C | def@0x27af3f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableaddcolumn` | modulo_funcao | M+0x32150; S=0x1019f4ec; sem C | def@0x27af58;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableaddrow` | modulo_funcao | M+0x323c0; S=0x1019f75c; sem C | def@0x27af6d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableclearrows` | modulo_funcao | M+0x33020; S=0x101a03bc; sem C | def@0x27af7f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablecolumnfitcontents` | modulo_funcao | M+0x339e0; S=0x101a0d7c; sem C | def@0x27af94;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablecolumnsfitcontents` | modulo_funcao | M+0x338f0; S=0x101a0c8c; sem C | def@0x27afb1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftabledeleterow` | modulo_funcao | M+0x32d50; S=0x101a00ec; sem C | def@0x27afcf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftabledrawcell` | modulo_funcao | M+0x354e0; S=0x101a287c; sem C | def@0x27afe4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablegetcellimg` | modulo_funcao | M+0x337e0; S=0x101a0b7c; sem C | def@0x27aff8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablegetcelltext` | modulo_funcao | M+0x336b0; S=0x101a0a4c; sem C | def@0x27b00e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablegetselrow` | modulo_funcao | M+0x33600; S=0x101a099c; sem C | def@0x27b025;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableinsertrowafter` | modulo_funcao | M+0x326d0; S=0x1019fa6c; sem C | def@0x27b03a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableinsertrowbefore` | modulo_funcao | M+0x329b0; S=0x1019fd4c; sem C | def@0x27b054;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableloadbitmaps` | modulo_funcao | M+0x31780; S=0x1019eb1c; sem C | def@0x27b06f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablepaint` | modulo_funcao | M+0x34930; S=0x101a1ccc; sem C | def@0x27b086;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableprocesswmsg` | modulo_funcao | M+0x340d0; S=0x101a146c; sem C | def@0x27b097;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablerowatpoint` | modulo_funcao | M+0x345a0; S=0x101a193c; sem C | def@0x27b0ae;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablerowfitcontents` | modulo_funcao | M+0x33e20; S=0x101a11bc; sem C | def@0x27b0c4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablerowsfitcontents` | modulo_funcao | M+0x33cc0; S=0x101a105c; sem C | def@0x27b0de;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablescrollbarbitmaps` | modulo_funcao | M+0x31a10; S=0x1019edac; sem C | def@0x27b0f9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablescrollbarbuttonbitmaps` | modulo_funcao | M+0x31f30; S=0x1019f2cc; sem C | def@0x27b115;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablesetcelldata` | modulo_funcao | M+0x33200; S=0x101a059c; sem C | def@0x27b137;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablesetcolumnalign` | modulo_funcao | M+0x33520; S=0x101a08bc; sem C | def@0x27b14e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablesetcolumnwidth` | modulo_funcao | M+0x33370; S=0x101a070c; sem C | def@0x27b168;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablesetrowheight` | modulo_funcao | M+0x33430; S=0x101a07cc; sem C | def@0x27b182;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftablesetupheader` | modulo_funcao | M+0x32070; S=0x1019f40c; sem C | def@0x27b19a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftableupdateselection` | modulo_funcao | M+0x34450; S=0x101a17ec; sem C | def@0x27b1b1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftaskslobbyevent` | modulo_funcao | M+0x6b7c0; S=0x101d8b5c; sem C | def@0x27b1cc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftaskslobbyonchat` | modulo_funcao | M+0x6b400; S=0x101d879c; sem C | def@0x27b1e2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftaskslobbyontaskdone` | modulo_funcao | M+0x6b0d0; S=0x101d846c; sem C | def@0x27b1f9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftcpstreamip` | runtime_handler | 0x10033130; [wave116/cas-10033130.md](wave116/cas-10033130.md) | 10033540.c:22;string@0x101112c4;E03 | — |
| `_ftcpstreamport` | runtime_handler | 0x100331d0; sem C/tradução exata | 10033540.c:23;string@0x101112a8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftcptimeouts` | runtime_handler | 0x10033270; sem C/tradução exata | 10033540.c:24;string@0x10111280;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fterraindetail` | runtime_handler | 0x100135d0; sem C/tradução exata | 1001aca0.c:154;string@0x1010eb04;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fterrainheight` | runtime_handler | 0x100140d0; sem C/tradução exata | 1001aca0.c:160;string@0x1010ea1c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fterrainshading` | runtime_handler | 0x100136e0; sem C/tradução exata | 1001aca0.c:155;string@0x1010eae4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fterrainsize` | runtime_handler | 0x10013fd0; sem C/tradução exata | 1001aca0.c:159;string@0x1010ea48;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftestdatafile` | modulo_funcao | M+0x44020; S=0x101b13bc; sem C | def@0x27b214;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftestsoundsys` | modulo_funcao | M+0x1cc70; S=0x1018a00c; sem C | def@0x27b227;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftext` | runtime_handler | 0x10025d90; sem C/tradução exata | 10029e60.c:62;string@0x10110910;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftextinputaddhistory` | modulo_funcao | M+0x2dc70; S=0x1019b00c; sem C | def@0x27b23a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputgettext` | modulo_funcao | M+0x2cd70; S=0x1019a10c; sem C | def@0x27b254;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputpaint` | modulo_funcao | M+0x2e000; S=0x1019b39c; sem C | def@0x27b26b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputprocesswmsg` | modulo_funcao | M+0x2d010; S=0x1019a3ac; sem C | def@0x27b280;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputsetcharset` | modulo_funcao | M+0x2cc80; S=0x1019a01c; sem C | def@0x27b29b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputsetmaskchar` | modulo_funcao | M+0x2cba0; S=0x10199f3c; sem C | def@0x27b2b5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputsetmaxchars` | modulo_funcao | M+0x2cf60; S=0x1019a2fc; sem C | def@0x27b2d0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextinputsettext` | modulo_funcao | M+0x2ce40; S=0x1019a1dc; sem C | def@0x27b2eb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftextureblend` | runtime_handler | 0x1000a6f0; sem C/tradução exata | 1001aca0.c:27;string@0x1010f9c4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftexturebuffer` | runtime_handler | 0x1000ae30; sem C/tradução exata | 1001aca0.c:37;string@0x1010f894;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftexturecoords` | runtime_handler | 0x1000a790; sem C/tradução exata | 1001aca0.c:28;string@0x1010f9a4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftexturefilter` | runtime_handler | 0x1000af20; sem C/tradução exata | 1001aca0.c:39;string@0x1010f854;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftextureheight` | runtime_handler | 0x1000aad0; sem C/tradução exata | 1001aca0.c:33;string@0x1010f904;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftexturename` | runtime_handler | 0x1000ab70; [wave20/cas-1000ab70.md](wave20/cas-1000ab70.md) | 1001aca0.c:34;string@0x1010f8ec;E03 | — |
| `_ftexturewidth` | runtime_handler | 0x1000aa30; sem C/tradução exata | 1001aca0.c:32;string@0x1010f91c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftformedx` | runtime_handler | 0x10017660; sem C/tradução exata | 1001aca0.c:175;string@0x1010e800;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftformedy` | runtime_handler | 0x10017670; sem C/tradução exata | 1001aca0.c:176;string@0x1010e7f4;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftformedz` | runtime_handler | 0x10017680; sem C/tradução exata | 1001aca0.c:177;string@0x1010e7e8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftformfilter` | runtime_handler | 0x10028980; sem C/tradução exata | 10029e60.c:102;string@0x10110478;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftformnormal` | runtime_handler | 0x10017270; sem C/tradução exata | 1001aca0.c:174;string@0x1010e80c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftformpoint` | runtime_handler | 0x10016c50; sem C/tradução exata | 1001aca0.c:172;string@0x1010e864;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftformvector` | runtime_handler | 0x10016f50; sem C/tradução exata | 1001aca0.c:173;string@0x1010e838;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftileimage` | runtime_handler | 0x10027360; sem C/tradução exata | 10029e60.c:86;string@0x10110660;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftooltipdraw` | modulo_funcao | M+0x23f50; S=0x101912ec; sem C | def@0x27b302;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftooltipsetup` | modulo_funcao | M+0x23c50; S=0x10190fec; sem C | def@0x27b314;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftooltipupdate` | modulo_funcao | M+0x23d40; S=0x101910dc; sem C | def@0x27b327;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftranslateentity` | runtime_handler | 0x10019330; sem C/tradução exata | 1001aca0.c:204;string@0x1010e430;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftranslateentityut` | modulo_funcao | M+0x1b430; S=0x101887cc; sem C | def@0x27b33b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftrianglenormalx` | modulo_funcao | M+0x3e810; S=0x101abbac; sem C | def@0x27b353;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftrianglenormaly` | modulo_funcao | M+0x3e840; S=0x101abbdc; sem C | def@0x27b369;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftrianglenormalz` | modulo_funcao | M+0x3e870; S=0x101abc0c; sem C | def@0x27b37f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftrianglevertex` | runtime_handler | 0x1000f680; sem C/tradução exata | 1001aca0.c:101;string@0x1010f0e8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_ftrim` | modulo_funcao | M+0xef30; S=0x1017c2cc; sem C | def@0x27b395;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_ftrisrendered` | runtime_handler | 0x1000a050; sem C/tradução exata | 1001aca0.c:21;string@0x1010fa88;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fttimerdisable` | modulo_funcao | M+0x9fe0; S=0x1017737c; sem C | def@0x27b3a0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fttimerenable` | modulo_funcao | M+0xa010; S=0x101773ac; sem C | def@0x27b3b4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fttimerexpired` | modulo_funcao | M+0xa070; S=0x1017740c; sem C | def@0x27b3c7;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fttimerinterval` | modulo_funcao | M+0xa040; S=0x101773dc; sem C | def@0x27b3db;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fttimerreset` | modulo_funcao | M+0xa0f0; S=0x1017748c; sem C | def@0x27b3f0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fturnentity` | runtime_handler | 0x10019000; sem C/tradução exata | 1001aca0.c:203;string@0x1010e458;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fturnvector` | modulo_funcao | M+0xc620; S=0x101799bc; sem C | def@0x27b402;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fudpmsgport` | runtime_handler | 0x10032390; sem C/tradução exata | 10033540.c:15;string@0x10111394;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_funblockdivespots` | modulo_funcao | M+0xaf4b0; S=0x1021c84c; sem C | def@0x27b413;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_funlockbuffer` | runtime_handler | 0x100257c0; [wave152/cas-100257c0.md](wave152/cas-100257c0.md) | 10029e60.c:41;string@0x10110b30;E03 | — |
| `_funweld` | modulo_funcao | M+0x3f180; S=0x101ac51c; sem C | def@0x27b42a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdate_duck_shot` | modulo_funcao | M+0x60930; S=0x101cdccc; sem C | def@0x27b437;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdate_forca` | modulo_funcao | M+0x63100; S=0x101d049c; sem C | def@0x27b44e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdate_guess` | modulo_funcao | M+0x66110; S=0x101d34ac; sem C | def@0x27b461;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdate_memoria` | modulo_funcao | M+0x67ae0; S=0x101d4e7c; sem C | def@0x27b474;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdate_puzzle` | modulo_funcao | M+0x69480; S=0x101d681c; sem C | def@0x27b489;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateapp` | modulo_funcao | M+0xdd800; S=0x1024ab9c; sem C | def@0x27b49d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateappnotween` | modulo_funcao | M+0xdd7d0; S=0x1024ab6c; sem C | def@0x27b4ad;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdatebbox` | modulo_funcao | M+0x21f80; S=0x1018f31c; sem C | def@0x27b4c4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateclient` | modulo_funcao | M+0x848b0; S=0x101f1c4c; sem C | def@0x27b4d5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateemitternotween` | modulo_funcao | M+0x5010; S=0x101723ac; sem C | def@0x27b4e8;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateemittertween` | modulo_funcao | M+0x5100; S=0x1017249c; sem C | def@0x27b503;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdategame` | modulo_funcao | M+0x708c0; S=0x101ddc5c; sem C | def@0x27b51c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdategamma` | runtime_handler | 0x10025680; sem C/tradução exata | 10029e60.c:24;string@0x10110c64;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fupdategentity` | modulo_funcao | M+0x17220; S=0x101845bc; sem C | def@0x27b52d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateinfoclient` | modulo_funcao | M+0x5be30; S=0x101c91cc; sem C | def@0x27b541;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateinfoserver` | modulo_funcao | M+0x5b6f0; S=0x101c8a8c; sem C | def@0x27b558;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdatekeycfg` | modulo_funcao | M+0x1b20; S=0x1016eebc; sem C | def@0x27b56f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdatenormals` | runtime_handler | 0x1000dae0; sem C/tradução exata | 1001aca0.c:66;string@0x1010f51c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fupdateparticlesnotween` | modulo_funcao | M+0x7700; S=0x10174a9c; sem C | def@0x27b582;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateparticlestween` | modulo_funcao | M+0x77a0; S=0x10174b3c; sem C | def@0x27b59f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdatepopmenu` | modulo_funcao | M+0xbb9c0; S=0x10228d5c; sem C | def@0x27b5ba;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdatescreen` | modulo_funcao | M+0xdda20; S=0x1024adbc; sem C | def@0x27b5ce;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateserver` | modulo_funcao | M+0x75930; S=0x101e2ccc; sem C | def@0x27b5e1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdatesoundssys` | modulo_funcao | M+0x1cd00; S=0x1018a09c; sem C | def@0x27b5f4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fupdateworld` | runtime_handler | 0x10009f10; sem C/tradução exata | 1001aca0.c:16;string@0x1010faf8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fupper` | runtime_handler | 0x10037bb0; sem C/tradução exata | 10038600.c:11;string@0x10111730;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fval` | modulo_funcao | M+0xe870; S=0x1017bc0c; sem C | def@0x27b60a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fvertexcoords` | runtime_handler | 0x1000eab0; [wave150/cas-1000eab0.md](wave150/cas-1000eab0.md) | 1001aca0.c:82;string@0x1010f338;E03 | — |
| `_fvertexnx` | runtime_handler | 0x1000ef00; sem C/tradução exata | 1001aca0.c:91;string@0x1010f21c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fvertexny` | runtime_handler | 0x1000efa0; sem C/tradução exata | 1001aca0.c:92;string@0x1010f204;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fvertexnz` | runtime_handler | 0x1000f040; sem C/tradução exata | 1001aca0.c:93;string@0x1010f1ec;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fvertextexcoords` | runtime_handler | 0x1000ec90; sem C/tradução exata | 1001aca0.c:85;string@0x1010f2ac;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fvertexu` | runtime_handler | 0x1000f3e0; sem C/tradução exata | 1001aca0.c:98;string@0x1010f158;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fvertexv` | runtime_handler | 0x1000f4c0; sem C/tradução exata | 1001aca0.c:99;string@0x1010f134;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fvertexw` | runtime_handler | 0x1000f5a0; sem C/tradução exata | 1001aca0.c:100;string@0x1010f110;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fvertexx` | runtime_handler | 0x1000ed20; sem C/tradução exata | 1001aca0.c:88;string@0x1010f264;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fvertexy` | runtime_handler | 0x1000edc0; sem C/tradução exata | 1001aca0.c:89;string@0x1010f24c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fvertexz` | runtime_handler | 0x1000ee60; sem C/tradução exata | 1001aca0.c:90;string@0x1010f234;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fviewport` | runtime_handler | 0x10025b50; sem C/tradução exata | 10029e60.c:49;string@0x10110a0c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fvmillisecs` | modulo_funcao | M+0x2390; S=0x1016f72c; sem C | def@0x27b614;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwaitkey` | runtime_handler | 0x10022d50; sem C/tradução exata | 10023580.c:8;string@0x10110198;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwallwndevent` | modulo_funcao | M+0x6dd80; S=0x101db11c; sem C | def@0x27b625;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwallwndonvote` | modulo_funcao | M+0x6ee70; S=0x101dc20c; sem C | def@0x27b638;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwallwndonwinner` | modulo_funcao | M+0x6ee90; S=0x101dc22c; sem C | def@0x27b64c;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fweld` | modulo_funcao | M+0x3fac0; S=0x101ace5c; sem C | def@0x27b662;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowapplyorigin` | modulo_funcao | M+0x2b210; S=0x101985ac; sem C | def@0x27b66d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowapplyviewport` | modulo_funcao | M+0x2b130; S=0x101984cc; sem C | def@0x27b685;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowatpoint` | modulo_funcao | M+0x28e30; S=0x101961cc; sem C | def@0x27b69f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowbackdropimg` | modulo_funcao | M+0x28cc0; S=0x1019605c; sem C | def@0x27b6b3;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowcaption` | modulo_funcao | M+0x28b50; S=0x10195eec; sem C | def@0x27b6cb;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowcheckclass` | modulo_funcao | M+0x2b4b0; S=0x1019884c; sem C | def@0x27b6df;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowdraw` | modulo_funcao | M+0x2b340; S=0x101986dc; sem C | def@0x27b6f6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowflags` | modulo_funcao | M+0x29030; S=0x101963cc; sem C | def@0x27b707;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowgetcontrol` | modulo_funcao | M+0x296c0; S=0x10196a5c; sem C | def@0x27b719;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowhide` | modulo_funcao | M+0x29060; S=0x101963fc; sem C | def@0x27b730;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowlock` | modulo_funcao | M+0x291f0; S=0x1019658c; sem C | def@0x27b741;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowmove` | modulo_funcao | M+0x2ab40; S=0x10197edc; sem C | def@0x27b752;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowmoveback` | modulo_funcao | M+0x29b60; S=0x10196efc; sem C | def@0x27b763;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowmovefront` | modulo_funcao | M+0x29770; S=0x10196b0c; sem C | def@0x27b778;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowpaintborderline` | modulo_funcao | M+0x2a580; S=0x1019791c; sem C | def@0x27b78e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowpaintframe` | modulo_funcao | M+0x2a740; S=0x10197adc; sem C | def@0x27b7aa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowpostmessage` | modulo_funcao | M+0x2a460; S=0x101977fc; sem C | def@0x27b7c1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowprocesswmsg` | modulo_funcao | M+0x29ed0; S=0x1019726c; sem C | def@0x27b7d9;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowredirectfree` | modulo_funcao | M+0x28530; S=0x101958cc; sem C | def@0x27b7f1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowredirectpaint` | modulo_funcao | M+0x283b0; S=0x1019574c; sem C | def@0x27b80a;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowredirectwmsg` | modulo_funcao | M+0x28200; S=0x1019559c; sem C | def@0x27b824;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowrescale` | modulo_funcao | M+0x28690; S=0x10195a2c; sem C | def@0x27b83d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowresize` | modulo_funcao | M+0x2ac00; S=0x10197f9c; sem C | def@0x27b851;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowsendtoback` | modulo_funcao | M+0x29730; S=0x10196acc; sem C | def@0x27b864;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowsendtofront` | modulo_funcao | M+0x296f0; S=0x10196a8c; sem C | def@0x27b87b;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowsetcontrol` | modulo_funcao | M+0x29680; S=0x10196a1c; sem C | def@0x27b893;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowsetfocus` | modulo_funcao | M+0x2a340; S=0x101976dc; sem C | def@0x27b8aa;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowsetparent` | modulo_funcao | M+0x292f0; S=0x1019668c; sem C | def@0x27b8bf;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowshow` | modulo_funcao | M+0x291b0; S=0x1019654c; sem C | def@0x27b8d5;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowshowmodal` | modulo_funcao | M+0x29270; S=0x1019660c; sem C | def@0x27b8e6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowskin` | modulo_funcao | M+0x28c50; S=0x10195fec; sem C | def@0x27b8fc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowskinborder` | modulo_funcao | M+0x28090; S=0x1019542c; sem C | def@0x27b90d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowskinref` | modulo_funcao | M+0x27fd0; S=0x1019536c; sem C | def@0x27b924;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowskinunref` | modulo_funcao | M+0x28020; S=0x101953bc; sem C | def@0x27b938;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowtooltip` | modulo_funcao | M+0x28bd0; S=0x10195f6c; sem C | def@0x27b94e;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowunlock` | modulo_funcao | M+0x29230; S=0x101965cc; sem C | def@0x27b962;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowupdate` | modulo_funcao | M+0x2a1c0; S=0x1019755c; sem C | def@0x27b975;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowupdatescrrc` | modulo_funcao | M+0x2ae20; S=0x101981bc; sem C | def@0x27b988;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwindowvisible` | modulo_funcao | M+0x290a0; S=0x1019643c; sem C | def@0x27b9a0;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwireframe` | runtime_handler | 0x10009d80; sem C/tradução exata | 1001aca0.c:12;string@0x1010fb78;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwordhi` | modulo_funcao | M+0x27bd0; S=0x10194f6c; sem C | def@0x27b9b4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwordlistpick` | modulo_funcao | M+0xdacd0; S=0x1024806c; sem C | def@0x27b9c1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwordlo` | modulo_funcao | M+0x27ba0; S=0x10194f3c; sem C | def@0x27b9d4;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwordtohex` | modulo_funcao | M+0x5b4e0; S=0x101c887c; sem C | def@0x27b9e1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fworldfree` | modulo_funcao | M+0xb8be0; S=0x10225f7c; sem C | def@0x27b9f1;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fworldparse` | modulo_funcao | M+0xb8af0; S=0x10225e8c; sem C | def@0x27ba01;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwrapvalue` | modulo_funcao | M+0x7b30; S=0x10174ecc; sem C | def@0x27ba12;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebitbool` | modulo_funcao | M+0x20fd0; S=0x1018e36c; sem C | def@0x27ba22;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebitfixed` | modulo_funcao | M+0x21aa0; S=0x1018ee3c; sem C | def@0x27ba35;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebitfloat` | modulo_funcao | M+0x21960; S=0x1018ecfc; sem C | def@0x27ba49;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebitint` | modulo_funcao | M+0x211d0; S=0x1018e56c; sem C | def@0x27ba5d;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebitstring` | modulo_funcao | M+0x21be0; S=0x1018ef7c; sem C | def@0x27ba6f;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebituint` | modulo_funcao | M+0x21640; S=0x1018e9dc; sem C | def@0x27ba84;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritebyte` | runtime_handler | 0x100364a0; sem C/tradução exata | 10036aa0.c:13;string@0x10111588;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwritebytes` | runtime_handler | 0x1002e0b0; sem C/tradução exata | 1002e4a0.c:19;string@0x10110f08;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwriteencriptedstring` | modulo_funcao | M+0x43180; S=0x101b051c; sem C | def@0x27ba97;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritefile` | runtime_handler | 0x1002f3a0; sem C/tradução exata | 1002fd20.c:7;string@0x101111d8;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwritefloat` | runtime_handler | 0x10036680; sem C/tradução exata | 10036aa0.c:16;string@0x10111544;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwriteinivalue` | modulo_funcao | M+0xd1e0; S=0x1017a57c; sem C | def@0x27bab2;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwriteint` | runtime_handler | 0x100365e0; sem C/tradução exata | 10036aa0.c:15;string@0x1011155c;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwriteline` | runtime_handler | 0x100367f0; sem C/tradução exata | 10036aa0.c:18;string@0x10111510;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwritenetmsgtype` | modulo_funcao | M+0x93950; S=0x10200cec; sem C | def@0x27bac6;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwritepixelfast` | runtime_handler | 0x10025950; [wave185/cas-10025950.md](wave185/cas-10025950.md) | 10029e60.c:45;string@0x10110ab8;E03 | — |
| `_fwriteplayerinfo` | modulo_funcao | M+0x79260; S=0x101e65fc; sem C | def@0x27badc;E01/E02 | L01-C:corpo_modulo_nao_exportado |
| `_fwriteshort` | runtime_handler | 0x10036540; sem C/tradução exata | 10036aa0.c:14;string@0x10111570;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_fwritestring` | runtime_handler | 0x10036720; sem C/tradução exata | 10036aa0.c:17;string@0x10111528;E03 | L02-H:handler_sem_exportacao_C_exata |
| `_l_2stored_scrolltext_data` | modulo_dado_ou_rotulo | M+0x10d2; S=0x1016e46e; sem C | def@0x27baf2;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_l_374fini` | modulo_dado_ou_rotulo | M+0xeea3; S=0x1017c23f; sem C | def@0x27bb11;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_l_374skip` | modulo_dado_ou_rotulo | M+0xee7a; S=0x1017c216; sem C | def@0x27bb20;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tastardata` | modulo_dado_ou_rotulo | M+0xdf6c8; S=0x1024ca64; sem C | def@0x27bb2f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tastarheap` | modulo_dado_ou_rotulo | M+0xdf690; S=0x1024ca2c; sem C | def@0x27bb3f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tastarnode` | modulo_dado_ou_rotulo | M+0xdf640; S=0x1024c9dc; sem C | def@0x27bb4f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tbitstream` | modulo_dado_ou_rotulo | M+0xde9a0; S=0x1024bd3c; sem C | def@0x27bb5f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgameskeleton` | modulo_dado_ou_rotulo | M+0xdde64; S=0x1024b200; sem C | def@0x27bb6f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgentfield` | modulo_dado_ou_rotulo | M+0xde32c; S=0x1024b6c8; sem C | def@0x27bb82;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgentframe` | modulo_dado_ou_rotulo | M+0xde368; S=0x1024b704; sem C | def@0x27bb92;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgentity` | modulo_dado_ou_rotulo | M+0xde3d4; S=0x1024b770; sem C | def@0x27bba2;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgentusr` | modulo_dado_ou_rotulo | M+0xe0d2c; S=0x1024e0c8; sem C | def@0x27bbb0;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgenv` | modulo_dado_ou_rotulo | M+0xde4a8; S=0x1024b844; sem C | def@0x27bbbe;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tglworld` | modulo_dado_ou_rotulo | M+0xde530; S=0x1024b8cc; sem C | def@0x27bbc9;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tgmesh` | modulo_dado_ou_rotulo | M+0xde2d8; S=0x1024b674; sem C | def@0x27bbd7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tguid16` | modulo_dado_ou_rotulo | M+0xde634; S=0x1024b9d0; sem C | def@0x27bbe3;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tguid32` | modulo_dado_ou_rotulo | M+0xde668; S=0x1024ba04; sem C | def@0x27bbf0;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tguid8` | modulo_dado_ou_rotulo | M+0xde600; S=0x1024b99c; sem C | def@0x27bbfd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlimage` | modulo_dado_ou_rotulo | M+0xdea30; S=0x1024bdcc; sem C | def@0x27bc09;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmentity` | modulo_dado_ou_rotulo | M+0xdf418; S=0x1024c7b4; sem C | def@0x27bc16;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmimgnode` | modulo_dado_ou_rotulo | M+0xdf31c; S=0x1024c6b8; sem C | def@0x27bc25;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmlight` | modulo_dado_ou_rotulo | M+0xdf3b0; S=0x1024c74c; sem C | def@0x27bc35;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmparams` | modulo_dado_ou_rotulo | M+0xdf364; S=0x1024c700; sem C | def@0x27bc43;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmsortedsurface` | modulo_dado_ou_rotulo | M+0xdf2dc; S=0x1024c678; sem C | def@0x27bc52;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmsurface` | modulo_dado_ou_rotulo | M+0xdf250; S=0x1024c5ec; sem C | def@0x27bc68;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tlmtriangle` | modulo_dado_ou_rotulo | M+0xdf1d0; S=0x1024c56c; sem C | def@0x27bc78;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tnetconnection` | modulo_dado_ou_rotulo | M+0xde8cc; S=0x1024bc68; sem C | def@0x27bc89;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tnetpacket` | modulo_dado_ou_rotulo | M+0xde848; S=0x1024bbe4; sem C | def@0x27bc9d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tnetserver` | modulo_dado_ou_rotulo | M+0xde95c; S=0x1024bcf8; sem C | def@0x27bcad;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tnetwindow` | modulo_dado_ou_rotulo | M+0xde890; S=0x1024bc2c; sem C | def@0x27bcbd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tpickedtri` | modulo_dado_ou_rotulo | M+0xde260; S=0x1024b5fc; sem C | def@0x27bccd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tsound` | modulo_dado_ou_rotulo | M+0xde7bc; S=0x1024bb58; sem C | def@0x27bcdd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tsoundchannel` | modulo_dado_ou_rotulo | M+0xde804; S=0x1024bba0; sem C | def@0x27bce9;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tsoundgroup` | modulo_dado_ou_rotulo | M+0xde71c; S=0x1024bab8; sem C | def@0x27bcfc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tsoundparams` | modulo_dado_ou_rotulo | M+0xde760; S=0x1024bafc; sem C | def@0x27bd0d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttaccentmap` | modulo_dado_ou_rotulo | M+0xdddb4; S=0x1024b150; sem C | def@0x27bd1f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttackedserverinfo` | modulo_dado_ou_rotulo | M+0xdfbec; S=0x1024cf88; sem C | def@0x27bd30;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttadminwindow` | modulo_dado_ou_rotulo | M+0xe0980; S=0x1024dd1c; sem C | def@0x27bd47;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttanchor` | modulo_dado_ou_rotulo | M+0xdede4; S=0x1024c180; sem C | def@0x27bd5a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttangles` | modulo_dado_ou_rotulo | M+0xddf04; S=0x1024b2a0; sem C | def@0x27bd68;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttarray` | modulo_dado_ou_rotulo | M+0xdf7f8; S=0x1024cb94; sem C | def@0x27bd76;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttarrayiterator` | modulo_dado_ou_rotulo | M+0xdf840; S=0x1024cbdc; sem C | def@0x27bd83;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttavatar` | modulo_dado_ou_rotulo | M+0xe08c0; S=0x1024dc5c; sem C | def@0x27bd98;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttavataraction` | modulo_dado_ou_rotulo | M+0xe0750; S=0x1024daec; sem C | def@0x27bda6;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttavataranim` | modulo_dado_ou_rotulo | M+0xe07dc; S=0x1024db78; sem C | def@0x27bdba;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttavatarmodel` | modulo_dado_ou_rotulo | M+0xe0834; S=0x1024dbd0; sem C | def@0x27bdcc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttballon` | modulo_dado_ou_rotulo | M+0xe020c; S=0x1024d5a8; sem C | def@0x27bddf;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttbutton` | modulo_dado_ou_rotulo | M+0xdeda8; S=0x1024c144; sem C | def@0x27bded;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttcensorarea` | modulo_dado_ou_rotulo | M+0xe0174; S=0x1024d510; sem C | def@0x27bdfb;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttchatwnd` | modulo_dado_ou_rotulo | M+0xe09c8; S=0x1024dd64; sem C | def@0x27be0d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttclient` | modulo_dado_ou_rotulo | M+0xe02a4; S=0x1024d640; sem C | def@0x27be1c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttclock` | modulo_dado_ou_rotulo | M+0xdf10c; S=0x1024c4a8; sem C | def@0x27be2a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttcolor` | modulo_dado_ou_rotulo | M+0xdeaac; S=0x1024be48; sem C | def@0x27be37;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttcreditsmenu` | modulo_dado_ou_rotulo | M+0xe12dc; S=0x1024e678; sem C | def@0x27be44;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttdatafile` | modulo_dado_ou_rotulo | M+0xdf528; S=0x1024c8c4; sem C | def@0x27be57;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttdatanode` | modulo_dado_ou_rotulo | M+0xdf4e4; S=0x1024c880; sem C | def@0x27be67;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttemitter` | modulo_dado_ou_rotulo | M+0xde0cc; S=0x1024b468; sem C | def@0x27be77;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttfemalebots` | modulo_dado_ou_rotulo | M+0xe134c; S=0x1024e6e8; sem C | def@0x27be86;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame` | modulo_dado_ou_rotulo | M+0xe008c; S=0x1024d428; sem C | def@0x27be98;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_duckshot` | modulo_dado_ou_rotulo | M+0xdfcf0; S=0x1024d08c; sem C | def@0x27bea4;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_duckshot_shots` | modulo_dado_ou_rotulo | M+0xdfd80; S=0x1024d11c; sem C | def@0x27beb9;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_forca` | modulo_dado_ou_rotulo | M+0xdfdb4; S=0x1024d150; sem C | def@0x27bed4;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_forca_letters` | modulo_dado_ou_rotulo | M+0xdfe14; S=0x1024d1b0; sem C | def@0x27bee6;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_guess` | modulo_dado_ou_rotulo | M+0xdfe5c; S=0x1024d1f8; sem C | def@0x27bf00;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_memoria` | modulo_dado_ou_rotulo | M+0xdfeb4; S=0x1024d250; sem C | def@0x27bf12;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgame_puzzle` | modulo_dado_ou_rotulo | M+0xdfefc; S=0x1024d298; sem C | def@0x27bf26;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgameconsole` | modulo_dado_ou_rotulo | M+0xe0480; S=0x1024d81c; sem C | def@0x27bf39;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgamesounds` | modulo_dado_ou_rotulo | M+0xe06dc; S=0x1024da78; sem C | def@0x27bf4c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgamewon` | modulo_dado_ou_rotulo | M+0xe13b0; S=0x1024e74c; sem C | def@0x27bf5e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgridmap` | modulo_dado_ou_rotulo | M+0xdf5f4; S=0x1024c990; sem C | def@0x27bf6d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgridpath` | modulo_dado_ou_rotulo | M+0xdf77c; S=0x1024cb18; sem C | def@0x27bf7c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgridwaypoint` | modulo_dado_ou_rotulo | M+0xdf734; S=0x1024cad0; sem C | def@0x27bf8c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgridxform` | modulo_dado_ou_rotulo | M+0xdf59c; S=0x1024c938; sem C | def@0x27bfa0;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttgui` | modulo_dado_ou_rotulo | M+0xdeb5c; S=0x1024bef8; sem C | def@0x27bfb1;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttguievent` | modulo_dado_ou_rotulo | M+0xdebdc; S=0x1024bf78; sem C | def@0x27bfbc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttguisounds` | modulo_dado_ou_rotulo | M+0xdff98; S=0x1024d334; sem C | def@0x27bfcc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttguitimer` | modulo_dado_ou_rotulo | M+0xdec20; S=0x1024bfbc; sem C | def@0x27bfdd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tthud` | modulo_dado_ou_rotulo | M+0xdf97c; S=0x1024cd18; sem C | def@0x27bfed;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttimageinfo` | modulo_dado_ou_rotulo | M+0xde154; S=0x1024b4f0; sem C | def@0x27bff8;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttinfoclient` | modulo_dado_ou_rotulo | M+0xdfc2c; S=0x1024cfc8; sem C | def@0x27c009;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttinfoserver` | modulo_dado_ou_rotulo | M+0xdfb34; S=0x1024ced0; sem C | def@0x27c01b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttinterfacewnd` | modulo_dado_ou_rotulo | M+0xe0ab8; S=0x1024de54; sem C | def@0x27c02d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttjoinmulti` | modulo_dado_ou_rotulo | M+0xe110c; S=0x1024e4a8; sem C | def@0x27c041;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttkeycfg` | modulo_dado_ou_rotulo | M+0xdde0c; S=0x1024b1a8; sem C | def@0x27c052;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlangfile` | modulo_dado_ou_rotulo | M+0xde6e8; S=0x1024ba84; sem C | def@0x27c060;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlanmenu` | modulo_dado_ou_rotulo | M+0xe1020; S=0x1024e3bc; sem C | def@0x27c070;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttline` | modulo_dado_ou_rotulo | M+0xdf560; S=0x1024c8fc; sem C | def@0x27c07f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlist` | modulo_dado_ou_rotulo | M+0xdf8c0; S=0x1024cc5c; sem C | def@0x27c08b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlistiterator` | modulo_dado_ou_rotulo | M+0xdf904; S=0x1024cca0; sem C | def@0x27c097;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlistnode` | modulo_dado_ou_rotulo | M+0xdf878; S=0x1024cc14; sem C | def@0x27c0ab;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlobby` | modulo_dado_ou_rotulo | M+0xe05ac; S=0x1024d948; sem C | def@0x27c0bb;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttloddata` | modulo_dado_ou_rotulo | M+0xdf9c4; S=0x1024cd60; sem C | def@0x27c0c8;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttlog` | modulo_dado_ou_rotulo | M+0xde9e8; S=0x1024bd84; sem C | def@0x27c0d7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttmalebots` | modulo_dado_ou_rotulo | M+0xe1318; S=0x1024e6b4; sem C | def@0x27c0e2;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttmaseclient` | modulo_dado_ou_rotulo | M+0xdfa84; S=0x1024ce20; sem C | def@0x27c0f2;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttmaselist` | modulo_dado_ou_rotulo | M+0xdfaf8; S=0x1024ce94; sem C | def@0x27c104;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttmenuswindow` | modulo_dado_ou_rotulo | M+0xe0ecc; S=0x1024e268; sem C | def@0x27c114;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttmultimenu` | modulo_dado_ou_rotulo | M+0xe0fe0; S=0x1024e37c; sem C | def@0x27c127;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttobjectactionparams` | modulo_dado_ou_rotulo | M+0xe0c0c; S=0x1024dfa8; sem C | def@0x27c138;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttobjectparams` | modulo_dado_ou_rotulo | M+0xe0c54; S=0x1024dff0; sem C | def@0x27c152;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttobjectslot` | modulo_dado_ou_rotulo | M+0xe0bb4; S=0x1024df50; sem C | def@0x27c166;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttoptionsmenu` | modulo_dado_ou_rotulo | M+0xe120c; S=0x1024e5a8; sem C | def@0x27c178;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttoptionsvideo` | modulo_dado_ou_rotulo | M+0xe12a4; S=0x1024e640; sem C | def@0x27c18b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttparticle` | modulo_dado_ou_rotulo | M+0xde06c; S=0x1024b408; sem C | def@0x27c19f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttparticle_color` | modulo_dado_ou_rotulo | M+0xddf78; S=0x1024b314; sem C | def@0x27c1af;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttparticle_def` | modulo_dado_ou_rotulo | M+0xde014; S=0x1024b3b0; sem C | def@0x27c1c5;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttparticle_range` | modulo_dado_ou_rotulo | M+0xddf40; S=0x1024b2dc; sem C | def@0x27c1d9;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttparticle_vector` | modulo_dado_ou_rotulo | M+0xddfb4; S=0x1024b350; sem C | def@0x27c1ef;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttplayer` | modulo_dado_ou_rotulo | M+0xe03fc; S=0x1024d798; sem C | def@0x27c206;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpophost` | modulo_dado_ou_rotulo | M+0xe1064; S=0x1024e400; sem C | def@0x27c214;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopip` | modulo_dado_ou_rotulo | M+0xe10b8; S=0x1024e454; sem C | def@0x27c223;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopmenu` | modulo_dado_ou_rotulo | M+0xe0e5c; S=0x1024e1f8; sem C | def@0x27c230;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopmenuparams` | modulo_dado_ou_rotulo | M+0xe0d84; S=0x1024e120; sem C | def@0x27c23f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopmenutype` | modulo_dado_ou_rotulo | M+0xe0dec; S=0x1024e188; sem C | def@0x27c254;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopspass` | modulo_dado_ou_rotulo | M+0xe1184; S=0x1024e520; sem C | def@0x27c267;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopupqueue` | modulo_dado_ou_rotulo | M+0xe053c; S=0x1024d8d8; sem C | def@0x27c277;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpopupwindow` | modulo_dado_ou_rotulo | M+0xe04f0; S=0x1024d88c; sem C | def@0x27c289;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttprogressbar` | modulo_dado_ou_rotulo | M+0xdeec4; S=0x1024c260; sem C | def@0x27c29c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttprovas` | modulo_dado_ou_rotulo | M+0xdfc7c; S=0x1024d018; sem C | def@0x27c2af;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttpvs` | modulo_dado_ou_rotulo | M+0xde588; S=0x1024b924; sem C | def@0x27c2bd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttquickhelp` | modulo_dado_ou_rotulo | M+0xe0b80; S=0x1024df1c; sem C | def@0x27c2c8;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttrallypoint` | modulo_dado_ou_rotulo | M+0xe0cc8; S=0x1024e064; sem C | def@0x27c2d9;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttrect` | modulo_dado_ou_rotulo | M+0xdea6c; S=0x1024be08; sem C | def@0x27c2eb;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttregmulti` | modulo_dado_ou_rotulo | M+0xe11c4; S=0x1024e560; sem C | def@0x27c2f7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttreportline` | modulo_dado_ou_rotulo | M+0xe03b8; S=0x1024d754; sem C | def@0x27c307;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttris` | modulo_dado_ou_rotulo | M+0xdf45c; S=0x1024c7f8; sem C | def@0x27c319;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttscrollbar` | modulo_dado_ou_rotulo | M+0xdef18; S=0x1024c2b4; sem C | def@0x27c324;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttscrollsets` | modulo_dado_ou_rotulo | M+0xdfa44; S=0x1024cde0; sem C | def@0x27c335;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttscrolltext` | modulo_dado_ou_rotulo | M+0xdfa0c; S=0x1024cda8; sem C | def@0x27c347;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttserver` | modulo_dado_ou_rotulo | M+0xe00e4; S=0x1024d480; sem C | def@0x27c359;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttserverinfo` | modulo_dado_ou_rotulo | M+0xdfb88; S=0x1024cf24; sem C | def@0x27c367;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttsinglemenu` | modulo_dado_ou_rotulo | M+0xe0f68; S=0x1024e304; sem C | def@0x27c379;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttsortqueue` | modulo_dado_ou_rotulo | M+0xdf93c; S=0x1024ccd8; sem C | def@0x27c38b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttstack` | modulo_dado_ou_rotulo | M+0xdf7b8; S=0x1024cb54; sem C | def@0x27c39c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttstatic` | modulo_dado_ou_rotulo | M+0xdf0d4; S=0x1024c470; sem C | def@0x27c3a9;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttable` | modulo_dado_ou_rotulo | M+0xdf068; S=0x1024c404; sem C | def@0x27c3b7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttablecell` | modulo_dado_ou_rotulo | M+0xdef60; S=0x1024c2fc; sem C | def@0x27c3c4;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttablecol` | modulo_dado_ou_rotulo | M+0xdefe8; S=0x1024c384; sem C | def@0x27c3d5;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttablerow` | modulo_dado_ou_rotulo | M+0xdefa4; S=0x1024c340; sem C | def@0x27c3e5;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttaskslobby` | modulo_dado_ou_rotulo | M+0xdff44; S=0x1024d2e0; sem C | def@0x27c3f5;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttextinput` | modulo_dado_ou_rotulo | M+0xdee54; S=0x1024c1f0; sem C | def@0x27c407;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttextinputhistory` | modulo_dado_ou_rotulo | M+0xdee18; S=0x1024c1b4; sem C | def@0x27c418;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttimer` | modulo_dado_ou_rotulo | M+0xde194; S=0x1024b530; sem C | def@0x27c430;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tttooltip` | modulo_dado_ou_rotulo | M+0xdeaf4; S=0x1024be90; sem C | def@0x27c43d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttwall` | modulo_dado_ou_rotulo | M+0xe0014; S=0x1024d3b0; sem C | def@0x27c44c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttwaterripple` | modulo_dado_ou_rotulo | M+0xe01c8; S=0x1024d564; sem C | def@0x27c458;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttwindow` | modulo_dado_ou_rotulo | M+0xded10; S=0x1024c0ac; sem C | def@0x27c46b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttwindowskin` | modulo_dado_ou_rotulo | M+0xdecb8; S=0x1024c054; sem C | def@0x27c479;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttwmessage` | modulo_dado_ou_rotulo | M+0xdec60; S=0x1024bffc; sem C | def@0x27c48b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_ttworldparams` | modulo_dado_ou_rotulo | M+0xe0c94; S=0x1024e030; sem C | def@0x27c49b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_tuntweenparams` | modulo_dado_ou_rotulo | M+0xde69c; S=0x1024ba38; sem C | def@0x27c4ae;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vanglesix` | modulo_dado_ou_rotulo | M+0xddac0; S=0x1024ae5c; sem C | def@0x27c4c2;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vanglesiy` | modulo_dado_ou_rotulo | M+0xddac4; S=0x1024ae60; sem C | def@0x27c4d1;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vanglesiz` | modulo_dado_ou_rotulo | M+0xddac8; S=0x1024ae64; sem C | def@0x27c4e0;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vbchoosecolorfailedflaga101b6` | modulo_dado_ou_rotulo | M+0xddc40; S=0x1024afdc; sem C | def@0x27c4ef;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vcharset_full` | modulo_dado_ou_rotulo | M+0xddb7c; S=0x1024af18; sem C | def@0x27c512;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vcharset_specialfull` | modulo_dado_ou_rotulo | M+0xddb58; S=0x1024aef4; sem C | def@0x27c525;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vcurguid16` | modulo_dado_ou_rotulo | M+0xddb20; S=0x1024aebc; sem C | def@0x27c53f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vcurguid32` | modulo_dado_ou_rotulo | M+0xddb24; S=0x1024aec0; sem C | def@0x27c54f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vcurguid8` | modulo_dado_ou_rotulo | M+0xddb1c; S=0x1024aeb8; sem C | def@0x27c55f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vfim_de_prova` | modulo_dado_ou_rotulo | M+0xddcf4; S=0x1024b090; sem C | def@0x27c56e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxent` | modulo_dado_ou_rotulo | M+0xddb30; S=0x1024aecc; sem C | def@0x27c581;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxsx` | modulo_dado_ou_rotulo | M+0xddb40; S=0x1024aedc; sem C | def@0x27c591;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxsy` | modulo_dado_ou_rotulo | M+0xddb44; S=0x1024aee0; sem C | def@0x27c5a0;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxsz` | modulo_dado_ou_rotulo | M+0xddb48; S=0x1024aee4; sem C | def@0x27c5af;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxx` | modulo_dado_ou_rotulo | M+0xddb34; S=0x1024aed0; sem C | def@0x27c5be;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxy` | modulo_dado_ou_rotulo | M+0xddb38; S=0x1024aed4; sem C | def@0x27c5cc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_bboxz` | modulo_dado_ou_rotulo | M+0xddb3c; S=0x1024aed8; sem C | def@0x27c5da;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_catsprite` | modulo_dado_ou_rotulo | M+0xddd08; S=0x1024b0a4; sem C | def@0x27c5e8;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_cleargetkey` | modulo_dado_ou_rotulo | M+0xddab0; S=0x1024ae4c; sem C | def@0x27c5fa;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_clientlogin` | modulo_dado_ou_rotulo | M+0xddd80; S=0x1024b11c; sem C | def@0x27c60e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_clientpass` | modulo_dado_ou_rotulo | M+0xddd88; S=0x1024b124; sem C | def@0x27c622;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_curtestmenu` | modulo_dado_ou_rotulo | M+0xddcfc; S=0x1024b098; sem C | def@0x27c635;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_datafile` | modulo_dado_ou_rotulo | M+0xddda0; S=0x1024b13c; sem C | def@0x27c649;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_divespotsx` | modulo_dado_ou_rotulo | M+0xddd38; S=0x1024b0d4; sem C | def@0x27c65a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_divespotsy` | modulo_dado_ou_rotulo | M+0xddd48; S=0x1024b0e4; sem C | def@0x27c66d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_drive_letter` | modulo_dado_ou_rotulo | M+0xddc88; S=0x1024b024; sem C | def@0x27c680;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_fdeltatime` | modulo_dado_ou_rotulo | M+0xddab8; S=0x1024ae54; sem C | def@0x27c695;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_game` | modulo_dado_ou_rotulo | M+0xddcec; S=0x1024b088; sem C | def@0x27c6a8;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_gameconsole` | modulo_dado_ou_rotulo | M+0xddd04; S=0x1024b0a0; sem C | def@0x27c6b5;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_gameskeleton` | modulo_dado_ou_rotulo | M+0xddab4; S=0x1024ae50; sem C | def@0x27c6c9;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_gamesounds` | modulo_dado_ou_rotulo | M+0xddd28; S=0x1024b0c4; sem C | def@0x27c6de;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_gamewon` | modulo_dado_ou_rotulo | M+0xddd9c; S=0x1024b138; sem C | def@0x27c6f1;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_got_piece` | modulo_dado_ou_rotulo | M+0xddcc4; S=0x1024b060; sem C | def@0x27c701;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_gridmapcolors` | modulo_dado_ou_rotulo | M+0xddc1c; S=0x1024afb8; sem C | def@0x27c713;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_gui` | modulo_dado_ou_rotulo | M+0xddb4c; S=0x1024aee8; sem C | def@0x27c729;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_guisounds` | modulo_dado_ou_rotulo | M+0xddce4; S=0x1024b080; sem C | def@0x27c735;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_guistrheight` | modulo_dado_ou_rotulo | M+0xddb54; S=0x1024aef0; sem C | def@0x27c747;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_guistrwidth` | modulo_dado_ou_rotulo | M+0xddb50; S=0x1024aeec; sem C | def@0x27c75c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_himode` | modulo_dado_ou_rotulo | M+0xddda4; S=0x1024b140; sem C | def@0x27c770;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_hud` | modulo_dado_ou_rotulo | M+0xddc20; S=0x1024afbc; sem C | def@0x27c77f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_ideltatime` | modulo_dado_ou_rotulo | M+0xddabc; S=0x1024ae58; sem C | def@0x27c78b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_infoclient` | modulo_dado_ou_rotulo | M+0xddc84; S=0x1024b020; sem C | def@0x27c79e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_infoserver` | modulo_dado_ou_rotulo | M+0xddc80; S=0x1024b01c; sem C | def@0x27c7b1;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_langfile` | modulo_dado_ou_rotulo | M+0xddb28; S=0x1024aec4; sem C | def@0x27c7c4;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_lastpickedavatar` | modulo_dado_ou_rotulo | M+0xddcf8; S=0x1024b094; sem C | def@0x27c7d5;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_lastwallstage` | modulo_dado_ou_rotulo | M+0xddcf0; S=0x1024b08c; sem C | def@0x27c7ee;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_lmparams` | modulo_dado_ou_rotulo | M+0xddbf0; S=0x1024af8c; sem C | def@0x27c804;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_loadwindow` | modulo_dado_ou_rotulo | M+0xddd1c; S=0x1024b0b8; sem C | def@0x27c815;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_maseclient` | modulo_dado_ou_rotulo | M+0xddc58; S=0x1024aff4; sem C | def@0x27c828;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_maselist` | modulo_dado_ou_rotulo | M+0xddc5c; S=0x1024aff8; sem C | def@0x27c83b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_menuactivewnd` | modulo_dado_ou_rotulo | M+0xddd7c; S=0x1024b118; sem C | def@0x27c84c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_needupdate` | modulo_dado_ou_rotulo | M+0xddd90; S=0x1024b12c; sem C | def@0x27c862;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_numdivespots` | modulo_dado_ou_rotulo | M+0xddd5c; S=0x1024b0f8; sem C | def@0x27c875;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_olddiveval` | modulo_dado_ou_rotulo | M+0xddd58; S=0x1024b0f4; sem C | def@0x27c88a;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_otempmeshes` | modulo_dado_ou_rotulo | M+0xddaf0; S=0x1024ae8c; sem C | def@0x27c89d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_pickedtri` | modulo_dado_ou_rotulo | M+0xddacc; S=0x1024ae68; sem C | def@0x27c8b1;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_popmenu` | modulo_dado_ou_rotulo | M+0xddd74; S=0x1024b110; sem C | def@0x27c8c3;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_popmenuparams` | modulo_dado_ou_rotulo | M+0xddd70; S=0x1024b10c; sem C | def@0x27c8d3;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_popupwindow` | modulo_dado_ou_rotulo | M+0xddd20; S=0x1024b0bc; sem C | def@0x27c8e9;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_popupwindowresult` | modulo_dado_ou_rotulo | M+0xddd24; S=0x1024b0c0; sem C | def@0x27c8fd;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_rndfemalebots` | modulo_dado_ou_rotulo | M+0xddd98; S=0x1024b134; sem C | def@0x27c917;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_rndmalebots` | modulo_dado_ou_rotulo | M+0xddd94; S=0x1024b130; sem C | def@0x27c92d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_scrolltext` | modulo_dado_ou_rotulo | M+0xddc50; S=0x1024afec; sem C | def@0x27c941;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_scrolltimer` | modulo_dado_ou_rotulo | M+0xddc54; S=0x1024aff0; sem C | def@0x27c954;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_sound` | modulo_dado_ou_rotulo | M+0xddb2c; S=0x1024aec8; sem C | def@0x27c968;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_taskslobby` | modulo_dado_ou_rotulo | M+0xddcdc; S=0x1024b078; sem C | def@0x27c976;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tduckshot` | modulo_dado_ou_rotulo | M+0xddc90; S=0x1024b02c; sem C | def@0x27c989;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tduckshot_shots` | modulo_dado_ou_rotulo | M+0xddc94; S=0x1024b030; sem C | def@0x27c99b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tforca` | modulo_dado_ou_rotulo | M+0xddc9c; S=0x1024b038; sem C | def@0x27c9b3;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tforca_letter` | modulo_dado_ou_rotulo | M+0xddca0; S=0x1024b03c; sem C | def@0x27c9c2;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tguess` | modulo_dado_ou_rotulo | M+0xddca4; S=0x1024b040; sem C | def@0x27c9d8;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tmemoria` | modulo_dado_ou_rotulo | M+0xddca8; S=0x1024b044; sem C | def@0x27c9e7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tmenuswindow` | modulo_dado_ou_rotulo | M+0xddd78; S=0x1024b114; sem C | def@0x27c9f8;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tprovas` | modulo_dado_ou_rotulo | M+0xddc8c; S=0x1024b028; sem C | def@0x27ca0d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_tpuzzle` | modulo_dado_ou_rotulo | M+0xddcc0; S=0x1024b05c; sem C | def@0x27ca1d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_trinormalx` | modulo_dado_ou_rotulo | M+0xddbf4; S=0x1024af90; sem C | def@0x27ca2d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_trinormaly` | modulo_dado_ou_rotulo | M+0xddbf8; S=0x1024af94; sem C | def@0x27ca40;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_trinormalz` | modulo_dado_ou_rotulo | M+0xddbfc; S=0x1024af98; sem C | def@0x27ca53;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_turnedx` | modulo_dado_ou_rotulo | M+0xddad0; S=0x1024ae6c; sem C | def@0x27ca66;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_turnedy` | modulo_dado_ou_rotulo | M+0xddad4; S=0x1024ae70; sem C | def@0x27ca76;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_turnedz` | modulo_dado_ou_rotulo | M+0xddad8; S=0x1024ae74; sem C | def@0x27ca86;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_wall` | modulo_dado_ou_rotulo | M+0xddce8; S=0x1024b084; sem C | def@0x27ca96;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_worldparams` | modulo_dado_ou_rotulo | M+0xddd6c; S=0x1024b108; sem C | def@0x27caa3;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vg_wstream` | modulo_dado_ou_rotulo | M+0xddd00; S=0x1024b09c; sem C | def@0x27cab7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vgcurgent` | modulo_dado_ou_rotulo | M+0xddb0c; S=0x1024aea8; sem C | def@0x27cac7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vgcurgentid` | modulo_dado_ou_rotulo | M+0xddb14; S=0x1024aeb0; sem C | def@0x27cad6;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vgcurgentmeshid` | modulo_dado_ou_rotulo | M+0xddb18; S=0x1024aeb4; sem C | def@0x27cae7;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vgcurglworld` | modulo_dado_ou_rotulo | M+0xddb10; S=0x1024aeac; sem C | def@0x27cafc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vglw_file` | modulo_dado_ou_rotulo | M+0xddb04; S=0x1024aea0; sem C | def@0x27cb0e;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vglw_tos` | modulo_dado_ou_rotulo | M+0xddb08; S=0x1024aea4; sem C | def@0x27cb1d;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vgnumparsed` | modulo_dado_ou_rotulo | M+0xddaec; S=0x1024ae88; sem C | def@0x27cb2b;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_viblitzsyslasterrornumbera101b6` | modulo_dado_ou_rotulo | M+0xddc44; S=0x1024afe0; sem C | def@0x27cb3c;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vplayersmode` | modulo_dado_ou_rotulo | M+0xddce0; S=0x1024b07c; sem C | def@0x27cb61;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vprofile_initialunused` | modulo_dado_ou_rotulo | M+0xddd68; S=0x1024b104; sem C | def@0x27cb73;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vprofile_initialvalue` | modulo_dado_ou_rotulo | M+0xddd60; S=0x1024b0fc; sem C | def@0x27cb8f;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vprofile_maxsum` | modulo_dado_ou_rotulo | M+0xddd64; S=0x1024b100; sem C | def@0x27cbaa;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vsblitzsysdllnamea101b6` | modulo_dado_ou_rotulo | M+0xddc24; S=0x1024afc0; sem C | def@0x27cbbf;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vsblitzsysdllversiona101b6` | modulo_dado_ou_rotulo | M+0xddc34; S=0x1024afd0; sem C | def@0x27cbdc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vsblitzsyslasterrordescriptiona101b6` | modulo_dado_ou_rotulo | M+0xddc48; S=0x1024afe4; sem C | def@0x27cbfc;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
| `_vshot` | modulo_dado_ou_rotulo | M+0xddc98; S=0x1024b034; sem C | def@0x27cc26;E01/E02 | L01-T:tipo_extensao_nao_demonstrados |
