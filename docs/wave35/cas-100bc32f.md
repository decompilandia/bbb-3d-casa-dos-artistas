# Relatório de decompilação — `FUN_100bc32f`

## Nome provável
Rotina de atualização de objeto/entidade de cena (inferência). Não há símbolo original disponível.

## Assinatura
```c
void FUN_100bc32f(int *param_1)
```
Recebe um ponteiro para a estrutura principal do objeto (inferência).

## Parâmetros
- `param_1`: ponteiro para o objeto/entidade. É preservado em `piVar3`; ao final é sobrescrito por um valor booleano usado na chamada final.

## Passo a passo
1. Guarda `iVar2 = param_1[0x60]`, ponteiro para uma subestrutura associada.
2. Chama `FUN_100bc1fc(param_1)` e `FUN_100bc4e5(param_1)`.
3. Zera `iVar2 + 0x0c`, chama `FUN_100bc289(param_1)` e armazena o resultado em `iVar2 + 0x10`; zera `iVar2 + 0x14` e `iVar2 + 0x18`.
4. Se a flag em `param_1 + 0x4a` for falsa ou a flag baixa em `param_1[0x10]` for falsa, limpa as flags em `param_1 + 0x58`, `+0x59` e `+0x5a`.
5. Se a flag em `param_1 + 0x4a` for verdadeira:
   - se a flag em `param_1 + 0x41` for verdadeira, define `vtable[5] = 0x2f` e chama `vtable[0](param_1)`;
   - se `param_1[0x19] == 3`, decide flags conforme `param_1[0x1d]` e `param_1[0x14]`;
   - caso contrário, define `param_1 + 0x58 = 1`, limpa `+0x59` e `+0x5a`, e zera `param_1[0x1d]`;
   - se `param_1 + 0x58` for verdadeiro, define `vtable[5] = 0x30` e chama `vtable[0](param_1)`;
   - se `param_1 + 0x5a` ou `param_1 + 0x59` for verdadeiro, define `vtable[5] = 0x30` e chama `vtable[0](param_1)`.
6. Se a flag em `param_1 + 0x41` for falsa:
   - se `iVar2 + 0x10` for falso, chama `FUN_100c0f1b` e `FUN_100c08da`; senão chama `FUN_100c1431`;
   - chama `FUN_100c07a9(param_1, flag em param_1 + 0x5a)`.
7. Chama `FUN_100c060b(param_1)`.
8. Se o byte em `param_1 + 0xc9` for falso:
   - se a flag baixa em `param_1[0x32]` for falsa, chama `FUN_100bf4ef(param_1)`; senão chama `FUN_100bfa7a()`;
   - caso contrário, define `vtable[5] = 1` e chama `vtable[0](param_1)`.
9. Calcula um booleano: verdadeiro se a flag em `param_1[100] + 0x10` for verdadeira ou a flag baixa em `param_1[0x10]` for verdadeira.
10. Chama `FUN_100be3a8(param_1_original, booleano)`.
11. Se a flag em `param_1 + 0x41` for falsa, chama `FUN_100bdd8f(param_1_original, 0)`.
12. Chama a função em `param_1_original[1]` no offset `+0x18`.
13. Chama a função em `param_1_original[100]` no offset `+0x08`.
14. Se `param_1_original[2] != 0`, a flag baixa em `param_1_original[0x10]` for falsa e a flag em `param_1_original[100] + 0x10` for verdadeira:
    - calcula `iVar5 = param_1_original[9]`, ajustando para `iVar5 * 3 + 2` se a flag baixa em `param_1_original[0x32]` for verdadeira;
    - preenche a estrutura em `param_1_original[2]`: `+0x04 = 0`, `+0x08 = param_1_original[0x47] * iVar5`, `+0x0c = 0`, `+0x10 = (flag em param_1 + 0x5a != 0) + 2`;
    - incrementa `iVar2 + 0x0c`.

## Globais/estruturas (offsets)
Objeto principal (`param_1`, `int *`):
- `+0x00`: ponteiro de vtable/funções.
- `+0x04`: ponteiro para componente/objeto secundário.
- `+0x08`: ponteiro para estrutura de saída/render (inferência).
- `+0x24` (`[9]`): inteiro base para cálculo.
- `+0x40` (`[0x10]`): flag baixa usada em várias condições.
- `+0x41`: flag de byte.
- `+0x4a`: flag de byte.
- `+0x50` (`[0x14]`): flag baixa.
- `+0x58` (`param_1 + 0x16`): flag de byte.
- `+0x59`: flag de byte.
- `+0x5a`: flag de byte.
- `+0x64` (`[0x19]`): inteiro de estado, comparado com `3`.
- `+0x74` (`[0x1d]`): inteiro/flag de estado.
- `+0xc8` (`[0x32]`): flag baixa.
- `+0xc9`: flag de byte.
- `+0x11c` (`[0x47]`): inteiro multiplicador.
- `+0x180` (`[0x60]`): ponteiro para subestrutura `iVar2`.
- `+0x190` (`[100]`): ponteiro para componente com flag em `+0x10`.

