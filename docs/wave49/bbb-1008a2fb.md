# Relatório de função (inferência)

## Nome provável
`SetEntityVisible` / alternância de visibilidade de entidade (inferência). A função aplica um flag booleano a uma entidade ou a todas as entidades quando `param_1 == -3`.

## Assinatura observada
```c
uint FUN_1008a2fb(int param_1, undefined4 param_2)
```

## Parâmetros
- `param_1`: índice/handle de entidade, ou `-3` para processar todas as entidades (inferência).
- `param_2`: valor tratado como booleano via `(char)param_2`; controla o bit `0x10` do campo de flags (inferência: visível/oculto).

## Retorno
- `0` ou `1` (resultado de `uStack_8 >> 0x18`), dependendo se a última entidade processada foi válida (inferência).

## Passo a passo
1. Inicializa `uStack_8 = 0`.
2. Chama `FUN_1008f084()` e compara com `*(int *)(PTR_DAT_100e885c + 0x1c)`.
3. Se forem iguais, define `DAT_100feaf4 = 0`.
4. Se `PTR_DAT_100e885c[0x20] == '\0'`, define `DAT_100feaf4 = 2`, mantém `uStack_8 = 0` e retorna `0`.
5. Caso contrário:
   - Se `param_1 == -3`, obtém a quantidade em `*(int *)(PTR_DAT_100e885c + 0xabc)`, define `param_1 = 0`.
   - Caso contrário, define limite `iVar3 = param_1 + 1`.
   - Itera `param_1` de `0`/valor inicial até `iVar3 - 1`.
   - Para cada índice, chama `FUN_10089832(param_1)` para obter ponteiro de objeto.
   - Se o objeto for `0`, define `uStack_8 = 0`.
   - Se válido:
     - Chama o ponteiro de função em `obj + 0x174`, passando `obj` e `param_2`.
     - Define `uStack_8 = 0x1000000`.
     - Ajusta o bit `0x10` de `obj + 0x34` conforme `(char)param_2`.
     - Se existir objeto secundário em `obj + 0x5c`:
       - Chama o mesmo ponteiro de função em `secundario + 0x174`.
       - Ajusta o bit `0x10` de `secundario + 0x34`.
   - Ao final, retorna `uStack_8 >> 0x18`.

## Globais / estruturas (offsets observados)
- `PTR_DAT_100e885c`: ponteiro global para estrutura/contexto 3D (inferência).
  - `+0x1c`: `int`, comparado com retorno de `FUN_1008f084()` (inferência: contexto/câmera ativa).
  - `+0x20`: `char`, flag de habilitação do processamento (inferência).
  - `+0xabc`: `int`, quantidade de entidades quando `param_1 == -3` (inferência).
- `DAT_100feaf4`: global de status/erro, recebe `0` ou `2` (inferência).
- Objeto retornado por `FUN_10089832`:
  - `+0x34`: `uint` flags; bit `0x10` é ligado/desligado.
  - `+0x5c`: ponteiro para objeto secundário/filho, pode ser `0`.
  - `+0x174`: ponteiro de função chamado com `(objeto, param_2)`.

## Chamadas importantes
- `FUN_1008f084()`: retorna `int`, usado para comparação com campo global `+0x1c`.
- `FUN_10089832(int)`: retorna ponteiro de objeto/entidade por índice ou `0`.
- Ponteiro de função em `obj + 0x174`: aplicado ao objeto principal e, se existir, ao secundário.

## Pseudocódigo limpo
```c
uint SetEntityVisible(int entityOrIndex, undefined4 visibleFlag)
{
    uint result = 0;
    int active = FUN_1008f084();

    if (*(int *)(g_context + 0x1c) == active) {
        g_status = 0;
    }

    if (g_context[0x20] == '\0') {
        g_status = 2;
        return 0;
    }

    int end;
    if (entityOrIndex == -3) {
        end = *(int *)(g_context + 0xabc);
        entityOrIndex = 0;
    } else {
        end = entityOrIndex + 1;
    }

    for (int i = entityOrIndex; i < end; i++) {
        void *obj = FUN_10089832(i);

        if (obj == NULL) {
            result = 0;
        } else {
            ((void (*)(void *, undefined4))(*(void **)(obj + 0x174)))(obj, visibleFlag);
            result = 0x1000000;

            if ((char)visibleFlag == '\0') {
                *(uint *)(obj + 0x34) &= ~0x10;
            } else {
                *(uint *)(obj + 0x34) |= 0x10;
            }

            void *child = *(void **)(obj + 0x5c);
            if (child != NULL) {
                ((void (*)(void *, undefined4))(*(void **)(child + 0x174)))(child, visibleFlag);

                if ((char)visibleFlag == '\0') {
                    *(uint *)(child + 0x34) &= ~0x10;
                } else {
                    *(uint *)(child + 0x34) |= 0x10;
                }
            }
        }
    }

    return result >> 0x18;
}
```