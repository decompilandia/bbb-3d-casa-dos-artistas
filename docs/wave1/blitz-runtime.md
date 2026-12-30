# Runtime Blitz3D — comparação de comandos (BBB vs Casa)

Fontes: `docs/blitz-commands-bbb.txt` (163 linhas) e `docs/blitz-commands-casa.txt` (167 linhas).

## Limpeza

- Linhas lixo removidas: `RhP%` (2 ocorrências, só em `blitz-commands-casa.txt`; presente também como string no binário da Casa, mas não é comando Blitz3D conhecido).
- Duplicatas: nenhuma nos dois arquivos.

## Contagem de comandos válidos

- BBB 3D: 163 comandos válidos.
- Casa dos Artistas: 165 comandos válidos (167 − 2 lixo).

## Diferenças reais (após limpeza)

1. `EntityRadius`: BBB `%entity#radius` vs Casa `%entity#x_radius#y_radius=0` (Casa expõe raio elipsoidal).
2. `VertexColor`: BBB `%surface%index#red#green#blue` vs Casa `%surface%index#red#green#blue#alpha=1` (Casa adiciona alpha).
3. `SetCubeMode%texture%mode` e `SetCubeFace%texture%face`: presentes só na Casa.
4. `RhP%`: lixo, só na Casa (removido).

## Versões do runtime Blitz3D

- Ambos os binários contêm as strings `Unable to run Blitz Basic module` e `blitz3d_create failed`, e `1.05`; a autópsia registra `blitzsys.dll` idêntica (timestamp 2002-05-31) nos dois jogos.
- A lista de comandos e os binários desempacotados mostram que a Casa inclui comandos de cubemap (`SetCubeMode`, `SetCubeFace`) e assinaturas estendidas (`EntityRadius` elipsoidal, `VertexColor` com alpha), ausentes no BBB. Verificação nos binários: `SetCubeMode` aparece em `casa3d-unpacked.exe`, não em `bbb3d-unpacked.exe`.
- Conclusão: o BBB foi construído com um runtime Blitz3D anterior (sem cubemaps/assinaturas estendidas); a Casa, com um runtime mais novo que expõe esses comandos. Não foi possível determinar números de versão exatos dos runtimes a partir dos artefatos analisados.
