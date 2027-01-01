# Relatório de tradução — `FUN_1001d0fb`

## Nome provável
`InitObjetoOuEntidade` / inicializador de instância com singleton global (inferência).  
A função parece preparar uma estrutura associada a `param_1`, criando/validando um singleton global e inicializando uma lista/nó interno.

## Parâmetros
- `param_1` (`int`/ponteiro): objeto/estrutura de destino a ser inicializado.  
  Campos usados: `+4` e `+0xc`.

## Passo a passo
1. Aloca bloco temporário de `0x14` (20) bytes.
2. Define `temp[1] = 0` (offset `+4`).
3. Define `temp[4] = 1` (offset `+16`).
4. Chama `FUN_100694b4()` — provável lock/mutex (inferência).
5. Se o singleton global `DAT_100fad08` for nulo:
   - torna o bloco temporário o singleton;
   - define `singleton[0] = 0` (offset `+0`);
   - anula `temp`;
   - define `singleton[2] = 0` (offset `+8`).
6. Incrementa o contador global `_DAT_100fad0c`.
7. Chama `FUN_10069550()` — provável unlock/mutex (inferência).
8. Se `temp` ainda existir, libera com `FUN_10069565(temp)` (inferência).
9. Lê `puVar1 = DAT_100fad08`.
10. Aloca novo bloco `pvVar2` de `0x14` bytes.
11. Define `pvVar2[1] = puVar1` (offset `+4` = singleton global).
12. Define `pvVar2[4] = 0` (offset `+16`).
13. Define `param_1 + 4 = pvVar2`.
14. Define `param_1 + 0xc = 0`.
15. Define `pvVar2[0] = pvVar2` (offset `+0`, auto-referência).
16. Define `pvVar2[2] = pvVar2` (offset `+8`, auto-referência).

## Globais / estruturas (offsets)
- `DAT_100fad08` (`0x100fad08`): ponteiro singleton global, provável gerenciador/tipo/raiz (inferência).
- `_DAT_100fad0c` (`0x100fad0c`): contador global incrementado a cada chamada (inferência).
- Bloco de 20 bytes (`0x14`):
  - `+0`: auto-referência / próximo/anterior em lista circular (inferência)
  - `+4`: ponteiro para singleton global
  - `+8`: auto-referência / outro elo da lista circular (inferência)
  - `+12`: não inicializado explicitamente nesta função
  - `+16`: flag/contador, inicializado em `0` ou `1`
- Estrutura apontada por `param_1`:
  - `+4`: ponteiro para bloco interno alocado
  - `+0xc`: valor inicializado em `0`

## Chamadas importantes
- `operator_new(0x14)`: alocação de blocos de 20 bytes.
- `FUN_100694b4()`: provável entrada em seção crítica (inferência).
- `FUN_10069550()`: provável saída de seção crítica (inferência).
- `FUN_10069565(ptr)`: provável liberação/destruição do bloco temporário (inferência).

## Pseudocódigo limpo
```c
void InitObjetoOuEntidade(int param_1)
{
    void **temp = operator_new(20);
    temp[1] = 0;          // offset +4
    temp[4] = 1;          // offset +16

    lock();               // FUN_100694b4 (inferência)

    if (g_singleton == NULL) {
        g_singleton = temp;
        g_singleton[0] = 0;   // offset +0
        temp = NULL;
        g_singleton[2] = 0;   // offset +8
    }

    g_counter++;           // _DAT_100fad0c

    unlock();             // FUN_10069550 (inferência)

    if (temp != NULL) {
        free_or_delete(temp); // FUN_10069565 (inferência)
    }

    void **node = operator_new(20);
    node[1] = g_singleton; // offset +4
    node[4] = 0;           // offset +16

    *(void **)(param_1 + 4) = node;
    *(int *)(param_1 + 0xc) = 0;

    node[0] = node;        // offset +0
    node[2] = node;        // offset +8
}
```