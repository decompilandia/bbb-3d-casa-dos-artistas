# Relatório de engenharia reversa — `FUN_10080cfc`

## Nome provável
`calloc` / `_calloc_impl` (alocação zerada) — **inferência**. A função recebe dois inteiros, multiplica-os para obter o tamanho total, valida overflow, aloca um bloco e garante preenchimento com zero. Pode também ser um helper interno do engine (ex.: `bbMemCalloc` / rotina de alocação de arrays), mas o padrão é fortemente compatível com `calloc`.

## Assinatura provável
```c
void *FUN_10080cfc(int count, int elem_size);
```
Retorno: ponteiro para bloco alocado e zerado, ou `NULL` em falha.

## Parâmetros
- `param_1` (`count`): quantidade de elementos — **inferência**.
- `param_2` (`elem_size`): tamanho de cada elemento — **inferência**.
- Retorno: bloco de memória inicializado em zero.

## Passo a passo
1. Calcula o tamanho total: `uVar2 = param_1 * param_2`.
2. Se `uVar2 < 0xffffffe1`, normaliza o tamanho:
   - se for `0`, usa `1`;
   - alinha para múltiplo de 16 em `uVar3`.
3. Entra em loop de alocação:
   - Se o modo global `DAT_1012f808 == 3` e `uVar2 <= DAT_1012f800`:
     - chama `FUN_1007ac83(9)` (provável lock/entrada de seção crítica);
     - aloca via `FUN_1008164c(uVar2)` (provável alocador de blocos pequenos);
     - restaura estado via `FUN_10080d95()`;
     - se sucesso, faz `memset(p, 0, uVar2)`.
   - Senão, se `DAT_1012f808 == 2` e `DAT_100e7be4 >= uVar3`:
     - chama `FUN_1007ac83(9)`;
     - aloca via `FUN_100820ef(uVar3 >> 4)` (provável pool por blocos de 16 bytes);
     - restaura estado via `FUN_10080e1e()`;
     - se sucesso, faz `memset(p, 0, uVar3)`.
   - Se os alocadores especializados não se aplicarem ou falharem, usa o alocador base:
     - `(*DAT_100d1160)(DAT_1012f804, 8, uVar3)`
     - inferência: `HeapAlloc(heapHandle, HEAP_ZERO_MEMORY, size)`.
   - Se obteve bloco não nulo, retorna.
   - Se falhou:
     - se `DAT_100feabc == 0`, retorna `NULL`;
     - tenta recuperação/crescimento via `FUN_10083ae1(uVar3)`;
     - se retornar `0`, retorna `NULL`;
     - caso contrário, repete o loop.
4. A função usa SEH padrão (`ExceptionList`, `puStack_*`, `local_8`).

## Globais / estruturas observadas
Não há offsets de struct explícitos; apenas globals e ponteiros de função:

- `DAT_1012f808`: modo/estratégia do heap — **inferência**; valores `2` e `3` ativam alocadores especializados.
- `DAT_1012f800`: limite para o modo `3` — **inferência**.
- `DAT_100e7be4`: capacidade/limite para o modo `2` — **inferência**.
- `DAT_100d1160`: ponteiro para alocador base — **inferência**: provável `HeapAlloc`.
- `DAT_1012f804`: handle do heap base — **inferência**.
- `DAT_100feabc`: flag/ponteiro de handler de recuperação (`new handler`) — **inferência**.
- `ExceptionList`, `puStack_c`, `puStack_10`, `local_14`: mecanismo SEH padrão do compilador.

## Chamadas importantes
- `FUN_1007ac83(9)` — provável lock/entrada de seção crítica.
- `FUN_1008164c(...)` — provável alocador de blocos pequenos (modo 3).
- `FUN_10080d95()` — provável cleanup/unlock associado ao modo 3.
- `FUN_100820ef(...)` — provável alocador por pool (modo 2).
- `FUN_10080e1e()` — provável cleanup/unlock associado ao modo 2.
- `memset(...)` — zera o bloco alocado.
- `(*DAT_100d1160)(...)` — alocador base, provável `HeapAlloc`.
- `FUN_10083ae1(...)` — tentativa de recuperação/crescimento do heap em caso de falha.

## Pseudocódigo limpo
```c
void *alloc_zeroed(int count, int elem_size)
{
    uint total = (uint)count * (uint)elem_size;
    uint aligned = total;

    if (total < 0xffffffe1) {
        if (total == 0)
            aligned = 1;
        aligned = (aligned + 0xF) & ~0xF;
    }

    for (;;) {
        void *p = NULL;
        uint zero_size = 0;

        if (aligned < 0xffffffe1) {
            if (heap_mode == 3 && total <= small_limit) {
                lock(9);
                p = small_alloc(total);
                unlock_mode3();
                zero_size = total;
                if (p != NULL)
                    memset(p, 0, zero_size);
                else
                    goto fallback;
            } else if (heap_mode == 2 && pool_capacity >= aligned) {
                lock(9);
                p = pool_alloc(aligned >> 4);
                unlock_mode2();
                zero_size = aligned;
                if (p != NULL)
                    memset(p, 0, zero_size);
            }

        fallback:
            if (p == NULL)
                p = base_alloc(heap_handle, 8, aligned); // provável HEAP_ZERO_MEMORY
        }

        if (p != NULL)
            return p;

        if (recovery_handler == NULL)
            return NULL;

        if (try_recover(aligned) == 0)
            return NULL;
    }
}
```