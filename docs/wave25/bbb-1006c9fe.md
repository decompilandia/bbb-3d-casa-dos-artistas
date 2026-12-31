# Relatório de tradução — `FUN_1006c9fe`

## Nome provável
**Criador/inicializador de objeto composto por componentes condicionais** (inferência).  
A função não cria um único objeto: ela instancia/clona vários subobjetos conforme bits de uma máscara de flags e os registra por meio de `FUN_1006a20b`. O nome semântico exato não é recuperável apenas do decompilado; os vtables são referências opacas `PTR_FUN_100d...`.

## Assinatura inferida
O Ghidra mostra `void FUN_1006c9fe(void)`, mas o código usa `unaff_EBP`, indicando parâmetros/variáveis acessados pela pilha do chamador (inferência de convenção/quadro). Parâmetros observados:

| Posição | Uso | Interpretação inferida |
|---|---|---|
| `EBP+0x08` | passado a construtores (`FUN_1006f8e4`, `FUN_1006f941`, `FUN_1007087c`, `FUN_100708bc`, `FUN_1006eaec`) | objeto/contexto pai ou associado |
| `EBP+0x0C` | máscara de flags (`& 0x01`, `& 0x02`, `& 0x04`, `& 0x08`, `& 0x10`, `& 0x20`) | bits de seleção de componentes |
| `EBP+0x10` | não referenciado no trecho visível | reservado/não usado observado (inferência) |
| `EBP+0x14` | se zero cria novo; se não zero clona via `FUN_10071...` | objeto fonte/modelo para clonagem |

## Variáveis locais relevantes
- `EBP-0x04`: estado aninhado de construção/destruição para tratamento de exceções (valores `0`, `2`, `4`, `5`, `6`, `8`, `0x0B`, `-1`).
- `EBP-0x10`: cache de `flags & 0x08`.
- `EBP-0x14`: cache de `flags & 0x02`.
- `EBP-0x1C`: ponteiro temporário para objeto recém-alocado em alguns blocos.
- `EBP-0x2C`: buffer de 4 `undefined4` usado por `FUN_100758d4` para inicializar um objeto de tamanho `0x18`.

## Passo a passo
1. Chama `FUN_1007622c()` e `FUN_100694b4()` (inferência: prólogo/setup de SEH ou contexto).
2. Calcula `hasFlag2 = flags & 0x02` e armazena em `EBP-0x14`.
3. Se `hasFlag2`:
   - Se não há fonte (`EBP+0x14 == 0`):
     - aloca `0x18` bytes;
     - inicializa `obj[1] = 0`;
     - vtable `PTR_FUN_100d2108`;
     - obtém 4 dwords via `FUN_100758d4(EBP-0x2C)` e copia para `obj[2..5]`;
   - Senão clona com `FUN_1007121e(fonte, 0, 1, ctx)`, onde `ctx = FUN_100174f0()`.
   - Registra com `FUN_1006a20b(obj, ctx)`.
4. Calcula `hasFlag8 = flags & 0x08` e armazena em `EBP-0x10`.
5. Se `hasFlag8`:
   - cria/clona objeto de tamanho `0x08` com vtable `PTR_FUN_100d20dc`;
   - registra.
6. Se `hasFlag8`:
   - cria/clona objeto de tamanho `0x08` com vtable `PTR_FUN_100d20bc`;
   - registra;
   - cria/clona objeto de tamanho `0x18` com vtable `PTR_FUN_100d20a0`, construtor `FUN_1006f8e4(pai)`;
   - registra.
7. Se `flags & 0x01`:
   - cria/clona objeto de tamanho `0x10` com vtable `PTR_FUN_100d208c`;
   - se novo, inicializa `obj[2..3]` com `double` retornado por `FUN_10075b2d()`;
   - registra.
8. Se `flags & 0x20`:
   - cria/clona objeto de tamanho `0x10` com vtable `PTR_FUN_100d2078`, construtor `FUN_1006f941(pai)`;
   - registra.
9. Se `flags & 0x04`:
   - cria/clona objeto de tamanho `0x08` com vtable `PTR_FUN_100d2068`;
   - registra.
