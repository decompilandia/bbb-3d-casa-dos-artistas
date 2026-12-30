# Relatório de reversão – `FUN_100a8fee`

## Nome provável

`bbCreateTexture` / `CreateTextureInternal` **(inferência)**: cria uma textura, registra-a na tabela global de texturas e retorna um handle (`uVar3`), ou `0xFFFFFFFF` em caso de falha.

## Assinatura observada

```c
uint FUN_100a8fee(undefined4 param_1, uint param_2, uint param_3, uint param_4)
```

### Parâmetros (inferências)

- `param_1`: entrada principal para a factory de textura; provavelmente largura, descritor ou nome base **(inferência)**.
- `param_2`: máscara de flags de criação/usuário.
- `param_3`: seletor de variante/níveis, aceita apenas `0x10`, `0x20`, `0x30`, `0x40`.
- `param_4`: máscara auxiliar/capacidades, usada no teste do bit `0x80`.

## Passo a passo

1. Calcula estado inicial:
   - `local_20 = 12`
   - `local_1c = 0`
   - `local_5 = 0` se `param_2 & 0x80 == 0`, senão `0x10`.
   - `local_18 = !(param_2 & 0x80)`.
2. Se `param_2 & 0x8000 == 0` e (`param_2 & 0x4000 != 0` ou `DAT_101336ac != 0x8000`), então `local_5 |= 0x80`.
3. Converte `param_2 & 3` em `local_10`:
   - `0 -> 0x80000000`
   - `1 -> 0x40000000`
   - `2 -> 0xC0000000`
   - outro valor: erro `0xFFFFFFFF`.
4. Converte `param_3` em `local_14`:
   - `0x10 -> 0`
   - `0x20 -> 1`
   - `0x30 -> 2`
   - `0x40 -> 3`
   - outro valor: erro `0xFFFFFFFF`.
5. Converte `param_2 & 0x700` em `local_c` (índice/formato), com mapeamento:
   - `0` ou `0x400 -> 3`
   - `0x100 -> 4`
   - `0x200` ou `0x600 -> 5`
   - `0x300 -> 2`
   - `0x500` ou `0x700 -> 1`
   - inválido: erro `0xFFFFFFFF`.
6. Calcula `uVar2` inicial `0x80`.
   - Se `param_2 & 0x100` e `(~DAT_101333c8 & param_4 & 0x80) == 0`, então `uVar2 = 1`.
   - Se `param_2 & 0x40`: `uVar2 |= 0x04000000` e ajusta `local_10`.
   - Se `param_2 & 0x1000`: `uVar2 |= 0x100`.
   - Se `param_2 & 0x20`: `uVar2 |= 0x08000000`.
   - Senão, se `param_2 & 0x10`: `uVar2 |= 0x10000000`.
7. Aloca handle: `uVar3 = FUN_100a895b()`. Se `-1`, retorna erro.
8. Chama factory: `iVar5 = DAT_10100224(param_1, local_10, local_14, &local_20, local_c, uVar2, 0)`.
9. Se `iVar5 == -1`, trata erro e retorna `-1`.
10. Obtém tipo/recurso: `iVar7 = DAT_101001ac(iVar5)`.
    - Se `0`: libera `iVar5` com `DAT_101000e8`, obtém erro via `DAT_10100188`, registra com `FUN_1009dcaa`, retorna `-1`.
    - Se `2`: `local_5 |= 0x40`.
    - Se `3`: `local_5 |= 0x08`.
11. Associa handle ao recurso criado: `FUN_100a8a7e(uVar3, iVar5)`.
12. Calcula índice na tabela global:
    - `iVar5 = (uVar3 & 0x1F) * 0x24`
    - bloco = `DAT_1016a4a0[uVar3 >> 5]`
    - `param_1._3_1_ = local_5 & 0x48`
    - `bloco[4 + iVar5] = local_5 | 1`
13. Se `(local_5 & 0x48) == 0`, `(local_5 & 0x80) != 0` e `param_2 & 2`:
    - Tenta operação adicional `local_14 = FUN_100a402a(uVar3, 0xFFFFFFFF, 2)`.
    - Se `-1`: verifica `FUN_1009dd26()`; se erro `0x83`, segue para sucesso.
    - Caso contrário, ajusta `param_3 &= 0xFFFFFF`, chama `FUN_100a4d3a(uVar3, &param_3 + 3, 1)`.
    - Se a sequência falhar, chama `FUN_100a38da(uVar3)` e retorna `-1`.
    - Se tudo ok, vai para sucesso.
14. Em sucesso:
    - `uVar2 = uVar3`.
    - Se `param_1._3_1_ == 0` e `param_2 & 8`, seta `bloco[4 + iVar5] |= 0x20`.
15. Chama `FUN_100a8c1a(uVar3)` e retorna `uVar2`.

## Globais / estruturas (inferências)

- `DAT_101336ac`: estado global comparado com `0x8000`; provável modo/dispositivo atual.
- `DAT_101333c8`: máscara de capacidades usada com `param_4`.
- `DAT_10100224`: ponteiro de função para criação de textura/recurso.
- `DAT_101001ac`: ponteiro de função para obter tipo do recurso criado.
- `DAT_101000e8`: ponteiro de função para liberar recurso.
- `DAT_10100188`: ponteiro de função para obter erro atual.
- `DAT_1016a4a0`: array de ponteiros para blocos de descritores de textura.
  - Cada bloco contém 32 entradas.
  - Cada entrada tem tamanho `0x24` bytes.
  - Byte no offset `+4` da entrada armazena flags/status da textura.
