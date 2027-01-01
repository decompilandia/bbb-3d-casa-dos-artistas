# Relatório de função `FUN_100c4f6b`

## Nome provável
`EntityOrder` / `bbEntityOrder` — define a ordem de renderização de uma ou mais entidades (inferência).

## Assinatura observada
```c
undefined1 FUN_100c4f6b(int param_1, int param_2)
```

- Retorno: byte/booleano (`undefined1`).
- `param_1`: índice/handle de entidade, ou `-3` para processar todas as entidades (inferência).
- `param_2`: valor de ordem a aplicar (inferência: ordem de renderização).

## Passo a passo
1. Inicializa `uVar1 = 0`.
2. Obtém um identificador/contexto via `FUN_100ce919()`.
3. Se `*(int *)(PTR_DAT_1011b8c4 + 0x1c)` for igual a esse identificador, define `DAT_101337d8 = 0`.
4. Se o byte em `PTR_DAT_1011b8c4[0x20]` for zero:
   - define `DAT_101337d8 = 2`;
   - retorna `0`.
5. Caso contrário, determina o intervalo de índices:
   - se `param_1 == -3`: inicia em `0` e vai até `*(int *)(PTR_DAT_1011b8c4 + 0xad4)`;
   - senão: processa apenas `param_1`, com limite `param_1 + 1`.
6. Para cada índice no intervalo:
   - obtém ponteiro de entidade/objeto via `FUN_100c46a2(param_1)`;
   - se for nulo, define `uVar1 = 0`;
   - senão percorre lista encadeada começando nesse ponteiro:
     - se `entidade->ordem (+0x20)` já for igual a `param_2`, define `uVar1 = 1`;
     - senão grava `param_2` em `entidade->ordem (+0x20)` e chama o método virtual em `entidade + 0x194`, atribuindo seu retorno a `uVar1`;
     - avança para `entidade->proximo (+0x64)`;
     - repete até o ponteiro ser nulo.
7. Retorna `uVar1`.

## Globais e estruturas

### Global principal
- `PTR_DAT_1011b8c4`: ponteiro para estrutura global de contexto/cena (inferência).
  - `+0x1c` (`28`): `int`, comparado com retorno de `FUN_100ce919()` (inferência: câmera/mundo ativo).
  - `+0x20` (`32`): byte de habilitação/estado (inferência: mundo/render ativo).
  - `+0xad4` (`2772`): `int`, quantidade de entidades quando `param_1 == -3` (inferência).

### Estado global
- `DAT_101337d8`: byte/estado global; recebe `0` ou `2` (inferência: estado de renderização/atualização).

### Estrutura de entidade/objeto (`iVar3`)
- `+0x20` (`32`): `int`, ordem atual da entidade (inferência).
- `+0x64` (`100`): ponteiro para próximo nó da lista encadeada (inferência: filhos/irmãos).
- `+0x194` (`404`): ponteiro de função (vtable), chamado como `int (*)(entidade*, int)` (inferência: método que aplica a ordem).

## Chamadas importantes
- `FUN_100ce919()`: retorna identificador/contexto atual (inferência).
- `FUN_100c46a2(int)`: retorna ponteiro para entidade/objeto por índice (inferência).
- Chamada virtual em `entidade + 0x194`: aplica `param_2` à entidade e retorna status (inferência).

## Pseudocódigo limpo
```c
bool EntityOrder(int entityIndexOrAll, int order)
{
    bool result = false;

    int currentContext = FUN_100ce919();
    if (g_context->activeId == currentContext) {
        g_state = 0;
    }

    if (g_context->enabledFlag == 0) {
        g_state = 2;
        return false;
    }

    int start;
    int end;

    if (entityIndexOrAll == -3) {
        start = 0;
        end = g_context->entityCount;
    } else {
        start = entityIndexOrAll;
        end = entityIndexOrAll + 1;
    }

    for (int i = start; i < end; i++) {
        Entity* entity = GetEntityByIndex(i); // FUN_100c46a2

        if (entity == NULL) {
            result = false;
        } else {
            for (Entity* node = entity; node != NULL; node = node->next) {
                if (node->order == order) {
                    result = true;
                } else {
                    node->order = order;
                    result = node->ApplyOrder(node, order); // vtable +0x194
                }
            }
        }
    }

    return result;
}
```