# Globais BBB3D — agrupamento por sistema

Fonte: `docs/wave4/data/globals-bbb.txt` (923 globais nomeadas; arquivo com 922 quebras de linha, última entrada sem newline).

Classificação por palavras-chave no nome (case-insensitive), com prioridade: memória → puzzle → avatar → rede → GUI → cena → jogo → outros. Contagens somam 923.

## Contagens por sistema

| Sistema | Contagem | % do total | Exemplos |
|---|---:|---:|---|
| GUI | 207 | 22,4% | `_fcreategui`, `_fcreatewindow`, `_fcreatehud`, `_fguidraw`, `_ttgui` |
| Cena (3D/cena) | 145 | 15,7% | `_fcreatecamera`, `_floadglworld`, `_frenderworld`, `_tglworld`, `_ttworldparams` |
| Rede | 135 | 14,6% | `_fcreatenet`, `_fmase_connect`, `_fclientcreateplayer`, `_fserveraddplayer`, `_ttlobby` |
| Jogo | 94 | 10,2% | `_fcreategame`, `_fupdategame`, `_fendgame`, `_fcreateplayer`, `_ttgame` |
| Avatar | 70 | 7,6% | `_fcreateavatar`, `_favatarupdate`, `_favataranimate`, `_ttavatar`, `_vg_lastpickedavatar` |
| Memória | 6 | 0,7% | `_aagame_memoria_pieces`, `_finitialize_memoria`, `_fupdate_memoria`, `_ffinalize_memoria`, `_ttgame_memoria`, `_vg_tmemoria` |
| Puzzle | 6 | 0,7% | `_aagame_puzzles_pieces`, `_finitialize_puzzle`, `_fupdate_puzzle`, `_ffinalize_puzzle`, `_ttgame_puzzle`, `_vg_tpuzzle` |
| Outros (runtime/infraestrutura Blitz) | 260 | 28,2% | `_fbackbuffer`, `_fcos`, `_fdebuglog`, `_fmillisecs`, `_ttlist` |
| **Total** | **923** | **100%** | — |

## Exemplos por sistema

### Jogo
- `_fcreategame`, `_fupdategame`, `_fendgame`, `_fresumegame`, `_frungame`
- `_fcreateplayer`, `_fdeleteplayer`, `_ffindplayerbyid`, `_ffindplayerbyname`
- `_finitialize_duck_shot`, `_fupdate_forca`, `_ffinalize_guess`, `_finitialize_math`
- `_fscrolltext_initialize`, `_fscrolltext_update`, `_fscrolltext_finalize`
- `_ttgame`, `_ttgame_duckshot`, `_ttgame_forca`, `_ttgame_guess`, `_ttgame_math`, `_ttprovas`
- `_vg_game`, `_vg_tduckshot`, `_vg_tforca`, `_vg_tguess`, `_vg_tmath`, `_vg_tprovas`

### Memória
- `_aagame_memoria_pieces`
- `_finitialize_memoria`, `_fupdate_memoria`, `_ffinalize_memoria`
- `_ttgame_memoria`, `_vg_tmemoria`

### Puzzle
- `_aagame_puzzles_pieces`
- `_finitialize_puzzle`, `_fupdate_puzzle`, `_ffinalize_puzzle`
- `_ttgame_puzzle`, `_vg_tpuzzle`

### Rede
- `_fcreatenet`, `_fcreatenetmsg`, `_fdeliverynetmsg`, `_fbroadcastnetmsg`, `_fbroadcastnetmsgex`
- `_fmase_connect`, `_fmase_connectasclient`, `_fmase_connectasserver`, `_fmase_disconnect`
- `_fclientcreateplayer`, `_fclientdelplayer`, `_fclientparsemsg`, `_fclientevent`
- `_fserveraddplayer`, `_fserverreportclient`, `_fserverplayergamestart`, `_fserverplayertaskstart`
- `_flobbyevent`, `_flobbyonjoin`, `_flobbyonready`, `_flobbyonselmodel`
- `_fjoinwindowevent`, `_floginwindowevent`, `_fcreatetaskslobby`, `_ftaskslobbyevent`
- `_tnetserver`, `_tnetconnection`, `_tnetpacket`, `_ttlobby`, `_ttclient`, `_ttmaseclient`
- `_vg_infoclient`, `_vg_infoserver`, `_vg_maseclient`, `_vg_maselist`, `_vg_taskslobby`

