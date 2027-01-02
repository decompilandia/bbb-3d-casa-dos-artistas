# Onda 232 — revisão contra as fontes

36 funções de BBB, selecionadas pelo mesmo critério de tamanho decrescente de
`tools/run-waves-nb.sh`. Casa já havia chegado a 3.716/3.716 na onda 231 e não
possui itens nesta fila. A lista completa está em `tools/tasks-wave232.json`.

A geração reutilizou literalmente o bloco Python de seleção do executor, com
`W=232`, sem executar o trecho do harness. Não houve nova tentativa de acesso
aos provedores: a tentativa da 231 já havia terminado com ambos bloqueados por
`[Errno 1] Operation not permitted`. Os 36 corpos completos dos `.c` foram
lidos e traduzidos localmente; nenhum relatório de provedor foi aproveitado.

## Pontos conferidos

As 27 entradas abaixo fazem exatamente uma chamada a `FUN_10075bff`, passando
o endereço de código indicado, e depois retornam sem valor. Nenhuma delas
estabelece por si só que se trate de registro de callback, tratador ou
finalizador; essas interpretações permanecem inferências. Os argumentos são
endereços, não leituras dos conteúdos dos rótulos.

| Arquivo/entrada BBB | Argumento exato de `FUN_10075bff` |
| --- | --- |
| `1002af95` | `&LAB_1002afa1` |
| `1002af5d` | `&LAB_1002af69` |
| `100274f1` | `&LAB_100274fd` |
| `1001f1d6` | `&LAB_1001f1e2` |
| `1001f199` | `&LAB_1001f1a5` |
| `1001f15e` | `&LAB_1001f16a` |
| `1001f123` | `&LAB_1001f12f` |
| `1001e1ed` | `&LAB_1001e1f9` |
| `1001e1b0` | `&LAB_1001e1bc` |
| `10019de7` | `&LAB_10019df3` |
| `10019607` | `&LAB_10019613` |
| `100195ca` | `&LAB_100195d6` |
| `1001958d` | `&LAB_10019599` |
| `1001955f` | `&LAB_100031ca` |
| `10019553` | `&LAB_100031ca` |
| `10017731` | `&LAB_1001773d` |
| `10017703` | `&LAB_100031ca` |
| `100176f7` | `&LAB_100031ca` |
| `100123db` | `&LAB_100123e7` |
| `100119ae` | `&LAB_100119ba` |
| `100100ef` | `&LAB_100100fb` |
| `10003e8f` | `&LAB_10003e9b` |
| `10003e52` | `&LAB_10003e5e` |
| `10003e10` | `&LAB_10003e1c` |
| `10003ddc` | `&LAB_10003de8` |
| `10001c15` | `&LAB_10001c21` |
| `10001beb` | `&LAB_10001bf7` |

| Demais funções BBB | Fidelidade preservada |
| --- | --- |
| `10011bf8`, `10011be6`, `10011bd4` | Chamam `FUN_1002da6e(2)`, `(1)` e `(0)`, respectivamente; em seguida chamam `__ftol()` e retornam `void`. Nenhum argumento ou resultado de FPU foi inventado. O nome sugere conversão, marcada como inferência; o fluxo de valores entre as chamadas não é explícito no C. |
| `1007aba5` | Lê e retorna `PTR_PTR_DAT_100e53c0` como `undefined *`; não retorna `&PTR_PTR_DAT_100e53c0` nem desreferencia o objeto apontado. O nome da global não prova o layout do alvo. |
| `1000bed7` | Chama `FUN_1000bdd2()` e retorna `1` em `undefined1`, sem testar ou encaminhar o resultado da chamada. |
| `1001e20b` | O arquivo tem esse endereço, a assinatura é `void thunk_FUN_1001ed7a(void)` e o corpo chama `FUN_1001e6e1(0)`. As três identidades foram preservadas sem renomeação silenciosa. |
| `1007b350` | Chama `FUN_1007b35f(0,0,1)`; ordem e número dos argumentos preservados; retorno `void`. |
| `1007b40d`, `1007b404` | Chamam respectivamente `FUN_1007ace4(0xd)` e `FUN_1007ac83(0xd)`; destinos distintos, constante 13, retorno `void`. |

Nomes propostos e interpretações além do corpo estão marcados como inferência.
Cada relatório inclui parâmetros e retorno, passos, acessos diretos, chamadas,
limites, SHA-256 da fonte e pseudocódigo conservador integral. Não se atribuiu
semântica de gameplay ou layout completo de objetos a estes wrappers mínimos.

## Validação e estado

- 36/36 relatórios não vazios, cada um com mais de 900 caracteres.
- SHA-256 de cada fonte e correspondência integral do bloco C conferidos.
- Nenhum dos 36 endereços já tinha relatório de BBB em outra onda.
- Ondas 231 e 232 verificadas em conjunto: **98/98** relatórios, com seções,
  assinaturas integrais, símbolos, hashes e ausência de duplicatas conferidos.
- Contagem por conjuntos de endereços: **7.735/7.799** documentadas;
  BBB **4.019/4.083**, faltam **64**; Casa **3.716/3.716**, faltam **0**.
- `bash -n tools/run-waves-nb.sh` passou; `W=233` preparado após concluir a 232.
  O executor continua limitado a uma onda e não commita automaticamente.

Foram executadas geração da fila, tradução local e verificações documentais.
O harness não foi executado novamente na 232; o acesso aos provedores falhou
na 231. Não foram executados jogo, renderização, gameplay ou rede dos jogos.
A cobertura mede análise documental, não uma reimplementação jogável,
compilação ou teste dos jogos originais. Desempacotamento e exportação Ghidra
são ferramentas já existentes e não foram executados nesta onda.

## Versionamento nesta sessão

HEAD inicial e final: `9a5c544` (`onda 230`), commitada pelo orquestrador.
Por instrução do usuário, não houve tentativa de escrita em `.git`, `git add`
ou commit. As ondas 231 e 232 ficam prontas para revisão e commit pelo
orquestrador, incluindo suas filas, relatórios e a atualização de `W`.
`.brief-sol.md`, `.sol.log` e `.sol-driver.log` não foram alterados.
A onda 233 não foi iniciada.
