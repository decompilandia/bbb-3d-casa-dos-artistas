# Relatório de `FUN_10008cbc`

## Nome provável
`EntityInView` / teste de visibilidade de entidade ou malha (inferência). A função retorna `undefined1`, interpretado como booleano, e calcula 8 pontos de canto em um ramo e 1 ponto no ramo alternativo antes de chamar rotinas de teste/desenho.

## Assinatura observada
```c
undefined1 FUN_10008cbc(int *param_1, undefined4 param_2)
```

- `param_1`: ponteiro para objeto com vtable; provavelmente entidade/malha (inferência).
- `param_2`: contexto/câmera/parâmetro auxiliar, tipo não determinado pelo decompilado.
- Retorno: `undefined1`, provavelmente `bool`.

## Passo a passo

1. Se `DAT_100fa7ec != 0`, executa atualização/depuração:
   - `FUN_10007604(param_1)`
   - `FUN_100084b4(param_2)`

2. Obtém um objeto via método virtual no offset `0x14` de `param_1`:
   - `piVar2 = param_1->vtable[0x14]()`.

3. Se `piVar2 != NULL` e `piVar2->vtable[0x48]()` retornar valor não zero:
   - Chama `FUN_10042fe0()`.
   - `uVar4 = FUN_100449f0()`.
   - `FUN_100449f0(uVar4)`.
   - `FUN_100087b3()`.
   - Copia 12 words (48 bytes) de `FUN_10008f17(uVar4)` para `local_4c`.
   - Calcula 8 vetores de 12 bytes:
     - `local_b8`, `local_ac`, `local_a0`, `local_94`, `local_88` via sequência com `FUN_10008edc`, `FUN_10007bda`, `FUN_10008eb9`.
     - `local_7c`, `local_70`, `local_64` via `FUN_10008942`.
   - Chama `FUN_1004fdf0(local_b8, 8)`.
   - Retorna `FUN_10050420(local_b8, 8)`.

4. Caso contrário, ramo alternativo:
   - `uVar4 = FUN_10045f30()`.
   - `FUN_100449f0(local_58, uVar4)`.
   - `FUN_100087b3()`.
   - `FUN_10008942(local_58, uVar4)`.
   - Chama `FUN_1004fdf0(local_58, 1)`.
   - Retorna `FUN_10050420(local_58, 1)`.

## Globais e estruturas

- `DAT_100fa7ec`: flag global de depuração/atualização (inferência).
- `param_1` é tratado como objeto com vtable:
  - offset `0x14`: método que retorna ponteiro para outro objeto.
- Objeto retornado por `0x14` também tem vtable:
  - offset `0x48`: método que retorna int/bool de validade.
- Buffers locais de 12 bytes, provavelmente vetores de 3 floats/ints:
  - `local_b8`, `local_ac`, `local_a0`, `local_94`, `local_88`, `local_7c`, `local_70`, `local_64`
  - `local_28`, `local_1c`, `local_10`
  - `local_58`
- `local_4c`: declarado como `undefined4[9]`, mas o loop copia 12 words; portanto o uso real parece ser 48 bytes (inferência de layout de pilha).

## Chamadas importantes

- `FUN_10007604(param_1)`
- `FUN_100084b4(param_2)`
- Método virtual em `*param_1 + 0x14`
- Método virtual em `*piVar2 + 0x48`
- `FUN_10042fe0()`
- `FUN_100449f0()`
- `FUN_100087b3()`
- `FUN_10008f17(uVar4)`
- `FUN_10008edc(buffer, índice)`
- `FUN_10007bda(dest, src)`
- `FUN_10008eb9(dest, src)`
- `FUN_10008942(dest, src)`
- `FUN_10045f30()`
- `FUN_1004fdf0(buffer, quantidade)`
- `FUN_10050420(buffer, quantidade)`

## Pseudocódigo limpo

```c
bool FUN_10008cbc(void *entity, undefined4 aux)
{
    if (DAT_100fa7ec != 0) {
        FUN_10007604(entity);
        FUN_100084b4(aux);
    }

    obj = entity->vtable[0x14 / sizeof(void *)]();

    if (obj != NULL && obj->vtable[0x48 / sizeof(void *)]() != 0) {
        FUN_10042fe0();

        uVar4 = FUN_100449f0();
        FUN_100449f0(uVar4);
        FUN_100087b3();

        src = FUN_10008f17(uVar4);
        memcpy(local_4c, src, 12 * sizeof(uint32_t));

        uVar4 = FUN_10008edc(local_1c, 0);
        FUN_10007bda(local_10, uVar4);
        FUN_10008eb9(local_b8, local_28);

        uVar4 = FUN_10008edc(local_10, 1);
        FUN_10007bda(local_1c, uVar4);
        FUN_10008eb9(local_ac, local_28);

        uVar4 = FUN_10008edc(local_10, 2);
        FUN_10007bda(local_1c, uVar4);
        FUN_10008eb9(local_a0, local_28);

        uVar4 = FUN_10008edc(local_10, 3);
        FUN_10007bda(local_1c, uVar4);
        FUN_10008eb9(local_94, local_28);

        uVar4 = FUN_10008edc(local_10, 4);
        FUN_10007bda(local_1c, uVar4);
        FUN_10008eb9(local_88, local_28);

        uVar4 = FUN_10008edc(local_10, 5);
        FUN_10008942(local_7c, uVar4);

        uVar4 = FUN_10008edc(local_10, 6);
        FUN_10008942(local_70, uVar4);

        uVar4 = FUN_10008edc(local_10, 7);
        FUN_10008942(local_64, uVar4);

        FUN_1004fdf0(local_b8, 8);
        return FUN_10050420(local_b8, 8);
    }

    uVar4 = FUN_10045f30();
    FUN_100449f0(local_58, uVar4);
    FUN_100087b3();
    FUN_10008942(local_58, uVar4);

    FUN_1004fdf0(local_58, 1);
    return FUN_10050420(local_58, 1);
}
```