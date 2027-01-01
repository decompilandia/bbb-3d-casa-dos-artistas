# Relatório de tradução — `FUN_100c7bcd`

## Nome provável
`AtualizarPosicaoDeEscritaNoBufferCircular` *(inferência)* — avança uma posição de escrita em blocos de tamanho fixo, registrando o início de cada bloco em um buffer circular.

## Assinatura
```c
void FUN_100c7bcd(void *param_1, int param_2);
```

- `param_1`: ponteiro para uma estrutura/objeto que contém o estado do buffer/stream.
- `param_2`: quantidade de bytes a processar/avançar.
- Retorno: `void`.

## Comportamento passo a passo
1. Se `param_2 <= 0`, a função retorna imediatamente.
2. Enquanto `param_2 > 0`:
   - Lê `remaining = *(int*)(param_1 + 0x398)`, ou seja, quantos bytes ainda restam no bloco atual.
   - Se `remaining == 0`, inicia um novo bloco:
     - Lê `chunkSize = *(int*)(param_1 + 0x394)`.
     - Se `param_2 < chunkSize`, define `remaining = chunkSize - param_2` e processa apenas `param_2` bytes neste bloco.
     - Caso contrário, processa `chunkSize` bytes e deixa `remaining` em `0`, forçando novo bloco na próxima iteração.
     - Registra a posição atual `*(int*)(param_1 + 0x378)` no slot circular:
       - `base = *(int*)(param_1 + 0x388)`
       - `index = *(int*)(param_1 + 0x38c)`
       - `base[index] = *(int*)(param_1 + 0x378)`
     - Incrementa `index`.
     - Se `index >= *(int*)(param_1 + 0x390)`, reinicia `index = 0`.
   - Se `remaining != 0`, consome o restante do bloco atual:
     - `toProcess = min(remaining, param_2)`
     - Atualiza `remaining -= toProcess`.
   - Atualiza:
     - `param_2 -= toProcess`
     - `*(int*)(param_1 + 0x378) += toProcess`

## Estrutura/offsets observados
| Offset | Tipo provável | Papel |
|---|---:|---|
| `+0x378` | `int` | Posição acumulada atual / offset de escrita. |
| `+0x388` | `int*` | Base de um array circular de posições de início de bloco. |
| `+0x38c` | `int` | Índice de escrita no array circular. |
| `+0x390` | `int` | Capacidade/limite do array circular. |
| `+0x394` | `int` | Tamanho padrão de cada bloco. |
| `+0x398` | `int` | Bytes restantes no bloco atual; `0` indica necessidade de iniciar novo bloco. |

## Chamadas importantes
- Nenhuma chamada de função externa é feita.
- A função opera apenas por leitura/escrita direta em memória.

## Pseudocódigo limpo
```c
void AtualizarPosicaoDeEscritaNoBufferCircular(void *obj, int bytes) {
    while (bytes > 0) {
        int remaining = obj->remainingInChunk; // +0x398

        int toProcess;

        if (remaining == 0) {
            int chunkSize = obj->chunkSize; // +0x394

            if (bytes < chunkSize) {
                obj->remainingInChunk = chunkSize - bytes; // +0x398
                toProcess = bytes;
            } else {
                toProcess = chunkSize;
                // remaining permanece 0
            }

            // registra início do bloco no buffer circular
            obj->chunkStarts[obj->chunkIndex] = obj->position; // +0x388, +0x38c, +0x378
            obj->chunkIndex++; // +0x38c

            if (obj->chunkIndex >= obj->chunkCapacity) { // +0x390
                obj->chunkIndex = 0;
            }
        } else {
            toProcess = (bytes < remaining) ? bytes : remaining;
            obj->remainingInChunk -= toProcess; // +0x398
        }

        bytes -= toProcess;
        obj->position += toProcess; // +0x378
    }
}
```