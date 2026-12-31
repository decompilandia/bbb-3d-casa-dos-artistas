# Relatório de Tradução — `FUN_100afb00`

## Nome provável
`ogg_vorbis_struct_free` / `vorbis_cleanup` (inferência) — função de liberação/destruição de uma estrutura Ogg Vorbis (caminho de debug `C:\dev\fmod360src\ogg_vorbis\...`).

## Parâmetros
- `param_1` (`int *`): ponteiro para a estrutura a ser liberada (tamanho 0x68 = 104 bytes). Se `NULL`, não faz nada.

## Passo a passo
1. Copia `param_1` para `_Dst`.
2. Se `param_1 != NULL`:
   1. Libera (via `FUN_10091bd9`, free com debug) os campos não-nulos nos offsets `0x00`, `0x04`, `0x14`, `0x30`, `0x34`, `0x38`.
   2. Se o campo no offset `0x60` (`param_1[0x18]`) for não-nulo:
      - Se o contador no offset `0x08` (`param_1[2]`) for `0`: chama `FUN_100af29d` uma vez sobre esse bloco.
      - Senão: itera `param_1[2]` vezes, chamando `FUN_100af29d` sobre cada elemento do array (stride de 0x14 = 20 bytes), liberando sub-estruturas.
      - Em seguida libera o próprio bloco `0x60`.
   3. Se o campo no offset `0x64` (`_Dst[0x19]`) for não-nulo: libera-o.
   4. Zera toda a estrutura com `_memset(_Dst, 0, 0x68)`.

## Globais / Estruturas (offsets)
Estrutura de 0x68 bytes (26 campos `int`):

| Offset | Campo | Uso |
|--------|-------|-----|
| 0x00 | `[0]` | ponteiro liberado |
| 0x04 | `[1]` | ponteiro liberado |
| 0x08 | `[2]` | contador de elementos do array em `0x60` |
| 0x14 | `[5]` | ponteiro liberado |
| 0x30 | `[0xc]` | ponteiro liberado |
| 0x34 | `[0xd]` | ponteiro liberado |
| 0x38 | `[0xe]` | ponteiro liberado |
| 0x60 | `[0x18]` | ponteiro para array/bloco de sub-estruturas (stride 0x14) |
| 0x64 | `[0x19]` | ponteiro liberado |

- `FUN_10091bd9(0, ptr, arquivo, linha)`: free com informação de debug (inferência).
- `FUN_100af29d(ptr)`: liberação de sub-estrutura (inferência).
- `_memset`: zera memória.

## Chamadas importantes
- `FUN_10091bd9` — free com debug (múltiplas chamadas, linhas 0x95–0x9a, 0xa3, 0xa5).
- `FUN_100af29d` — free de sub-estrutura do array.
- `_memset` — zera a estrutura após liberação.

## Pseudocódigo limpo

```c
void ogg_vorbis_struct_free(int *s) {
    int *dst = s;
    if (s == NULL) return;

    if (s[0])  free_dbg(s[0],  "ogg_vorbis", 0x95);
    if (s[1])  free_dbg(s[1],  "ogg_vorbis", 0x96);
    if (s[5])  free_dbg(s[5],  "ogg_vorbis", 0x97);
    if (s[12]) free_dbg(s[12], "ogg_vorbis", 0x98);
    if (s[13]) free_dbg(s[13], "ogg_vorbis", 0x99);
    if (s[14]) free_dbg(s[14], "ogg_vorbis", 0x9a);

    if (s[24]) { // offset 0x60
        if (s[2] == 0) {
            sub_free(s[24]);
        } else {
            int *p = NULL;
            for (int i = 0; i < s[2]; i++) {
                sub_free((int)p + dst[24]);
                p = (int *)((char *)p + 0x14);
            }
        }
        free_dbg(dst[24], "ogg_vorbis", 0xa3);
    }

    if (dst[25]) { // offset 0x64
        free_dbg(dst[25], "ogg_vorbis", 0xa5);
    }

    memset(dst, 0, 0x68);
}
```