# Relatório de tradução — `FUN_100ef0ab`

## Nome provável
`Stream_Read` / leitura de bytes de um stream/buffer circular (inferência).

## Assinatura provável
```c
int Stream_Read(void *stream, void *dest, int count);
```
- `param_1`: ponteiro para estrutura de stream.
- `param_2`: buffer de destino; pode ser `0`/`NULL` para descartar bytes (inferência).
- `param_3`: quantidade de bytes solicitada.
- Retorno: bytes efetivamente lidos, `-1` em erro/estado inválido, `0` em EOF (inferência).

## Passo a passo
1. Se `stream == NULL` ou bit 0 das flags estiver ativo, retorna `-1`.
2. Se bit 1 das flags estiver ativo (provável EOF), retorna `0`.
3. Adquire lock/critical section associada ao stream (`stream[0x0e]`).
4. Enquanto ainda houver bytes a ler (`count != 0`) e não tiver atingido o limite de leitura (`bVar2 == false`):
   - Obtém posição de leitura (`stream[9]`).
   - Se posição de escrita (`stream[8]`) for menor que a posição de leitura:
     - Calcula bytes disponíveis até o fim do buffer (`stream[7] - readPos`).
     - Se a quantidade pedida for menor, lê apenas a quantidade pedida; senão lê até o fim do buffer.
   - Caso contrário:
     - Calcula bytes disponíveis até a posição de escrita (`stream[8] - readPos`).
     - Se a quantidade pedida couber, lê a quantidade pedida.
     - Senão lê o disponível e marca que atingiu o limite (`bVar2 = true`).
   - Se `dest != NULL`, copia o bloco lido para `dest` e avança `dest`.
   - Avança posição de leitura, acumula bytes lidos e decrementa `count`.
   - Se a posição de leitura atingir ou ultrapassar o fim do buffer, volta para o início (`stream[6]`).
5. Libera lock/critical section.
6. Se atingiu o limite de leitura e bit 5 das flags estiver desligado, ativa bit 1 (provável EOF).
7. Retorna total lido.

## Globais / estrutura (offsets)
Campos acessados via `uint *param_1`, índices em palavras de 32 bits:

| Índice | Offset em bytes | Uso provável |
|---|---:|---|
| `param_1[0]` | `0x00` | Flags de estado do stream |
| `param_1[6]` | `0x18` | Início do buffer |
| `param_1[7]` | `0x1C` | Fim/limite do buffer |
| `param_1[8]` | `0x20` | Posição de escrita |
| `param_1[9]` | `0x24` | Posição de leitura |
| `param_1[0x0E]` | `0x38` | Lock/critical section associada |

Bits de flags observados:
- bit 0 (`0x01`): estado inválido/fechado/erro (inferência).
- bit 1 (`0x02`): EOF (inferência).
- bit 5 (`0x20`): condição que impede marcação automática de EOF (inferência).

Chamadas importantes:
- `FUN_100cea24`: provável entrada/acquire de lock.
- `FUN_100cea36`: provável saída/release de lock.
- `FUN_10099c40`: provável `memcpy`/cópia de bloco de memória.

## Pseudocódigo limpo
```c
int Stream_Read(Stream *s, void *dest, int count)
{
    int total = 0;
    int reachedWritePos = 0;

    if (s == NULL || (s->flags & 1))
        return -1;

    if (s->flags & 2)
        return 0;

    Lock(s->lock);

    while (count != 0 && !reachedWritePos) {
        uint readPos = s->readPos;
        int chunk;

        if (s->writePos < readPos) {
            chunk = s->end - readPos;
            if (count < chunk)
                chunk = count;
        } else {
            chunk = s->writePos - readPos;
            if (count <= chunk) {
                chunk = count;
            } else {
                chunk = s->writePos - readPos;
                reachedWritePos = 1;
            }
        }

        if (dest != NULL) {
            memcpy(dest, (void *)readPos, chunk);
            dest = (char *)dest + chunk;
        }

        s->readPos += chunk;
        total += chunk;
        count -= chunk;

        if (s->readPos >= s->end)
            s->readPos = s->start;
    }

    Unlock(s->lock);

    if (reachedWritePos && !(s->flags & 0x20))
        s->flags |= 2;

    return total;
}
```