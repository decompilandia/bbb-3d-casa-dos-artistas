# Relatório de tradução — `FUN_1007befb`

## Nome provável (inferência)

`Aplicar/atualizar textura em slot de superfície/brush` — rotina de baixo nível que valida um alvo, prepara um slot de textura e cria/associa um recurso de textura conforme flags do descritor.

## Assinatura observada

```c
void FUN_1007befb(int param_1, int param_2, byte *param_3, byte *param_4)
```

Parâmetros inferidos:

- `param_1`: contexto/renderizador ou objeto principal; campo `+0x18` é usado como handle/contexto base.
- `param_2`: deslocamento/índice do slot dentro da estrutura apontada por `param_3 + 8`.
- `param_3`: descritor/alvo principal; contém flags em `+0`, ponteiro em `+4` e base de slots em `+8`.
- `param_4`: descritor de textura; contém flags em `+0`, nome/dados em `+8`, valor em `+0x14` e handle/ponteiro em `+0x18`.

## Validações iniciais

A função retorna imediatamente se:

1. `*(int *)(param_3 + 4) == 0`
2. `*(char *)(*(int *)(param_3 + 4) + 8) == '\0'`
3. `*(int *)(param_3 + 8) == 0`

Cálculo do slot:

```c
piVar1 = (int *)(*(int *)(param_3 + 8) + 0xc + param_2);
```

## Estruturas e offsets observados

### `param_3` (alvo principal)

| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0` | `byte` | flags; bit `8` (`param_3 & 8`) seleciona caminho alternativo |
| `+4` | `int *` | ponteiro para estrutura auxiliar; `+8` dessa estrutura é flag `char` |
| `+8` | `int` | base dos slots; slot calculado como `base + 0xC + param_2` |

### Estrutura apontada por `param_3 + 4`

| Offset | Tipo observado | Uso |
|---|---:|---|
| `+8` | `char` | flag de validade/ativação; deve ser diferente de `'\0'` |

### `param_4` (descritor de textura)

| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0` | `byte` | flags; bit `1` (`param_4 & 1`) e bit `4` (`param_4 & 4`) |
| `+8` | bytes | nome/dados passados para criação de recurso |
| `+0x14` | `int` | tamanho/contador/parâmetro de criação; comparado com `4` |
| `+0x18` | `int` | handle/ponteiro validado por `FUN_100844c0`; pode ser zero |

### `param_1`

| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x18` | `int`/handle | contexto base passado para funções de criação/lock |

## Chamadas importantes

- `FUN_10084488(ctx, 1)`: preparação/início de operação; retorno deve ser diferente de zero.
- `FUN_100844a4(slot, 1)`: preparação/lock do slot; retorno deve ser diferente de zero.
- `FUN_100844c0(handle)`: validação do handle em `param_4 + 0x18`; retorno deve ser diferente de zero.
- `FUN_1007c126(ctx, nome, ...)`: criação/carregamento de recurso de textura; retorna ponteiro/handle.
- `FUN_10076990(slot, recurso)`: associa recurso ao slot.
- `FUN_10076990(slot, ctx, valor)`: variante observada com contexto e valor de `param_4 + 0x14`.
- `FUN_10075e75(slot, handle, recurso)`: associação com handle, caminho com flag `4`.
- `FUN_10075e6e(slot, handle, recurso)`: associação com handle, caminho sem flag `4`.
- `FUN_1007b8dc()`: rotina chamada em falha de preparação/validação (inferência: limpeza/erro).

## Fluxo passo a passo

1. Configura manipulador de exceções/SEH (`ExceptionList`, `local_8`).
2. Valida alvo principal (`param_3`).
3. Calcula ponteiro do slot (`piVar1`).
4. Se `param_3 & 8 == 0`:
   - Se `param_4 & 1 == 0`:
     - Se `param_4 + 0x18 == 0`:
       - Tenta preparar contexto e slot.
       - Se sucesso, cria recurso com `param_4 + 0x14` e associa ao slot.
     - Senão:
       - Tenta preparar contexto, slot e validar handle.
       - Se sucesso:
         - Se `param_4 & 4 != 0`: cria recurso com parâmetro `1` e associa com handle via `FUN_10075e75`.
         - Senão: cria recurso sem terceiro argumento observado e associa com handle via `FUN_10075e6e`.
   - Senão (`param_4 & 1 != 0`):
     - Tenta preparar contexto e slot.
     - Se sucesso:
       - Associa slot usando contexto e `param_4 + 0x14`.
       - Se `param_4 + 0x14 != 4`, retorna.
       - Se `*slot == 0`, retorna.
       - Caso contrário, cria recurso a partir de `*slot` e `param_4 + 8`, substituindo `*slot`.
5. Se `param_3 & 8 != 0`:
   - Tenta preparar contexto e slot.
   - Se sucesso:
     - `*slot = param_1 + 0x18`
     - Cria recurso a partir desse valor e `param_4 + 8`
     - Substitui `*slot` pelo recurso criado.
6. Em qualquer falha de preparação/validação, chama `FUN_1007b8dc()`.
7. Restaura `ExceptionList` antes de retornar.

## Observações

- A função usa padrão SEH do compilador MSVC; os blocos `ExceptionList = &local_14` representam restauração da cadeia de exceções.
- `FUN_1007c126` aparece com 2 ou 3 argumentos conforme o caminho; a assinatura real pode ter parâmetro opcional/variádico (inferência).
- Nomes semânticos das funções auxiliares são inferências, pois apenas endereços estão disponíveis.

## Pseudocódigo limpo

```c
void FUN_1007befb(Context *ctx, int slotOffset, Target *target, TexDesc *tex)
{
    // validações iniciais
    if (!target || !target->aux || !target->aux->activeFlag)
        return;
    if (!target->slotBase)
        return;

    int *slot = (int *)(target->slotBase + 0x0C + slotOffset);

    // caminho principal: target sem flag 8
    if (!(target->flags & 8)) {
        if (!(tex->flags & 1)) {
            if (tex->handle == 0) {
                if (Begin(ctx->field18, 1) && LockSlot(slot, 1)) {
                    void *res = CreateResource(ctx->field18, tex->nameOrData, tex->sizeOrCount);
                    AssignSlot(slot, res);
                    return;
                }
            } else {
                if (Begin(ctx->field18, 1) && LockSlot(slot, 1) && Validate(tex->handle)) {
                    if (tex->flags & 4) {
                        void *res = CreateResource(ctx->field18, tex->nameOrData, 1);
                        AssignWithHandle(slot, tex->handle, res);
                    } else {
                        void *res = CreateResource(ctx->field18, tex->nameOrData);
                        AssignWithHandle2(slot, tex->handle, res);
                    }
                    return;
                }
            }
        } else {
            if (Begin(ctx->field18, 1) && LockSlot(slot, 1)) {
                AssignSlot(slot, ctx->field18, tex->sizeOrCount);

                if (tex->sizeOrCount != 4)
                    return;
                if (*slot == 0)
                    return;

                int tmp = *slot;
                tmp = CreateResource(tmp, tex->nameOrData);
                *slot = tmp;
                return;
            }
        }
    } else {
        // caminho alternativo: target com flag 8
        if (Begin(ctx->field18, 1) && LockSlot(slot, 1)) {
            int tmp = ctx->field18;
            *slot = tmp;
            tmp = CreateResource(tmp, tex->nameOrData);
            *slot = tmp;
            return;
        }
    }

    OnFailureOrCleanup();
}
```