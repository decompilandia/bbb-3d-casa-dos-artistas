# Relatório de tradução — `FUN_100bdaa3`

## Nome provável (inferência)
`ReadLengthPrefixedBlock` / `Parse2ByteLengthChunk`: lê um bloco cujo tamanho é dado por 2 bytes iniciais, registra metadados em um objeto associado e consome o payload.

## Assinatura observada
```c
undefined4 FUN_100bdaa3(int *param_1);
```
- `param_1`: ponteiro para uma estrutura/wrapper de leitura (inferência: stream/reader).
- Retorno: `0` em falha de leitura/refill; `1` em sucesso.

## Passo a passo
1. Obtém o buffer de leitura em `param_1[6]`.
2. Obtém o cursor atual em `buffer[0]` e a quantidade disponível em `buffer[1]`.
3. Se não houver bytes disponíveis, chama a função de refill em `buffer[3]`; se falhar, retorna `0`.
4. Consome o primeiro byte (`bVar2`) e decrementa a quantidade disponível.
5. Se após isso não restarem bytes, chama novamente o refill; se falhar, retorna `0`.
6. Lê o segundo byte do cursor e calcula:
   ```
   iVar1 = (uint)primeiro_byte * 0x100 + (uint)segundo_byte - 2
   ```
   Ou seja, interpreta os 2 bytes como tamanho total do bloco e subtrai os 2 bytes do próprio prefixo.
7. Preenche campos do objeto apontado por `*param_1`:
   - `(*param_1)+0x14 = 0x5b`
   - `(*param_1)+0x18 = param_1[0x5f]`
   - `(*param_1)+0x1c = iVar1`
8. Chama o método na vtable do objeto em `(*param_1)+4`, passando `param_1` e `1`.
9. Atualiza o buffer:
   - `buffer[0] = cursor + 1` (avança após o segundo byte)
   - `buffer[1] = quantidade_restante - 1`
10. Se `iVar1 > 0`, chama a função em `buffer+0x10` (offset 16 da estrutura de buffer), passando `param_1` e `iVar1` (inferência: leitura/skip do payload).
11. Retorna `1`.

## Globais / estruturas e offsets
- `param_1` (wrapper de stream):
  - `param_1[0]` / `*param_1`: ponteiro para objeto associado.
  - `param_1[6]`: ponteiro para estrutura de buffer.
  - `param_1[0x5f]` (offset `0x17c`): valor copiado para `(*param_1)+0x18` (inferência: contexto/pai/estado).
- Objeto apontado por `*param_1`:
  - offset `+0x00`: ponteiro de vtable/métodos.
  - offset `+0x04`: método chamado com `(param_1, 1)`.
  - offset `+0x14`: recebe constante `0x5b`.
  - offset `+0x18`: recebe `param_1[0x5f]`.
  - offset `+0x1c`: recebe `iVar1` (tamanho do payload).
- Estrutura de buffer (`param_1[6]`):
  - offset `+0x00`: cursor de leitura (`byte *`).
  - offset `+0x04`: bytes disponíveis (`int`).
  - offset `+0x0c`: função de refill (`code *`), chamada com `param_1`.
  - offset `+0x10`: função chamada com `(param_1, iVar1)` (inferência: consumir/ler payload).

## Chamadas importantes
- Refill do buffer: `(*(code *)buffer[3])(param_1)`.
- Método do objeto: `(**(code **)(*obj + 4))(param_1, 1)`.
- Consumo do payload: `(**(code **)(buffer + 0x10))(param_1, iVar1)`, apenas se `iVar1 > 0`.

## Pseudocódigo limpo
```c
uint32_t FUN_100bdaa3(int *stream)
{
    int *obj;
    uint32_t *buf;
    byte *cursor;
    int available;
    char ok;
    byte first;
    int payload_size;
    int remaining;

    obj = stream;
    buf = (uint32_t *)stream[6];

    cursor = (byte *)buf[0];
    available = buf[1];

    if (available == 0) {
        ok = ((char (*)(int *))buf[3])(stream);
        if (!ok) return 0;
        cursor = (byte *)buf[0];
        available = buf[1];
    }

    remaining = available - 1;
    first = *cursor;
    cursor++;

    if (remaining == 0) {
        ok = ((char (*)(int *))buf[3])(stream);
        if (!ok) return 0;
        remaining = buf[1];
        cursor = (byte *)buf[0];
    }

    payload_size = (uint32_t)first * 0x100 + (uint32_t)*cursor - 2;

    *(uint32_t *)(*obj + 0x14) = 0x5b;
    *(int *)(*obj + 0x18) = obj[0x5f];
    *(int *)(*obj + 0x1c) = payload_size;

    ((void (*)(int *, int))(*((void **)*obj))[1])(obj, 1);

    buf[0] = (uint32_t)(cursor + 1);
    buf[1] = remaining - 1;

    if (payload_size > 0) {
        ((void (*)(int *, int))(buf[4]))(obj, payload_size);
    }

    return 1;
}
```