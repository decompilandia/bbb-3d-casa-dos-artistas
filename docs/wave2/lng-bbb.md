# Relatório: arquivo de localização `pt-br.lng` (BBB 3D)

Fonte verificada: `~/workspace/bbb-3d/installed/app/pt-br.lng`
(único `.lng` encontrado em `installed/app`; não há equivalente em `casa-dos-artistas` analisado aqui).

## Formato

- Codificação: **ISO-8859-1** (Latin-1), com terminadores de linha **CRLF**.
- Estrutura: arquivo de texto plano, uma entrada por linha, no formato **`chave=valor`**.
- Comentários/seções: linhas iniciadas com `;` (ex.: `; Startup`, `; Console Msgs`). Linhas em branco separam blocos.
- Placeholders posicionais: `%1`, `%2`, `%3`, `%4` (substituídos em runtime).
- Quebras de linha embutidas: sequência `^n` (e `^f3` para cor/formato em `gamepaused`).
- Aspas literais aparecem em alguns valores (`bsysloaderrormsg`, `novideofile`, `novideoboard`, `menuerrcreatmsg`).
- Todas as 245 linhas não-comentário contêm `=`; 245 chaves únicas (sem duplicatas).

## Número de entradas

- Total de entradas (chave=valor): **245**
- Linhas do arquivo: 290 (incluindo comentários e linhas em branco).
- Seções conforme comentários do próprio arquivo:

| Seção (comentário) | Entradas |
|---|---:|
| (cabeçalho: `apptitle`) | 1 |
| `; Startup` | 4 |
| `; Console Msgs` | 29 |
| `; Chat msg` | 9 |
| `; Lobby tooltips` | 26 |
| `; Game` | 9 |
| `;Menus tooltips` | 103 |
| `;Interface` | 22 |
| `;Tasks` / `;Duck Shooter` (provas + paredão + vitória) | 39 |
| `;blitzsys` | 1 |
| `;functions` | 2 |
| **Total** | **245** |

## Categorias de texto

Agrupamento funcional (UI, gameplay, rede, erros), derivado das seções e prefixos das chaves:

| Categoria | Seções/prefixos típicos | Entradas (aprox.) |
|---|---|---:|
| **UI (interface/menus/tooltips)** | `;Interface`, `;Menus tooltips`, `; Lobby tooltips`, `apptitle`, `menugen*`, `menuopt*`, `interface*` | ~151 (22 + 103 + 26) |
| **Gameplay (jogo em si)** | `; Game`, `;Tasks`/`;Duck Shooter`, `; Chat msg` (parte), `remainingfood`, `task*`, `wall*`, `gamewon` | ~57 (9 + 39 + 9) |
| **Rede (conexão/servidor/conta)** | `; Startup`, `; Console Msgs`, `console*`, `menuhost*`, `menujoin*`, `menulogin*`, `menureg*`, `menuemail*` | ~? (4 + 29 + parte dos 103 de menus) |
| **Erros** | chaves `*err*`, `*fail*`, `*notfound*`, `bsysloaderrormsg`, `novideofile`, `novideoboard`, `outofmemory`, `ip_failed` | ~30 |

Observação: a categoria "Menus tooltips" concentra tanto UI (tooltips de botões) quanto rede (login/hospedagem/registro de conta e erros de servidor), por isso as contagens por categoria se sobrepõem; a tabela de seções acima é a contagem não ambígua.

### Detalhamento por categoria funcional

