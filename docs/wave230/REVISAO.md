# Onda 230 — revisão contra as fontes

72 funções: 36 BBB e 36 Casa, selecionadas pelo mesmo critério de tamanho
decrescente de `tools/run-waves-nb.sh`. A lista completa está em
`tools/tasks-wave230.json`.

O harness `tools/nemotron-beam-swarm.py` foi executado somente para esta lista.
Os dois provedores falharam com `[Errno 1] Operation not permitted`; a tentativa
foi interrompida com Ctrl-C (saída 130), sem deixar o harness rodando. Nenhum
relatório de provedor foi aproveitado. Os 72 itens foram traduzidos localmente,
com os corpos completos dos respectivos `.c` lidos e conferidos. Portanto não
há correções de texto do enxame a atribuir nesta onda: houve substituição dos
itens sem saída por análise direta da fonte.

## Pontos conferidos

| Funções | Fidelidade preservada |
| --- | --- |
| BBB `1004fd90` | Uma escrita de quatro bytes em `base + 0x254`; não inventar os campos anteriores ou o tamanho total da estrutura. |
| BBB `100a7c19`, `100a7c26`, `100a7c33` | Desreferenciar `param_1` antes de somar cinco; ler um byte; retornar a máscara `1`, `2` ou `4`, sem conversão booleana adicional. |
| BBB `10048af0` | `*param_1 + 0x24`: base indireta, sem leitura no endereço calculado. |
| BBB `10047880`, `100475f0`, `10047600`, `100475e0`, `10045f20`, `10045f10` | Soma direta à base: respectivamente `0x164`, `0x11c`, `0xe4`, `0xf8`, `0x28`, `0x44`; nenhum campo é lido. |
| BBB `10004734` | Encaminha `param_1 + 4`, sem desreferenciar. |
| BBB `100a8574`, `10040040` | O primeiro zera 16 bytes; o segundo zera só uma palavra de quatro bytes. |
| BBB `100775c0`, `10077360` | Entrada implícita `in_ST0`, conversão explícita para `double`, duas chamadas na ordem original. |
| BBB `1009490a` | Chamada indireta via o valor de `DAT_100d10c4`, sem inventar o destino. |
| BBB `1000100a`, `10019db0` | Endereços de locais de um byte versus endereço de posição da pilha; assinaturas incompletas não foram substituídas por contratos inventados. |
| BBB `10003dfc` | Duas chamadas consecutivas de `FUN_10003fba`, preservadas. |
| BBB `10011857` | Guarda o retorno de `FUN_100202ba(0)` e retorna `1` sem testar o resultado. |
| Casa `100d2420` | `_malloc(param_1)` em wrapper declarado `void`: retorno de ponteiro não foi acrescentado silenciosamente. |
| Casa `10001be4` | Passa o endereço de código `&LAB_10001bf0`, sem afirmar registro de callback como fato. |
| Demais wrappers e acessores | Destinos, ordem, argumentos constantes, globais e retornos mantidos conforme cada `.c`; funções com corpos iguais mantêm identidades distintas. |

Nomes propostos e interpretações além do corpo estão marcados como inferência.
Os relatórios não atribuem uma estrutura completa ou significado de gameplay
a estes trechos mínimos. Cada relatório contém parâmetros, passos, acessos
diretos, chamadas, limites e o pseudocódigo conservador completo.

## Validação e estado

- 72/72 relatórios não vazios, cada um com mais de 900 caracteres.
- SHA-256 de cada fonte e correspondência integral de seu bloco C conferidos.
- Nenhum dos 72 endereços já tinha relatório do mesmo jogo em outra onda.
- Contagem por conjuntos de endereços: **7.637/7.799** documentadas;
  BBB **3.947/4.083**, faltam **136**; Casa **3.690/3.716**, faltam **26**.
- `bash -n tools/run-waves-nb.sh` passou. O executor agora faz uma única onda,
  reaproveita a lista em retomadas e deixa revisão e commit manuais; não faz
  `git add -A`, não commita e não escreve logs fora do repositório.

O que foi executado nesta onda: geração da fila, tentativa do harness, tradução
local e verificações documentais. O acesso aos provedores não funcionou.
Não foi executado jogo, renderização, gameplay nem rede; o repositório ainda
não contém reimplementação jogável. A cobertura acima mede análise documental,
não uma compilação ou um teste de execução dos jogos originais. O desempacotador
e a exportação Ghidra são ferramentas já existentes e não foram executados aqui.

## Bloqueio de versionamento nesta sessão

`git add -- docs/wave230 tools/tasks-wave230.json tools/run-waves-nb.sh`
falhou com `Unable to create .../.git/index.lock: Read-only file system`.
O commit `onda 230` não foi criado; HEAD continua `bb350a3` e o índice não
recebeu os arquivos desta onda. O total de 7.637 acima inclui estes 72 relatórios
ainda não commitados; o total no HEAD continua 7.565. `W=231` foi preparado
no arquivo de trabalho para o próximo passo, mas também não está commitado.
A onda 231 não foi iniciada, pois depende do commit da 230. Os três arquivos
`.brief-sol.md`, `.sol.log` e `.sol-driver.log` ficaram fora da tentativa de add.
