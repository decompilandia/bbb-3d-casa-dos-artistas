# Fase 2 — inventário inicial para reimplementar BBB primeiro

Estado após as ondas 233–234, em 2027-01-01 (data UTC do ambiente).
**7.799/7.799 corpos exportados documentados**: BBB 4.083/4.083 e Casa
3.716/3.716; nenhuma pendência por endereço. `W=235` é o próximo número de
onda, sem fila iniciada. HEAD de referência: `0e605dd` (`onda 232`); os novos
arquivos aguardam o orquestrador. Nenhum commit foi feito nesta sessão.

Este é um inventário inicial documental, sem implementação. Nenhum jogo foi
executado. Os totais indicam cobertura dos `.c` existentes, não equivalência
funcional, recuperação de toda a lógica Blitz ou revisão semântica de todo o
acervo histórico. Casa fica como referência comparativa para depois do BBB.

## Evidência e limites

- **Tradução** significa descrição de um corpo Ghidra; o pseudocódigo e os
  nomes propostos podem conter inferências. Não transformar o nome proposto
  em comportamento confirmado sem consultar o `.c` e seus chamadores.
- **Inventário de símbolos** significa que o nome `_f...`/`_tt...` foi
  encontrado; isso não fornece o corpo, assinatura ou ligação ao endereço PE.
- **Manual/idioma/assets** documentam a interface e o comportamento esperado;
  não comprovam fórmulas, temporizações ou implementação interna.
- **Inferência** identifica uma interpretação ou organização proposta.
- **Lacuna Lxx** identifica informação ainda não demonstrada ou trabalho
  necessário. Não preencher lacunas com comportamento de outros jogos BBB.

Fontes principais: [síntese BBB](wave5/sintese-bbb.md),
[inventário `_f`](wave1/funcs-inventario.md),
[globais por sistema](wave5/globals-bbb.md),
[manual traduzido](wave1/manual-bbb.md), [idioma](wave2/lng-bbb.md),
[rede](wave1/rede.md), [formatos](wave1/formatos.md),
[minigames](wave2/minigames.md), [avatares](wave2/avatares.md) e
[autópsia](AUTOPSIA-bbb3d.md). As classificações antigas por faixa de endereço
são hipóteses; não devem decidir sozinhas onde está a lógica do jogo.

## Ponto de partida nas traduções

| Tradução | Evidência útil | Limite / próximo vínculo necessário |
| --- | --- | --- |
| [`bbWinMain`, `1000147e`](wave13/bbb-1000147e.md) | Inicializa runtime, trata linha de comando e chama método da vtable `+0x24` com `DAT_100fa6c0`. | **L01:** identificar o módulo executado e ligar suas entradas à lógica BBB; isso não é ainda o fluxo dos menus. |
| [`10001680`](wave11/bbb-10001680.md) | Percorre nomes via runtime, preenche mapa e carrega bloco binário com ajustes de referências. | A interpretação dos nomes como “mídias” é inferência do relatório. **L01:** esclarecer se correspondem a símbolos do módulo; separar ponteiro de código, dados e nomes. |
| [`1000bedf`](wave24/bbb-1000bedf.md) | Registra assinaturas de comandos e endereços de handlers da API 3D. | Evidência de runtime; não equivale ao carregador próprio da casa. **L02:** ligar chamadas de jogo à API e distinguir engine de lógica. |
| [`1001e827`](wave12/bbb-1001e827.md), [`1001e9fd`](wave11/bbb-1001e9fd.md) | Descritor de sessão e enumeração compatíveis com DirectPlay, segundo as traduções. | **L03:** presença do suporte DirectPlay não prova que o BBB usa esse caminho em suas partidas; mapear chamadores. |
| [`10019ee5`](wave53/bbb-10019ee5.md) | Criação de stream UDP, socket e bind, segundo a tradução. | **L03:** não fornece porta do jogo, formato de mensagem nem descoberta LAN da aplicação. |
| [Ondas 233](wave233/REVISAO.md) e [234](wave234/REVISAO.md) | Wrappers, acessos mínimos a globais, retornos constantes e entradas vazias. | Completam cobertura; seus corpos isolados não recuperam IA, regras ou telas. |