- **UI**: títulos de janela (`apptitle`), dias da semana e dia atual (`interfaceweekdays`, `interfaceday`), velocidades (`intarfacespeeds`), tooltips de dock/needs/relações/opções/popularidade/aceitação/motivação/energia/fome/higiene/velocidade/admin, menus principal/single/multi/login/host/join/registro/opções/genéricos, tooltips do lobby (modelo, pronto, relógio, admin, atributos carisma/caráter/resistência/libido/higiene/ânimo).
- **Gameplay**: estado do jogo (`remainingfood`, `remainingplates`, `numdirtyplates`, `needenergy`, `needfood`, `needmotivation`, `nopath`, `setwinner`, `taskwillstart`), provas (`tasksgen*`, `tasksduck*`, `taskshang*`, `tasksguess*`, `tasksmath*`, `tasksmemo*`, `taskspuzz*`, `tasksbox*`), paredão/votação (`walltopst`, `wallchosen1st/2st`, `waitforleadervote`, `waitforpeoplevote`, `playerhouseleave`), vitória (`gamewon`), pausa (`gamepaused`), chat in-game (`gameplayerjoin/quit/timeout/kicked/rename`, `modelinuse/select/unselect`, `reallyquit`).
- **Rede**: inicialização TCP/IP (`ip_failed`, `outofmemory`, `hostnotfound`, `sessionok`), console (`console*`: help, comandos, conexão, senha, sala cheia, kick/ban), lobby/sala (`consolejoingamestart`, `consolehostlost`, `consoleconnected`, `consoledisconnected`, `consolewrongpass`, `consolegamefull`, `consolealreadyrunning`), host/join/registro/login/email (todo o bloco `menuhost*`, `menujoin*`, `menulogin*`, `menureg*`, `menuemail*`).
- **Erros**: `ip_failed`, `outofmemory`, `hostnotfound`, `consoleinvalidargnum`, `consoleinvalidcmd`, `consoleexecnotfound`, `consolewrongpass`, `consolegamefull`, `consolehostlost`, `wrongnick`, `youhasbeenkicked`, `youhasbeeneliminated`, `menuerr*` (samepass, acnotrem, creat, cdkeyn, loginalex, hijack, cdkeya, unkn, desc, desa, int, unkret, invlog, offonl, loguse, exp, emnotsent, lognotfd, notcon, seralcon, servnotfound, invfile), `menugennoservermsg`, `menuhostnumpmsg`, `menuhostreqfieldsmsg`, `menusingledelmsg`, `menulogindelacmsg`, `bsysloaderrormsg`, `novideofile`, `novideoboard`, `menuerrcreatmsg` (com aspas desbalanceadas), `menuerrinvfilemsg`.

## Exemplos de entradas

```
apptitle=Big Brother Brasil 3d
ip_failed=Seu computador precisa ter o protocolo TCP/IP instalado, consulte o manual.
consolehelp=Lista de comandos:^n help                   - Lista de comandos^n help %1                - Ajuda sobre comando %1^n^n creategame             - Cria um jogo^n ...
lobbycharactertip=Caráter: Mais alto caráter, melhor aceitação com o público.^nPorém um baixo caráter permite ter acesso mais^nrápido a algumas opções.
menumainmultip=Clique para jogar^n On-line.
interfaceweekdays=Domingo,Segunda,Terça,Quarta,Quinta,Sexta,Sábado
taskshangerrorsmsg=erros: (%1/6)
wallchosen2st=do público foi:
gamewon=Parabéns! Você é o grande vencedor do Big Brother Brasil 3D!
bsysloaderrormsg="Erro ao inicializar. BlitzSys.Dll não encontrada!"
novideoboard="Não foi encontrada uma placa de vídeo compatível com o jogo^n ou o DirectX 7 ou superior não está instalado.^n Você pode instalar o mesmo a partir do CD de instalação do "Big Brother Brasil 3D On-line".
```

## Observações

- O arquivo é a versão pt-BR (português do Brasil) do jogo; não foi comparado com outras localizações (não presentes em `installed/app`).
- `^n` é o marcador de quebra de linha próprio do engine (Blitz); `^f3` é marcador de cor.
- Algumas strings contêm aspas duplas internas não escapadas (`menuerrcreatmsg`, `novideoboard`), o que pode indicar parsing tolerante ou bug.
- `intarfacespeeds` (typo "intarf") e `tasksgenfigmsg` terminam com tabulação; preservar ao regravar.
- A seção `;Tasks` não tem entradas próprias; as provas estão agrupadas sob `;Duck Shooter`.
- `lobbydone2tip` e `lobbystarttip` contêm espaços finais; preservar se regravar.
