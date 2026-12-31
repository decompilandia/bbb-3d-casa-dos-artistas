# Relatório de tradução — `FUN_100e03bb`

## Nome provável (inferência)
Processador de comandos/mensagens associado a um objeto/estado (`param_1` + `param_2`), usando um buffer de comando em `param_3`. O nome exato não é recuperável do decompilado; a função parece aplicar efeitos de comandos numerados, com comportamento diferente conforme `param_4`.

## Assinatura observada
```c
void FUN_100e03bb(int param_1, int param_2, char *param_3, char param_4);
```

## Parâmetros
- `param_1`: ponteiro para objeto/entidade principal (inferência).
- `param_2`: ponteiro para estrutura de estado associada ao objeto (inferência).
- `param_3`: ponteiro para buffer de comando; `param_3[0]` e `param_3[2]` são usados.
- `param_4`: flag de modo de aplicação (inferência): quando não-zero, alguns blocos são aplicados imediatamente; quando zero, outros blocos condicionais são aplicados.

## Variáveis locais relevantes
- `cVar2 = param_3[2]`: byte de comando.
- `bVar5 = cVar2 - 1`: código zero-based usado nas faixas.
- `iVar3 = *(int *)(param_2 + 0x10)`: ponteiro para subestrutura vinculada ao estado.
- `cVar4 = cVar2 + '>'` (i.e. `cVar2 + 62`): valor auxiliar no bloco de comandos `0xc1..0xca`.

## Passo a passo
1. Lê o comando em `param_3[2]` e obtém a subestrutura em `param_2 + 0x10`.
2. Calcula `bVar5 = comando - 1`.
3. Se `param_4 != 0`, aplica blocos imediatos:
   - Comandos `1..65` (`bVar5 < 0x41`): define `param_2+0x2c` diretamente.
   - Comandos `66..75` (`0x41 <= bVar5 < 0x4b`): soma um delta armazenado em `param_2+0x7b` a `param_2+0x2c`, com clamp superior em `0x40`.
   - Comandos `76..85` (`0x4a < bVar5 < 0x55`): subtrai delta de `param_2+0x2c`, com clamp inferior em `0`.
   - Comandos `129..193` (`0x7f < bVar5 < 0xc1`): define `param_2+0x30` e `iVar3+0x2c` para `bVar5 - 0x80`, e seta bit `0x04` em `iVar3+0x20`.
4. Aplica blocos de ajuste de `param_2+0x2c`:
   - Comandos `86..95` (`0x54 < bVar5 < 0x5f`): atualiza delta em `param_2+0x7b`; se `param_4 == 0`, soma delta e clampa em `0x40`.
   - Comandos `96..105` (`0x5e < bVar5 < 0x69`): atualiza delta; se `param_4 == 0`, subtrai delta e clampa em `0`.
5. Aplica blocos de ajuste em `iVar3+0x24`:
   - Comandos `106..115` (`0x68 < bVar5 < 0x73`): atualiza `param_2+0x40` e soma `param_2+0x40 * 0x10` a `iVar3+0x24`.
   - Comandos `116..125` (`0x72 < bVar5 < 0x7d`): atualiza `param_2+0x40` e subtrai `param_2+0x40 * 0x10` de `iVar3+0x24`; seta flags em `iVar3+0x20` conforme sinal do resultado.
6. Bloco de comandos `194..203` (`0xc0 < bVar5 < 0xcb`):
   - Se `param_1+0x5d0 == 0`: aplica valor derivado em `param_2+0x40` ou `param_2+0x50`, copia `param_2+0x24` para `param_2+0x4c`, e zera `param_2+0x51` se `*param_3 != 0`.
   - Caso contrário, chama `FUN_100dfc89(param_1, param_2)`.
7. Bloco de comandos `204..213` (`0xca < bVar5 < 0xd5`):
   - Se `param_1+0x5d0 == 0`: atualiza `param_2+0x54` e `param_2+0x55`; se `iVar3+0x1f != 0`, retorna; senão usa `param_1+0x5c8 & 0x10`.
   - Caso contrário, usa `iVar3+0x1f`.
   - Se o valor resultante for zero: chama `FUN_100dfd97()` se `param_2+0x55 == 0x15`, senão `FUN_100dfcfe(param_1, param_2)`.

## Offsets e estruturas observadas

### `param_1` (objeto/entidade, inferência)
- `+0x5c8`: byte de flags; bits `0x20` e `0x10` são testados.
- `+0x5d0`: int; usado como seletor de modo/estado.

### `param_2` (estado, inferência)
- `+0x10`: ponteiro para subestrutura `iVar3`.
- `+0x24`: int; copiado para `+0x4c` no bloco `0xc1`.
- `+0x2c`: int/uint; valor principal ajustado por vários comandos; clampado entre `0` e `0x40`.
- `+0x30`: uint; definido no bloco `0x80..0xc0`.
- `+0x40`: char/byte; delta ou valor derivado.
- `+0x4c`: uint/int; recebe `+0x24`.
- `+0x50`: char; recebe valor derivado quando bit `0x20` de `param_1+0x5c8` está setado.
- `+0x51`: byte; zerado condicionalmente.
- `+0x54`: char; atualizado no bloco `0xcb..0xd4`.
- `+0x55`: char/byte; atualizado para `8` ou comparado com `0x15`.
- `+0x7b`: char/byte; delta temporário usado em vários blocos.

