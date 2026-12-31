# Relatório de tradução — `FUN_1001b0cd`

## Nome provável (inferência)

`InserirN` / equivalente a `insert(pos, count, value)` de um buffer dinâmico estilo `std::vector<unsigned char>` (ou string de bytes).  
A função insere `param_3` cópias do byte apontado por `param_4` na posição `param_2` de um contêiner gerenciado por `param_1`.

## Parâmetros

| Parâmetro | Tipo (decompilado) | Papel provável |
|---|---|---|
| `param_1` | `int` / ponteiro `this` | Objeto contêiner com buffer dinâmico |
| `param_2` | `undefined1 *` | Posição de inserção no buffer (`pos`) |
| `param_3` | `uint` | Quantidade de elementos a inserir (`n`) |
| `param_4` | `undefined1 *` | Ponteiro para o valor a repetir (`*param_4`) |

## Estrutura inferida do contêiner (`this`)

| Offset | Campo provável | Significado |
|---:|---|---|
| `+0x04` | `begin` | Início do buffer alocado |
| `+0x08` | `end` | Fim lógico do buffer / tamanho atual |
| `+0x0C` | `cap` | Fim da capacidade alocada |

## Chamadas importantes

- `operator_new` — aloca novo buffer quando a capacidade é insuficiente.
- `FUN_10069565` — libera o buffer antigo (inferência: `delete[]`/`free`).

## Passo a passo

1. Lê `end = this->end`.
2. Verifica se a capacidade restante (`cap - end`) é menor que `n`.
3. Se for insuficiente:
   - Calcula tamanho atual (`oldSize = end - begin`, ou `0` se `begin == NULL`).
   - Calcula crescimento como `max(oldSize, n)` em termos práticos: se `oldSize <= n`, usa `n`; caso contrário, usa `oldSize`.
   - Nova capacidade = `oldSize + crescimento`.
   - Aloca novo buffer.
   - Copia os elementos anteriores a `pos` para o novo buffer.
   - Preenche `n` cópias de `*param_4`.
   - Copia os elementos de `pos` até o antigo `end` para depois dos inseridos.
   - Libera o buffer antigo via `FUN_10069565`.
   - Atualiza `cap`, `begin` e `end`.
4. Se a capacidade for suficiente:
   - Calcula `tail = end - pos`.
   - Se `tail < n`:
     - Desloca a cauda para a direita por `n`.
     - Preenche a região extra além do antigo `end`.
     - Preenche `[pos, end)` com `*param_4`.
   - Se `tail >= n`:
     - Se `n == 0`, retorna.
     - Desloca os últimos `n` elementos da cauda para o novo fim.
     - Desloca `[pos, end - n)` para a direita por `n`.
     - Preenche `[pos, pos + n)` com `*param_4`.
   - Atualiza `end += n`.

## Pseudocódigo limpo

```c
struct DynBuf {
    unsigned char *begin; // +0x04
    unsigned char *end;   // +0x08
    unsigned char *cap;   // +0x0C
};

void Insert(DynBuf *self, unsigned char *pos, uint n, const unsigned char *valuePtr)
{
    unsigned char *oldEnd = self->end;

    /* Capacidade insuficiente: realocar */
    if ((uint)(self->cap - oldEnd) < n) {
        size_t oldSize = self->begin ? (size_t)(oldEnd - self->begin) : 0;
        size_t growth = (self->begin == NULL || oldSize <= n) ? n : oldSize;
        size_t newCap = oldSize + growth;

        unsigned char *newBuf = (unsigned char *)operator_new(newCap);
        unsigned char *dst = newBuf;

        /* Copia prefixo [begin, pos) */
        for (unsigned char *src = self->begin; src != pos; ++src, ++dst) {
            if (dst) *dst = *src;
        }

        /* Preenche n cópias do valor */
        for (uint i = 0; i < n; ++i, ++dst) {
            if (dst) *dst = *valuePtr;
        }

        /* Copia sufixo [pos, oldEnd) */
        if (pos != oldEnd) {
            for (unsigned char *src = pos; src != oldEnd; ++src, ++dst) {
                if (dst) *dst = *src;
            }
        }

        FUN_10069565(self->begin); /* libera buffer antigo (inferência) */

        self->cap = newBuf + newCap;
        self->begin = newBuf;
        self->end = newBuf + oldSize + n;
        return;
    }

    /* Capacidade suficiente: inserção in-place */
    size_t tail = (size_t)(oldEnd - pos);

    if (tail < n) {
        /* Desloca cauda para a direita */
        unsigned char *dst = pos + n;
        if (pos != oldEnd) {
            for (unsigned char *src = pos; src != oldEnd; ++src, ++dst) {
                if (dst) *dst = *src;
            }
        }

        /* Preenche região extra além do antigo end */
        unsigned char *p = oldEnd;
        size_t extra = n - tail;
        for (size_t i = 0; i < extra; ++i, ++p) {
            if (p) *p = *valuePtr;
        }

        /* Preenche [pos, oldEnd) */
        for (unsigned char *p2 = pos; p2 != oldEnd; ++p2) {
            *p2 = *valuePtr;
        }
    } else {
        if (n == 0) return;

        /* Desloca os últimos n elementos para o novo fim */
        unsigned char *dst = oldEnd + n;
        for (unsigned char *src = oldEnd - n; src != oldEnd; ++src, ++dst) {
            if (dst) *dst = *src;
        }

        /* Desloca [pos, oldEnd - n) para a direita por n */
        unsigned char *d = oldEnd;
        unsigned char *s = oldEnd - n;
        while (pos != s) {
            --s;
            --d;
            *d = *s;
        }

        /* Preenche [pos, pos + n) */
        unsigned char *fillEnd = pos + n;
        for (unsigned char *p = pos; p != fillEnd; ++p) {
            *p = *valuePtr;
        }
    }

    self->end = oldEnd + n;
}
```