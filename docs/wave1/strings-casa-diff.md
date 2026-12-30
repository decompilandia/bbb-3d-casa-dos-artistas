# Strings — diferenças de feature (casa vs BBB)

## Contagens
- `strings-so-casa.txt`: 4369 linhas
- `strings-so-bbb.txt`: 1584 linhas

## Casa (strings-so-casa.txt)
Busca `talento|voto|internet|telefone|prova|tarefa` retornou 1 linha:
- `_fservervoteinternet`

## BBB (strings-so-bbb.txt)
Busca `lider|paredao|online|login` retornou strings de multiplayer/login:
- `BBB3D_ONLINE`
- `_fcreateloginwindow`, `_ffreeloginwindow`, `_floginwindowevent`, `_ttloginmulti`
- assets `gfx\menu\multiplayer\login\...`
- tips/mensagens: `menuemaillogintip`, `menuerrloginalexmsg`, `menuloginacremmsg`, `menulogindelacmsg`, `menulogindelactip`, `menuloginemailtip`, `menuloginlogintip`, `menuloginnewactip`, `menuloginremetip`, `menureglogintip`

## Leitura
- Casa tem apenas `_fservervoteinternet` entre os termos pesquisados (voto/internet), sem evidência de login/multiplayer/paredão/líder nas buscas feitas.
- BBB tem módulo de login/multiplayer/online (`BBB3D_ONLINE`, janelas de login, assets e mensagens de login).
- Arquivo casa é maior (4369 vs 1584 linhas), mas as features pesquisadas concentram-se em login/online no BBB.