# Onda 233 — revisão contra as fontes

36 funções BBB selecionadas pelo bloco Python de `tools/run-waves-nb.sh`,
reutilizado literalmente com `W=233`, sem executar o harness. A fila completa
está em `tools/tasks-wave233.json`; os campos de provedor mantêm o formato
do executor, mas nenhum provedor foi chamado. Casa permanece completa.
Os 36 corpos integrais dos `.c` em `~/workspace/bbb-3d/decomp` foram lidos
e traduzidos localmente, conforme a instrução do usuário.

## Pontos conferidos

| Entradas BBB | Operação exata preservada |
| --- | --- |
| `100687af`, `10068780`, `1006873c` | `FUN_10068a02(0,1)` e retorno `void`. |
| `100686f8` | `FUN_10068b1e(0,1)` e retorno `void`. |
| `1006829a`, `1006826b`, `1006820f` | `FUN_10068481(0,1)` e retorno `void`. |
| `100681cb` | `FUN_10068548(0,1)` e retorno `void`. |
| `1007705a` | `__cintrindisp2()`; preservar a grafia, sem inventar valores de FPU. |
| `1001e203` | Escreve `0` em `DAT_100fad3c`; a declaração e a largura da global não aparecem neste corpo. |
| `10080e1e`, `10080d95`, `1007b515`, `1007b49a`, `1007a845`, `1007a6f7`, `1007a536`, `1007a4d7`, `10079d95`, `10079d3d` | `FUN_1007ace4(9)`; cada endereço mantém relatório próprio. |
| `100686cb`, `1006869e`, `10068671` | `FUN_10068d77(0)`. |
| `1006823e`, `1006819e`, `10068171` | `FUN_100685a7(0)`. |
| `1002d4f8`, `1002d4f2` | Retornam respectivamente `DAT_100fb09c` e `DAT_100fb098` como `undefined4`; não retornam o endereço das globais. |
| `100216df`, `1001e2b8` | `FUN_10001fd7(1)`. |
| `1001ed7a` | `FUN_1001e6e1(0)`; esta é a entrada normal, distinta do arquivo `1001e20b.c` com assinatura de thunk documentado na 232. |
| `100790e0` | `__ctrandisp1()`. |
| `100774e0`, `10077050` | `__ctrandisp2()`, distinto de `__cintrindisp2`. |
| `10068647`, `1006861d` | Respectivamente `FUN_100687d4()` e `FUN_100682bf()`. |

Todos os wrappers acima fazem uma única chamada e retornam sem valor; não
testam nem encaminham explicitamente resultado. Não foram atribuídos nomes
de gameplay aos destinos ou significado às constantes. Nomes propostos e
interpretações adicionais estão marcados como inferência. Cada relatório
contém parâmetros e retorno, passos, acessos, chamadas, limites, SHA-256 da
fonte e forma C integral usada como pseudocódigo conservador.

## Validação e estado

- 36/36 relatórios não vazios, com mais de 900 caracteres.
- Hashes e correspondência integral dos blocos C com os `.c` conferidos.
- Nenhum endereço desta fila tem outro relatório BBB em ondas anteriores.
- Contagem por conjuntos: **7.771/7.799**; BBB **4.055/4.083**, faltam **28**;
  Casa **3.716/3.716**, faltam **0**.
- O valor intermediário preparado após a revisão foi `W=234`; a continuação
  está em `docs/wave234/REVISAO.md`, com seus próprios totais.

Executadas seleção da fila, tradução local e verificações documentais.
Nenhuma tentativa de enxame, desempacotamento ou nova exportação Ghidra.
Não foram executados jogo, renderização, gameplay ou rede. A cobertura é
documental; ainda não há reimplementação jogável.

## Versionamento nesta sessão

HEAD inicial confirmado: `0e605dd` (`onda 232`). Nenhuma escrita em `.git`,
nenhum `git add` ou commit; os arquivos ficam para o orquestrador.
`.brief-sol.md`, `.sol.log` e `.sol-driver.log` não foram alterados.
