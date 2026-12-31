# Relatório de tradução — `FUN_10089cfd`

## Nome provável
`FreeEntity` / liberação de entidade (inferência).  
A função libera uma entidade identificada por índice, ou todas as entidades quando `param_1 == -3` (inferência).

## Parâmetros
- `param_1: int` — índice/handle da entidade a liberar; valor especial `-3` indica liberação de todas as entidades (inferência).

## Retorno
- `undefined1` / byte — resultado da última chamada ao método de liberação executado; `0` se nenhuma entidade foi processada ou se a operação estiver desabilitada.

## Passo a passo
1. Inicializa o retorno `uVar2 = 0`.
2. Chama `FUN_1008f084()` e compara o resultado com o campo `+0x1c` da estrutura global apontada por `PTR_DAT_100e885c`.
3. Se forem iguais, zera o global `DAT_100feaf4`.
4. Verifica o byte no offset `+0x20` da mesma estrutura global.
5. Se esse byte for `'\0'`, define `DAT_100feaf4 = 2`, mantém retorno `0` e não processa entidades.
6. Caso contrário:
   - Se `param_1 == -3`, usa como limite superior o valor em `global + 0xabc` e reinicia `param_1 = 0`, processando todos os índices de `0` até esse limite.
   - Caso contrário, processa apenas o índice informado, usando limite `param_1 + 1`.
7. Para cada índice:
   - Resolve a entidade com `FUN_10089832(param_1)`.
   - Se não existir, define retorno `0`.
   - Se existir:
     - Chama o método no slot `+0x160` da entidade, passando a própria entidade.
     - Zera os campos `+0x54` e `+0x30` da entidade.
     - Se existir objeto secundário em `+0x5c`:
       - Chama o método no slot `+0x160` desse objeto secundário.
       - Zera seus campos `+0x54`, `+0x30` e `+0x60`.
       - Zera o ponteiro `+0x5c` da entidade principal.
8. Retorna `uVar2`.

## Globais e estruturas

### Estrutura global principal (`PTR_DAT_100e885c`)
- `+0x1c`: `int` — comparado com o retorno de `FUN_1008f084()`.
- `+0x20`: `char` — flag de habilitação; se zero, a liberação/processamento é desabilitado.
- `+0xabc`: `int` — quantidade/limite usado no modo de liberação total (`param_1 == -3`).

### Global
- `DAT_100feaf4`: flag/estado global; recebe `0` ou `2` conforme o fluxo.

### Estrutura de entidade/objeto (`iVar4`)
- `+0x30`: campo desconhecido; zerado após liberação.
- `+0x54`: campo desconhecido; zerado após liberação.
- `+0x5c`: ponteiro para objeto secundário/dependente; zerado após liberação.
- `+0x60`: campo desconhecido do objeto secundário; zerado após liberação.
- `+0x160`: ponteiro de função/método virtual de liberação.

## Chamadas importantes
- `FUN_1008f084()` — retorna valor comparado com `global + 0x1c`.
- `FUN_10089832(int)` — resolve índice em ponteiro de entidade/objeto; retorna `0` se inválido.
- Método em `entidade + 0x160` — provável rotina de liberação/destruição da entidade (inferência).
- Método em `objeto_secundario + 0x160` — provável rotina de liberação/destruição do dependente (inferência).

## Pseudocódigo limpo

```c
unsigned char FreeEntity(int param_1)  // nome inferido
{
    unsigned char result = 0;
    int current = FUN_1008f084();

    if (*(int *)(g_state + 0x1c) == current) {
        g_flag_100feaf4 = 0;
    }

    if (g_state[0x20] == '\0') {
        g_flag_100feaf4 = 2;
        return 0;
    }

    int limit;
    if (param_1 == -3) {
        limit = *(int *)(g_state + 0xabc);
        param_1 = 0;
    } else {
        limit = param_1 + 1;
    }

    for (; param_1 < limit; param_1++) {
        Entity *entity = ResolveEntity(param_1);  // FUN_10089832

        if (entity == NULL) {
            result = 0;
        } else {
            result = entity->Release(entity);  // slot +0x160, inferência

            entity->field_54 = 0;
            entity->field_30 = 0;

            Entity *child = entity->field_5c;
            if (child != NULL) {
                child->Release(child);  // slot +0x160, inferência

                child->field_54 = 0;
                child->field_30 = 0;
                child->field_60 = 0;

                entity->field_5c = NULL;
            }
        }
    }

    return result;
}
```