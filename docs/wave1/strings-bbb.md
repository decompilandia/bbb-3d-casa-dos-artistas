# Análise de strings — BBB3D (`strings-bbb.txt`)

Fonte: `docs/wave1/data/strings-bbb.txt` (15.038 strings únicas).

## Contagens por categoria (grep, contagens podem se sobrepor)

| Categoria | Critério (grep) | Contagem |
|---|---|---:|
| Caminhos de asset `.png`/`.b3d`/`.ogg` | linhas contendo `\.(png\|b3d\|ogg)` (case-insensitive) | 179 (139 `.png` + 1 `.PNG` + 3 `.b3d` + 36 `.ogg`) |
| Textos PT de gameplay | palavras-chave PT/estado de jogo | 16 |
| Comandos/console | linhas contendo `console` | 37 (mais 7 contendo `command`) |
| Rede | linhas contendo `ip \|port\|socket\|tcp\|udp\|lobby\|kicked\|ready at/on\|has left\|queried current\|interacted with` | 169 |

## Exemplos representativos

### Caminhos de asset
- `..\bbb\root\gfx\avatars\caio.b3d`
- `gfx\admin\b01.png`, `gfx\admin\bg_adm.png`
- `gfx\common\ballon_talk.png`, `gfx\common\pointer.png`, `gfx\common\shadow.png`
- `gfx\hostoptions\popup_host_options.png`
- (áudio) 36 ocorrências `.ogg` (ex.: via grep `.ogg`)

### Textos PT de gameplay
- `Acertou: `
- `arquivos faltando ou corrompidos, por favor re-instale o jogo`
- `changed the model to `, `changed the name from `
- `selected model `, `selected no model`
- `interacted with player `, `queried current players`
- `is ready at game/lobby/task`, `is ready on lobby`, `is task done`
- `has left`, `has been kicked`
- `o fim.`

### Comandos/console
- Atalhos de debug: `A - Increase polys`, `T - Animate`, `W - Wireframe toogle`, `Y - Stop anim`, `Z - Decrease polys`
- Funções de console: `_fcreategameconsole`, `_fenablegameconsole`, `_fgameconsoleexecute`, `_fgameconsoleprint`, `_fdisablegameconsole`, `_ffreegameconsole`
- Comandos de info: `_finfo_clientaddquery`, `_finfoclientqueryinternet`, `_finfoclientsendquerylan`
- `_fmase_clientcommand`, `_fmase_servercommand`
- `$CommandLine`, `ExecFile$command`, `GetCommandLineA`

### Rede
- Mensagens de sessão: `from IP `, `has been kicked`, `has left`, `is ready at game/lobby/task`, `queried current players`, `interacted with player `
- API de rede: `%CreateTCPServer%port`, `%CreateUDPStream%port=0`, `%OpenTCPStream$server%server_port%local_port=0`, `SendUDPMsg%udp_stream%dest_ip%dest_port=0`
- Portas/streams: `%TCPStreamPort%tcp_stream`, `%UDPMsgPort%udp_stream`, `%UDPStreamPort%udp_stream`
- `%CameraPick%camera#viewport_x#viewport_y`, `Lobby started`

## Observações
- A maior parte das 15.038 strings são símbolos internos da engine (Blitz3D/BlitzMax) e bibliotecas; as categorias acima são subconjuntos filtrados.
- Contagens por grep podem se sobrepor (uma linha pode casar múltiplos critérios); não somam ao total.