**L01 — ligação entre símbolos e corpos é o bloqueio inicial.** Há nomes como
`_frunbbb`, `_frungame`, `_fupdategame`, `_fserverstartwall` e `_floadglworld`
no inventário. Uma busca literal por `_frunbbb`, `_floadglworld`,
`_fserverstartwall` e `_floadluvs` nos 4.083 `.c` BBB não encontrou ocorrências.
Isso demonstra ausência desses nomes no texto exportado, não ausência da
lógica no binário. O arquivo histórico `wave4/data/globals-bbb.txt` contém
valores associados a nomes; sua base, domínio e significado devem ser
validados antes de tratá-los como endereços de função. Não basta somar a
ImageBase. O carregador e o módulo carregado são candidatos a investigar
(inferência); nenhum mapeamento novo foi estabelecido nesta sessão.

## Sistemas BBB a especificar

Os nomes abaixo estão no inventário de símbolos, salvo quando a coluna fonte
indica apenas manual/assets. A divisão em sistemas é proposta de organização
(inferência), sem escolher engine ou linguagem de reimplementação.

| Sistema | Âncoras documentais | Contrato a recuperar / lacuna |
| --- | --- | --- |
| Inicialização e ciclo principal | `_frunbbb`, `_frungame`, `_fupdategame`, `_fendgame`, `_fresumegame`; tradução `bbWinMain`. | **L01/L02:** ordem real de inicialização, máquina de estados, eventos, encerramento e dependências do runtime. |
| GUI e idioma | `_fcreategui`, `_fguiupdate`, `_fguidraw`, `_fguipushevent`, `_fguipopevent`; janelas e `pt-br.lng`. | **L04:** geometrias, prioridades de eventos, foco, teclas e ciclo de vida das janelas. Chaves e imagens não bastam para reproduzir handlers. |
| Configuração | `config.cfg`, `_fcreateoptionswindow`, `_foptionswindowevent`; manual. | **L04:** valores padrão, limites, persistência e quando opções entram em vigor. Arquivo presente: VideoCard 1, ColorBits 16, LightMap 1, Cammode 1, Sound 1, Gamma 110, MusVolume 100, SFXVolume 100; são valores observados, não padrões comprovados. |
| Cena, iluminação e câmera | `_floadglworld`, `_freadglwchunks`, `_freadglwentity`, `_freadglwframe`, `_freadglwmesh`, `_floadluvs`, `_floadloddata`, `_fclientupdatecamera`; GLW/LUV/B3D. | **L05:** layouts de arquivos, convenções de eixos/unidades, transformações, associação de luzes/texturas/UV, picking e os três modos de câmera. |
| Navegação e objetos | `_floadgridmapfromraw`, `_fgridmapwalkable`, `_fgridmapfindfreeneigh`, `_fgridpathaddwaypoint`, `_fserveravatarwalk`; `gfx/scene/grid.raw`. | **L06:** dimensões e codificação da grade, custo da rota, ocupação, colisões, vínculo entre objeto e posição de uso. Nomes não demonstram algoritmo de busca. |
| Avatares e animações | `_floadavatardata`, `_favatarupdate`, `_favatarwalkstart/loop/end`, `_favatarusestart/loop/end`, `_favatarinteractstart/loop/end`; 12 modelos BBB. | **L07:** estrutura de avatar, filas/cancelamento de ações, sequências/frames, duração e sincronismo. Não foram identificadas aqui animações nomeadas dos modelos. |
| Necessidades e relações | `_fservermodifyavatarneed`, `_fservermodifyavatarrelation`, `_favatarrelationlevel`; manual, HUD e idioma. | **L08:** escalas, deltas, limiares, consumo por tempo, efeitos das ações e cálculo de popularidade/aceitação. O manual descreve seis traços e seis barras; não fornece as fórmulas. |
| Bots | `_fservercreatebots`, `_fserverprocessbots`, `_fserverbotfindwill`, `_fserverbotrandomwill`, `_fserverbottryexecutewill`. | **L09:** seleção de objetivos, probabilidades, prioridades, condições de execução e reação a falhas. O prefixo não comprova modelo de IA. |
| Calendário, líder, paredão e final | `_fserveradjustclock`, `_fserverstarttask`, `_fserverstartwall`, `_fclientsendvote`, `_fwallwndonvote`, `_fwallwndonwinner`, `_fserversendwinner`; regras do manual. | **L10:** conversão entre tempo real e tempo de jogo, transições, desempate, elegibilidade, votação dos bots/público e término. |
| Provas | `_finitializeprova`, `_fprovatimer`, `_fprovapaint`, `_ffinalizeprova`; famílias initialize/update/finalize das seis provas. | **L11:** entradas, aleatoriedade, tempo, pontuação, empate, término, resultado de bots e envio ao host. |
| Sessão, lobby e replicação | `_fcreatenet`, `_fcreateserver`, `_fclientparsemsg`, `_fserverparsemsg`, `_fclientsendready`, `_fservercheckready`, `_finfoclientquerylan`; rede/manual. | **L03:** transporte efetivamente usado, portas, descoberta, cabeçalhos, IDs, payloads, autoridade por campo, ordenação e desconexão. Não presumir DirectPlay apenas pelos imports. |
| Console, chat e administração | `_fgameconsoleexecute`, `_fclientsendchat`, `_fclientkickplayer`, `_fnetserverbanip`; ajuda traduzida em `pt-br.lng`. | **L03/L04:** parser, permissões, limites de mensagem, execução de arquivo e persistência de banimento. |
| Partidas salvas | Tela single do manual; `_floaddatafile`, `_fsavedatafile`, `_floadbinarydatafile`, `_fsavebinarydatafile`. | **L12:** nomes/caminhos dos saves, formato e campos serializados. Esses nomes genéricos não demonstram que sejam os leitores de saves. Não confundir os `.dat` instalados com saves. |
| Áudio e apresentação | Assets `sfx/game`, `sfx/gui`, `sfx/tasks`; comandos de som do inventário e opções de volume. | **L13:** associação evento–arquivo, loops, espacialização e transições. Nenhum áudio foi reproduzido ou incorporado ao relatório. |

