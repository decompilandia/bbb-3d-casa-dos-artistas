# Relatório de tradução — `FUN_100c6cf0`

## Nome provável (inferência)
`AtualizarEstadoDeRenderizacaoDeMalhaOuSuperficie` — função de preparação/validação de estado de renderização associado a um objeto 3D (malha/superfície), com atualização de índices de textura/camada e escolha de callback de desenho.

## Assinatura
```c
void FUN_100c6cf0(int *obj); // obj = ponteiro para estrutura principal (inferência)
```

## Visão geral
A função valida parâmetros de faixa/camada/índice, atualiza uma tabela indexada por superfície/camada, reporta erros por meio do objeto de contexto em `obj[0]`, escolhe uma função de callback em `obj[0x66]+4` e inicializa o estado de renderização em `obj[0x66]`.

## Validações realizadas
1. `bVar8 = (obj[0x5b] != 0)`.
2. Se `bVar8`:
   - exige `obj[0x49] == 1`;
   - exige `obj[0x5b] <= obj[0x5c] <= 0x3f`.
3. Se `!bVar8`:
   - exige `obj[0x5c] == 0`.
4. Se `obj[0x5d] != 0`:
   - exige `obj[0x5e] == obj[0x5d] - 1`.
5. Exige `obj[0x5e] <= 0x0d`.
6. Se alguma validação falhar, define erro `0x10` no contexto e chama `obj[0][0](obj)`.

## Passo a passo
1. Obtém `state = obj[0x66]`.
2. Calcula flags de modo/faixa.
3. Valida parâmetros; em caso de erro reporta e retorna após chamada de erro.
4. Para cada superfície em `obj[0x4a .. obj[0x49]-1]`:
   - obtém `surfId = surf[1]` (offset `+4`);
   - acessa tabela `base = obj[0x23] + surfId * 0x100`;
   - se modo faixa e `*base < 0`, reporta erro `0x73`;
   - para camadas de `obj[0x5b]` até `obj[0x5c]`:
     - lê valor atual, normalizando negativo para `0`;
     - exige igualdade com `obj[0x5d]`, senão erro `0x73`;
     - grava `obj[0x5e]` na posição.
5. Escolhe callback em `state+4`:
   - se `obj[0x5d] == 0`: `FUN_100c6f34` ou `FUN_100c7197`;
   - senão: `FUN_100c73b5` ou `FUN_100c7487`.
6. Para cada superfície:
   - modo faixa: chama `FUN_100c6287(obj, 0, surf[0x18/4], state+0x2c+...)`, copia resultado para `state+0x3c`;
   - modo não-faixa e `obj[0x5d]==0`: chama `FUN_100c6287(obj, 1, surf[0x14/4], state+0x2c+...)`;
   - zera `state+0x18[i]`.
7. Zera flags/campos de estado e define `state+0x28 = obj[0x3f]`.

## Globais/estruturas e offsets
### Objeto principal `obj` (`int *`)
| Offset | Campo inferido |
|---|---|
| `+0x00` | ponteiro para contexto/dispatch (`ctx`) |
| `+0x23` | base da tabela indexada por `surfId * 0x100` |
| `+0x3f` | valor copiado para `state+0x28` |
| `+0x49` | quantidade de superfícies/itens |
| `+0x4a` | array de ponteiros para superfícies |
| `+0x5b` | início da faixa / flag de modo faixa |
| `+0x5c` | fim da faixa |
| `+0x5d` | índice/camada antiga |
| `+0x5e` | índice/camada nova |
| `+0x66` | ponteiro para `state` |

### Superfície apontada por `obj[0x4a + i]`
| Offset | Uso |
|---|---|
| `+0x04` | `surfId` usado na tabela |
| `+0x14` | parâmetro para `FUN_100c6287` no modo não-faixa |
| `+0x18` | parâmetro para `FUN_100c6287` no modo faixa |

### Contexto `ctx = obj[0]`
| Offset | Uso |
|---|---|
| `+0x14` | código de erro (`0x10` ou `0x73`) |
| `+0x18` | parâmetro de erro A |
| `+0x1c` | parâmetro de erro B |
| `+0x20` | parâmetro de erro C |
| `+0x24` | parâmetro de erro D |
| `+0x00` | método de erro 0 |
| `+0x04` | método de erro 1 |