10. Se `flags & 0x04` novamente:
    - cria/clona objeto de tamanho `0x08` com vtable `PTR_FUN_100d2058`;
    - registra.
11. Se `hasFlag8`:
    - cria/clona objeto de tamanho `0x2C` com vtable `PTR_FUN_100d202c`, construtor `FUN_1007087c(pai, 0, 0)`;
    - registra;
    - se `hasFlag8`:
      - cria/clona objeto de tamanho `0x2C` com vtable `PTR_FUN_100d2000`, construtor `FUN_1007087c(pai, 0, 1)`;
      - registra.
12. Se `flags & 0x10`:
    - cria/clona objeto de tamanho `0x10` com vtable `PTR_FUN_100d1fe0`, construtor `FUN_100708bc(pai)`;
    - registra;
    - se `flags & 0x10`:
      - cria/clona objeto de tamanho `0x0C` com vtable `PTR_FUN_100d1fd4`, construtor `FUN_1006eaec(pai)`;
      - registra.
13. Se `hasFlag2` (`flags & 0x02`):
    - cria/clona objeto de tamanho `0x10` com vtable `PTR_FUN_100d1fb4`;
    - se novo, inicializa `obj[2..3]` com `double` retornado por `FUN_1006c6fb()`;
    - registra.
14. Define `EBP-0x04 = -1`.
15. Chama `FUN_10069550()`.
16. Restaura `ExceptionList` de `EBP-0x0C` e retorna.

## Chamadas importantes
- `FUN_1007622c()` — início/contexto (inferência).
- `FUN_100694b4()` / `FUN_10069550()` — setup/teardown de tratamento de exceções (inferência).
- `operator_new(tamanho)` — alocação dos componentes.
- `FUN_100174f0()` — obtém contexto/instância usado em clonagem e registro.
- `FUN_1006a20b(obj, ctx)` — registro/inserção do componente criado/clonado.
- `FUN_100758d4(EBP-0x2C)` — preenche 4 dwords para objeto `0x18`.
- `FUN_10075b2d()` — retorna `undefined8` para objeto `0x10`.
- `FUN_1006c6fb()` — retorna `undefined8` para objeto `0x10` final.
- `FUN_1006f8e4(pai)`, `FUN_1006f941(pai)`, `FUN_1007087c(pai, 0, b)`, `FUN_100708bc(pai)`, `FUN_1006eaec(pai)` — construtores de componentes dependentes do pai.
- `FUN_1007121e`, `FUN_100712e2`, `FUN_100713be`, `FUN_1007149a`, `FUN_1007155e`, `FUN_10071622`, `FUN_100716e6`, `FUN_100717c2`, `FUN_1007189e`, `FUN_1007196d`, `FUN_10071a3c`, `FUN_10071b00`, `FUN_10071bc4` — clonagem de componentes quando há fonte.

## Estruturas/offsets observados
### Objeto de tamanho `0x18` (`PTR_FUN_100d2108`)
- `+0x00`: vtable `PTR_FUN_100d2108`
- `+0x04`: inicializado com `0`
- `+0x08..+0x1C`: 4 dwords copiados de `FUN_100758d4`

### Objeto de tamanho `0x08` (vtables `PTR_FUN_100d20dc`, `PTR_FUN_100d20bc`, `PTR_FUN_100d2068`, `PTR_FUN_100d2058`)
- `+0x00`: vtable correspondente
- `+0x04`: inicializado com `0`

### Objeto de tamanho `0x10` com valor de 8 bytes (`PTR_FUN_100d208c`, `PTR_FUN_100d1fb4`)
- `+0x00`: vtable correspondente
- `+0x04`: inicializado com `0`
- `+0x08`: `undefined8` (double) de `FUN_10075b2d()` ou `FUN_1006c6fb()`

### Objeto de tamanho `0x10` com construtor dependente do pai (`PTR_FUN_100d2078`, `PTR_FUN_100d1fe0`)
- `+0x00`: vtable correspondente
- `+0x04`: inicializado com `0`
- construção adicional via `FUN_1006f941(pai)` ou `FUN_100708bc(pai)`

