# Relatório de tradução — `FUN_1004baa0`

## Nome provável (inferência)
`Container::insert(pos, count, value)` — inserção de `count` cópias de `value` em um array dinâmico/contêiner estilo `std::vector`, com realocação quando necessário.

## Parâmetros
- `this` (`param_1`, via `__thiscall`): objeto contêiner.
- `param_2`: ponteiro/iterador de posição de inserção (`pos`).
- `param_3`: quantidade de elementos a inserir (`n`).
- `param_4`: valor a ser inserido (ou ponteiro para ele, conforme tipo do elemento).

## Estrutura do contêiner (offsets observados)
- `this + 0x04`: ponteiro de início do buffer (`begin`).
- `this + 0x08`: ponteiro de fim lógico (`end`).
- `this + 0x0C`: ponteiro de fim da capacidade (`capacity_end`).
- Elementos ocupam `4` bytes cada (`>> 2`).

## Passo a passo
1. Calcula se há capacidade livre suficiente: `n <= (capacity_end - end) / 4`.
2. Se houver capacidade:
   - Se `n <= (end - pos) / 4`:
     - Copia os últimos `n` elementos para o final estendido.
     - Prepara/destrói a faixa intermediária `[pos, end - n)`.
     - Preenche `[pos, pos + n)` com `value`.
     - Avança `end` em `n * 4`.
   - Caso contrário (`n` maior que a cauda):
     - Move a cauda `[pos, end)` para `[pos + n, end + n)`.
     - Constrói `n - (end - pos)/4` cópias de `value` a partir de `end`.
     - Preenche a faixa original `[pos, end)` com `value`.
     - Avança `end` em `n * 4`.
3. Se não houver capacidade:
   - Calcula nova capacidade com crescimento: `size + max(n, size)` (com caso especial para buffer inicial nulo).
   - Aloca novo buffer com `operator_new`.
   - Copia prefixo `[begin, pos)`.
   - Insere `n` cópias de `value`.
   - Copia sufixo `[pos, end)`.
   - Destrói os elementos do buffer antigo.
   - Libera o buffer antigo com `FUN_10069565`.
   - Atualiza `begin`, `end` e `capacity_end`.

## Chamadas importantes
- `FUN_1004bdc0(dest, src)`: cópia/construção de elemento (inferência).
- `FUN_10054050()`: destruição de elemento, chamada como `__thiscall` com `ECX = elemento` (inferência).
- `FUN_10054170(...)`: operação de elemento com argumento; no contexto de preenchimento provavelmente cópia/atribuição de `value`, mas a assinatura exata é incerta (inferência).
- `operator_new`: alocação do novo buffer.
- `FUN_10069565`: liberação do buffer antigo.

## Pseudocódigo limpo
```c
void Container::insert(void *pos, uint n, Value value) {
    uint size = (end - begin) / 4;
    uint cap  = (capacity_end - begin) / 4;

    if (n <= cap - size) {
        // capacidade suficiente
        uint tail = (end - pos) / 4;

        if (n <= tail) {
            // move últimos n para o final estendido
            for (i = 0; i < n; i++)
                copy_construct(end + i, end - n + i);

            // prepara faixa [pos, end - n)
            for (p = end - n; p != pos; p -= 4)
                destroy(p - 4);

            // preenche [pos, pos + n)
            for (p = pos; p != pos + n * 4; p += 4)
                copy_or_assign(p, value);

            end += n * 4;
        } else {
            // move cauda para pos + n
            for (p = pos; p != end; p += 4)
                copy_construct(pos + n + (p - pos), p);

            // constrói extras em end
            for (i = 0; i < n - tail; i++)
                copy_construct(end + i * 4, value);

            // preenche [pos, end)
            for (p = pos; p != end; p += 4)
                copy_or_assign(p, value);

            end += n * 4;
        }
    } else {
        // realocação
        uint growth = (begin == NULL || size <= n) ? n : size;
        uint new_cap = size + growth;

        void *new_buf = operator_new(new_cap * 4);

        // prefixo
        for (p = begin; p != pos; p += 4)
            copy_construct(new_buf + (p - begin), p);

        // n cópias de value
        for (i = 0; i < n; i++)
            copy_construct(new_buf + (pos - begin) + i * 4, value);

        // sufixo
        for (p = pos; p != end; p += 4)
            copy_construct(new_buf + (pos - begin) + n * 4 + (p - pos), p);

        // destrói antigos
        for (p = begin; p != end; p += 4)
            destroy(p);

        delete_old_buffer(begin);

        if (begin == NULL) {
            begin = new_buf;
            end = new_buf + n * 4;
        } else {
            begin = new_buf;
            end = new_buf + ((end - old_begin) / 4 + n) * 4;
        }
        capacity_end = new_buf + new_cap * 4;
    }
}
```