## Telas e fluxo esperado

A tabela descreve o manual traduzido e as famílias de símbolos; é um mapa de
navegação documental. **L04:** estados, IDs de eventos e condições exatas de
cada transição ainda exigem os corpos correspondentes. Não representa uma
máquina de estados já recuperada do executável.

| Origem | Destino / operação documentada | Âncoras |
| --- | --- | --- |
| Menu principal | Jogar; Jogar On-line; Opções; Créditos; Sair. | Manual, `_fcreatemainwindow`, `_fmainwindowevent`. |
| Jogar | Lista de partidas; continuar ou nova partida; apagar; voltar. | Manual, `_fcreatespwindow`, `gfx/menu/single`. Fluxo exato nova partida → seleção depende de L04/L12. |
| Jogar On-line | Rede Local ou Internet; voltar. | Manual, `_fcreatemultiwindow`. |
| Rede Local | Hospedar ou Participar. Hospedar pede nome, senha opcional, quantidade e local. | `_fcreatelanwindow`, `_fcreatepophostwindow`, pasta `multiplayer/lan`. |
| Participar | Descobrir/listar servidores, atualizar/parar busca, entrar, voltar. | `_fcreatejoinwindow`, `_finfoclientquerylan`, pasta `multiplayer/join`. |
| Internet | Login/conta; hospedar/participar; registro/remoção/recuperação por e-mail. | `_fcreateloginwindow`, `_fcreateregwindow`, `_fcreatepopemailwindow`; manual. Endpoints, disponibilidade e respostas são lacunas; não houve acesso externo. |
| Sala / escolha de personagem | Seleção exclusiva de avatar, edição de características/apelido, chat; host administra e inicia após todos concluírem. | `_flobbyonready`, `_flobbyonselmodel`, `_fservercheckready`, `gfx/lobby`, `multiplayer/lobby`. |
| Casa | HUD com relógio, estados, relações, configurações; clique em alvo abre ações; chat e câmera. | Manual, `_fcreateinterfacewnd`, `_fcreatechatwnd`, famílias avatar/client. |
| Calendário da casa | Quinta: prova do líder; domingo: indicações; terça: eliminação; três finalistas no final, conforme manual. | `rules.html` traduzido; L10 mantém abertas as transições efetivas e os casos especiais. |
| Provas / votação / término | Preparação de prova e resultado; janela de votação; vencedor. | `_fcreatetaskslobby`, `_ftaskslobbyontaskdone`, `_fwallwndonvote`, `_fserversendwinner`. Ligações exatas entre esses eventos são L10/L11. |
| Configurações dentro da partida | Velocidade (single: jogador; multi: host), administrar, opções, sair da casa/jogo. | Manual. Sem atribuir efeitos de persistência ou desconexão ainda não demonstrados. |

