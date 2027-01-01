# Relatório de função decompilada

## Nome provável
`fseek` / `_fseeki64` — posicionamento em stream de arquivo (inferência).

## Assinatura provável
```c
int stream_seek(void *stream, unsigned int offset_lo, unsigned int offset_hi, int origin);
```
O offset de 64 bits é formado por `CONCAT44(offset_hi, offset_lo)`.

## Parâmetros
- `param_1`: ponteiro para estrutura de stream/arquivo.
- `param_2`: parte baixa do offset de 64 bits.
- `param_3`: parte alta do offset de 64 bits.
- `param_4`: origem do seek (`0`=início, `1`=posição atual, `2`=fim), inferência.

## Retorno
- `0` em sucesso.
- `-1` em falha; nesse caso `errno` é definido como `0x16` (`EINVAL`), inferência.

## Passo a passo
1. Combina `param_2` e `param_3` em um offset de 64 bits.
2. Valida se o stream possui flags compatíveis com leitura/escrita (`flags & 0x83 != 0`) e se `origin` é `0`, `1` ou `2`.
3. Se a validação falhar, define `errno = 0x16` e retorna `-1`.
4. Limpa o bit `0x10` das flags, provavelmente indicador de EOF.
5. Se `origin == 1` (`SEEK_CUR`), obtém a posição atual via `FUN_100a3e35`, soma ao offset e converte a operação para origem `0`.
6. Chama `FUN_1009b492`, provavelmente flush/preparação do stream.
7. Lê as flags atuais:
   - Se o bit `0x80` não estiver ativo e as condições de leitura/buffer forem atendidas, define `stream+0x18 = 0x200`.
   - Se o bit `0x80` estiver ativo, limpa os bits `0x01` e `0x02`.
8. Chama `FUN_100a8c65` com o handle em `stream+0x10`, o offset final e a origem.
9. Se o resultado não for `-1`, retorna `0`; caso contrário retorna `-1`.

## Globais / estrutura do stream (offsets)
| Offset | Tipo inferido | Uso |
|---|---:|---|
| `+0x0c` | `uint32` flags | bits `0x01`, `0x02`, `0x08`, `0x10`, `0x80`, `0x400` etc. |
| `+0x10` | handle/descritor | passado para seek de baixo nível |
| `+0x18` | tamanho de buffer | definido como `0x200` em certas condições |

## Chamadas importantes
| Função | Papel inferido |
|---|---|
| `FUN_1009dd1d` | obtém ponteiro para `errno` |
| `FUN_100a3e35` | obtém posição atual do stream |
| `FUN_1009b492` | flush/preparação do stream |
| `FUN_100a8c65` | seek de baixo nível no handle |

## Pseudocódigo limpo
```c
int stream_seek(Stream *s, uint32 offset_lo, uint32 offset_hi, int origin)
{
    long long offset = ((long long)offset_hi << 32) | offset_lo;

    if (((s->flags & 0x83) == 0) ||
        (origin != 0 && origin != 1 && origin != 2)) {
        *errno_ptr() = 0x16; /* EINVAL */
        return -1;
    }

    s->flags &= ~0x10; /* limpa EOF */

    if (origin == 1) { /* SEEK_CUR */
        offset += stream_tell(s);
        origin = 0;
    }

    stream_flush_or_prepare(s);

    uint32 f = s->flags;
    if ((f & 0x80) == 0) {
        if ((f & 0x01) && (f & 0x08) && !(f & 0x400)) {
            s->buf_size = 0x200;
        }
    } else {
        s->flags &= ~0x03;
    }

    if (lowlevel_seek(s->handle, offset, origin) != -1) {
        return 0;
    }

    return -1;
}
```