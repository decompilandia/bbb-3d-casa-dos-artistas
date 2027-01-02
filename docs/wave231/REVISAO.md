# Onda 231 — revisão contra as fontes

62 funções: 36 BBB e as 26 restantes de Casa, selecionadas pelo mesmo critério
de tamanho decrescente de `tools/run-waves-nb.sh`. A lista completa está em
`tools/tasks-wave231.json`.

O executor gerou a fila e executou `tools/nemotron-beam-swarm.py` somente para
ela. Nemotron e Beam voltaram a falhar com `[Errno 1] Operation not permitted`.
O harness terminou com `RESULT wall=10s ok=0/62`, ambos os provedores parados,
sem relatórios aproveitáveis. O executor retornou código 1; não houve nova
execução do enxame. Os 62 corpos completos dos `.c` foram lidos e traduzidos
localmente. Não houve texto de provedor a corrigir: todos os relatórios são
análises diretas das fontes.

## Pontos conferidos

| Funções | Fidelidade preservada |
| --- | --- |
| BBB `10045f00`, `10044c30` | Retornam a base direta mais `0x38` e `0x18`, respectivamente; não desreferenciam a base nem leem campos. |
| BBB `1001e07f` | Chama `FUN_1001e05e(0x1234)` e retorna `1` em `undefined1`, sem testar o resultado do destino. |
| BBB `1006c61d`, `1006c611`, `10069c96`, `10069c8a`, `10069bdb`, `10069bcf`, `100698ba`, `100698ae`, `100694a8`, `1006949c`, `10068607`, `100685fb` | Uma chamada a `FUN_10075bff(&LAB_100031ca)` em cada corpo. Endereços de função distintos mantidos, mesmo com corpos iguais. |
| BBB `100698d4` | O argumento é `&LAB_100698e0`, não o rótulo compartilhado `100031ca`. |
| BBB `100687be`, `1006878f`, `1006874b`, `10068707`, `100686d8`, `100686ab`, `1006867e`, `10068651`, `10068627` | Argumentos respectivos de `FUN_10075bff`: `&LAB_100687ca`, `&LAB_1006879b`, `&LAB_10068757`, `&LAB_10068713`, `&LAB_100686e4`, `&LAB_100686b7`, `&LAB_1006868a`, `&LAB_1006865d`, `&LAB_10068633`. |
| BBB `100682a9`, `1006827a`, `1006824b`, `1006821e`, `100681da`, `100681ab`, `1006817e` | Argumentos respectivos de `FUN_10075bff`: `&LAB_100682b5`, `&LAB_10068286`, `&LAB_10068257`, `&LAB_1006822a`, `&LAB_100681e6`, `&LAB_100681b7`, `&LAB_1006818a`. |
| BBB `1003047c`, `10030452`, `1002cb21`, `1002afd7` | Argumentos respectivos de `FUN_10075bff`: `&LAB_10030488`, `&LAB_1003045e`, `&LAB_1002cb2d`, `&LAB_1002afe3`. Passagem de endereço de código não foi convertida em registro de callback como fato. |
| Casa `1009a9b0` | Chama exatamente `__ctrandisp2()`; wrapper `void`, sem retorno explícito do resultado. |
| Casa `1008bd28`, `10001c04`; `1008bcfe`, `10001bda` | Chamam respectivamente `FUN_1008beb5()` e `FUN_1008b933()`, mantendo cada identidade. |
| Casa `1007c6d0`, `10059e20`; `10077610`; `10047e60`, `10047e50` | Chamam respectivamente `FUN_10067150()`; `FUN_10087df0()`; `FUN_10045a20()` e `FUN_10045a10()`. Sem argumentos explícitos, todos `void`. |
| Casa `10004040` | Retorno `undefined4` com padrão `0xfffffffd`; -3 é apenas sua interpretação com sinal em 32 bits. |
| Casa `100ce793`, `10009350`, `1000146e`; `1008d078` | Retorno `undefined1`: `1` no primeiro grupo, `0` no último. Não transformar automaticamente em semântica de sucesso/falha. |
| Casa `100acdf0`, `100a8958` | Retorno `undefined4` igual a zero; preservar a largura de quatro bytes. |
| Casa `100f989f`, `100cdaeb`, `100a2c25`, `1008d085`, `10068ae0`, `1005c360`, `10055a60`, `1002a7d0`, `10023780` | Corpos `void` contendo somente `return;`; nenhuma operação ou finalidade adicional inventada. |

Nomes propostos e interpretações além do corpo estão marcados como inferência.
Cada relatório inclui parâmetros e retorno, passos, acessos diretos, chamadas,
limites, SHA-256 da fonte e pseudocódigo conservador integral. Estes trechos
não demonstram layouts completos ou semântica de gameplay.

## Validação e estado

- 62/62 relatórios não vazios, cada um com mais de 900 caracteres.
- SHA-256 de cada fonte e correspondência integral do bloco C conferidos.
- Nenhum dos 62 endereços já tinha relatório do mesmo jogo em outra onda.
- Contagem ao concluir esta onda, por conjuntos de endereços:
  **7.699/7.799** documentadas; BBB **3.983/4.083**, faltam **100**;
  Casa **3.716/3.716**, faltam **0**.
- `bash -n tools/run-waves-nb.sh` passou; `W=232` preparado após concluir
  esta onda. O executor continua limitado a uma onda, sem commit automático.

Foram executadas a geração da fila, a tentativa do harness, a tradução local
e as verificações documentais. O acesso aos provedores não funcionou.
Não foram executados jogo, renderização, gameplay ou rede dos jogos. A cobertura
mede análise documental; não representa uma reimplementação jogável, compilação
ou teste dos jogos originais. Desempacotamento e exportação Ghidra são ferramentas
já existentes e não foram executados nesta onda.

## Versionamento nesta sessão

HEAD inicial confirmado: `9a5c544` (`onda 230`), já commitado pelo orquestrador.
A revisão da 230 descreve o estado de sua própria sessão e não o HEAD atual.
Por instrução do usuário, não houve tentativa de escrita em `.git`, `git add`
ou commit. A fila, os relatórios e o executor ficam prontos para o orquestrador.
`.brief-sol.md`, `.sol.log` e `.sol-driver.log` não foram alterados.
A continuação foi concluída e registrada em `docs/wave232/REVISAO.md`; seus
totais não estão incluídos nos números de conclusão da 231 acima. O valor
intermediário `W=232` foi depois avançado para `W=233` ao concluir a 232.
