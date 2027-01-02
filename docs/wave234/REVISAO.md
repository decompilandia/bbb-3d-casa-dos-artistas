# Onda 234 — revisão contra as fontes

28 funções BBB, as últimas pendentes. Fila em `tools/tasks-wave234.json`,
gerada pelo mesmo bloco Python de seleção do executor, com `W=234`, após
concluir a onda 233. Mantido o formato da fila; seus campos de provedor não
significam execução. Nenhum harness ou provedor foi chamado. Todos os corpos
completos dos `.c` em `~/workspace/bbb-3d/decomp` foram lidos e traduzidos
localmente. Casa já estava completa.

## Pontos conferidos

| Entradas BBB | Operação exata preservada |
| --- | --- |
| `100586d0`, `10034470` | Chamam `FUN_10041330()`. |
| `10030472`, `10001c0b` | Chamam `FUN_100687d4()`. |
| `10030448`, `10001be1` | Chamam `FUN_100682bf()`. |
| `10026f41`, `10026f36`, `10026f2b` | Chamam respectivamente `FUN_10025def()`, `FUN_10025deb()` e `FUN_10025de7()`; destinos distintos preservados. |
| `100135d6` | Chama `FUN_10026b51()`. |
| `1000f6f3`, `1000f6eb` | Chamam respectivamente `FUN_1000f75a()` e `FUN_1000f6fb()`. |
| `1000f68e`, `1000f685` | Chamam respectivamente `FUN_1000f6f3()` e `FUN_1000f6eb()`; os níveis de encaminhamento não foram achatados. |
| `100384d0` | Retorna `0xfffffffd` como `undefined4`; -3 é a interpretação com sinal desse padrão de 32 bits, não um contrato recuperado. |
| `100c591c`, `100c4f96` | Retornam zero como `undefined4` (quatro bytes). |
| `1008ef6f`, `10001479` | Retornam `1` como `undefined1` (um byte), sem atribuir sucesso como fato. |
| `100698c6` | Retorna zero como `undefined1`, sem atribuir falha como fato. |
| `100cb13a`, `1008efa6`, `1007e735`, `1007d713`, `100698d3`, `10050e90`, `10036d90`, `10036830` | Corpos `void` contendo apenas `return;`, sem acrescentar operação ou finalidade. |

Os 14 wrappers fazem uma chamada cada, sem argumentos explícitos, seguida
de retorno `void`. Não capturam, testam ou encaminham explicitamente resultado.
Todos os nomes propostos e interpretações adicionais estão marcados como
inferência. Cada relatório contém parâmetros, retorno, passos, acessos,
chamadas, limites, SHA-256 da fonte e forma C integral como pseudocódigo
conservador, no padrão das ondas anteriores.

## Validação e estado final

- 28/28 relatórios não vazios, cada um com mais de 900 caracteres.
- Ondas 233 e 234 verificadas juntas: **64/64** hashes e corpos integrais
  correspondem às respectivas fontes; nenhuma entrada nova duplicada.
- Comparação completa entre conjuntos de `.c` e relatórios por jogo:
  **7.799/7.799** documentadas; BBB **4.083/4.083** e Casa **3.716/3.716**.
  Zero ausências, zero endereços documentados fora das fontes, zero duplicatas
  em ambos os jogos. Essa comparação verifica cobertura, não audita novamente
  a exatidão semântica dos relatórios históricos.
- `W=235` preparado ao terminar esta onda; sintaxe do executor conferida com
  `bash -n tools/run-waves-nb.sh`. Nenhuma onda 235 foi iniciada.
- Inventário inicial da próxima fase em `docs/FASE2-inventario.md`, ancorado
  nas traduções e com lacunas explícitas. Não é implementação de jogo.

Foram executadas seleção das filas, tradução local e verificações documentais.
Não houve tentativa de enxame, nova exportação Ghidra ou desempacotamento.
Não foram executados jogo, renderização, gameplay ou rede. Os 100% medem
análise documental dos corpos exportados, sem demonstrar que a exportação
recupera toda a lógica do executável. Ainda não existe jogo jogável no repo.

## Versionamento nesta sessão

HEAD inicial: `0e605dd` (`onda 232`), mantido. Sem escrita em `.git`, `git add`
ou commit, conforme instrução; filas, relatórios e W ficam para o orquestrador.
`.brief-sol.md`, `.sol.log` e `.sol-driver.log` não foram alterados.
