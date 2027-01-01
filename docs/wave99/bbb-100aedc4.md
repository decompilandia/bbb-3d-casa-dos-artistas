# Relatório de função decompilada

## Nome provável
`ogg_vorbis_state_clear` / limpeza de estado de decodificador Ogg Vorbis (inferência).  
A função libera ponteiros internos de uma estrutura e zera toda a estrutura.

## Parâmetros
- `param_1`: ponteiro para uma estrutura de estado de tamanho `0x2c` bytes (44 bytes) (inferência).

## Passo a passo
1. Verifica se o ponteiro em `param_1 + 0x10` é não nulo.
2. Se for não nulo, chama `FUN_10091bd9` para liberar esse ponteiro, informando arquivo-fonte e linha `0x119` (281).
3. Repete o mesmo para os ponteiros em `param_1 + 0x14`, `+0x18`, `+0x1c` e `+0x20`, com linhas `0x11a`, `0x11c`, `0x11d` e `0x11e`.
4. Zera toda a estrutura apontada por `param_1` com `_memset(param_1, 0, 0x2c)`.
5. Retorna.

## Globais / estruturas (offsets)
Estrutura apontada por `param_1`, tamanho `0x2c` bytes:

| Offset | Tamanho | Descrição inferida |
|---|---:|---|
| `0x00`–`0x0c` | 16 bytes | Campos não liberados por esta função; significado não determinável |
| `0x10` | 4 bytes | Ponteiro interno liberado, se não nulo |
| `0x14` | 4 bytes | Ponteiro interno liberado, se não nulo |
| `0x18` | 4 bytes | Ponteiro interno liberado, se não nulo |
| `0x1c` | 4 bytes | Ponteiro interno liberado, se não nulo |
| `0x20` | 4 bytes | Ponteiro interno liberado, se não nulo |
| `0x24`–`0x28` | 8 bytes | Campos não liberados por esta função; significado não determinável |

Observação: os cinco campos em `0x10`–`0x20` são tratados como ponteiros alocados dinamicamente. Seus significados exatos não são determináveis apenas pelo código fornecido (inferência).

## Chamadas importantes
- `FUN_10091bd9(0, ptr, "C:\\dev\\fmod360src\\ogg_vorbis\\vorbis\\...", linha)`  
  Provável rotina de liberação de memória com informação de depuração (arquivo e linha) (inferência).
- `_memset(param_1, 0, 0x2c)`  
  Zera toda a estrutura após liberar os ponteiros internos.

## Pseudocódigo limpo
```c
void ogg_vorbis_state_clear(void *state)
{
    if (state->ptr_10 != NULL) {
        mem_free_debug(0, state->ptr_10, "C:\\dev\\fmod360src\\ogg_vorbis\\vorbis\\...", 0x119);
    }
    if (state->ptr_14 != NULL) {
        mem_free_debug(0, state->ptr_14, "C:\\dev\\fmod360src\\ogg_vorbis\\vorbis\\...", 0x11a);
    }
    if (state->ptr_18 != NULL) {
        mem_free_debug(0, state->ptr_18, "C:\\dev\\fmod360src\\ogg_vorbis\\vorbis\\...", 0x11c);
    }
    if (state->ptr_1c != NULL) {
        mem_free_debug(0, state->ptr_1c, "C:\\dev\\fmod360src\\ogg_vorbis\\vorbis\\...", 0x11d);
    }
    if (state->ptr_20 != NULL) {
        mem_free_debug(0, state->ptr_20, "C:\\dev\\fmod360src\\ogg_vorbis\\vorbis\\...", 0x11e);
    }

    memset(state, 0, 0x2c);
}
```