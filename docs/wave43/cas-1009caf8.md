# Relatório de função decompilada

## Nome provável
`fread` — leitura de `param_2 * param_3` bytes de um stream para um buffer, retornando a quantidade de elementos completos lidos. (inferência)

## Assinatura provável
```c
size_t fread(void *ptr, size_t size, size_t nmemb, FILE *stream);
```

- `param_1`: buffer de destino (`ptr`)
- `param_2`: tamanho de cada elemento (`size`)
- `param_3`: quantidade de elementos (`nmemb`)
- `param_4`: ponteiro para estrutura de stream (`FILE *`)
- retorno: número de elementos completos efetivamente lidos

## Passo a passo
1. Calcula `total = param_2 * param_3`.
2. Se `total == 0`, retorna `param_3` sem ler dados. (inferência: caso degenerado/size zero)
3. Define o tamanho de bloco de leitura:
   - se `(stream->flags & 0x10c) == 0`, usa `0x1000`;
   - caso contrário, usa `stream[6]` (tamanho do buffer interno). (inferência)
4. Enquanto ainda houver bytes a ler (`remaining != 0`):
   - Se o stream não estiver em modo de leitura/buffer válido ou não houver bytes disponíveis no buffer interno:
     - Se `remaining < blockSize`, lê um byte por vez via `FUN_100a3ced`;
       - em EOF (`-1`), encerra e retorna os elementos já lidos.
     - Caso contrário, lê um bloco alinhado ao tamanho do buffer via `FUN_100a4cd5`;
       - retorno `0`: marca EOF (`flags |= 0x10`) e retorna elementos lidos;
       - retorno `-1`: marca erro (`flags |= 0x20`) e retorna elementos lidos;
       - sucesso: avança destino e decrementa `remaining`.
   - Caso contrário, copia `min(remaining, bytesDisponiveis)` do buffer interno do stream para o destino via `FUN_10099c40`;
     - atualiza ponteiro do buffer, quantidade disponível e destino.
5. Retorna `(total - remaining) / param_2`, ou seja, elementos completos lidos.

## Globais / estrutura de stream (offsets inferidos)
Estrutura apontada por `param_4` (`int *`):

| Offset | Campo provável | Uso observado |
|---:|---|---|
| `+0` | ponteiro atual do buffer de leitura (`char *`) | origem da cópia em `FUN_10099c40` |
| `+4` | bytes disponíveis no buffer interno | decrementado durante cópia |
| `+12` | flags (`ushort`) | testado com `0x10c`; recebe `0x10` (EOF) ou `0x20` (erro) |
| `+16` | descritor/handle de arquivo | passado para `FUN_100a4cd5` |
| `+24` | tamanho do buffer interno | usado como tamanho de bloco |

Constante local:
- `0x1000`: tamanho padrão de bloco quando as flags de leitura/buffer não estão ativas. (inferência)

## Chamadas importantes
- `FUN_10099c40(dest, src, n)`: cópia de memória, equivalente a `memcpy`. (inferência)
- `FUN_100a3ced(stream)`: obtém/preenche próximo byte do stream, equivalente a leitura unitária/buffer fill. (inferência)
- `FUN_100a4cd5(fd, dest, n)`: leitura de baixo nível do descritor para o buffer, equivalente a `_read`/`read`. (inferência)

## Pseudocódigo limpo
```c
size_t fread(void *ptr, size_t size, size_t nmemb, FILE *stream)
{
    size_t total = size * nmemb;
    size_t remaining = total;
    char *dest = (char *)ptr;

    if (total == 0) {
        return nmemb;
    }

    size_t blockSize = ((stream->flags & 0x10c) == 0)
                       ? 0x1000
                       : stream->bufferSize;

    while (remaining != 0) {
        if (((stream->flags & 0x10c) == 0) || stream->available == 0) {
            if (remaining < blockSize) {
                int c = filbuf_like(stream);
                if (c == -1) {
                    goto done;
                }
                *dest++ = (char)c;
                remaining--;
                blockSize = stream->bufferSize; // inferência: reavaliado no próximo ciclo
            } else {
                size_t toRead = remaining;
                if (blockSize != 0) {
                    toRead -= remaining % blockSize;
                }

                int r = read_like(stream->fd, dest, toRead);
                if (r == 0) {
                    stream->flags |= 0x10; // EOF
                    goto done;
                }
                if (r == -1) {
                    stream->flags |= 0x20; // erro
                    goto done;
                }

                remaining -= r;
                dest += r;
            }
        } else {
            size_t n = (stream->available <= remaining)
                       ? stream->available
                       : remaining;

            memcpy(dest, stream->cursor, n);

            remaining -= n;
            stream->available -= n;
            stream->cursor += n;
            dest += n;
        }
    }

done:
    return (total - remaining) / size;
}
```