### `iVar3 = *(param_2 + 0x10)` (subestrutura, inferência)
- `+0x1f`: char; usado como flag/condição.
- `+0x20`: byte de flags; bits `0x04`, `0x20` e `0x01` são setados.
- `+0x24`: int; ajustado por comandos de incremento/decremento.
- `+0x2c`: uint; definido no bloco `0x80..0xc0`.

### `param_3` (buffer de comando)
- `[0]`: char; usado como condição para zerar `param_2+0x51`.
- `[2]`: char; código de comando principal.

## Chamadas importantes
- `FUN_100dfc89(param_1, param_2)` — chamada no bloco de comandos `194..203` quando `param_1+0x5d0 != 0`.
- `FUN_100dfd97()` — chamada sem argumentos visíveis no decompilado quando `param_2+0x55 == 0x15`.
- `FUN_100dfcfe(param_1, param_2)` — chamada no bloco de comandos `204..213` no caso padrão.

## Pseudocódigo limpo
```c
void FUN_100e03bb(int obj, int state, char *cmd, char applyNow)
{
    char command = cmd[2];
    int *sub = *(int **)(state + 0x10);
    unsigned char code = (unsigned char)(command - 1);

    if (applyNow != 0) {
        if (code < 0x41) {
            *(unsigned int *)(state + 0x2c) = code;
        } else if (code < 0x4b) {
            if ((char)(command - 0x42) != 0)
                *(char *)(state + 0x7b) = command - 0x42;
            *(int *)(state + 0x2c) += *(unsigned char *)(state + 0x7b);
            if (*(int *)(state + 0x2c) > 0x40)
                *(int *)(state + 0x2c) = 0x40;
        }

        if (code > 0x4a && code < 0x55) {
            if ((char)(command - 0x4c) != 0)
                *(char *)(state + 0x7b) = command - 0x4c;
            *(int *)(state + 0x2c) -= *(unsigned char *)(state + 0x7b);
            if (*(int *)(state + 0x2c) < 0)
                *(int *)(state + 0x2c) = 0;
        }

        if (code > 0x7f && code < 0xc1) {
            *(unsigned int *)(state + 0x30) = code - 0x80;
            *(unsigned char *)(sub + 0x20) |= 0x04;
            *(unsigned int *)(sub + 0x2c) = code - 0x80;
        }
    }

    if (code > 0x54 && code < 0x5f) {
        if ((char)(command - 0x56) != 0)
            *(char *)(state + 0x7b) = command - 0x56;
        if (applyNow == 0) {
            *(int *)(state + 0x2c) += *(unsigned char *)(state + 0x7b);
            if (*(int *)(state + 0x2c) > 0x40)
                *(int *)(state + 0x2c) = 0x40;
        }
    }

    if (code > 0x5e && code < 0x69) {
        if ((char)(command - 0x60) != 0)
            *(char *)(state + 0x7b) = command - 0x60;
        if (applyNow == 0) {
            *(int *)(state + 0x2c) -= *(unsigned char *)(state + 0x7b);
            if (*(int *)(state + 0x2c) < 0)
                *(int *)(state + 0x2c) = 0;
        }
    }

    if (code > 0x68 && code < 0x73) {
        if ((char)(command - 0x6a) != 0)
            *(char *)(state + 0x40) = command - 0x6a;
        *(int *)(sub + 0x24) += *(unsigned char *)(state + 0x40) * 0x10;
    }

    if (code > 0x72 && code < 0x7d) {
        if ((char)(command - 0x74) != 0)
            *(char *)(state + 0x40) = command - 0x74;
        *(int *)(sub + 0x24) -= *(unsigned char *)(state + 0x40) * 0x10;
        if (*(int *)(sub + 0x24) < 1)
            *(unsigned char *)(sub + 0x20) |= 0x20;
        else
            *(unsigned char *)(sub + 0x20) |= 0x01;
    }

    if (code > 0xc0 && code < 0xcb) {
        char derived = command + '>'; /* command + 62 */
        if (*(int *)(obj + 0x5d0) == 0) {
            if (derived != 0) {
                if ((*(unsigned char *)(obj + 0x5c8) & 0x20) == 0)
                    *(char *)(state + 0x40) = derived * 2;
                else
                    *(char *)(state + 0x50) = derived * 2;
            }
            *(unsigned int *)(state + 0x4c) = *(unsigned int *)(state + 0x24);
            if (cmd[0] != 0)
                *(unsigned char *)(state + 0x51) = 0;
        } else {
            FUN_100dfc89(obj, state);
        }
    }

    if (code > 0xca && code < 0xd5) {
        unsigned char flag;
        if (*(int *)(obj + 0x5d0) == 0) {
            if ((char)(command + '4') != 0) { /* command + 52 */
                *(char *)(state + 0x54) = command + '4';
                *(unsigned char *)(state + 0x55) = 8;
            }
            if (*(char *)(sub + 0x1f) != 0)
                return;
            flag = *(unsigned char *)(obj + 0x5c8) & 0x10;
        } else {
            flag = *(unsigned char *)(sub + 0x1f);
        }

        if (flag == 0) {
            if (*(char *)(state + 0x55) == 0x15)
                FUN_100dfd97();
            else
                FUN_100dfcfe(obj, state);
        }
    }
}
```

## Observações finais
- A função é fortemente baseada em faixas de códigos de comando; os valores hexadecimais acima são exatamente os do decompilado.
- Nomes semânticos de campos e da função são inferências; os offsets listados não foram inventados.