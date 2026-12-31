# Relatório de tradução — `FUN_100a0dbf`

## Nome provável
**Alocador de blocos pequenos em pools/páginas** (inferência).  
Pode corresponder a algo como `bbMemAlloc`, `AllocMem`, `PoolAlloc` ou rotina interna de alocação de objetos pequenos do runtime Blitz3D. A função recebe um tamanho e retorna um ponteiro para memória alocada, usando pools circulares de 4 MB divididos em páginas de 4 KB.

## Assinatura inferida
```c
int *PoolAllocSmall(uint size);   // param_1 = tamanho solicitado (inferência)
```
- **Parâmetro:** `uint param_1` — tamanho solicitado em bytes (inferência; observado limite prático de até `0xF0` = 240 bytes).
- **Retorno:** `int *` — ponteiro para bloco alocado, ou `NULL` em falha.

## Visão geral
A função percorre uma lista circular de pools de memória. Cada pool possui um array de entradas, uma por página de 4 KB. Cada entrada guarda:
- bytes livres restantes na página;
- um limiar usado para evitar tentativas inúteis de alocação.

Se encontra página com espaço suficiente, chama `FUN_100a0fc7` para alocar dentro dela. Se não encontra, tenta commitar novas páginas em um pool existente via `DAT_101001dc` (inferência: `VirtualAlloc`). Se não houver pool utilizável, cria um novo pool com `FUN_100a0ac7` (inferência).

## Passo a passo
1. Inicia em `PTR_LOOP_10116970`, o pool corrente (cache).
2. Se o pool for válido (`pool[4] != -1`):
   - Varre entradas da entrada corrente até o fim do array.
   - Depois varre do início do array até a entrada corrente, formando busca circular.
   - Para cada entrada, testa:
     - `param_1 <= entrada[0]` (bytes livres suficientes);
     - `param_1 < entrada[1]` (limiar permite tentativa).
   - Se passar, chama `FUN_100a0fc7(base_da_página, entrada[0], param_1)`.
   - Se retornar ponteiro não nulo:
     - atualiza `entrada[0] -= param_1`;
     - atualiza cursor de alocação do pool;
     - marca pool como corrente;
     - retorna o ponteiro.
   - Se retornar nulo, ajusta `entrada[1] = param_1` para evitar repetição inútil.
3. Avança para o próximo pool (`pool = pool[0]`).
4. Se voltou ao pool inicial, procura um pool com entradas não usadas:
   - condição observada: `pool[4] != -1` e `pool[3] != 0`.
5. Se nenhum pool utilizável existir:
   - chama `FUN_100a0ac7()` para criar novo pool;
   - se falhar, retorna `NULL`;
   - faz alocação manual da primeira página e retorna `base_da_página + 0x40`.
6. Se encontrou pool com entradas livres:
   - calcula a base da primeira entrada não usada;
   - conta até 16 entradas consecutivas com valor `-1`;
   - commita essa quantidade de páginas com `DAT_101001dc`;
   - zera a memória commitada;
   - inicializa cabeçalhos das páginas com `0xF0` / `0xF1`;
   - atualiza cursores do pool;
   - faz alocação manual da primeira página e retorna `base_da_página + 0x40`.

## Globais e estruturas

### Globais observadas
- `PTR_LOOP_10116970` — pool corrente (cache).
- `PTR_LOOP_10114950` — cabeça da lista circular de pools.
- `DAT_101001dc` — ponteiro de função para commit de memória; assinatura compatível com `VirtualAlloc` (inferência).
- `FUN_100a0ac7` — criação de novo pool (inferência).
- `FUN_100a0fc7` — alocação dentro de uma página (inferência).

### Estrutura do pool (offsets em bytes, 32 bits)
| Offset | Campo observado | Uso |
|---:|---|---|
| `+0x00` | próximo pool | lista circular |
| `+0x04` | não observado claramente | uso desconhecido |
| `+0x08` | cursor de alocação | ponteiro para entrada atual |
| `+0x0C` | cursor de commit | ponteiro para primeira entrada não usada |
| `+0x10` | base do pool | endereço base da memória do pool |
| `+0x14` | não observado claramente | uso desconhecido |
| `+0x18` | início do array de entradas | 1024 pares de `int` (inferência) |
| `+0x2018` | fim do array de entradas | limite observado como `pool + 0x806` em unidades de `int*` |

### Entrada de página (par de `int`, 8 bytes)
| Offset na entrada | Campo | Uso |
|---:|---|---|
| `+0` | bytes livres | espaço restante da página |
| `+4` | limiar | condição `param_1 < limiar` |

### Cabeçalho de página (base da página)
| Offset | Campo observado | Uso |
|---:|---|---|
| `+0x00` | ponteiro/offset de próximo livre | atualizado como `base + param_1 + 8` |
| `+0x04` | bytes livres restantes | atualizado como `0xF0 - param_1` ou decrementado |
| `+0x08` | byte de classe/tamanho | `*(char *)(base + 8) = param_1` |
| `+0x40` | endereço retornado | retorno manual observado como `base + 0x40` |

## Chamadas importantes
- `FUN_100a0fc7(base_página, bytes_livres, param_1)` — tenta alocar dentro da página; retorna ponteiro ou `NULL`.
- `FUN_100a0ac7()` — cria novo pool; retorna descritor do pool ou `NULL`.
- `DAT_101001dc(...)` — commita páginas; assinatura observada compatível com `VirtualAlloc(addr, size, MEM_COMMIT, PAGE_READWRITE)` (inferência).
- `_memset(...)` — zera páginas recém-commitadas.

## Pseudocódigo limpo
```c
void *PoolAllocSmall(uint size)
{
    Pool *cur = g_currentPool;

    for (;;) {
        if (cur->base != -1) {
            /* busca circular nas entradas da página */
            for (PageEntry *e = cur->allocCursor; e < cur->entriesEnd; e += 2) {
                if (size <= e->free && size < e->threshold) {
                    void *p = AllocInPage(PageBase(cur, e), e->free, size);
                    if (p) {
                        e->free -= size;
                        cur->allocCursor = e;
                        g_currentPool = cur;
                        return p;
                    }
                    e->threshold = size;
                }
            }
            for (PageEntry *e = cur->entriesStart; e < cur->allocCursor; e += 2) {
                if (size <= e->free && size < e->threshold) {
                    void *p = AllocInPage(PageBase(cur, e), e->free, size);
                    if (p) {
                        e->free -= size;
                        cur->allocCursor = e;
                        g_currentPool = cur;
                        return p;
                    }
                    e->threshold = size;
