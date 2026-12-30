# Inventário de minigames/tarefas (provas)

Fontes verificadas:
- `~/workspace/bbb-3d/installed/app/gfx/tasks`
- `~/workspace/casa-dos-artistas/installed/app/gfx/tasks`
- `grep -i task docs/wave1/data/funcs-bbb.txt`

## BBB 3D — provas/minigames (`gfx/tasks`)

Pastas (6): `duck`, `hangman`, `math`, `memory`, `puzzle`, `random`.
Arquivo comum: `bg_provas.png`.

- **duck**: `bg_shot_duck.jpg`, `canon.b3d`, `canon.jpg`, `duck.png`, `target.png`
- **hangman**: `bg_popup_forca.png`, `letter_01.png`, `letter_02.png`
- **math**: `square_text.png`
- **memory**: `01.jpg` … `10.jpg` (10 imagens)
- **puzzle**: `image_01.jpg` … `image_20.jpg` (20 imagens)
- **random**: `box.png`, `square_text.png`

## Casa dos Artistas 4 3D — provas/minigames (`gfx/tasks`)

Pastas (5): `duck`, `guess`, `hangman`, `memory`, `puzzle`.
Arquivos na raiz: `bg_provas.png`, `square_text.png`.

- **duck**: `bg_shot_duck.jpg`, `canon.b3d`, `canon.jpg`, `duck.png`, `duckr.bmp`, `target.png`
- **guess**: `square_text.png`
- **hangman**: `bg_popup_forca.png`, `letter_01.png`, `letter_02.png`
- **memory**: `01.jpg` … `10.jpg` (10 imagens)
- **puzzle**: `image_01.jpg` … `image_20.jpg` (20 imagens)

## Diferenças observadas

- BBB possui `math` e `random`, ausentes na Casa.
- Casa possui `guess`, ausente no BBB.
- `duck`: Casa tem `duckr.bmp` extra; BBB não.
- `bg_provas.png` presente em ambos, tamanhos diferentes (BBB 5476 bytes; Casa 27049 bytes, conforme `ls`).
- `memory` e `puzzle` têm a mesma quantidade de imagens (10 e 20) em ambos.
- `hangman` tem os mesmos 3 arquivos em ambos.

## Funções `_f` relacionadas a tasks (BBB, verificado)

`_fclmsg_ontaskstart`, `_fcreatetaskslobby`, `_ffreetaskslobbywindow`, `_fserverbotstaskstart`, `_fserverplayertaskdone`, `_fserverplayertaskstart`, `_fserverstarttask`, `_fsrvmsg_onstagetaskdone`, `_fsrvmsg_onstagetaskstart`, `_ftaskslobbyevent`, `_ftaskslobbyonchat`, `_ftaskslobbyontaskdone`. Adicionais em BBB: `_ffinalizeprova`, `_finitializeprova`, `_fprovablinkingtext`, `_fprovapaint`, `_fprovashowmsg`, `_fprovatimer`.

Obs.: não foi verificado `funcs-casa.txt` neste passo (limite de comandos); a lista de funções acima é apenas do BBB.
