# Callgraph BBB3D — análise de distribuição

Fonte: `docs/wave4/data/callgraph-bbb.txt` (100 funções mais chamadas).

## Distribuição observada

- Lista ordenada decrescente, de `FUN_10069565` (596 chamadas) a `FUN_100b4d56` (22 chamadas).
- Concentração forte no topo: as 10 primeiras somam ~2621 chamadas (top1=596, top2=468, top3=379, top4/top5=238 cada). Isso indica distribuição de cauda longa (poucos hubs muito chamados, muitas funções com dezenas de chamadas).
- Faixa intermediária: dezenas de funções entre ~100 e ~30 chamadas, sugerindo código de apoio reutilizado.
- Base da lista: ~20–30 chamadas, provavelmente funções de lógica mais específicas ou helpers locais.

## Runtime vs. lógica (hipótese a verificar)

- Os nós com maior contagem (centenas de chamadas) são candidatos a utilitários de runtime/infraestrutura (alocação, tabelas, despacho, acesso a estruturas), não necessariamente lógica de jogo, porque a frequência extrema é típica de helpers genéricos.
- Funções com contagens moderadas/baixas (dezenas) são mais prováveis de representar lógica de jogo ou módulos específicos.
- Sem nomes simbólicos/decompilação, a classificação é inferência estatística; não confirmada.

## Hubs prováveis

- `FUN_10069565` — 596 (maior hub).
- `FUN_10001fd7` — 468.
- `FUN_1007622c` — 379.
- `FUN_100694b4` e `FUN_10069550` — 238 cada (par adjacente, possível get/set ou wrappers).
- `FUN_10091bd9` — 157; `FUN_10031070` — 155; `FUN_10076400` — 151; `FUN_10001e5b` — 126; `FUN_10079cd3` — 113.

## Padrões notáveis

- Pares de funções adjacentes com contagens idênticas ou próximas (ex.: `FUN_100694b4`/`FUN_10069550`, `FUN_10092475`/`FUN_100924e5`, `FUN_100bf750`/`FUN_100bf773`, `FUN_100b8d4f`/`FUN_100b8d85`) sugerem funções emparelhadas (get/set, encode/decode) ou wrappers consecutivos.
- Agrupamento por faixa de endereço sugere múltiplos módulos; hubs principais concentram-se em `0x10069xxx`, `0x10001xxx` e `0x10076xxx`.

## Limitações

- Dados apenas de contagem de chamadas, sem assinaturas, callers/callees nem decompilação. Identificação de runtime vs. lógica requer inspeção adicional.
