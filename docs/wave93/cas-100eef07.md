# Relatório de Tradução — FUN_100eef07

## Nome provável
`ReleaseSound` / `FreeAudioObject` (inferência) — rotina de destruição/liberação de um objeto de áudio (contexto FMOD, conforme string de debug `F:\dev\fmodsrc372win\src\system\...`).

## Parâmetros
- `param_1` (`int`): ponteiro para a estrutura do objeto de áudio a ser liberado. Se `NULL` (0), a função retorna 0 sem fazer nada.

## Retorno
- `undefined4` (int/bool): `0` se `param_1 == 0`; `1` caso contrário (sucesso na liberação).

## Passo a passo
1. Se `param_1 == 0`, retorna `0` imediatamente.
2. Se o campo em `param_1 + 0xc` for diferente de `-1`:
   - Chama `FUN_100eeaab` com esse valor (liberação de recurso associado, inferência: handle de canal/stream).
   - Seta `param_1 + 0xc` para `-1`.
3. Se o campo em `param_1 + 0x18` for diferente de `0`:
   - Chama `FUN_100d2588(0, valor, arquivo_debug, 0x407)` (inferência: free com rastreamento de debug).
   - Seta `param_1 + 0x18` para `0`.
4. Se o campo em `param_1 + 0x28` for diferente de `0`:
   - Chama `FUN_100d2588(0, valor, arquivo_debug, 0x40d)`.
   - Seta `param_1 + 0x28` para `0`.
5. Se o campo em `param_1 + 0x38` for diferente de `0`:
   - Chama `FUN_100ce9fd(valor)` (liberação de outro recurso, inferência).
   - Seta `param_1 + 0x38` para `0`.
6. Chama `FUN_100d2588(0, param_1, arquivo_debug, 0x417)` para liberar a própria estrutura.
7. Retorna `1`.

## Globais / Estruturas (offsets)
| Offset | Tipo provável | Uso |
|--------|---------------|-----|
| `+0x0c` | int (handle) | Recurso liberado por `FUN_100eeaab`; sentinela `-1` = não alocado |
| `+0x18` | ponteiro | Buffer/memória liberada por `FUN_100d2588` (linha debug 0x407) |
| `+0x28` | ponteiro | Buffer/memória liberada por `FUN_100d2588` (linha debug 0x40d) |
| `+0x38` | ponteiro/handle | Recurso liberado por `FUN_100ce9fd` |

- `s_F__dev_fmodsrc372win_src_system__10123434`: string de caminho de arquivo de debug (FMOD src/system), passada como parâmetro de rastreamento para `FUN_100d2588`.

## Chamadas importantes
- `FUN_100eeaab(int)` — liberação de recurso associado ao campo `+0x0c` (inferência: canal/stream FMOD).
- `FUN_100d2588(int, ptr, char*, int)` — free com debug (arquivo + linha); usada para buffers e para a própria estrutura.
- `FUN_100ce9fd(int)` — liberação de recurso associado ao campo `+0x38` (inferência).

## Pseudocódigo limpo

```c
int ReleaseAudioObject(void *obj)
{
    if (obj == NULL)
        return 0;

    if (*(int *)((char *)obj + 0x0c) != -1) {
        ReleaseResource(*(int *)((char *)obj + 0x0c));   // FUN_100eeaab
        *(int *)((char *)obj + 0x0c) = -1;
    }

    if (*(void **)((char *)obj + 0x18) != NULL) {
        DebugFree(0, *(void **)((char *)obj + 0x18),
                  "F:\\dev\\fmodsrc372win\\src\\system\\...", 0x407);
        *(void **)((char *)obj + 0x18) = NULL;
    }

    if (*(void **)((char *)obj + 0x28) != NULL) {
        DebugFree(0, *(void **)((char *)obj + 0x28),
                  "F:\\dev\\fmodsrc372win\\src\\system\\...", 0x40d);
        *(void **)((char *)obj + 0x28) = NULL;
    }

    if (*(void **)((char *)obj + 0x38) != NULL) {
        ReleaseResource2(*(void **)((char *)obj + 0x38)); // FUN_100ce9fd
        *(void **)((char *)obj + 0x38) = NULL;
    }

    DebugFree(0, obj, "F:\\dev\\fmodsrc372win\\src\\system\\...", 0x417);
    return 1;
}
```

> Nota: nomes de funções auxiliares (`ReleaseResource`, `DebugFree`, etc.) são inferências baseadas no padrão de uso; os offsets e valores literais (sentinela `-1`, linhas `0x407`/`0x40d`/`0x417`) são extraídos diretamente do decompilado.