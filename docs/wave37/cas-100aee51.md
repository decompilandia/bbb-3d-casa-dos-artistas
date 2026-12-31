# Relatório de tradução — `FUN_100aee51`

## Nome provável (inferência)
`CarregarImagemDeArquivo` / rotina interna de carga de imagem (possivelmente ligada a `bbLoadImage`/`bbLoadAnimImage` do runtime Blitz3D). A função valida uma entrada obrigatória, inicializa um contexto de leitura, cria uma imagem via vtable do objeto recebido, preenche paleta/dimensões e transfere dados de linhas.

## Assinatura observada
```c
undefined4 FUN_100aee51(void *obj, int arg1, void *arg2, int arg3);
```
Parâmetros (posições relativas a `EBP`):

| Parâmetro | Offset | Uso observado |
|---|---:|---|
| `obj` | `EBP+0x08` | Objeto com vtable; usado para criar/preencher a imagem. |
| `arg1` | `EBP+0x0C` | Passado a `FUN_100aeca5` como terceiro argumento; provável flags/modo (inferência). |
| `arg2` | `EBP+0x10` | Deve ser não nulo; passado a `FUN_100aeca5` como segundo argumento; provável arquivo/caminho/stream (inferência). |
| `arg3` | `EBP+0x18` | Se diferente de `2`, ajusta campos `+0x44` e `+0x48` do contexto. |

## Passo a passo
1. Executa `FUN_10099a6c()` (configuração/SEH, inferência).
2. Se `arg2 == 0`, retorna `0`.
3. Zera `EBP-0x14` (handle de imagem) e `EBP-0x04`.
4. Inicializa estrutura auxiliar em `EBP-0x248` via `FUN_100b7e58`.
5. Configura callback/ponteiro em `EBP-0x248` (`FUN_100af03a`) e ponteiro em `EBP-0x240` (`&LAB_100af065`).
6. Inicializa contexto principal em `EBP-0x1C4` com `FUN_100b78d9(ctx, 0x3E, 0x1B0)`.
7. Lê/prepara entrada com `FUN_100aeca5(ctx, arg2, arg1)`.
8. Chama `FUN_100b79a4(ctx, 1)`.
9. Se `arg3 != 2`, define `ctx+0x48 = 0` e `ctx+0x44 = 1`.
10. Obtém vtable de `obj` em `puVar1`.
11. Cria imagem:
    ```c
    image = puVar1[0](ctx+0x1C, ctx+0x20, ctx+0x24 << 3, 0xFF00, 0xFF, 0xFF0000);
    ```
12. Se `ctx+0x24 == 1`, obtém paleta via `puVar1[13](image)` e preenche 256 entradas com valores `i` nos três primeiros bytes de cada grupo de 4 bytes.
13. Obtém descritor/ponteiro via `puVar1[16](image)`.
14. Se `ctx+0x103 == 1`, converte `ctx+0x104` e `ctx+0x106` para inteiros e grava em `desc+0x18` e `desc+0x1C`.
15. Se `ctx+0x103 == 2`, grava `ctx+0x104 * 100` em `desc+0x18` e `ctx+0x106 * 100` em `desc+0x1C`.
16. Chama `FUN_100b7cbd(ctx)`.
17. Enquanto `ctx+0x78 < ctx+0x60`:
    - `tmp = puVar1[6](image, ctx+0x60 - ctx+0x78 - 1);`
    - `FUN_100b7dd4(ctx, &tmp, 1);`
18. Chama `FUN_100b7c26(ctx)`.
19. Chama `FUN_100b7999(ctx)`.
20. Restaura `ExceptionList` e retorna `image`.

## Globais / estruturas observadas

### Global
| Nome | Offset/uso | Observação |
|---|---|---|
| `ExceptionList` | `EBP-0x0C` → global | Restaurada no epílogo SEH. |

### Estrutura principal `ctx` (base `EBP-0x1C4`)
| Campo | Offset relativo à base | Offset em `EBP` | Tipo observado | Uso |
|---|---:|---:|---|---|
| `width` | `+0x1C` | `EBP-0x1A8` | `int` | Argumento 0 da criação da imagem. |
| `height` | `+0x20` | `EBP-0x1A4` | `int` | Argumento 1 da criação da imagem. |
| `depth` | `+0x24` | `EBP-0x1A0` | `int` | Se `== 1`, preenche paleta; usado como `depth << 3`. |
| `flagA` | `+0x44` | `EBP-0x180` | `int` | Definido como `1` se `arg3 != 2`. |
| `flagB` | `+0x48` | `EBP-0x17C` | `byte` | Definido como `0` se `arg3 != 2`. |
| `total` | `+0x60` | `EBP-0x164` | `uint` | Limite do loop de transferência. |
| `current` | `+0x78` | `EBP-0x14C` | `uint` | Contador/posição no loop. |
| `mode` | `+0x103` | `EBP-0x0C1` | `char` | `1` ou `2` determina conversão de dimensões. |
| `w2` | `+0x104` | `EBP-0x0C0` | `ushort` | Usado para `desc+0x18`. |
| `h2` | `+0x106` | `EBP-0x0BE` | `ushort` | Usado para `desc+0x1C`. |

