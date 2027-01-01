# Relatório de função decompilada

## Nome provável
`_os_lacing_expand` (inferência: expansão da tabela de lacing de um estado de stream Ogg; compatível com `ogg_stream_state` da libogg/FMOD).

## Assinatura provável
```c
void _os_lacing_expand(ogg_stream_state *os, int needed);
```

- `param_1`: ponteiro para estrutura de estado de stream Ogg (`ogg_stream_state *`), inferência.
- `param_2`: quantidade adicional de entradas de lacing necessárias (`needed`), inferência.

## Passo a passo
1. Lê `lacing_storage` em `param_1 + 0x18`.
2. Lê `lacing_fill` em `param_1 + 0x1c`.
3. Verifica se a capacidade atual é insuficiente: `lacing_storage <= lacing_fill + needed`.
4. Se insuficiente, calcula nova capacidade: `lacing_storage + needed + 0x20`.
5. Atualiza `lacing_storage` com a nova capacidade.
6. Realoca o array `lacing_vals` (`param_1 + 0x10`) para `nova_capacidade * 4` bytes.
7. Realoca o array `granule_vals` (`param_1 + 0x14`) para `nova_capacidade * 8` bytes.
8. Armazena os ponteiros realocados de volta na estrutura.

## Globais / estrutura (offsets observados)
Estrutura apontada por `param_1`, provavelmente `ogg_stream_state` (inferência):

| Offset | Campo provável | Tipo provável | Uso |
|---:|---|---|---|
| `+0x10` | `lacing_vals` | `int *` | Array de valores de lacing; realocado |
| `+0x14` | `granule_vals` | `ogg_int64_t *` / `long long *` | Array de granule positions; realocado |
| `+0x18` | `lacing_storage` | `int` / `long` | Capacidade alocada de entradas de lacing |
| `+0x1c` | `lacing_fill` | `int` / `long` | Quantidade de entradas de lacing em uso |

Observação: os nomes dos campos são inferência baseada na estrutura conhecida de `ogg_stream_state`; os offsets vêm diretamente do código.

## Chamadas importantes
- `FUN_10091c7c(0, ptr_antigo, novo_tamanho, arquivo_fonte, linha)`:
  - Usada como alocador/reallocador interno.
  - Primeiro argumento `0` pode indicar pool padrão/heap global (inferência).
  - Terceiro argumento é o tamanho em bytes.
  - Quarto argumento é string de origem: `C:\dev\fmod360src\ogg_vorbis\ogg...`.
  - Quinto argumento é número de linha: `0xee` e `0xef`.

## Pseudocódigo limpo
```c
void _os_lacing_expand(ogg_stream_state *os, int needed)
{
    if (os->lacing_storage <= os->lacing_fill + needed) {
        os->lacing_storage += needed + 0x20;

        os->lacing_vals = realloc_interno(
            0,
            os->lacing_vals,
            os->lacing_storage * sizeof(int),
            "C:\\dev\\fmod360src\\ogg_vorbis\\ogg...",
            0xee
        );

        os->granule_vals = realloc_interno(
            0,
            os->granule_vals,
            os->lacing_storage * sizeof(long long),
            "C:\\dev\\fmod360src\\ogg_vorbis\\ogg...",
            0xef
        );
    }
}
```