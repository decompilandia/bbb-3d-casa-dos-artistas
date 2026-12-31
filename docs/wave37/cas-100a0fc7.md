# Relatório de tradução — `FUN_100a0fc7`

## Nome provável (inferência)
`PoolAlloc` / alocador de bloco em pool fixo de bytes (inferência). A função não chama outras funções; opera diretamente sobre um buffer controlado por `param_1`.

## Parâmetros
- `param_1`: ponteiro para a estrutura/controlador do pool (inferência).
- `param_2`: orçamento/limite de busca em bytes (inferência), usado para interromper a varredura quando insuficiente.
- `param_3`: tamanho solicitado do bloco; também é gravado como marcador de 1 byte no início do bloco (`bVar3 = (byte)param_3`).

## Estrutura inferida de `param_1`
- Offset `0` (`param_1[0]`): cursor atual de alocação, como `byte *`.
- Offset `4` (`param_1[1]`): quantidade de bytes livres restantes no trecho atual.
- Offset `8` (`param_1 + 2`): início da área de dados do pool.
- Offset `0xF8` (`param_1 + 0x3E`, em bytes): limite final da área de dados.
- Blocos alocados: primeiro byte contém o tamanho/marcador; payload retornado começa em `bloco + 8`.
- Blocos livres: sequências de bytes zero.

## Passo a passo
1. Obtém o cursor atual `pbVar2 = *param_1` e o limite `pbVar1 = param_1 + 0x3E`.
2. Converte `param_3` para byte (`bVar3`).
3. Se o trecho atual tem bytes livres suficientes (`param_1[1] >= param_3`):
   - grava `*pbVar2 = bVar3`;
   - avança o cursor em `param_3` bytes e reduz o restante, se ainda houver espaço antes do limite;
   - caso contrário, zera o restante e reinicia o cursor em `param_1 + 2`;
   - o ponteiro de retorno de payload é `pbVar2 + 8`.
4. Caso contrário, procura um trecho livre suficiente:
   - avança por blocos alocados usando o primeiro byte como tamanho;
   - ao encontrar zeros, mede a corrida de bytes livres;
   - se suficiente, aloca ali;
   - se não suficiente, atualiza o cursor/restante ou decrementa `param_2`, retornando `0` se o orçamento ficar abaixo de `param_3`;
   - se chegar ao fim sem espaço, reinicia a busca do início da área de dados;
   - se ainda não houver espaço, retorna `0`.
5. Ao alocar em trecho encontrado, grava o marcador, atualiza cursor/restante e define payload como `bloco + 8`.
6. Retorna `param_1 + 16 * (payload - param_1)` (forma equivalente à expressão decompilada).

## Chamadas importantes
Nenhuma chamada externa importante; apenas manipulação de ponteiros, bytes e aritmética.

## Pseudocódigo limpo

```c
int PoolAlloc(int *pool, uint searchBudget, uint size)
{
    byte *cur = (byte *)pool[0];
    byte *end = (byte *)(pool + 0x3E);
    byte tag = (byte)size;

    if ((uint)pool[1] < size) {
        byte *p = cur;
        if (cur[pool[1]] != 0)
            p = cur + pool[1];

        for (;;) {
            for (;;) {
                if (end <= p + size) {
                    p = (byte *)(pool + 2);
                    for (;;) {
                        for (;;) {
                            if (cur <= p) return 0;
                            if (end <= p + size) return 0;
                            if (*p == 0) break;
                            p += *p;
                        }
                        uint freeRun = 1;
                        byte *q = p;
                        while (*++q == 0) freeRun++;
                        if (size <= freeRun) break;
                        searchBudget -= freeRun;
                        p = q;
                        if (searchBudget < size) return 0;
                    }
                    if (p + size < end) {
                        pool[0] = (int)(p + size);
                        pool[1] = freeRun - size;
                    } else {
                        pool[1] = 0;
                        pool[0] = (int)(pool + 2);
                    }
                    *p = tag;
                    cur = p + 8;
                    goto done;
                }
                if (*p == 0) break;
                p += *p;
            }

            uint freeRun = 1;
            byte *q = p;
            while (*++q == 0) freeRun++;
            if (size <= freeRun) break;

            if (p == cur) {
                pool[1] = freeRun;
                p = q;
            } else {
                searchBudget -= freeRun;
                p = q;
                if (searchBudget < size) return 0;
            }
        }

        if (p + size < end) {
            pool[0] = (int)(p + size);
            pool[1] = freeRun - size;
        } else {
            pool[1] = 0;
            pool[0] = (int)(pool + 2);
        }
        *p = tag;
        cur = p + 8;
    } else {
        *cur = tag;
        if (cur + size < end) {
            pool[0] = pool[0] + size;
            pool[1] = pool[1] - size;
        } else {
            pool[1] = 0;
            pool[0] = (int)(pool + 2);
        }
        cur += 8;
    }

done:
    return (int)pool + 16 * ((int)cur - (int)pool);
}
```