### Estado `state = obj[0x66]`
| Offset | Uso |
|---|---|
| `+0x04` | callback de desenho selecionado |
| `+0x08` | byte zerado |
| `+0x0c` | zerado |
| `+0x10` | zerado |
| `+0x14` | zerado |
| `+0x18` | array zerado por superfície |
| `+0x28` | recebe `obj[0x3f]` |
| `+0x2c` | base para slots de textura/camada |
| `+0x3c` | recebe valor lido por `FUN_100c6287` |

## Chamadas importantes
- `ctx[0](obj)` — reporta erro de validação (`0x10`).
- `ctx[1](obj, -1)` — reporta erro de tabela/camada (`0x73`).
- `FUN_100c6287(obj, modo, id, destino)` — função auxiliar de consulta/atualização de dados de textura/camada (inferência).
- Callbacks selecionados: `FUN_100c6f34`, `FUN_100c7197`, `FUN_100c73b5`, `FUN_100c7487`.

## Pseudocódigo limpo
```c
void FUN_100c6cf0(int *obj) {
    int *ctx = (int *)obj[0];
    int *state = (int *)obj[0x66];

    int hasRange = (obj[0x5b] != 0);
    int invalid = 0;
    int countOk;

    if (hasRange) {
        if (obj[0x5c] < obj[0x5b] || obj[0x5c] > 0x3f) invalid = 1;
        countOk = (obj[0x49] == 1);
    } else {
        countOk = (obj[0x5c] == 0);
    }
    if (!countOk) invalid = 1;

    if (obj[0x5d] != 0 && obj[0x5e] != obj[0x5d] - 1) invalid = 1;
    if (obj[0x5e] > 0x0d) invalid = 1;

    if (invalid) {
        ctx[0x14 / 4] = 0x10;
        ctx[0x18 / 4] = obj[0x5b];
        ctx[0x1c / 4] = obj[0x5c];
        ctx[0x20 / 4] = obj[0x5d];
        ctx[0x24 / 4] = obj[0x5e];
        ((void (*)(int *))ctx[0])(obj);
    }

    for (int i = 0; i < obj[0x49]; i++) {
        int *surf = (int *)obj[0x4a + i];
        int surfId = surf[1];
        int *table = (int *)(obj[0x23] + surfId * 0x100);

        if (hasRange && *table < 0) {
            ctx[0x14 / 4] = 0x73;
            ctx[0x18 / 4] = surfId;
            ctx[0x1c / 4] = 0;
            ((void (*)(int *, int))ctx[1])(obj, -1);
        }

        int layer = obj[0x5b];
        if (layer <= obj[0x5c]) {
            int *p = table + layer;
            do {
                int cur = *p;
                if (cur < 0) cur = 0;
                if (obj[0x5d] != cur) {
                    ctx[0x14 / 4] = 0x73;
                    ctx[0x18 / 4] = surfId;
                    ctx[0x1c / 4] = layer;
                    ((void (*)(int *, int))ctx[1])(obj, -1);
                }
                layer++;
                *p = obj[0x5e];
                p++;
            } while (layer <= obj[0x5c]);
        }
    }

    if (obj[0x5d] == 0) {
        state[1] = hasRange ? (int)FUN_100c7197 : (int)FUN_100c6f34;
    } else {
        state[1] = hasRange ? (int)FUN_100c7487 : (int)FUN_100c73b5;
    }

    int *slot = (int *)(state + 0x18 / 4);
    for (int i = 0; i < obj[0x49]; i++) {
        int *surf = (int *)obj[0x4a + i];

        if (hasRange) {
            int id = surf[0x18 / 4];
            int *dest = (int *)(state + 0x2c / 4 + id);
            FUN_100c6287(obj, 0, id, dest);
            state[0x3c / 4] = *dest;
        } else if (obj[0x5d] == 0) {
            int id = surf[0x14 / 4];
            FUN_100c6287(obj, 1, id, (int *)(state + 0x2c / 4 + id));
        }

        *slot = 0;
        slot++;
    }

    *(unsigned char *)(state + 8) = 0;
    state[0x0c / 4] = 0;
    state[0x10 / 4] = 0;
    state[0x14 / 4] = 0;
    state[0x28 / 4] = obj[0x3f];
}
```