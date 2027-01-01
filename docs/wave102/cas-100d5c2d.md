# Relatório de função decompilada

## Nome provável
`FSOUND_*_Free` / rotina interna de liberação de recurso de áudio (inferência: caminho `F:/dev/fmodsrc372win/src/fsound/...` indica FMOD 3.72; padrão de liberação de buffers + objeto).

## Assinatura
```c
undefined4 FUN_100d5c2d(int *param_1)
```
- **param_1**: ponteiro para estrutura de recurso de áudio (int*). Se NULL, retorna 0.
- **retorno**: 1 em sucesso de liberação, 0 se param_1 for NULL.

## Passo a passo
1. Se `param_1 == NULL`, retorna 0 (nada a liberar).
2. Se o campo no offset `0x00` (`*param_1`) for não-nulo: chama `FUN_100eeef6(*param_1)` (provável fechamento de handle/stream/arquivo) e zera `*param_1`.
3. Se o campo no offset `0x48` (`param_1[0x12]`) for não-nulo: chama `FUN_100d2588(0, param_1[0x12], <arquivo>, 0x10b)` (provável free de buffer) e zera.
4. Se o campo no offset `0x4c` (`param_1[0x13]`) for não-nulo: chama `FUN_100d2588(0, param_1[0x13], <arquivo>, 0x10c)` e zera.
5. Se o campo no offset `0x1c` (`param_1[7]`) for não-nulo: chama `FUN_100d2588(0, param_1[7], <arquivo>, 0x10d)` e zera.
6. Chama `FUN_100d2588(0, param_1, <arquivo>, 0x10e)` para liberar a própria estrutura.
7. Retorna 1.

## Globais / estruturas (offsets)
Estrutura apontada por `param_1` (campos int, 4 bytes):
- `+0x00` (`param_1[0]`): handle/stream/arquivo associado (inferência).
- `+0x1c` (`param_1[7]`): buffer auxiliar (inferência).
- `+0x48` (`param_1[0x12]`): buffer de dados #1 (inferência).
- `+0x4c` (`param_1[0x13]`): buffer de dados #2 (inferência).

Constante string global: `s_F__dev_fmodsrc372win_src_fsound__1011ec20` (caminho de fonte FMOD, usado como tag de debug/alocação).

## Chamadas importantes
- `FUN_100eeef6(ptr)` — provável fechamento de handle/stream (inferência).
- `FUN_100d2588(0, ptr, src_path, line)` — provável rotina de free de memória com rastreamento de arquivo/linha (inferência; assinatura típica de alocador FMOD).

## Pseudocódigo limpo
```c
int FSOUND_Resource_Free(int *res)
{
    if (res == NULL) return 0;

    if (res->handle != 0) {          // offset 0x00
        CloseHandle(res->handle);     // FUN_100eeef6 (inferência)
        res->handle = 0;
    }
    if (res->buf1 != 0) {            // offset 0x48
        MemFree(0, res->buf1, SRC, 0x10b);  // FUN_100d2588 (inferência)
        res->buf1 = 0;
    }
    if (res->buf2 != 0) {            // offset 0x4c
        MemFree(0, res->buf2, SRC, 0x10c);
        res->buf2 = 0;
    }
    if (res->aux != 0) {             // offset 0x1c
        MemFree(0, res->aux, SRC, 0x10d);
        res->aux = 0;
    }
    MemFree(0, res, SRC, 0x10e);     // libera a própria estrutura
    return 1;
}
```