### GUI
- `_fcreategui`, `_fcreatewindow`, `_fcreatehud`, `_fcreatebutton`, `_fcreatestatic`
- `_fcreateadminwindow`, `_fcreatechatwnd`, `_fcreateinterfacewnd`, `_fcreatemainwindow`
- `_fcreateoptionswindow`, `_fcreateprogressbar`, `_fcreatetextinput`, `_fcreatetable`
- `_fchatwndevent`, `_fadminwindowpopulate`, `_finterfacewndevent`, `_foptionswindowevent`
- `_fguidraw`, `_fguiupdate`, `_fguiresize`, `_fguipopevent`, `_fguipushevent`
- `_fhudcreatesprite`, `_fhudpositionsprite`, `_fhudresizesprite`, `_fhudspritealpha`
- `_ttgui`, `_ttguievent`, `_tthud`, `_ttwindow`, `_ttbutton`, `_tttable`, `_tttextinput`
- `_vg_gui`, `_vg_guisounds`, `_vg_hud`, `_vg_loadwindow`, `_vg_popupwindow`

### Avatar
- `_fcreateavatar`, `_ffreeavatar`, `_favatarupdate`, `_favataranimate`, `_favatarstopanim`
- `_favatarwalkstart`, `_favatarwalkloop`, `_favatarwalkend`, `_favatarwalkaction`
- `_favatarusestart`, `_favataruseloop`, `_favataruseend`, `_favataruseaction`
- `_favatarinteractstart`, `_favatarinteractloop`, `_favatarinteractend`
- `_favatarmodelanimate`, `_favatarmodelanimating`, `_favatarmodelanimation`
- `_ttavatar`, `_ttavatarmodel`, `_ttavataraction`, `_ttavataranim`
- `_vg_lastpickedavatar`

### Cena (3D/cena)
- `_fcreatecamera`, `_fcamerapick`, `_fcameraproject`, `_fcamerarange`, `_fcamerazoom`
- `_fcreateimage`, `_floadimage`, `_floadtexture`, `_floadanimmesh`, `_floadglworld`
- `_fcreateemitter`, `_femitterplay`, `_femitterpause`, `_fparticledefsizes`
- `_fcreatecensorarea`, `_fdrawcensorareas`, `_fhidecensorarea`, `_fshowcensorarea`
- `_fcreategridxformfromdata`, `_fgridmapread`, `_fgridmapwrite`, `_fgriddistance`
- `_fentityx`, `_fentityy`, `_fentityz`, `_fentitypitch`, `_fentityyaw`, `_fentityroll`
- `_fmoveentity`, `_fpositionentity`, `_frotateentity`, `_ftranslateentity`, `_fturnentity`
- `_frenderworld`, `_fglworldgetgentities`, `_fglworldnextgentity`, `_fglworldskyboxanim`
- `_tglworld`, `_tgentity`, `_tgmesh`, `_ttworldparams`, `_ttimageinfo`, `_ttloddata`
- `_vg_worldparams`, `_vg_gridmapcolors`, `_vg_curglworld`

### Outros (runtime/infraestrutura Blitz)
- `_fbackbuffer`, `_ffrontbuffer`, `_fcls`, `_fclscolor`, `_fcolor`, `_fflip`, `_fend`
- `_fcos`, `_fsin`, `_ffloor`, `_fsqr`, `_frand`, `_fseedrnd`
- `_fdebuglog`, `_fmillisecs`, `_fkeyhit`, `_fmousex`, `_fgraphics`, `_fgraphics3d`
- `_fclosefile`, `_freadfile`, `_fwritefile`, `_floadbinarydatafile`, `_ffreedatafile`
- `_ttlist`, `_ttarray`, `_ttstack`, `_tttimer`, `_ttrect`, `_ttcolor`
- `_vgnumparsed`, `_vg_fdeltatime`, `_vg_ideltatime`, `_child`

## Limitações
- A classificação é heurística por nome; globais com nomes genéricos (ex.: `_fcreatewall`, `_fcreatepivot`) podem pertencer a mais de um subsistema, mas foram alocados conforme a primeira regra aplicável.
- 260 globais permanecem em "Outros" por serem utilitários/runtime do Blitz (matemática, arquivos, entrada, temporizadores, estruturas de dados) sem vínculo direto aos 7 sistemas listados.