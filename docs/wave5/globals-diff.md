# Diff de globais: BBB → Casa 3D

Comparação de nomes de globais entre `docs/wave4/data/globals-bbb.txt` (922 linhas) e `docs/wave4/data/globals-casa.txt` (1009 linhas). Endereços diferem por build; comparação feita apenas por nome.

- Globais comuns: 896
- Removidas na Casa: 27
- Novas na Casa: 114

## Removidas na Casa (presentes no BBB)

### CD / mídia
- `_fcdrom_exists`
- `_fiscd_inserted`
- `_fopencddoor`

### Janelas de login
- `_fcreateloginwindow`
- `_ffreeloginwindow`
- `_floginwindowevent`
- `_ttloginmulti`

### Janela de e-mail (pop email)
- `_fcreatepopemailwindow`
- `_ffreepopemailwindow`
- `_fpopemailwindowevent`
- `_ttpopemail`

### Matemática
- `_ffinalize_math`
- `_finitialize_math`
- `_fupdate_math`
- `_ttgame_math`
- `_vg_tmath`

### Debug / estatísticas / gráficos / tela
- `_fdebuglog`
- `_fruntimestats`
- `_fgraphics`
- `_vl_screen`
- `_factivetextures`

### Arquivos / utilitários / entidades
- `_ffilesize`
- `_fchr`
- `_fentityclass`

### MASE (cliente de rede BBB)
- `_fmase_clientcommand`
- `_fmase_register`

### Execução
- `_frunbbb`

## Novas na Casa

### Cliente / rede
- `_fconnectclient`
- `_fcreateclient`
- `_ffreeclient`
- `_fcreatenetconnection`
- `_ffreenetconnection`
- `_fnetconnectionconnect`
- `_fnetconnectionflush`
- `_fnetconnectiongetrcvdbank`
- `_fnetconnectiongetrcvdsize`
- `_fnetconnectionisonline`
- `_fnetconnectionreceive`
- `_fnetconnectionupdate`
- `_fhostip`
- `_fcounthostips`
- `_fclmsg_oninetvote`
- `_fclmsg_onsetloser`
- `_fserveradjustclock`
- `_fservervoteinternet`
- `_fserverplayermakebot`
- `_fserverplayermakespectator`
- `_fserversendloser`
- `_fserversendwinner`
- `_fserversendmodifyneed`
- `_fserversendmodifyrelation`
- `_fserverstarttask`
- `_fserverstartwall`
- `_fsrvmsg_onadjustspeed`

### Avatar / LOD / cliente
- `_fclientavatarlod`
- `_fsetlodlevel`
- `_fclientupdatecamera`
- `_fclientupdatereport`
- `_fclientstopbot`
- `_fclientendcurrenttask`

### Água / ripples / balão
- `_fclientcreatewaterripple`
- `_fclientfreewaterripples`
- `_fclientupdatewaterripples`
- `_fclientfreeballon`
- `_fclientupdateballon`

### Jogo ganho (gamewon)
- `_fcreategamewon`
- `_ffreegamewonwnd`
- `_fgamewonwndevent`
- `_vg_gamewon`
- `_ttgamewon`

### Tarefas / lobby / paredes
- `_ffreetaskslobbywindow`
- `_ffreewallwnd`
- `_vg_lastwallstage`

### Censura (áreas)
- `_ffreecensorarea`
- `_fmovecensorarea`
- `_fresizecensorarea`

### Sprites / texturas
- `_fcreatesprite`
- `_fcreatetexture`
- `_fpositiontexture`
- `_ftexturebuffer`

### Imagem / buffer / retângulos
- `_fimagebuffer`
- `_fimageheight`
- `_fimagewidth`
- `_freadpixelfast`
- `_fwritepixelfast`
- `_fcopyrect`
- `_flockbuffer`
- `_funlockbuffer`
- `_frect`

### Mundo GL / grid
- `_ffreeglworld`
- `_fglworldupdate`
- `_ffreegridxform`
- `_fgridmapfindfreeneigh`

### HUD / janelas / logs
- `_ffreehud`
- `_fguimouseoverwindow`
- `_fcreatepopipwindow`
- `_ffreepopipwindow`
- `_fpopipwindowevent`
- `_ttpopip`
- `_fcreatelog`
- `_ffreelog`
- `_ffreerandomnames`

### CD key / CD
- `_fscr_checkcdkey`
- `_fscr_loadcheckcdkey`
- `_fscr_reversestring`
- `_fis_cd_inserted`

### Entidades / picking
- `_fentityclasstype`
- `_fentitydistance`
- `_fentityinview`
- `_flinepick`
- `_tpickedtri`
- `_vg_pickedtri`

### MD5 / tempo / clock
- `_fmd5`
- `_fgettime`
- `_finterfacewndonclock`

### Entrada (teclado / mouse)
- `_fkeydown`
- `_fmousedown`
- `_fmousexspeed`
- `_fmousey`
- `_fmouseyspeed`
- `_fmousezspeed`

### Save / load
- `_floadgame`
- `_fsavedgamedesc`
- `_fsavegame`

### Diversos / execução
- `_fdampvalue`
- `_fopenbitstream`
- `_fupdate_duck_shot`
- `_fupdateclient`
- `_fruncasa3d`

### Rotação / bots / mesh / PVS / texto
- `_vg_turnedx`
- `_vg_turnedy`
- `_vg_turnedz`
- `_ttfemalebots`
- `_ttmalebots`
- `_vg_rndfemalebots`
- `_vg_rndmalebots`
- `_vgcurgentmeshid`
- `_ttpvs`
- `_tttextinputhistory`
- `_tlmentity`
- `_vg_cleargetkey`

> Lista agrupada por tema aproximado; nomes preservados conforme arquivos de entrada.
