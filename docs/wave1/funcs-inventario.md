# Inventário de funções `_f` — BBB vs Casa 3D

Fontes: `docs/wave1/data/funcs-bbb.txt` (1420), `docs/wave1/data/funcs-casa.txt` (1506). Comuns: 1404. Só Casa: 102 (`funcs-so-casa.txt`). Só BBB: 16 (`funcs-so-bbb.txt`).

## Totais

| Arquivo | Funções `_f` |
|---|---:|
| funcs-bbb.txt | 1420 |
| funcs-casa.txt | 1506 |
| Comuns | 1404 |
| Só Casa | 102 |
| Só BBB | 16 |

## Inventário por sistema (prefixos sugeridos)

Contagem por `grep -c '^_f<prefixo>'` em cada arquivo (prefixos podem se sobrepor, ex.: `cl` inclui `clmsg`).

| Sistema/prefixo | BBB | Casa | Δ |
|---|---:|---:|---:|
| client | 30 | 33 | +3 |
| net | 18 | 18 | 0 |
| gui | 29 | 31 | +2 |
| task | 3 | 3 | 0 |
| ai | 0 | 0 | 0 |
| bot | 0 | 0 | 0 |
| menu | 1 | 1 | 0 |
| house | 0 | 0 | 0 |
| avatar | 44 | 44 | 0 |

## Outros prefixos frequentes (inventário complementar)

| Prefixo | BBB | Casa | Δ |
|---|---:|---:|---:|
| server | 43 | 47 | +4 |
| cl (inclui clmsg) | 63 | 68 | +5 |
| clmsg | 18 | 20 | +2 |
| entity | 30 | 33 | +3 |
| window | 38 | 39 | +1 |
| game | 8 | 9 | +1 |
| mesh | 0 | 3 | +3 |
| texture | 4 | 7 | +3 |
| sound | 3 | 4 | +1 |
| anim | 5 | 5 | 0 |
| camera | 11 | 11 | 0 |
| light | 6 | 6 | 0 |
| terrain | 4 | 4 | 0 |
| brush | 3 | 3 | 0 |
| surface | 1 | 1 | 0 |
| triangle | 4 | 4 | 0 |
| vertex | 7 | 11 | +4 |
| color | 3 | 3 | 0 |
| image | 3 | 3 | 0 |
| font | 2 | 2 | 0 |
| text | 12 | 16 | +4 |
| list | 23 | 23 | 0 |
| table | 25 | 26 | +1 |
| key | 5 | 7 | +2 |
| mouse | 7 | 7 | 0 |
| file | 3 | 3 | 0 |
| debug | 1 | 1 | 0 |
| log | 3 | 2 | -1 |
| init | 8 | 7 | -1 |
| create | 88 | 91 | +3 |
| free | 82 | 84 | +2 |
| update | 26 | 25 | -1 |
| render | 1 | 1 | 0 |
| draw | 9 | 9 | 0 |
| paint | 1 | 2 | +1 |
| process | 1 | 1 | 0 |
| main | 1 | 1 | 0 |
| run | 4 | 3 | -1 |
| scr | 22 | 24 | +2 |
| input | 0 | 0 | 0 |
| timer | 0 | 0 | 0 |
| random | 0 | 0 | 0 |
| matrix | 0 | 0 | 0 |
| vector | 0 | 0 | 0 |

Observação: muitas funções não casam com nenhum desses prefixos (são identificadas por verbo/funcionalidade, não por sistema). A soma dos prefixos excede o total por sobreposição (ex.: `create`/`free`/`update` aparecem em vários sistemas).

## Funções novas da Casa (102), agrupadas

### client (3)
- _fclientavatarlod
- _fclientendcurrenttask
- _fclientstopbot

### clmsg (2)
- _fclmsg_oninetvote
- _fclmsg_onsetloser

### server (4)
- _fserverplayermakebot
- _fserverplayermakespectator
- _fserversendloser
- _fservervoteinternet

### entity (3)
- _fentityclasstype
- _fentityserialize
- _fentityunserialize

### gui (2)
- _fguihidepointer
- _fguishowpointer

### mesh (3)
- _fmeshdepth
- _fmeshheight
- _fmeshwidth

### texture (3)
- _ftextureheight
- _ftexturename
- _ftexturewidth

### vertex (4)
- _fvertexnx
- _fvertexny
- _fvertexnz
- _fvertexw

### text (1)
- _ftextinputaddhistory

### table (1)
- _ftableinsertrowbefore

### key (2)
- _fkeyframeserializepointer
- _fkeyframeunserializepointer

### list (1)
- _flist_debugdump

### game (1)
- _fgamewonwndevent

### window (1)
- _fwindowvisible

### paint (1)
- _fpaintmesh

### run (1)
- _fruncasa3d

### sound (1)
- _fsoundvolume

### create (5)
- _fcreatedir
- _fcreategamewon
- _fcreatelmlight2
- _fcreatepopipwindow
- _fcreatepvs

### free (4)
- _ffreegamewonwnd
- _ffreepopipwindow
- _ffreepvs
- _ffreerandomnames

### Outros (59) — sem prefixo de sistema conhecido
- _faddlmentity
- _fblendtexturemultiply
- _fceil
- _fcopymesh
- _fgentityserialize
- _fgentityserializepointer
- _fgentityunserialize
- _fgentityunserializepointer
- _fgetblue
- _fgetbrushtexture
- _fgetgreen
- _fgetred
- _fgetsurfacebrush
- _fgettexcolor
- _fgettrianglearea
- _fgfxmode3dexists
- _fglworldreset
- _fhsvtorgb
- _finterfacewndonclock
- _fis_cd_inserted
- _flmentityvisible
- _flmimagemeasurecontrast
- _floadanimmesh2
- _floadgame
- _floadmesh2
- _floadpvs
- _floadterrainlightmap
- _fmase_serverresetcdkey
- _fmovieheight
- _fmoviewidth
- _fpickedentity
- _fpickednx
- _fpickednz
- _fpickedsurface
- _fpickedtriangle
- _fpickedu
- _fpickeduvw
- _fpickedv
- _fpickedw
- _fpopipwindowevent
- _fpvscreatecells
- _fpvsdisable
- _fpvsdisplaystatus
- _fpvsenable
- _fpvssave
- _fpvssmooth
- _fpvsupdate
- _fray_intersect_triangle
- _fresizeimage
- _frgbtoint
- _fsavedgamedesc
- _fsavegame
- _fscr_checkcdkey
- _fscr_loadcheckcdkey
- _fshowendimgs
- _fstrippath
- _fturnvector
- _fvmillisecs
- _fwaitkey

## Funções só do BBB (16)

- _factivetextures
- _fcreateloginwindow
- _fcreatepopemailwindow
- _ffinalize_math
- _ffreeloginwindow
- _ffreepopemailwindow
- _fgfxmodeexists
- _finitialize_math
- _fiscd_inserted
- _flist_valuestring
- _floginwindowevent
- _fpopemailwindowevent
- _frunbbb
- _fruntimestats
- _fstop
- _fupdate_math