Provas documentadas: tiro ao pato (`duck`), forca (`hangman`), matemática
(`math`), memória (`memory`), quebra-cabeças (`puzzle`) e adivinhar número.
Esta última está no manual e nos símbolos `_finitialize_guess` etc.; BBB tem
pasta `random`, não `guess`. A associação `random` → adivinhar número é
**inferência**, até rastrear o carregamento. Não importar a disposição de
pastas da Casa como regra do BBB. Os detalhes do manual (quatro tentativas no
número, puzzle de 12 partes, forca até 20 letras) são requisitos documentais;
limites efetivos, timers, distribuição e pontuação permanecem L11.

## Arquivos e assets originais, fora do repositório

Raiz BBB existente: `~/workspace/bbb-3d/`.
`installed/app/` contém **930 arquivos / 37.099.088 bytes**, contados novamente
nesta sessão. `decomp/` contém os 4.083 `.c`; `unpacked/` contém o PE
`bbb3d-unpacked.exe` e dump; `disc/` e `extracted/` conservam material da
extração. A presença desses arquivos não comprova que o jogo rode.
Nenhum asset original foi copiado ou convertido nesta fase. Há materiais
históricos em `data/bbb-3d` no repo; a referência para os assets deste
inventário é a instalação externa acima.

| Conjunto instalado | Quantidade observada | Uso / trabalho pendente |
| --- | ---: | --- |
| Modelos `.b3d` | 79 no total; 12 em `gfx/avatars` | Formato Blitz3D, casa/móveis/avatares e canhão da prova; preservar hierarquia, materiais, rig e animações ao avaliar importador. L05/L07. |
| `.lod` | 12 | Um por avatar BBB; esquema e seleção por distância não especificados. L05/L07. |
| `.luv` | 103, somando 55.168 bytes | Dados próprios associados a iluminação/UV por hipótese histórica; esquema por validar. L05. |
| Imagens | 331 PNG, 228 JPG, 103 BMP | UI, texturas e iluminação; confirmar transparência, dimensões e associações, sem substituir arte. L04/L05. |
| Áudio | 40 OGG, 13 WAV | Eventos, ambiente, GUI e provas; somente inventariado. L13. |
| Vídeos e fonte | 2 AVI, 1 TTF | Apresentação e tipografia; gatilhos de exibição ainda não especificados. |
| Idioma / configuração / manual | `pt-br.lng`, `config.cfg`, HTML | Fonte para chaves, rótulos e comportamento esperado; não substitui a recuperação da lógica. |

Correção local de inventário antigo: [avatares da onda 2](wave2/avatares.md)
diz “13”, mas sua tabela lista 12. A listagem atual confirma **12** `.b3d`,
**12** `.lod`, **24** texturas de avatar (`default`/`swimming`), coerente com
os 12 personagens do manual. O relatório histórico não foi reescrito.

### Fila inicial de especificação dos formatos

Caminhos abaixo são relativos a `~/workspace/bbb-3d/installed/app/`.
“Decodificar” aqui permanece trabalho futuro; nenhum parser novo ou conteúdo
extraído foi produzido nesta sessão.

