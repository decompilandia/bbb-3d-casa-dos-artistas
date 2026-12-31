# Relatório de função `FUN_1008d7bc`

## Nome provável
- **Provável:** rotina de liberação/destruição de objeto/entidade do motor (ex.: `FreeEntity`/`DeleteEntity`), **inferência**.
- Nome interno confirmado pelo decompilado: `FUN_1008d7bc`.

## Assinatura observada
```c
uint FUN_1008d7bc(int *param_1)
```

- `param_1`: ponteiro para estrutura de objeto/entidade a ser liberada.
- Retorno: `uint` de status; `0` em caso de entrada nula, `1` em caso de sucesso (inferência).

## Passo a passo
1. Obtém um valor de contexto via `FUN_1008f084()`.
2. Se o campo `+0x1c` da estrutura global apontada por `PTR_DAT_100e885c` for igual a esse valor, zera `DAT_100feaf4`.
3. Se `param_1 == NULL`, define `DAT_100feaf4 = 0x0e` e retorna `0`.
4. Se o byte no campo de tipo/classificação em `param_1[4]` (offset `16`) for `5`, chama `FUN_10092fc4(param_1)` para limpeza especial.
5. Obtém novamente o contexto via `FUN_1008f084()`.
6. Se o campo global `+0x1c` for igual a esse contexto, enquanto o byte global em `+0x69` for diferente de zero, chama `FUN_1009490a(0)`.
7. Remove `param_1` de uma lista duplamente encadeada:
   - `param_1->prev->next = param_1->next`
   - `param_1->next->prev = param_1->prev`
8. Transforma o nó em lista auto-referenciada:
   - `param_1->next = param_1`
   - `param_1->prev = param_1`
9. Define byte em `param_1 + 0x5ab` como `0`.
10. Define byte em `param_1 + 0x5ac` (`param_1 + 0x16b` em aritmética de `int*`) como `1`.
11. Se `param_1[0x48]` (offset `0x120`) for não nulo e `param_1[0x50]` (offset `0x140`) for maior que zero, percorre um array de estruturas de tamanho `0x6c`.
12. Para cada elemento do array:
    - Se o elemento for não nulo, lê a cabeça de lista circular em `elemento + 8`.
    - Enquanto o nó atual for diferente de `elemento + 8`, chama `FUN_10089cfd` sobre o campo `+8` do objeto apontado por `nó + 8`, depois remove/avança o nó via `FUN_1008d0fc`.
13. Retorna `1`.

## Globais e estruturas

### Global apontada por `PTR_DAT_100e885c` (inferência: estado global do motor)
- `+0x1c`: valor comparado com retorno de `FUN_1008f084()`; provável contexto/mundo ativo.
- `+0x69`: byte de flag; enquanto não for zero, chama `FUN_1009490a(0)`.

### `DAT_100feaf4`
- Código de status/erro global.
- `0`: limpo quando contexto coincide.
- `0x0e`: entrada nula.

### Estrutura de `param_1`
- Offset `0` (`param_1[0]`): ponteiro `next` da lista duplamente encadeada.
- Offset `4` (`param_1[1]`): ponteiro `prev` da lista duplamente encadeada.
- Offset `16` (`param_1[4]`): tipo/classificação, verificado como `char`.
- Offset `0x5ab`: byte de flag, definido como `0`.
- Offset `0x5ac` (`param_1 + 0x16b` em bytes): byte de flag, definido como `1`.
- Offset `0x120` (`param_1[0x48]`): ponteiro para array de estruturas de tamanho `0x6c`.
- Offset `0x140` (`param_1[0x50]`): quantidade de elementos desse array.

### Elemento do array de tamanho `0x6c`
- Offset `+8`: cabeça/sentinel de lista circular duplamente encadeada.

### Nó da lista circular
- Offset `+8`: ponteiro para objeto associado.
- O objeto associado possui campo `+8`, cujo valor é passado para `FUN_10089cfd`.

## Chamadas importantes
- `FUN_1008f084()`: obtém contexto atual (inferência).
- `FUN_10092fc4(param_1)`: limpeza especial para tipo `5` (inferência).
- `FUN_1009490a(0)`: processamento/flush enquanto flag global `+0x69` não for zero (inferência).
- `FUN_10089cfd(ptr)`: processa/libera payload de nó (inferência).
- `FUN_1008d0fc(node)`: remove nó da lista circular e retorna ponteiro para o próximo nó (inferência).

## Pseudocódigo limpo
```c
uint FUN_1008d7bc(Objeto *obj)
{
    uint contexto = FUN_1008f084();

    if (g_engine->campo_1c == contexto) {
        g_erro = 0;
    }

    if (obj == NULL) {
        g_erro = 0x0e;
        return 0;
    }

    if ((char)obj->tipo == 5) {
        FUN_10092fc4(obj);
    }

    contexto = FUN_1008f084();
    if (g_engine->campo_1c == contexto) {
        while (g_engine->flag_69 != 0) {
            FUN_1009490a(0);
        }
    }

    /* Remove da lista duplamente encadeada */
    obj->prev->next = obj->next;
    obj->next->prev = obj->prev;

    /* Torna o nó auto-referenciado */
    obj->next = obj;
    obj->prev = obj;

    obj->flag_5ab = 0;
    obj->flag_5ac = 1;

    if (obj->array_120 != NULL && obj->quantidade_140 > 0) {
        for (int i = 0; i < obj->quantidade_140; i++) {
            Container *c = (Container *)((char *)obj->array_120 + i * 0x6c);

            if (c != NULL) {
                Node *node = (Node *)(c + 8); /* offset +8 dentro do elemento */

                if (node != NULL) {
                    while (node != (Node *)(c + 8)) {
                        void *objetoDoNo = *(void **)(node + 8);
                        FUN_10089cfd(*(void **)((char *)objetoDoNo + 8));

                        int *proximo = FUN_1008d0fc(node);
                        node = (Node *)*proximo;
                    }
                }
            }
        }
    }

    return 1;
}
```