# Relatório de tradução — `FUN_100bc0e5`

## Nome provável (inferência)

`SweepGeneration` / `FreeMemoryGeneration` — rotina que finaliza handles ativos e libera blocos de memória associados a uma geração/índice (`0` ou `1`) de um gerenciador de memória.

## Parâmetros

- `param_1` (`int *`): ponteiro para um contexto/objeto gerenciador.  
  - `param_1[0]`: ponteiro para tabela de funções/vtable (usado para reportar erro).  
  - `param_1[1]`: ponteiro para a estrutura interna do gerenciador (`iVar1`).
- `param_2` (`int`): índice de geração/banco, validado para ser `0` ou `1`. Valores fora desse intervalo disparam erro.

## Passo a passo

1. Obtém `iVar1 = param_1[1]`, a estrutura interna do gerenciador.
2. Valida `param_2`:
   - Se `param_2 < 0` ou `param_2 > 1`, preenche campos de erro em `*param_1 + 0x14` (`0xe`) e `*param_1 + 0x18` (`param_2`), então chama a primeira função da vtable com `param_1`.
3. Se `param_2 == 1`, processa duas listas de handles/finalizadores:
   - Percorre a lista em `iVar1 + 0x44`.
   - Para cada nó com flag em `+0x22` diferente de zero:
     - zera a flag em `+0x22`;
     - chama a função em `+0x30`, passando `param_1` e o endereço `nó + 0x28`.
   - Zera a cabeça da lista em `iVar1 + 0x44`.
   - Repete o mesmo para a lista em `iVar1 + 0x48`, depois zera sua cabeça.
4. Libera a lista de blocos em `iVar1 + 0x3c + param_2 * 4`:
   - Salva a cabeça, zera o campo.
   - Para cada nó:
     - calcula tamanho `iVar4 = nó[2] + 0x10 + nó[1]`;
     - chama `FUN_100bdd6b(param_1, nó, iVar4)`;
     - decrementa `iVar1 + 0x4c` por `iVar4`;
     - avança para o próximo nó via `*nó`.
5. Libera a lista de blocos em `iVar1 + 0x34 + param_2 * 4`, com a mesma lógica do passo 4.
6. Retorna.

## Globais / estruturas e offsets

### Contexto `param_1`

| Offset | Tipo inferido | Descrição |
|---|---:|---|
| `param_1[0]` (`+0x00`) | `void **` / vtable | Tabela de funções; primeira entrada usada para reportar erro. |
| `param_1[1]` (`+0x04`) | `struct MemManager *` | Estrutura interna do gerenciador. |
| `*param_1 + 0x14` | `int` | Código de erro (`0xe`). |
| `*param_1 + 0x18` | `int` | Valor inválido de `param_2`. |

### Gerenciador `iVar1 = param_1[1]`

| Offset | Tipo inferido | Descrição |
|---|---:|---|
| `+0x34 + param_2*4` | `BlockNode *` | Cabeça de uma lista de blocos a liberar. |
| `+0x3c + param_2*4` | `BlockNode *` | Cabeça de outra lista de blocos a liberar. |
| `+0x44` | `HandleNode *` | Cabeça de lista de handles/finalizadores, processada apenas se `param_2 == 1`. |
| `+0x48` | `HandleNode *` | Cabeça de outra lista de handles/finalizadores, processada apenas se `param_2 == 1`. |
| `+0x4c` | `int` | Contador/total de bytes alocados; decrementado pelo tamanho de cada bloco liberado. |

### Nó de bloco (`BlockNode`, `puVar2`)

| Offset | Campo | Descrição |
|---|---:|---|
| `+0x00` | `BlockNode *next` | Próximo nó da lista. |
| `+0x04` | `int` | Campo de tamanho 1 (`puVar2[1]`). |
| `+0x08` | `int` | Campo de tamanho 2 (`puVar2[2]`). |
| tamanho total liberado | `campo2 + 0x10 + campo1` | Usado em `FUN_100bdd6b` e no decremento de `+0x4c`. |

### Nó de handle/finalizador (`HandleNode`, `iVar4`)

| Offset | Campo | Descrição |
|---|---:|---|
| `+0x22` | `char` | Flag de ativação/marcação. |
| `+0x24` | `HandleNode *next` | Próximo nó da lista. |
| `+0x28` | `void *` / payload | Argumento passado ao callback. |
| `+0x30` | `void (*)(param_1, payload)` | Ponteiro de função de finalização/callback. |

## Chamadas importantes

- `(**(code **)*param_1)(param_1)`: chamada de erro/reportagem quando `param_2` é inválido.
- `FUN_100bdd6b(param_1, ptr, size)`: rotina de liberação de bloco de memória (inferência).
- Callbacks em `HandleNode + 0x30`: finalizadores/rotinas associadas a handles ativos, chamados apenas quando `param_2 == 1`.

## Pseudocódigo limpo

```c
void FUN_100bc0e5(Context *ctx, int gen)
{
    MemManager *m = ctx->manager; /* ctx[1] */

    if (gen < 0 || gen > 1) {
        ctx->vtable_target->error_code = 0xe;   /* (*ctx)[0] + 0x14 */
        ctx->vtable_target->error_value = gen;  /* (*ctx)[0] + 0x18 */
        ctx->vtable[0](ctx);
    }

    if (gen == 1) {
        for (HandleNode *h = m->handle_list_44; h != NULL; h = h->next) {
            if (h->flag != 0) {
                h->flag = 0;
                h->callback(ctx, &h->payload_or_data); /* h + 0x28 */
            }
        }
        m->handle_list_44 = NULL;

        for (HandleNode *h = m->handle_list_48; h != NULL; h = h->next) {
            if (h->flag != 0) {
                h->flag = 0;
                h->callback(ctx, &h->payload_or_data); /* h + 0x28 */
            }
        }
        m->handle_list_48 = NULL;
    }

    /* Libera lista em +0x3c + gen*4 */
    BlockNode *b = m->block_list_3c[gen];
    m->block_list_3c[gen] = NULL;
    while (b != NULL) {
        BlockNode *next = b->next;
        int size = b->field2 + 0x10 + b->field1;
        FUN_100bdd6b(ctx, b, size);
        m->total_bytes -= size;
        b = next;
    }

    /* Libera lista em +0x34 + gen*4 */
    b = m->block_list_34[gen];
    m->block_list_34[gen] = NULL;
    while (b != NULL) {
        BlockNode *next = b->next;
        int size = b->field2 + 0x10 + b->field1;
        FUN_100bdd6b(ctx, b, size);
        m->total_bytes -= size;
        b = next;
    }
}
```