# Relatório de tradução — `FUN_100d2ff3`

## Nome provável (inferência)

`Stream_Seek` / `BBSeek` — função de posicionamento (`seek`) de um stream/objeto de arquivo, com suporte a tipos de stream diferentes.

## Assinatura

```c
uint Stream_Seek(uint *stream, uint offset, int whence);
```

- `stream` (`param_1`): ponteiro para estrutura de stream; `NULL` é inválido.
- `offset` (`param_2`): deslocamento solicitado.
- `whence` (`param_3`): modo de posicionamento, interpretado como `char`: `0 = SEEK_SET`, `1 = SEEK_CUR`, `2 = SEEK_END`.

Retorno: nova posição lógica, ou `0xFFFFFFFF` em erro de validação.

## Validação inicial

1. Se `stream == NULL`, retorna `-1` (`0xFFFFFFFF`).
2. Se `whence` não for `0`, `1` ou `2`, retorna `-1`.
3. Lê o tipo do stream em `stream[0] & 0x0F`.

## Estrutura inferida de `stream` (índices em `uint`, 4 bytes cada)

| Índice | Offset (bytes) | Campo inferido |
|---|---:|---|
| `[0]` | `0x00` | flags/tipo; nibble baixo seleciona o backend (`0..3`) |
| `[1]` | `0x04` | handle/recurso de baixo nível ou stream subjacente |
| `[2]` | `0x08` | não referenciado nesta função (reservado/padding, inferência) |
| `[3]` | `0x0C` | posição lógica atual |
| `[4]` | `0x10` | contexto passado ao callback de stream customizado |
| `[5]` | `0x14` | tamanho/limite máximo do stream |
| `[6]` | `0x18` | offset dentro do buffer interno (usado no tipo 3) |
| `[7]` | `0x1C` | flag de estado sujo/dirty (usado no tipo 3) |

## Comportamento por tipo de stream

### Tipo 0 — stream de baixo nível/arquivo

- Chama `FUN_1009b2b5(stream[1], offset, whence)`.
- Depois executa o bloco comum de normalização:
  - converte `whence` em posição absoluta;
  - limita ao intervalo `[0, stream[5]]`;
  - grava em `stream[3]`;
  - retorna o resultado da chamada de baixo nível.

### Tipo 1 — stream em memória/buffer simples

- `whence == 0`: `stream[3] = offset`.
- `whence == 1`: `stream[3] += offset`.
- `whence == 2`: `offset = stream[5] + offset`, depois `stream[3] = offset`.
- Limita `stream[3]` a `[0, stream[5]]`.
- Retorna `stream[3]`.

### Tipo 2 — stream customizado via callback

- Se `DAT_1013a87c == NULL`, retorna `0`.
- Caso contrário, chama:
  ```c
  uVar3 = DAT_1013a87c(stream[4], offset, param_3);
  ```
- Depois executa o bloco comum de normalização e retorna `uVar3`.

### Tipo 3 — stream com buffer interno de 2048 bytes

- Calcula a posição absoluta alvo `uVar3`, conforme `whence`.
- Limita `uVar3` a `[0, stream[5]]`.
- Calcula delta no buffer:
  ```c
  delta = (uVar3 - stream[3]) + stream[6];
  ```
- Se `0 <= delta < 0x800` (2048):
  - atualiza `stream[6] = delta`;
  - atualiza `stream[3] = uVar3`;
  - retorna `uVar3`.
- Caso contrário:
  - atualiza `stream[3] = uVar3`;
  - marca `stream[7] = 1`;
  - calcula offset dentro do bloco de 2048:
    ```c
    stream[6] = uVar3 - (uVar3 & 0xFFFFF800);
    ```
  - chama `FUN_1009b2b5(stream[1], uVar3 & 0xFFFFF800, 0)` para posicionar o backend no início do bloco;
  - retorna `uVar3`.

## Bloco comum de normalização (tipos 0 e 2)

Após a operação específica:

1. `uVar2 = offset`.
2. Se `whence != 0`:
   - `whence == 1`: `uVar2 = stream[3] + offset`;
   - `whence == 2`: `uVar2 = stream[5] + offset`.
3. Se `uVar2 > stream[5]`, `uVar2 = stream[5]`.
4. Se `uVar2 < 0`, `uVar2 = 0`.
5. `stream[3] = uVar2`.
6. Retorna `uVar3` (resultado do backend/callback).

## Chamadas importantes

- `FUN_1009b2b5`: função de seek/posicionamento de baixo nível (inferência: equivalente a `lseek`/`fseek` do backend).
- `DAT_1013a87c`: ponteiro global para função de seek de stream customizado; assinatura inferida:
  ```c
  uint custom_seek(uint context, uint offset, undefined4 whence);
  ```

## Pseudocódigo limpo

```c
uint Stream_Seek(uint *stream, uint offset, int whence_char)
{
    char whence = (char)whence_char;
    uint type;
    uint result;
    uint pos;

    if (stream == NULL)
        return 0xFFFFFFFF;
    if (whence != 0 && whence != 1 && whence != 2)
        return 0xFFFFFFFF;

    type = stream[0] & 0x0F;

    if (type == 0) {
        result = FUN_1009b2b5(stream[1], offset, (int)whence);
    }
    else if (type == 1) {
        if (whence != 0) {
            if (whence == 1) {
                stream[3] += offset;
                goto clamp_simple;
            }
            if (whence == 2)
                offset = stream[5] + offset;
        }
        stream[3] = offset;

    clamp_simple:
        if ((int)stream[5] < (int)stream[3])
            stream[3] = stream[5];
        if ((int)stream[3] < 0)
            stream[3] = 0;
        return stream[3];
    }
    else if (type == 2) {
        if (DAT_1013a87c == NULL)
            return 0;
        result = DAT_1013a87c(stream[4], offset, whence_char);
    }
    else if (type == 3) {
        pos = offset;
        if (whence != 0) {
            if (whence == 1)
                pos = stream[3];
            else {
                pos = 0;
                if (whence == 2)
                    pos = stream[5];
            }
            pos += offset;
        }

        if ((int)stream[5] < (int)pos)
            pos = stream[5];
        if ((int)pos < 0)
            pos = 0;

        {
            uint delta = (pos - stream[3]) + stream[6];
            if (delta < 0x800) {
                stream[6] = delta;
                stream[3] = pos;
                return pos;
            }
        }

        stream[3] = pos;
        stream[7] = 1;
        stream[6] = pos - (pos & 0xFFFFF800);
        FUN_1009b2b5(stream[1], pos & 0xFFFFF800, 0);
        return pos;
    }
    else {
        return 0;
    }

    /* Bloco comum para tipos 0 e 2 */
    pos = offset;
    if (whence != 0) {
        if (whence == 1)
            pos = stream[3] + offset;
        else if (whence == 2)
            pos = stream[5] + offset;
    }
    if ((int)stream[5] < (int)pos)
        pos = stream[5];
    if ((int)pos < 0)
        pos = 0;

    stream[3] = pos;
    return result;
}
```