### Objeto de tamanho `0x0C` (`PTR_FUN_100d1fd4`)
- `+0x00`: vtable `PTR_FUN_100d1fd4`
- `+0x04`: inicializado com `0`
- `+0x08`: inicializado com `0`
- construção adicional via `FUN_1006eaec(pai)`

### Objeto de tamanho `0x2C` (`PTR_FUN_100d202c`, `PTR_FUN_100d2000`)
- `+0x00`: vtable correspondente
- construção via `FUN_1007087c(pai, 0, 0)` ou `FUN_1007087c(pai, 0, 1)`

### Objeto de tamanho `0x18` com construtor dependente do pai (`PTR_FUN_100d20a0`)
- `+0x00`: vtable `PTR_FUN_100d20a0`
- `+0x04`: inicializado com `0`
- construção adicional via `FUN_1006f8e4(pai)`

## Pseudocódigo limpo
```c
void FUN_1006c9fe(void *parent, uint flags, void *unused, void *source)
{
    FUN_1007622c();
    FUN_100694b4();

    int hasFlag2 = flags & 0x02;
    int ctorState = 0;

    if (hasFlag2) {
        void *obj;
        void *ctx;
        if (source == NULL) {
            obj = operator_new(0x18);
            if (obj != NULL) {
                obj[1] = 0;
                obj[0] = &PTR_FUN_100d2108;
                void *tmp = FUN_100758d4(&local_2C);
                obj[2] = tmp[0];
                obj[3] = tmp[1];
                obj[4] = tmp[2];
                obj[5] = tmp[3];
            }
        } else {
            ctx = FUN_100174f0();
            obj = FUN_1007121e(source, 0, 1, ctx);
        }
        ctx = FUN_100174f0();
        FUN_1006a20b(obj, ctx);
    }

    int hasFlag8 = flags & 0x08;

    if (hasFlag8) {
        void *obj;
        void *ctx;
        if (source == NULL) {
            obj = operator_new(0x08);
            if (obj != NULL) {
                obj[1] = 0;
                obj[0] = &PTR_FUN_100d20dc;
            }
            ctx = FUN_100174f0();
        } else {
            ctx = FUN_100174f0();
            obj = FUN_100712e2(source, 0, 1, ctx);
        }
        FUN_1006a20b(obj, ctx);
    }

    if (hasFlag8) {
        void *obj;
        void *ctx;

        /* componente 0x08 */
        if (source == NULL) {
            obj = operator_new(0x08);
            if (obj != NULL) {
                obj[1] = 0;
                obj[0] = &PTR_FUN_100d20bc;
            }
            ctx = FUN_100174f0();
        } else {
            ctx = FUN_100174f0();
            obj = FUN_100713be(source, 0, 1, ctx);
        }
        FUN_1006a20b(obj, ctx);

        /* componente 0x18 com construtor dependente do pai */
        if (source == NULL) {
            obj = operator_new(0x18);
            if (obj != NULL) {
                obj[1] = 0;
                ctorState = 2;
                obj[0] = &PTR_FUN_100d20a0;
                FUN_1006f8e4(parent);
            }
            ctorState = 0;
            ctx = FUN_100174f0();
        } else {
            ctx = FUN_100174f0();
            obj = FUN_1007149a(source, 0, 1, ctx);
        }
        FUN_1006a20b(obj, ctx);
    }

    if (flags & 0x01) {
        void *obj;
        void *ctx;
        if (source == NULL) {
            obj = operator_new(0x10);
            if (obj != NULL) {
                obj[1] = 0;
                obj[0] = &PTR_FUN_100d208c;
                *(double *)(obj + 2) = FUN_10075b2d();
            }
            ctx = FUN_100174f0();
        } else {
            ctx = FUN_100174f0();
            obj = FUN_1007155e(source, 0, 1, ctx);
        }
        FUN_1006a20b(obj, ctx);
    }

    if (flags & 0x20) {
        void *obj;
        void *ctx;
        if (source == NULL) {
            obj = operator_new(0x10);
            if (obj != NULL) {
                obj[1] = 0;
                ctorState = 4;
                obj[0] = &PTR_FUN_100d2078;
                FUN_1006f941(parent);
            }
            ctorState = 0;
            ctx = FUN_100174f0();
        } else {
            ctx = FUN_100174f0();
            obj = FUN_10071622(source, 0, 1, ctx);
        }
        FUN_1006a20b(obj, ctx);
    }

    if (flags & 0x04) {
        void *obj;
        void *ctx;
        if (source == NULL) {
            obj = operator_new(0x08);
            if (obj != NULL) {
                obj[1] = 0;
                obj[0] = &PTR_FUN_100d2068;
            }
            ctx = FUN_100174f0();
        } else {
            ctx = FUN_100174f0();
            obj = FUN_100716e6(source, 0, 1, ctx);
        }
        FUN_1006a20b(obj, ctx);
    }

    if (flags & 0x04) {
        void *obj;
        void *ctx;
        if (source == NULL) {
            obj = operator_new(0x08);
            if (obj != NULL) {
                obj[1] = 0;
                obj[0] = &PTR_FUN_100d2058;
            }
            ctx = FUN_100174f0();
        } else {
            ctx = FUN_100174f0();
            obj = FUN_100717c2(source, 0, 1, ctx);
        }
        FUN_1006a20b(obj, ctx);
    }

    if (hasFlag8) {
        void *obj;
        void *ctx;
        if (source == NULL) {
            obj = operator_new(0x2C);
            ctorState = 5;
            if (obj != NULL) {
                FUN_1007087c(parent, 0, 0);
                obj[0] = &PTR_FUN_100d202c;
            }
            ctorState = 0;
            ctx = FUN_100174f0();
        } else {
            ctx = FUN_100174f0();
            obj = FUN_1007189e(source, 0, 1, ctx);
        }
        FUN_1006a20b(obj, ctx);

        if (hasFlag8) {
            if (source == NULL) {
                obj = operator_new(0x2C);
                ctorState = 6;
                if (obj != NULL) {
                    FUN_1007087c(parent, 0, 1);
                    obj[0] = &PTR_FUN_100d2000;
                }
                ctorState = 0;
                ctx = FUN_100174f0();
            } else {
                ctx = FUN_100174f0();
                obj = FUN_1007196d(source, 0, 1, ctx);
            }
            FUN_1006a20b(obj, ctx);
        }
    }

    if (flags & 0x10) {
        void *obj;
        void *ctx;
        if (source == NULL) {
            obj = operator_new(0x10);
            if (obj != NULL) {
                obj[1] = 0;
                ctorState = 8;
                obj[0] = &PTR_FUN_100d1fe0;
                FUN_100708bc(parent);
            }
            ctorState = 0;
            ctx = FUN_100174f0();
        } else {
            ctx = FUN_100174f0();
            obj = FUN_10071a3c(source, 0, 1, ctx);
        }
        FUN_1006a20b(obj, ctx);
    }

    if (flags & 0x10) {
        void *obj;
        void *ctx;
        if (source == NULL) {
            obj = operator_new(0x0C);
            if (obj != NULL) {
                obj[1] = 0;
                obj[2] = 0;
                ctorState = 0x0B;
                obj[0] = &PTR_FUN_100d1fd4;
                FUN_1006eaec(parent);
            }
            ctorState = 0;
            ctx = FUN_100174f0();
        } else {
            ctx = FUN_100174f0();
            obj = FUN_10071b00(source, 0, 1, ctx);
        }
        FUN_1006a20b(obj, ctx);
    }

    if (hasFlag2) {
        void *obj;
        void *ctx;
        if (source == NULL) {
            obj = operator_new(0x10);
            if (obj != NULL) {
                obj[1] = 0;
                obj[0] = &PTR_FUN_100d1fb4;
                *(double *)(obj + 2) = FUN_1006c6fb();
            }
            ctx = FUN_100174f0();
        } else {
            ctx = FUN_100174f0();
            obj = FUN_10071bc4(source, 0, 1, ctx);
        }
        FUN_1006a20b(obj, ctx);
    }

    ctorState = -1;
    FUN_10069550();
    ExceptionList = *(void **)(EBP - 0x0C);
}
```