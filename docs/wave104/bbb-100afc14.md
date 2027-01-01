# FUN_100afc14 — provável limpeza/destrutor de estrutura Ogg Vorbis (inferência)

## Nome provável
Limpeza/destrutor de uma estrutura de 0xb4 bytes associada ao decodificador Ogg Vorbis do FMOD (inferência). Pode corresponder a uma rotina `*_clear`/`*_free` de estado de decodificação.

## Parâmetros
- `param_1` (`void *`): ponteiro para a estrutura alvo de 180 bytes (`0xb4`).

## Passo a passo
1. Guarda o ponteiro original em `_Dst`.
2. Chama `FUN_100b02a7` sobre o campo em `+0x10`, provável limpeza de buffer/subestrutura embutida (inferência).
3. Executa 7 iterações, começando em `+0x30`, avançando 16 bytes por iteração.
4. Em cada iteração, libera o ponteiro armazenado no primeiro campo do bloco atual (`*puVar1`), usando `FUN_10091bd9`.
5. Libera o ponteiro em `+0x24`.
6. Libera o ponteiro em `+0x98`.
7. Libera o ponteiro em `+0xa0`.
8. Zera toda a estrutura com `_memset(_Dst, 0, 0xb4)`.

## Globais/estruturas (offsets)
- Estrutura alvo: tamanho `0xb4` (180 bytes).
- `+0x10`: subestrutura/buffer limpa por `FUN_100b02a7`; provável `oggpack_buffer` ou buffer equivalente (inferência).
- `+0x24`: ponteiro de heap liberado.
- `+0x30 + k*0x10`, para `k = 0..6`: ponteiro de heap no primeiro campo de cada bloco de 16 bytes.
- `+0x98`: ponteiro de heap liberado; fica no interior/adjacência do último bloco de 16 bytes (inferência de layout).
- `+0xa0`: ponteiro de heap liberado.
- String global de origem: `s_C__dev_fmod360src_ogg_vorbis_vor_...`, usada para rastreio de liberação.

## Chamadas importantes
- `FUN_100b02a7((int)param_1 + 0x10)`: limpeza de buffer/subestrutura embutida.
- `FUN_10091bd9(0, ptr, arquivo, linha)`: provável wrapper de liberação de memória com rastreio por arquivo/linha (inferência).
- `_memset(_Dst, 0, 0xb4)`: zera a estrutura após liberar os recursos.

## Pseudocódigo limpo
```c
void FUN_100afc14(void *param_1)
{
    void *base = param_1;
    undefined4 *p = (undefined4 *)((char *)param_1 + 0x30);
    int count = 7;

    clear_embedded_buffer((char *)param_1 + 0x10); // inferência

    do {
        free_tracked(0, *p, "C:\\dev\\fmod360src\\ogg_vorbis\\vorbis\\...", 0x50);
        p += 4;          // avança 16 bytes
        count--;
    } while (count != 0);

    free_tracked(0, *(undefined4 *)((char *)base + 0x24), "C:\\dev\\fmod360src\\ogg_vorbis\\vorbis\\...", 0x51);
    free_tracked(0, *(undefined4 *)((char *)base + 0x98), "C:\\dev\\fmod360src\\ogg_vorbis\\vorbis\\...", 0x52);
    free_tracked(0, *(undefined4 *)((char *)base + 0xa0), "C:\\dev\\fmod360src\\ogg_vorbis\\vorbis\\...", 0x53);

    memset(base, 0, 0xb4);
}
```