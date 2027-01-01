# Relatório de tradução — `FUN_100a7f9e`

## Nome provável
`ogg_sync_buffer` (inferência forte: comportamento idêntico ao `ogg_sync_buffer` do libogg).

## Assinatura provável
```c
char *ogg_sync_buffer(ogg_sync_state *oy, long size);
```

## Parâmetros
- `param_1` (`int *` / provavelmente `ogg_sync_state *`): ponteiro para estrutura de sincronização Ogg.
- `param_2` (`int` / provavelmente `long`): quantidade mínima de bytes livres desejada no buffer.

## Estrutura inferida (`ogg_sync_state`)
Offsets em relação a `param_1`:

| Offset | Campo provável | Tipo provável | Descrição |
|---:|---|---|---|
| `+0` | `data` | `char *` / `void *` | ponteiro base do buffer |
| `+4` | `storage` | `int` / `long` | capacidade total alocada |
| `+8` | `fill` | `int` / `long` | quantidade de dados válidos já presentes |
| `+12` | `returned` | `int` / `long` | quantidade de bytes já consumidos/retornados e pendentes de deslocamento |

## Passo a passo
1. Lê `returned = param_1[3]`.
2. Se `returned != 0`:
   - reduz `fill` em `returned`: `param_1[2] -= param_1[3]`;
   - se ainda houver dados válidos (`fill > 0`), desloca o conteúdo restante para o início do buffer com `FUN_10076990` (provável `memmove`);
   - zera `returned`.
3. Verifica se o espaço livre é suficiente: `storage - fill < size`.
4. Se não for suficiente:
   - recalcula o tamanho solicitado como `fill + 0x1000 + size`;
   - se o buffer ainda não existir (`data == 0`), aloca com `FUN_10091ae1` (provável alocador/malloc);
   - caso contrário, realoca com `FUN_10091c7c` (provável realloc);
   - atualiza `storage` e `data`.
5. Retorna `data + fill`, ou seja, ponteiro para a área onde o chamador pode escrever novos dados.

Observação: a função não incrementa `fill`; isso normalmente ocorre depois, via função equivalente a `ogg_sync_wrote` (inferência).

## Chamadas importantes
- `FUN_10076990` — provável `memmove`, usado para compactar o buffer após consumo parcial.
- `FUN_10091ae1` — provável alocação inicial, chamada quando `data == 0`.
- `FUN_10091c7c` — provável realocação, chamada quando o buffer já existe.
- String `s_C__dev_fmod360src_ogg_vorbis_ogg_...` — indica origem em código Ogg Vorbis/FMOD, usada como informação de arquivo/linha para alocação.

## Pseudocódigo limpo
```c
char *ogg_sync_buffer(ogg_sync_state *oy, long size)
{
    if (oy->returned != 0) {
        oy->fill -= oy->returned;
        if (oy->fill > 0) {
            memmove(oy->data, oy->data + oy->returned, oy->fill);
        }
        oy->returned = 0;
    }

    if (oy->storage - oy->fill < size) {
        long new_size = oy->fill + 0x1000 + size;

        if (oy->data == NULL) {
            oy->data = alloc(new_size, "C:\\dev\\fmod360src\\ogg_vorbis\\ogg...", 0x20a);
        } else {
            oy->data = realloc(oy->data, new_size, "C:\\dev\\fmod360src\\ogg_vorbis\\ogg...", 0x208);
        }

        oy->storage = new_size;
    }

    return oy->data + oy->fill;
}
```