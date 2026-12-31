# Relatório de tradução — `FUN_100c9aeb`

## Nome provável (inferência)
`RemoveEntityFromWorld` / `FreeOrDetachEntity` — rotina de desvinculação/liberação de uma entidade/objeto da lista ativa do mundo, com notificação opcional.

## Assinatura
```c
uint RemoveEntityFromWorld(Entity* param_1, char param_2);
```

- `param_1`: ponteiro para a estrutura da entidade/objeto.
- `param_2`: flag booleana; quando verdadeira, permite chamar o callback de destruição/remoção.
- Retorno: `1` se a remoção foi executada; `0` em caso de falha/estado inválido.

## Passo a passo
1. Obtém o mundo/contexto atual via `FUN_100ce919()`.
2. Se o mundo atual for igual ao valor global em `PTR_DAT_1011b8c4 + 0x1c`, zera o status global `DAT_101337d8`.
3. Valida `param_1`:
   - Se for nulo ou se o byte em `param_1 + 0x4d2` for zero, define `DAT_101337d8 = 0x0E` e retorna `0`.
4. Verifica se o flag global em `PTR_DAT_1011b8c4 + 0xaa8` é diferente de zero:
   - Se for zero, define `DAT_101337d8 = 2` e retorna `0`.
5. Se estiver ativo, salva o byte/campo em `param_1[0x134]` (`iVar1`).
6. Processa o recurso/handle em `param_1[0xbc]`:
   - `iVar2 = FUN_100c5752(param_1[0xbc])`;
   - `param_1[0xe7] = iVar2`;
   - `FUN_100c4ec0(param_1[0xbc])`.
7. Zera/limpa campos da entidade:
   - `param_1[0xda] = 0`;
   - byte em `param_1 + 0x4d0 = 0`;
   - `param_1[0xd5] = 0`;
   - `param_1[0xd6] = 0`;
   - `param_1[0xbc] = -1`;
   - byte em `param_1 + 0x4d4 = 1`;
   - `param_1[0xdd] = -1`;
   - preenche 16 inteiros a partir de `param_1 + 0xbd` com `-1`.
8. Ajusta contexto de mundo:
   - Obtém mundo atual novamente.
   - Se diferente de `PTR_DAT_1011b8c4 + 0x156c`, chama `FUN_100d6c26(0)` e `FUN_100cea24(PTR_DAT_1011b8c4 + 0x1574)`.
   - Chama `FUN_100d6c26(0)` e `FUN_100cea24(PTR_DAT_1011b8c4 + 0x1578)`.
9. Remove a entidade da lista duplamente encadeada circular:
   - `next->prev = prev`;
   - `prev->next = next`;
   - `param_1->prev = param_1`;
   - `param_1->next = param_1`.
10. Restaura contexto:
    - `FUN_100cea36(PTR_DAT_1011b8c4 + 0x1578)`;
    - Obtém mundo atual novamente.
    - Se diferente de `PTR_DAT_1011b8c4 + 0x156c`, chama `FUN_100cea36(PTR_DAT_1011b8c4 + 0x1574)`.
11. Se o campo salvo `iVar1` tiver byte baixo não zero, existir callback em `param_1[0xb3]` e `param_2 != 0`, chama:
    - `callback(param_1, 0, 0, param_1[0xcd])`.
12. Retorna `1`.

## Globais e estruturas

### Estado global apontado por `PTR_DAT_1011b8c4`
| Offset | Uso inferido |
|---|---|
| `+0x1c` | Mundo/contexto atual de referência |
| `+0xaa8` | Flag de estado ativo/carregado |
| `+0x156c` | Mundo/contexto de referência para restauração |
| `+0x1574` | Ponteiro de contexto de mundo 1 |
| `+0x1578` | Ponteiro de contexto de mundo 2 |

### Global de status
| Símbodo | Uso |
|---|---|
| `DAT_101337d8` | Código de status/erro da operação |

### Estrutura de `param_1` (offsets em bytes, via índices `int`)
| Offset | Campo | Uso |
|---|---|---|
| `0x000` | `prev` | Nó anterior na lista duplamente encadeada |
| `0x004` | `next` | Próximo nó na lista duplamente encadeada |
| `0x2cc` (`0xb3`) | `callback` | Ponteiro de função de notificação |
| `0x2f0` (`0xbc`) | `resourceHandle` | Handle/recurso associado, liberado e invalidado |
| `0x2f4`..`0x330` (`0xbd`..`0xcc`) | `array[16]` | Array de 16 inteiros, preenchido com `-1` |
| `0x334` (`0xcd`) | `callbackUserData` | Dado passado ao callback |
| `0x354` (`0xd5`) | `field_d5` | Zerado |
| `0x358` (`0xd6`) | `field_d6` | Zerado |
| `0x368` (`0xda`) | `field_da` | Zerado |
| `0x374` (`0xdd`) | `field_dd` | Definido como `-1` |
| `0x39c` (`0xe7`) | `convertedHandle` | Resultado de `FUN_100c5752(resourceHandle)` |
| `0x4d0` (`0x134`) | `flag_4d0` | Salvo, depois zerado no byte baixo |
| `0x4d2` | `validFlag` | Flag de validade verificada no início |
| `0x4d4` (`0x135`) | `flag_4d4` | Definido como `1` |

## Chamadas importantes
| Função | Papel inferido |
|---|---|
| `FUN_100ce919()` | Obtém mundo/contexto atual |
| `FUN_100c5752(int)` | Converte/obtém valor associado ao handle |
| `FUN_100c4ec0(int)` | Libera/release do handle/recurso |
| `FUN_100d6c26(0)` | Reset/flush de contexto |
| `FUN_100cea24(ptr)` | Define contexto de mundo atual |
| `FUN_100cea36(ptr)` | Restaura contexto de mundo anterior |
| `param_1[0xb3]` | Callback de remoção/destruição, se presente |

## Pseudocódigo limpo
```c
uint RemoveEntityFromWorld(Entity* e, char notify) {
    int currentWorld = GetCurrentWorld();

    if (g->currentWorldRef == currentWorld) {
        status = 0;
    }

    if (e == NULL || !e->validFlag) {
        status = 0x0E;
        return 0;
    }

    if (g->activeFlag == 0) {
        status = 2;
        return 0;
    }

    int savedFlag = e->flag_4d0;

    int converted = ConvertHandle(e->resourceHandle);
    e->convertedHandle = converted;

    ReleaseHandle(e->resourceHandle);

    e->field_da = 0;
    e->flag_4d0 = 0;
    e->field_d5 = 0;
    e->field_d6 = 0;
    e->resourceHandle = -1;
    e->flag_4d4 = 1;
    e->field_dd = -1;

    for (int i = 0; i < 16; i++) {
        e->array[i] = -1;
    }

    currentWorld = GetCurrentWorld();
    if (currentWorld != g->worldRef) {
        ResetContext(0);
        SetWorldContext(g->worldPtr1);
    }

    ResetContext(0);
    SetWorldContext(g->worldPtr2);

    // Desvinculação da lista duplamente encadeada circular
    e->next->prev = e->prev;
    e->prev->next = e->next;
    e->prev = e;
    e->next = e;

    RestoreWorldContext(g->worldPtr2);

    currentWorld = GetCurrentWorld();
    if (currentWorld != g->worldRef) {
        RestoreWorldContext(g->worldPtr1);
    }

    if ((savedFlag & 0xFF) != 0 &&
        e->callback != NULL &&
        notify != 0) {
        e->callback(e, 0, 0, e->callbackUserData);
    }

    return 1;
}
```