Subestrutura `iVar2` (`param_1[0x60]`):
- `+0x0c`: inteiro contador/estado.
- `+0x10`: byte/bool resultante de `FUN_100bc289`.
- `+0x14`: inteiro, zerado.
- `+0x18`: inteiro, zerado.

Estrutura em `param_1[2]`:
- `+0x04`: inteiro, zerado.
- `+0x08`: inteiro, `param_1[0x47] * iVar5`.
- `+0x0c`: inteiro, zerado.
- `+0x10`: inteiro, `(flag +0x5a != 0) + 2`.

## Chamadas importantes
- `FUN_100bc1fc(param_1)`
- `FUN_100bc4e5(param_1)`
- `FUN_100bc289(param_1)`
- Chamadas virtuais via `*param_1` com valores `0x2f`, `0x30` e `1`
- `FUN_100c0f1b(param_1)`
- `FUN_100c08da(param_1)`
- `FUN_100c1431()`
- `FUN_100c07a9(param_1, flag +0x5a)`
- `FUN_100c060b(param_1)`
- `FUN_100bf4ef(param_1)`
- `FUN_100bfa7a()`
- `FUN_100be3a8(param_1_original, booleano)`
- `FUN_100bdd8f(param_1_original, 0)`
- Chamada virtual em `param_1[1] + 0x18`
- Chamada virtual em `param_1[100] + 0x08`

## Pseudocódigo limpo
```c
void FUN_100bc32f(int *param_1)
{
    int *e = param_1;
    int *aux = (int *)e[0x60];

    FUN_100bc1fc(e);
    FUN_100bc4e5(e);

    aux[3] = 0;                 /* +0x0c */
    unsigned char r = FUN_100bc289(e);
    ((unsigned char *)aux)[0x10] = r; /* +0x10 */
    aux[5] = 0;                 /* +0x14 */
    aux[6] = 0;                 /* +0x18 */

    if (!*((unsigned char *)e + 0x4a) || !*(unsigned char *)&e[0x10]) {
        *((unsigned char *)e + 0x58) = 0;
        *((unsigned char *)e + 0x59) = 0;
        *((unsigned char *)e + 0x5a) = 0;
    }

    if (*((unsigned char *)e + 0x4a)) {
        if (*((unsigned char *)e + 0x41)) {
            ((int *)*e)[5] = 0x2f;
            ((void (*)(int *))(*e)[0])(e);
        }

        if (e[0x19] == 3) {
            if (e[0x1d] == 0) {
                if (!*(unsigned char *)&e[0x14])
                    *((unsigned char *)e + 0x58) = 1;
                else
                    *((unsigned char *)e + 0x5a) = 1;
            } else {
                *((unsigned char *)e + 0x59) = 1;
            }
        } else {
            *((unsigned char *)e + 0x58) = 1;
            *((unsigned char *)e + 0x59) = 0;
            *((unsigned char *)e + 0x5a) = 0;
            e[0x1d] = 0;
        }

        if (*((unsigned char *)e + 0x58)) {
            ((int *)*e)[5] = 0x30;
            ((void (*)(int *))(*e)[0])(e);
        }
        if (*((unsigned char *)e + 0x5a) || *((unsigned char *)e + 0x59)) {
            ((int *)*e)[5] = 0x30;
            ((void (*)(int *))(*e)[0])(e);
        }
    }

    if (!*((unsigned char *)e + 0x41)) {
        if (!*((unsigned char *)aux + 0x10)) {
            FUN_100c0f1b(e);
            FUN_100c08da(e);
        } else {
            FUN_100c1431();
        }
        FUN_100c07a9(e, *((unsigned char *)e + 0x5a));
    }

    FUN_100c060b(e);

    if (!*((unsigned char *)e + 0xc9)) {
        if (!*(unsigned char *)&e[0x32])
            FUN_100bf4ef(e);
        else
            FUN_100bfa7a();
    } else {
        ((int *)*e)[5] = 1;
        ((void (*)(int *))(*e)[0])(e);
    }

    int flag = 0;
    if (*((unsigned char *)e[100] + 0x10) || *(unsigned char *)&e[0x10])
        flag = 1;

    FUN_100be3a8(e, flag);

    if (!*((unsigned char *)e + 0x41))
        FUN_100bdd8f(e, 0);

    ((void (*)(int *))(((int *)e[1])[6]))(e);   /* +0x18 */
    ((void (*)(int *))(((int *)e[100])[2]))(e); /* +0x08 */

    if (e[2] != 0 && !*(unsigned char *)&e[0x10] && *((unsigned char *)e[100] + 0x10)) {
        int iVar5 = e[9];
        if (*(unsigned char *)&e[0x32])
            iVar5 = iVar5 * 3 + 2;

        int *s = (int *)e[2];
        s[1] = 0;                      /* +0x04 */
        s[2] = e[0x47] * iVar5;       /* +0x08 */
        s[3] = 0;                      /* +0x0c */
        s[4] = (*((unsigned char *)e + 0x5a) != 0) + 2; /* +0x10 */

        aux[3]++;                      /* iVar2 + 0x0c */
    }
}
```