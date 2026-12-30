# Rede (multiplayer) — Big Brother 3D / Casa dos Artistas 4 3D

Fonte: `docs/wave1/data/rede-strings.txt` (533 linhas, strings extraídas de `strings-bbb.txt` e `strings-casa.txt`). Observação: o arquivo contém strings de runtime/engine (Blitz3D) misturadas; apenas o que segue foi verificado por grep nas strings do executável.

## 1. Comandos de console de rede (verificados)

Chaves de ajuda/comandos (presentes em ambos os jogos):
- `consolebanhelp`
- `consolecreategamehelp`
- `consolejoingamehelp`
- `consolejoingamestart`
- `consolekickhelp`
- `consolekicking`

Comandos de partida:
- `creategame`
- `joingame`

Funções de console/rede correspondentes (sufixo `_f...`):
- `_fcreategame`, `_fjoingame`
- `_fcreategameconsole`, `_fcreategameconsolewindow`
- `_fgc_banhelp`, `_fgc_creategamehelp`, `_fgc_joingamehelp`, `_fgc_kickhelp`
- `_fmase_servercommand` (comando de servidor "mase")
- `_fclientkickplayer`, `_fclientsendkick`, `_fgameonkick`, `_fsrvmsg_onkick`
- `_fnetserverbanip`, `_fnetserverisipbanned`, `_fnetserverunbanip`, `_fnetserverremoveconnection`

Mensagens de estado:
- `has been kicked` / `youhasbeenkicked`
- `gameplayerkicked`
- `Server not responding!`
- `menugennoservermsg` ("sem servidor" / nenhum servidor encontrado)

## 2. Hostnames, IPs e portas

### Hostnames verificados
- `Big Brother 3D - www.greenlandstudios.com` (créditos/título do BBB3D)
- `Casa dos Artistas 4 3D - www.greenlandstudios.com` (créditos/título do Casa4)
- `greenland.homeip.net` (apenas em `strings-casa.txt` — hostname DynDNS/HomeIP)
- `http://www.ciadosoftware.com.br/casa`
- `www.ciadosoftware.com.br/casa4`
- Créditos: `Todo pessoal da Globo Marcas/Globo.com` (BBB3D)

### IPs
Nenhum endereço IP literal foi encontrado nas strings.

### Portas
Nenhuma porta fixa (número) foi encontrada nas strings. As portas são parâmetros de runtime da API Blitz3D (`%CreateTCPServer%port`, `%CreateUDPStream%port=0`, `%OpenTCPStream$server%server_port%local_port=0`, `SendUDPMsg%udp_stream%dest_ip%dest_port=0`); não há valor hardcoded.

### Placeholders HTTP
- `http://` e `http:\\` (strings genéricas de protocolo).

### Bibliotecas/links externos (não de jogo)
- `http://www.6ixsoft.com` (FreeImage)

## 3. Fluxo de lobby/login

### Big Brother 3D (BBB3D)
Janela de login e contas:
- `_fcreateloginwindow`, `_floginwindowevent`, `_vg_clientlogin`, `_ttloginmulti`
- Mensagens de UI: `menuemaillogintip`, `menuerrloginalexmsg`, `menuloginacremmsg`, `menulogindelacmsg`, `menulogindelactip`, `menuloginemailtip`, `menuloginhosttip`, `menuloginjointip`, `menuloginlogintip`, `menuloginnewactip`, `menuloginremetip`, `menureglogintip`

Descoberta de servidores / info server:
- `_fcreateinfoserver`, `_ffreeinfoserver`, `_fupdateinfoserver`
- `_finfoclientfindserver`, `_finfoclientquerylan`, `_finfoclientsendquerylan`
- `_vg_infoserver`, `_ttinfoserver`, `_ttackedserverinfo`, `_ttserverinfo`

LAN:
- `_fcreatelanwindow`, `_flanwindowevent`, `_ffreelanwindow`
- `_ttlanmenu`, `menumultilantip`
- `gfx\menu\multiplayer\lan\...`

Servidor de partida / lobby:
- `_fcreateserver`, `_fcreatenetserver`, `_fcreatetcpserver`, `_fclosetcpserver`
- `_fserverplayerlobbydone`, `_fservercheckready`, `_fserverplayergamestart`
- `_fmase_clientserver_common`, `_fmase_connectasserver`, `_fmase_serverlistcreate`, `_fmase_serverlistfree`, `_fmase_serverlistprepare`, `_fmase_serverlistupdate`
- `_fgenmaselogin` (geração de login "mase")

### Casa dos Artistas 4 (Casa4)
- Não foram encontradas strings de janela de login/contas por e-mail (não há `_fcreateloginwindow` nem `menuemaillogintip` etc.); apenas `menuloginhosttip`, `menuloginjointip`.
- `_fgenmaselogin` presente.
- Descoberta LAN: `_finfoclientquerylan`, `_finfoclientsendquerylan`, `_fcreateinfoserver`, `_ffreeinfoserver`, `_fupdateinfoserver`.
- LAN explícito: `menubrlanb01*` ... `menubrlanbgfile`, `menumultilantip`.
- Servidor de partida: `_fcreateserver`, `_fcreatenetserver`, `_fcreatetcpserver`; `_fserverplayerlobbydone`, `_fservercheckready`, `_fserverplayergamestart`.
- Extras não vistos no BBB3D: `_fservervoteinternet`, `_fserverplayermakebot`, `_fserverplayermakespectator`, `_fserversendloser`, `_fcreategamewon`, `cannotkickbot`.

## 4. Dependência de servidor central vs. LAN

### O que pode rodar em LAN (sem central)
- Ambos os jogos permitem criar servidor local (`creategame` / `_fcreategame`) e entrar (`joingame` / `_fjoingame`), com descoberta LAN (`_finfoclientquerylan`, `_finfoclientsendquerylan`, `_fcreatelanwindow`).
- Mensagem `menugennoservermsg` indica caso de nenhum servidor encontrado.
- Comandos de console permitem banir/kickar (`consolebanhelp`, `consolekickhelp`, `consolekicking`), sugerindo administração do servidor pelo host.

### O que depende de servidor central / internet
- BBB3D: fluxo de login por contas/e-mail e "mase" (`_fgenmaselogin`, `_fmase_*`, `_ttloginmulti`) sugere autenticação/registro em serviço remoto; porém **nenhum hostname de servidor central de jogo foi encontrado** nas strings (apenas `www.greenlandstudios.com` como site/créditos).
- Casa4: hostname explícito `greenland.homeip.net` (DynDNS/HomeIP) — indica servidor central/dinâmico para internet; além de `http://www.ciadosoftware.com.br/casa` e `www.ciadosoftware.com.br/casa4` (site de suporte/download). `_fservervoteinternet` sugere opção de partida via internet (dependente de conectividade externa).
- Ambos usam HTTP apenas como strings genéricas (`http://`, `http:\\`); não foi verificado endpoint específico de API além dos acima.

### Conclusão preservação
- Partidas LAN são autocontidas (host cria servidor TCP/UDP e clientes descobrem via broadcast/query LAN).
- Funcionalidades de login/contas (BBB3D) e partida via internet / resolução de `greenland.homeip.net` (Casa4) dependem de serviços externos provavelmente extintos; preservação offline deve focar no modo LAN/host local.
- Não há IPs/portas fixos no binário; configuração de porta é runtime.