### Estrutura auxiliar `handler` (base `EBP-0x248`)
| Campo | Offset em `EBP` | Uso |
|---|---:|---|
| `callback` | `EBP-0x248` | Recebe `FUN_100af03a`. |
| `field8` | `EBP-0x240` | Recebe `&LAB_100af065`. |

### Descritor retornado por `puVar1[16]`
| Campo | Offset | Uso |
|---|---:|---|
| `field0x18` | `+0x18` | Recebe largura convertida. |
| `field0x1C` | `+0x1C` | Recebe altura convertida. |

### Paleta retornada por `puVar1[13]`
- Acessada como array de grupos de 4 bytes.
- Para `i = 0..255`:
  - `palette[i*4 + 0] = i`
  - `palette[i*4 + 1] = i`
  - `palette[i*4 + 2] = i`

## Chamadas importantes
| Chamada | Uso |
|---|---|
| `FUN_10099a6c()` | Preparação/SEH (inferência). |
| `FUN_100b7e58(EBP-0x248)` | Inicializa estrutura auxiliar. |
| `FUN_100b78d9(ctx, 0x3E, 0x1B0)` | Inicializa contexto principal. |
| `FUN_100aeca5(ctx, arg2, arg1)` | Lê/prepara a entrada. |
| `FUN_100b79a4(ctx, 1)` | Configura modo do contexto. |
| `puVar1[0](...)` | Cria imagem. |
| `puVar1[13](image)` | Obtém paleta. |
| `puVar1[16](image)` | Obtém descritor da imagem. |
| `puVar1[6](image, index)` | Obtém ponteiro/valor por linha (inferência). |
| `FUN_100b7cbd(ctx)` | Finaliza/posiciona leitura (inferência). |
| `FUN_100b7dd4(ctx, &tmp, 1)` | Transfere 1 unidade (inferência). |
| `FUN_100b7c26(ctx)` | Pós-processamento/flush (inferência). |
| `FUN_100b7999(ctx)` | Limpeza do contexto (inferência). |
| `__ftol()` | Conversão de valor para inteiro. |

## Pseudocódigo limpo
```c
undefined4 FUN_100aee51(void *obj, int arg1, void *arg2, int arg3)
{
    void *image = 0;
    int tmp;
    Context ctx;
    AuxHandler handler;

    FUN_10099a6c();

    if (arg2 == 0)
        return 0;

    image = 0;
    /* EBP-0x04 = 0 */

    FUN_100b7e58(&handler);
    handler.callback = FUN_100af03a;
    handler.field8 = &LAB_100af065;

    FUN_100b78d9(&ctx, 0x3E, 0x1B0);
    FUN_100aeca5(&ctx, arg2, arg1);
    FUN_100b79a4(&ctx, 1);

    if (arg3 != 2) {
        ctx.flagB = 0;
        ctx.flagA = 1;
    }

    {
        void **vtable = (void **)obj;

        image = ((CreateImageFn)vtable[0])(
            ctx.width,
            ctx.height,
            ctx.depth << 3,
            0xFF00,
            0xFF,
            0xFF0000
        );

        if (ctx.depth == 1) {
            unsigned char *palette = (unsigned char *)vtable[13](image);
            for (int i = 0; i < 0x100; i++) {
                palette[i * 4 + 0] = (unsigned char)i;
                palette[i * 4 + 1] = (unsigned char)i;
                palette[i * 4 + 2] = (unsigned char)i;
            }
        }

        ImageDesc *desc = (ImageDesc *)vtable[16](image);

        if (ctx.mode == 1) {
            /* conversão via __ftol() a partir de ctx.w2/ctx.h2 */
            desc->field0x18 = ftol_from_ushort(ctx.w2);
            desc->field0x1C = ftol_from_ushort(ctx.h2);
        } else if (ctx.mode == 2) {
            desc->field0x18 = (unsigned int)ctx.w2 * 100;
            desc->field0x1C = (unsigned int)ctx.h2 * 100;
        }
    }

    FUN_100b7cbd(&ctx);

    while (ctx.current < ctx.total) {
        tmp = (int)((void **)obj)[6](image, ctx.total - ctx.current - 1);
        FUN_100b7dd4(&ctx, &tmp, 1);
    }

    FUN_100b7c26(&ctx);
    FUN_100b7999(&ctx);

    ExceptionList = *(void **)(EBP - 0x0C); /* epílogo SEH */
    return image;
}
```