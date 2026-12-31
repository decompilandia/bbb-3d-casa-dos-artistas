# Relatório de tradução — `FUN_1005ddb0`

## Nome provável (inferência)

`InserirElementoEmVetor6Bytes` / equivalente a `std::vector<T>::insert` para um contêiner dinâmico de elementos de 6 bytes.

A função insere uma cópia do elemento apontado por `param_3` na posição `param_2` de um vetor dinâmico, realocando o buffer quando não há capacidade livre.

## Assinatura provável

```c
T* Container6::insert(T* pos, const T* value);
// this em ECX
```

- `this` (`param_1`): ponteiro para o objeto contêiner.
- `param_2`: ponteiro de inserção no buffer atual (`T* pos`).
- `param_3`: ponteiro para o elemento fonte de 6 bytes (`const T* value`).
- Retorno: ponteiro para o elemento inserido no buffer resultante.

## Estrutura do contêiner (offsets observados)

| Offset | Campo | Tipo provável |
|---|---:|---|
| `this + 0x04` | `begin` | `T*` — início do buffer |
| `this + 0x08` | `end` | `T*` — fim lógico (um após o último elemento) |
| `this + 0x0C` | `capacity_end` | `T*` — fim da capacidade alocada |

- Tamanho do elemento: **6 bytes**.
- Layout provável do elemento: 4 bytes + 2 bytes (`int`/`float` + `short`), inferência.

## Passo a passo

1. Lê `begin`, `end` e `capacity_end`.
2. Calcula `pos - begin` em bytes (`iVar5`), usado no retorno.
3. Calcula espaço livre em elementos: `(capacity_end - end) / 6`.
4. Se não há espaço livre:
   - Calcula tamanho atual: `(end - begin) / 6`.
   - Fator de crescimento: `1` se o vetor estiver vazio ou tiver menos de 2 elementos; caso contrário, igual ao tamanho atual.
   - Nova capacidade: `tamanho_atual + fator_crescimento`.
   - Aloca `nova_capacidade * 6` bytes.
   - Copia os elementos anteriores a `pos` para o novo buffer.
   - Copia o elemento fonte na posição de inserção.
   - Move os elementos de `pos` até `end` para após o elemento inserido.
   - Destrói os elementos do buffer antigo.
   - Libera o buffer antigo.
   - Atualiza `capacity_end`.
   - Atualiza `begin`.
   - Calcula o novo `end` como `novo_buffer + (quantidade_retornada_por_FUN_10043630 + 1) * 6`.
5. Se há espaço livre:
   - Se a inserção ocorre no fim (`(end - pos) / 6 == 0`):
     - Chama rotina de movimentação/preparação do espaço.
     - Constrói/preenche um elemento no fim com o valor fonte.
   - Caso contrário, inserção no meio:
     - Move o último elemento para abrir espaço no fim.
     - Desloca os elementos de `pos` até o penúltimo uma posição para a direita.
     - Preenche a posição `pos` com o valor fonte.
   - Incrementa `end` em 6 bytes.
6. Retorna `begin + (índice_original_da_posição) * 6`.

## Chamadas importantes

| Chamada | Papel provável |
|---|---|
| `operator_new` | Aloca novo buffer. |
| `FUN_1005eb70(dest, src)` | Copia/constrói um elemento de 6 bytes. |
| `FUN_1004f0b0(src_begin, src_end, dest)` | Move/copía intervalo de elementos. |
| `FUN_10036d90(begin, end)` | Destrói intervalo de elementos do buffer antigo. |
| `FUN_10069565(ptr)` | Libera/deleta buffer antigo. |
| `FUN_1005e720(dest, count, value)` | Constrói/preenche `count` elementos com `value`. |
| `FUN_10043630()` | Provável método de tamanho/quantidade do contêiner; usado para calcular o novo `end` após realocação. |

## Pseudocódigo limpo

```c
T* Container6::insert(T* pos, const T* value)
{
    T* begin = this->begin;          // this + 0x04
    T* end   = this->end;            // this + 0x08
    T* cap   = this->capacity_end;   // this + 0x0C

    ptrdiff_t posOffsetBytes = (char*)pos - (char*)begin;

    // Espaço livre em elementos
    if ((cap - end) / 6 == 0) {
        // Realocação
        size_t oldSize = (begin == nullptr) ? 0 : (end - begin) / 6;
        size_t growth = (begin == nullptr || oldSize < 2) ? 1 : oldSize;
        size_t newCap = oldSize + growth;

        T* newBuf = (T*)operator_new(newCap * 6);

        T* dst = newBuf;
        for (T* src = begin; src != pos; src += 6, dst += 6)
            copyElement(dst, src);          // FUN_1005eb70

        copyElement(dst, value);            // elemento inserido
        dst += 6;

        moveElements(pos, end, dst);        // FUN_1004f0b0
        destroyRange(begin, end);           // FUN_10036d90
        deleteBuffer(begin);                // FUN_10069565

        this->capacity_end = newBuf + newCap * 6;

        size_t oldSize2 = this->size();    // inferência: FUN_10043630
        this->begin = newBuf;
        this->end = newBuf + (oldSize2 + 1) * 6;
    } else {
        // Há capacidade livre
        if ((end - pos) / 6 == 0) {
            // Inserção no fim
            moveElements(pos, end, pos + 6); // FUN_1004f0b0
            constructFill(end, 1, value);     // FUN_1005e720
        } else {
            // Inserção no meio
            moveElements(end - 6, end, end); // abre espaço no fim
            for (T* src = end - 6; src != pos; src -= 6)
                moveElement(src, src - 6);   // deslocamento para a direita

            // Preenche a posição de inserção
            T* p = pos;
            T* limit = pos + 6;
            while (p != limit) {
                *p = *value;                 // 4 bytes
                *((short*)((char*)p + 4)) = *((short*)((char*)value + 4));
                p += 6;
            }
        }

        this->end += 6;
    }

    return this->begin + (posOffsetBytes / 6) * 6;
}
```