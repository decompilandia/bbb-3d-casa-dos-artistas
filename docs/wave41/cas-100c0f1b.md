# Relatório de tradução — `FUN_100c0f1b`

## Nome provável (inferência)
`InitMeshSurfaceSet` / inicialização de conjunto de superfícies de mesh (inferência).

## Assinatura
```c
void FUN_100c0f1b(int *param_1);
```

- `param_1`: ponteiro para estrutura/objeto principal (inferência: mesh ou objeto 3D), tratado como array de `int`.

## Retorno
- `void`.

## Passo a passo

1. Aloca um bloco de `0x18` bytes usando a função apontada por `param_1[1]`, passando `param_1`, `1` e `0x18`.
2. Armazena o ponteiro alocado em `param_1[0x69]`.
3. Define o primeiro campo do bloco alocado como `&DAT_100ae0b0` (provável vtable/tipo de superfície).
4. Valida `param_1[10]` (campo de tipo/categoria) contra `param_1[9]` (provável contagem/quantidade):
   - se `param_1[10] == 1`, exige `param_1[9] == 1`;
   - se `param_1[10]` for `2` ou `3`, exige `param_1[9] == 3`;
   - se `param_1[10]` for `4` ou `5`, exige `param_1[9] == 4`;
   - se `param_1[10] <= 0` ou `>= 6`, exige `param_1[9] >= 1`;
   - em caso de falha, define código de erro `10` e chama o manipulador de erro via `*param_1`.
5. Lê `param_1[0xb]` (provável modo/variante) e configura `param_1[0x19]` e o callback `puVar1[1]`:
   - modo `1`: define `param_1[0x19] = 1`; se `param_1[10]` for `1` ou `3`, usa callback `FUN_100c1281`; se `param_1[9] > 1`, zera bytes em posições `+0x30` dos elementos `1..param_1[9]-1` do array base `param_1[0x31]`;
   - modo `2`: define `param_1[0x19] = 3`; conforme `param_1[10]`, usa `FUN_100c10fb`, `FUN_100c12a4` ou segue para o caso comum; pode chamar `FUN_100c104b(param_1)`;
   - modo `4`: define `param_1[0x19] = 4`; se `param_1[10] == 5`, usa `FUN_100c12fd` e chama `FUN_100c104b(param_1)`; se `== 4`, segue para o caso comum;
   - se `param_1[0xb] == param_1[10]`: define `param_1[0x19] = param_1[9]` e usa callback `FUN_100c1209`;
   - caso comum (`LAB_100c0fe3`): define `puVar1[1] = FUN_100c1209`;
   - se nenhum caso válido, define código de erro `27` (`0x1b`) e chama o manipulador de erro.
6. Ao final:
   - se o byte em `param_1 + 0x4a` for zero, define `param_1[0x1a] = param_1[0x19]`;
   - caso contrário, define `param_1[0x1a] = 1`.

## Globais / estruturas (offsets observados)

| Símbolo / offset | Uso |
|---|---|
| `param_1[0]` (`+0x00`) | ponteiro para estrutura de erro/vtable; usado para definir código e chamar manipulador |
| `param_1[1]` (`+0x04`) | ponteiro para alocador/fábrica; chama função em `param_1[1][0]` |
| `param_1[9]` (`+0x24`) | provável contagem/quantidade (inferência) |
| `param_1[10]` (`+0x28`) | provável tipo/categoria (inferência) |
| `param_1[0xb]` (`+0x2c`) | provável modo/variante (inferência) |
| `param_1[0x19]` (`+0x64`) | valor de configuração derivado do modo |
| `param_1[0x1a]` (`+0x68`) | valor final de configuração, possivelmente ajustado por flag |
| byte `param_1 + 0x4a` | flag que força `param_1[0x1a] = 1` |
| `param_1[0x31]` (`+0xc4`) | ponteiro base para array de estruturas de tamanho `0x54` |
| `param_1[0x69]` (`+0x1a4`) | ponteiro para bloco alocado de `0x18` bytes |
| bloco alocado `+0x00` | `&DAT_100ae0b0` (provável tipo/vtable de superfície) |
| bloco alocado `+0x04` | callback selecionado (`puVar1[1]`) |
| array base `+ i*0x54 + 0x30` | byte zerado para elementos `i >= 1` em um caso específico |
| `DAT_100ae0b0` | constante global usada como tipo/vtable do bloco alocado |
| códigos de erro | `10` (`0x0a`) e `27` (`0x1b`) |

## Chamadas importantes

- Alocador/fábrica: `(**(code **)param_1[1])(param_1, 1, 0x18)`
- Manipulador de erro: `(**(code **)*param_1)(param_1)` após definir código em `*param_1 + 0x14`
- `FUN_100c104b(param_1)` em alguns ramos
- Callbacks possíveis em `puVar1[1]`:
  - `FUN_100c1281`
  - `FUN_100c10fb`
  - `FUN_100c12a4`
  - `FUN_100c12fd`
  - `FUN_100c1209`

## Pseudocódigo limpo

```c
void FUN_100c0f1b(int *obj)
{
    SurfaceLike *surf = (SurfaceLike *)((*(code **)obj[1])(obj, 1, 0x18));
    obj[0x69] = (int)surf;

    surf->type_or_vtable = &DAT_100ae0b0;

    /* validação de tipo/categoria x contagem */
    int type = obj[10];
    int count = obj[9];
    int ok = 0;

    if (type == 1) {
        ok = (count == 1);
    } else if (type > 1 && type < 4) {
        ok = (count == 3);
    } else if (type >= 4 && type <= 5) {
        ok = (count == 4);
    } else {
        ok = (count >= 1);
    }

    if (!ok) {
        *(int *)(*obj + 0x14) = 10;
        (*(code *)*obj)(obj);
    }

    /* configuração conforme modo */
    int mode = obj[0xb];

    if (mode == 1) {
        obj[0x19] = 1;
        if (obj[10] == 1 || obj[10] == 3) {
            surf->callback = FUN_100c1281;
            if (obj[9] > 1) {
                int i = 1;
                int off = 0x54;
                do {
                    *(unsigned char *)(off + 0x30 + obj[0x31]) = 0;
                    i++;
                    off += 0x54;
                } while (i < obj[9]);
            }
            goto finish;
        }
    } else if (mode == 2) {
        obj[0x19] = 3;
        if (obj[10] == 3) {
            surf->callback = FUN_100c10fb;
            FUN_100c104b(obj);
            goto finish;
        }
        if (obj[10] == 1) {
            surf->callback = FUN_100c12a4;
            goto finish;
        }
        if (obj[10] == 2) {
            goto common_callback;
        }
    } else if (mode == 4) {
        obj[0x19] = 4;
        if (obj[10] == 5) {
            surf->callback = FUN_100c12fd;
            FUN_100c104b(obj);
            goto finish;
        }
        if (obj[10] == 4) {
            goto common_callback;
        }
    } else if (mode == obj[10]) {
        obj[0x19] = obj[9];
common_callback:
        surf->callback = FUN_100c1209;
        goto finish;
    }

    *(int *)(*obj + 0x14) = 0x1b;
    (*(code *)*obj)(obj);

finish:
    if (*(unsigned char *)((char *)obj + 0x4a) == 0) {
        obj[0x1a] = obj[0x19];
    } else {
        obj[0x1a] = 1;
    }
}
```