- `param_1._3_1_`: quarto byte de `param_1`, usado como cache temporário de `local_5 & 0x48`.

## Chamadas importantes

- `FUN_100a895b()`: aloca handle de textura.
- `FUN_100a8a7e(handle, recurso)`: associa recurso D3D/driver ao handle.
- `FUN_100a8c1a(handle)`: finalização/decremento/liberação de lock.
- `FUN_100a402a(handle, ...)`: lock/leitura de textura.
- `FUN_100a4d3a(handle, ptr, 1)`: operação sobre pixels/bytes da textura.
- `FUN_100a9f2a(handle, local_14)`: operação auxiliar de textura.
- `FUN_100a38da(handle)`: libera textura em caso de falha.
- `FUN_1009dd1d()`, `FUN_1009dd26()`: acesso a errno/erro atual.
- `FUN_1009dcaa(...)`: registro de erro.

## Pseudocódigo limpo

```c
uint CreateTextureInternal(void *param_1, uint flags, uint param_3, uint param_4)
{
    byte local_5;
    uint local_10;
    int local_14;
    int local_c;
    uint uVar2;
    uint handle;
    int resource;
    int type;

    uint local_20 = 12;
    uint local_1c = 0;

    local_5 = (flags & 0x80) ? 0x10 : 0;

    if ((flags & 0x8000) == 0 &&
        ((flags & 0x4000) != 0 || DAT_101336ac != 0x8000)) {
        local_5 |= 0x80;
    }

    switch (flags & 3) {
        case 0: local_10 = 0x80000000; break;
        case 1: local_10 = 0x40000000; break;
        case 2: local_10 = 0xC0000000; break;
        default: return 0xFFFFFFFF;
    }

    switch (param_3) {
        case 0x10: local_14 = 0; break;
        case 0x20: local_14 = 1; break;
        case 0x30: local_14 = 2; break;
        case 0x40: local_14 = 3; break;
        default: return 0xFFFFFFFF;
    }

    switch (flags & 0x700) {
        case 0:
        case 0x400: local_c = 3; break;
        case 0x100: local_c = 4; break;
        case 0x200:
        case 0x600: local_c = 5; break;
        case 0x300: local_c = 2; break;
        case 0x500:
        case 0x700: local_c = 1; break;
        default: return 0xFFFFFFFF;
    }

    uVar2 = 0x80;
    if ((flags & 0x100) &&
        ((~DAT_101333c8 & param_4 & 0x80) == 0)) {
        uVar2 = 1;
    }

    if (flags & 0x40) {
        uVar2 |= 0x04000000;
        local_10 = (local_10 & 0xFF000000) | 0x00010000;
    }

    if (flags & 0x1000) uVar2 |= 0x100;
    if (flags & 0x20) uVar2 |= 0x08000000;
    else if (flags & 0x10) uVar2 |= 0x10000000;

    handle = FUN_100a895b();
    if (handle == 0xFFFFFFFF) return 0xFFFFFFFF;

    resource = DAT_10100224(param_1, local_10, local_14, &local_20, local_c, uVar2, 0);
    if (resource == -1) return 0xFFFFFFFF;

    type = DAT_101001ac(resource);
    if (type == 0) {
        DAT_101000e8(resource);
        FUN_1009dcaa(DAT_10100188());
        FUN_100a8c1a(handle);
        return 0xFFFFFFFF;
    }

    if (type == 2) local_5 |= 0x40;
    if (type == 3) local_5 |= 0x08;

    FUN_100a8a7e(handle, resource);

    int index = (handle & 0x1F) * 0x24;
    void *block = DAT_1016a4a0[handle >> 5];
    param_1_byte3 = local_5 & 0x48;
    ((byte *)block)[4 + index] = local_5 | 1;

    if (((local_5 & 0x48) == 0) &&
        ((local_5 & 0x80) != 0) &&
        (flags & 2)) {

        int lock = FUN_100a402a(handle, 0xFFFFFFFF, 2);
        if (lock == -1) {
            int *err = FUN_1009dd26();
            if (*err != 0x83) {
                FUN_100a38da(handle);
                FUN_100a8c1a(handle);
                return 0xFFFFFFFF;
            }
        } else {
            param_3 &= 0xFFFFFF;
            int ok = FUN_100a4d3a(handle, (char *)&param_3 + 3, 1);
            if (!((ok != 0) ||
                  (((char)param_3) != 0x1A) ||
                  (FUN_100a9f2a(handle, local_14) != -1)) ||
                (FUN_100a402a(handle, 0, 0) == -1)) {

                FUN_100a38da(handle);
                FUN_100a8c1a(handle);
                return 0xFFFFFFFF;
            }
        }
    }

    uVar2 = handle;
    if (param_1_byte3 == 0 && (flags & 8)) {
        ((byte *)block)[4 + index] |= 0x20;
    }

    FUN_100a8c1a(handle);
    return uVar2;
}
```