| Arquivo | Bytes | Evidência disponível e lacuna |
| --- | ---: | --- |
| `gfx/scene/house.glw` | 47.744 | Relatório de formatos registra magic `GLWF`, marcadores `ENVI`, `AMBL`, `SKYB`, câmera/neblina/meshes e referências B3D. **L05:** comprimentos, limites, hierarquia, tipos de campos, transformações e referências precisam de especificação; marcadores legíveis não demonstram sozinhos um esquema completo. |
| `gfx/scene/lmaps/*.luv` | 103 arquivos | `almof_hall.luv` tem 256 bytes. Relatório histórico observa inteiros pequenos e candidatos a floats LE, sem magic. **L05:** provar contagens, índices de faces/vértices, conjuntos UV e vínculo com os modelos e BMP; não aplicar um layout especulativo aos 103 arquivos. |
| `bbb3d.dat` | 72.798 | Relatórios anteriores descrevem dados sem esquema legível e hipótese de ofuscação/empacotamento. **L14:** finalidade, estrutura e vínculo com leitores ainda desconhecidos; não afirmar que contém regras, textos ou saves. |
| `bbb.dat` | 12.297 | Presença e tamanho confirmados; papel e estrutura não estabelecidos. **L14:** identificar o uso e os consumidores a partir da lógica, sem confundir com `bbb3d.dat`. |
| `gfx/scene/grid.raw` | 4.818 | Presença confirmada, símbolos de leitura de grade no inventário. **L06:** formato, dimensões, orientação, flags e correspondência com a casa ainda não demonstrados. |
| `gfx/avatars/*.lod` | 12 arquivos | Formato próprio ainda sem contrato validado; L05/L07. |

Identidade dos exemplares (SHA-256 dos arquivos externos, apenas leitura):

```text
house.glw      89ab4bcc9f4a55e100fe4d02e412bbfc253e361c3953baaa1549d50916136c0e
almof_hall.luv 73960e31914bb93653f44fdb3a3548e70ee80afc6603372193f3386d16678c73
grid.raw       4d32483d1bb2c242fccdeec0a332d84a6afd487a8fab26c2f59b3a8f7f93b589
bbb3d.dat      92c06303ac1d4649ca14e45f9607ae3df61a9811210c7c1617f072d867fe3aa9
bbb.dat        dfa07d494e901983be30d16d8653e51849d5acbc033644d5d08517da48a7f9ec
```

## Próximas entregas propostas (inferência de ordem de trabalho)

1. Resolver **L01/L02**: catálogo de símbolos com domínio/base demonstrados,
   vínculo a corpos e separação entre comandos de runtime e funções BBB.
   Usar as traduções como índice e conferir `.c`/binário nos pontos necessários.
   Saída revisável: tabela símbolo → origem → corpo → evidência → lacuna.
2. Especificar **L04/L05/L06/L07** com cenas e telas: inventário de referências
   de assets e contratos de leitura/transformação, seguido de um visualizador
   local quando os formatos estiverem demonstrados. Um visualizador futuro
   não equivalerá a simulação social ou jogo completo.
3. Recuperar **L08–L11**: ações, necessidades, relações, bots, relógio,
   votação e seis provas, com condições e valores diretamente sustentados
   pelos corpos. Onde só houver manual, manter o status documental explícito.
4. Recuperar **L12/L03/L13**: persistência, protocolo e eventos de apresentação;
   executar validações locais de offline/LAN quando houver implementação.
   Não presumir que o suporte de rede do runtime é o protocolo da aplicação.
5. Só então consolidar diferenças da Casa e reaproveitar contratos comprovados.
   Os símbolos em comum são pistas de reaproveitamento, não prova de que
   percentuais fixos de implementação se transferem sem diferenças.

A ordem acima não é compromisso de arquitetura ou escolha de engine.
**L14** permanece aberto para os dois DAT até demonstrar finalidade e formato;
nenhum conteúdo foi suposto para desbloquear a implementação.

## O que foi executado e o que ainda não roda

Nesta sessão rodaram seleção local das filas 233/234, geração dos 64 relatórios,
comparação com os respectivos `.c` e hashes, contagem completa por conjuntos,
checagem de duplicatas, sintaxe do executor e inventário de metadados dos
assets externos. As ferramentas de desempacotamento/exportação e o harness
continuam existentes; não foram executados aqui. As falhas de provedores das
ondas anteriores não foram repetidas.

Nenhum executável de jogo foi iniciado; não houve renderização, simulação,
prova, carregamento de save ou sessão de rede. **Ainda não há jogo jogável.**
A fase 2 começou como análise documental e inventário com lacunas nomeadas.
