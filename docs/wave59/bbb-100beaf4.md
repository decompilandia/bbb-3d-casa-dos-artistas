# Relatório de tradução — `FUN_100beaf4`

## Nome provável (inferência)
`FUN_100beaf4` parece ser uma rotina de **validação + reinicialização de uma estrutura/objeto de 0x1B0 bytes**. O nome exato não pode ser determinado apenas pelo decompilado.

## Assinatura
```c
void FUN_100beaf4(int *param_1, int param_2, int param_3)
```

## Parâmetros
- `param_1`: ponteiro para a estrutura/objeto principal, com tamanho esperado de `0x1B0` bytes.
- `param_2`: valor validado contra `0x3E` (62). Se diferente, dispara a rotina de erro indireta.
- `param_3`: valor validado contra `0x1B0` (432). Se diferente, dispara a rotina de erro indireta.

## Passo a passo
1. Zera o campo no offset `0x04` (`param_1[1] = 0`).
2. Verifica se `param_2 == 0x3E`. Se não for:
   - escreve `0x0C` no offset `*param_1 + 0x14`;
   - escreve `0x3E` no offset `*param_1 + 0x18`;
   - escreve `param_2` no offset `*param_1 + 0x1C`;
   - chama a função apontada por `*param_1`, passando `param_1`.
3. Verifica se `param_3 == 0x1B0`. Se não for:
   - escreve `0x15` no offset `*param_1 + 0x14`;
   - escreve `0x1B0` no offset `*param_1 + 0x18`;
   - escreve `param_3` no offset `*param_1 + 0x1C`;
   - chama a função apontada por `*param_1`, passando `param_1`.
4. Preserva:
   - o ponteiro/campo no offset `0x00` (`*param_1`);
   - o campo no offset `0x0C` (`param_1[3]`).
5. Zera toda a estrutura com `_memset(param_1, 0, 0x1B0)`.
6. Restaura os dois campos preservados nos offsets `0x00` e `0x0C`.
7. Define o byte no offset `0x10` como `1`.
8. Chama `FUN_100c294c(param_1)`.
9. Zera explicitamente vários campos:
   - offset `0x08` (`param_1[2]`);
   - offset `0x18` (`param_1[6]`);
   - offsets `0x90`, `0x94`, `0x98`, `0x9C` (`param_1[0x24]` a `param_1[0x27]`);
   - pares de offsets `0xA0/0xB0`, `0xA4/0xB4`, `0xA8/0xB8`, `0xAC/0xBC`;
   - offset `0x10C` (`param_1[0x43]`).
10. Chama `FUN_100bd646(param_1)`.
11. Chama `FUN_100c2413(param_1)`.
12. Define o campo no offset `0x14` (`param_1[5]`) como `200`.

## Globais / estrutura (offsets observados)
Estrutura apontada por `param_1`, tamanho `0x1B0` bytes:

| Offset | Índice int | Uso observado |
|---:|---:|---|
| `0x00` | `[0]` | Preservado; também usado como ponteiro para rotina de erro/indireção |
| `0x04` | `[1]` | Zerado |
| `0x08` | `[2]` | Zerado |
| `0x0C` | `[3]` | Preservado |
| `0x10` | byte em `[4]` | Definido como `1` |
| `0x14` | `[5]` | Definido como `200` |
| `0x18` | `[6]` | Zerado |
| `0x90` | `[0x24]` | Zerado |
| `0x94` | `[0x25]` | Zerado |
| `0x98` | `[0x26]` | Zerado |
| `0x9C` | `[0x27]` | Zerado |
| `0xA0` | `[0x28]` | Zerado |
| `0xA4` | `[0x29]` | Zerado |
| `0xA8` | `[0x2A]` | Zerado |
| `0xAC` | `[0x2B]` | Zerado |
| `0xB0` | `[0x2C]` | Zerado |
| `0xB4` | `[0x2D]` | Zerado |
| `0xB8` | `[0x2E]` | Zerado |
| `0xBC` | `[0x2F]` | Zerado |
| `0x10C` | `[0x43]` | Zerado |

Tamanho total da estrutura: `0x1B0` bytes.

## Chamadas importantes
- `_memset(param_1, 0, 0x1B0)`
- Chamada indireta: `(**(code **)*param_1)(param_1)` (usada como rotina de erro/validação)
- `FUN_100c294c(param_1)`
- `FUN_100bd646(param_1)`
- `FUN_100c2413(param_1)`

## Pseudocódigo limpo
```c
void FUN_100beaf4(int *obj, int expected_a, int expected_b)
{
    obj[1] = 0;

    if (expected_a != 0x3E) {
        ((int *)(*obj))[0x14 / 4] = 0x0C;   // offset 0x14
        ((int *)(*obj))[0x18 / 4] = 0x3E;   // offset 0x18
        ((int *)(*obj))[0x1C / 4] = expected_a; // offset 0x1C
        (*(void (*)(int *))(*obj))(obj);
    }

    if (expected_b != 0x1B0) {
        ((int *)(*obj))[0x14 / 4] = 0x15;   // offset 0x14
        ((int *)(*obj))[0x18 / 4] = 0x1B0;  // offset 0x18
        ((int *)(*obj))[0x1C / 4] = expected_b; // offset 0x1C
        (*(void (*)(int *))(*obj))(obj);
    }

    {
        int saved_vtable_or_first = obj[0];
        int saved_field_0c = obj[3];

        memset(obj, 0, 0x1B0);

        obj[0] = saved_vtable_or_first;
        obj[3] = saved_field_0c;
    }

    ((unsigned char *)obj)[0x10] = 1;

    FUN_100c294c(obj);

    obj[2] = 0;
    obj[6] = 0;
    obj[0x24] = 0;
    obj[0x25] = 0;
    obj[0x26] = 0;
    obj[0x27] = 0;

    for (int i = 0; i < 4; i++) {
        obj[0x28 + i] = 0;   // offsets 0xA0..0xAC
        obj[0x2C + i] = 0;   // offsets 0xB0..0xBC
    }

    obj[0x43] = 0;

    FUN_100bd646(obj);
    FUN_100c2413(obj);

    obj[5] = 200;
}
```