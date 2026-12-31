# Relatório: FUN_100cf8d0

## Nome provável (inferência)
`Sound_AllocBuffer` / alocação de buffer de sample de som (interno FMOD 3.72 usado pelo engine).

## Parâmetros
- `param_1` (int/ponteiro): estrutura de som/sample (inferência: `FSOUND_SAMPLE*` ou estrutura interna equivalente).

## Passo a passo
1. Lê `flags = *(uint*)(param_1 + 0x124)` e `baseSize = *(int*)(param_1 + 0x10c)`.
2. Se `(flags & 0xc00000) == 0` (caminho de alocação permitido):
   - Se `flags & 0x10`: `baseSize <<= 1` (inferência: ajuste para estéreo).
   - Se `flags & 0x40`: `baseSize <<= 1`; senão, se `flags & 0x4000000`: `baseSize *= *(int*)(param_1 + 0x120)`.
   - Se já existe buffer anterior em `param_1 + 0x108`, libera via `FUN_100d2588`.
   - Zera `param_1 + 0x104` (ponteiro de dados).
   - Calcula tamanho total:
     - Se não `flags & 0x4000000`: `total = baseSize + 0x48`.
     - Senão: `total = baseSize + 0x40 + *(int*)(param_1 + 0x120) * 8`.
   - Aloca memória via `FUN_100d25e1(0, total, ...)`; armazena em `param_1 + 0x108`.
   - Se alocação OK:
     - `param_1 + 0x104 = buffer + 0x10` (dados após header de 16 bytes).
     - Se não (`flags & 0x4000`) ou não (`flags & 0x4000000`): zera `param_1 + 0x178`.
     - Senão: aloca `baseSize` bytes em `param_1 + 0x178` (buffer secundário, inferência: 3D/streaming).
     - Retorna 1.
   - Se alocação falhou: seta erro global `DAT_101337d8 = 0xc` (12) e retorna 0.
3. Senão (`flags & 0xc00000 != 0`): seta erro global `DAT_101337d8 = 10` e retorna 0.

## Globais / estruturas (offsets)
Estrutura `param_1`:
- `+0x104`: ponteiro de dados do sample (sound data).
- `+0x108`: ponteiro do buffer alocado.
- `+0x10c`: tamanho base (samples/bytes).
- `+0x120`: multiplicador (inferência: número de canais ou fator).
- `+0x124`: flags de sample.
- `+0x178`: buffer secundário (inferência: 3D/streaming).

Global:
- `DAT_101337d8`: código de erro FMOD (10 ou 12).

Flags observados:
- `0x10`: dobra tamanho (inferência: estéreo).
- `0x40`: dobra tamanho (inferência: outro modo estéreo/16-bit).
- `0x4000`: habilita alocação secundária (com `0x4000000`).
- `0x4000000`: multiplica tamanho por `+0x120`; altera cálculo do total.
- `0xc00000`: bits que bloqueiam alocação (erro 10).

## Chamadas importantes
- `FUN_100d2588(0, ptr, ...)` — liberação de memória (free) do FMOD.
- `FUN_100d25e1(0, size, ...)` — alocação de memória (malloc) do FMOD com info de debug.

## Pseudocódigo limpo
```c
int Sound_AllocBuffer(Sound *s) // inferência
{
    uint flags = s->flags;          // +0x124
    int size = s->baseSize;         // +0x10c

    if ((flags & 0xc00000) == 0) {
        if (flags & 0x10) size <<= 1;
        if (flags & 0x40) {
            size <<= 1;
        } else if (flags & 0x4000000) {
            size *= s->factor;     // +0x120
        }

        if (s->buffer) {           // +0x108
            FMOD_Free(0, s->buffer);
        }
        s->data = 0;               // +0x104

        int total;
        if (!(flags & 0x4000000)) {
            total = size + 0x48;
        } else {
            total = size + 0x40 + s->factor * 8;
        }

        void *buf = FMOD_Alloc(0, total);
        s->buffer = buf;           // +0x108
        if (buf) {
            s->data = (int)buf + 0x10; // +0x104
            if (!((flags & 0x4000) && (flags & 0x4000000))) {
                s->secondary = 0;  // +0x178
            } else {
                s->secondary = FMOD_Alloc(0, size); // +0x178
            }
            return 1;
        }
        g_fmodError = 0xc;         // DAT_101337d8
        return 0;
    }

    g_fmodError = 10;
    return 0;
}
```