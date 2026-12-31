# Relatório de função decompilada

## Nome provável
`FSOUND_OggVorbis_Free` / rotina de liberação de recurso Ogg Vorbis (inferência), com base na string de caminho `F:\dev\fmodsrc372win\ogg_vorbis\...`.

## Parâmetros
- `param_1` / `_Dst`: ponteiro para estrutura de estado do recurso Ogg Vorbis, tamanho aparente `0x2c8` bytes (inferência).

## Passo a passo
1. Se o ponteiro for nulo, retorna `0`.
2. Chama rotinas de limpeza em subestruturas/offsets `+0x92`, `+0x76` e `+0x1c` (em unidades de `int`).
3. Se existirem ponteiros em `[0x12]` e contador em `[0xd]`, libera elemento por elemento:
   - cada elemento de tamanho `0x20` a partir de `[0x12]`;
   - cada elemento de tamanho `0x10` a partir de `[0x13]`.
4. Libera os blocos base `[0x12]` e `[0x13]`.
5. Libera ponteiros individuais `[0xf]`, `[0x11]`, `[0x10]` e `[0xe]`, se não nulos.
6. Chama limpeza em `_Dst + 6`.
7. Se `*_Dst` não for nulo, chama callback/ponteiro de função em `_Dst[0xb0]`, passando `*_Dst`.
8. Zera toda a estrutura com `_memset(_Dst, 0, 0x2c8)`.
9. Retorna `0`.

## Globais/estruturas (offsets)
Offsets em bytes, considerando `_Dst` como `int *`:

| Campo | Offset bytes | Uso |
|---|---:|---|
| `*_Dst` | `0x000` | handle/objeto principal |
| `_Dst + 6` | `0x018` | subestrutura limpa por `FUN_100ef972` |
| `_Dst[0x0d]` | `0x034` | contador de elementos |
| `_Dst[0x0e]` | `0x038` | ponteiro liberado individualmente |
| `_Dst[0x0f]` | `0x03c` | ponteiro liberado individualmente |
| `_Dst[0x10]` | `0x040` | ponteiro liberado individualmente |
| `_Dst[0x11]` | `0x044` | ponteiro liberado individualmente |
| `_Dst[0x12]` | `0x048` | base de array de elementos de `0x20` bytes |
| `_Dst[0x13]` | `0x04c` | base de array de elementos de `0x10` bytes |
| `_Dst + 0x1c` | `0x070` | subestrutura limpa por `FUN_100ef855` |
| `_Dst + 0x76` | `0x1d8` | subestrutura limpa por `FUN_100f0901` |
| `_Dst + 0x92` | `0x248` | subestrutura limpa por `FUN_100f08ad` |
| `_Dst[0xb0]` | `0x2c0` | callback/ponteiro de função |
| tamanho total | `0x2c8` | área zerada ao final |

## Chamadas importantes
- `FUN_100f08ad`: limpeza em `_Dst + 0x92`.
- `FUN_100f0901`: limpeza em `_Dst + 0x76`.
- `FUN_100ef855`: limpeza em `_Dst + 0x1c`.
- `FUN_100f00e7`: liberação de elemento de `0x20` bytes.
- `FUN_100f0015`: liberação de elemento de `0x10` bytes.
- `FUN_100d2588`: liberação de blocos de memória, com arquivo/linha de depuração.
- `FUN_100ef972`: limpeza em `_Dst + 6`.
- `_memset`: zera a estrutura.
- Callback indireto em `_Dst[0xb0]`: provável fechamento/destruição do objeto associado a `*_Dst` (inferência).

## Pseudocódigo limpo
```c
int FUN_100dace9(OggState *obj)
{
    if (obj == NULL) {
        return 0;
    }

    cleanup_0x248(obj + 0x92);
    cleanup_0x1d8(obj + 0x76);
    cleanup_0x070(obj + 0x1c);

    if (obj->field_0x48 != 0 && obj->field_0x34 > 0) {
        for (int i = 0; i < obj->field_0x34; i++) {
            free_elem_0x20(obj->field_0x48 + i * 0x20);
            free_elem_0x10(obj->field_0x4c + i * 0x10);
        }

        free_block(0, obj->field_0x48, "F:\\dev\\fmodsrc372win\\ogg_vorbis\\...", 0x2b9);
        free_block(0, obj->field_0x4c, "F:\\dev\\fmodsrc372win\\ogg_vorbis\\...", 0x2ba);
    }

    if (obj->field_0x3c != 0) {
        free_block(0, obj->field_0x3c, "F:\\dev\\fmodsrc372win\\ogg_vorbis\\...", 700);
    }
    if (obj->field_0x44 != 0) {
        free_block(0, obj->field_0x44, "F:\\dev\\fmodsrc372win\\ogg_vorbis\\...", 0x2bd);
    }
    if (obj->field_0x40 != 0) {
        free_block(0, obj->field_0x40, "F:\\dev\\fmodsrc372win\\ogg_vorbis\\...", 0x2be);
    }
    if (obj->field_0x38 != 0) {
        free_block(0, obj->field_0x38, "F:\\dev\\fmodsrc372win\\ogg_vorbis\\...", 0x2bf);
    }

    cleanup_0x018(obj + 6);

    if (obj->field_0x00 != 0) {
        ((void (*)(void *))obj->field_0x2c0)(obj->field_0x00);
    }

    memset(obj, 0, 0x2c8);
    return 0;
}
```