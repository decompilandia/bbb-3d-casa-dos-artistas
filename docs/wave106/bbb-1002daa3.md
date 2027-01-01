# Relatório de `FUN_1002daa3`

## Nome provável
Construtor/inicializador de objeto/estrutura com 10 campos `dword` (inferência). O trecho não permite identificar o nome real no jogo.

## Parâmetros
- `param_1` (`this`): ponteiro para estrutura de pelo menos 10 `dword` (40 bytes) (inferência).
- `param_2` a `param_10`: valores armazenados nos campos da estrutura.

Mapeamento observado:

| Parâmetro | Campo | Offset |
|---|---:|---:|
| `param_2` | `param_1[0]` | `+0` |
| `param_3` | `param_1[1]` | `+4` |
| `param_4` | `param_1[3]` | `+12` |
| `param_5` | `param_1[4]` | `+16` |
| `param_6` | `param_1[5]` | `+20` |
| `param_7` | `param_1[6]` | `+24` |
| `param_8` | `param_1[7]` | `+28` |
| `param_9` | `param_1[8]` | `+32` |
| `param_10` | `param_1[9]` | `+36` |

O campo `param_1[2]` (`+8`) não recebe diretamente um parâmetro; é calculado dentro da função.

## Passo a passo
1. Armazena `param_2` em `param_1[0]`.
2. Armazena `param_4` em `param_1[3]`.
3. Armazena `param_5` em `param_1[4]`.
4. Armazena `param_6` em `param_1[5]`.
5. Armazena `param_7` em `param_1[6]`.
6. Armazena `param_8` em `param_1[7]`.
7. Armazena `param_9` em `param_1[8]`.
8. Armazena `param_3` em `param_1[1]`.
9. Armazena `param_10` em `param_1[9]`.
10. Chama `FUN_1002512d(0xffffff)`.
11. Define `uVar3 = 0`.
12. Lê `uVar2 = param_1[4]`.
13. Calcula `uVar1 = FUN_10026f2b(uVar2, 0)`.
14. Calcula `uVar2 = FUN_10026dd0(uVar1, uVar2, uVar3)`.
15. Armazena o resultado em `param_1[2]`.
16. Retorna `param_1`.

## Globais / estruturas
- Nenhuma global explícita aparece no trecho.
- Estrutura apontada por `param_1` possui campos `dword` nos offsets: `+0`, `+4`, `+8`, `+12`, `+16`, `+20`, `+24`, `+28`, `+32`, `+36`.
- Constante usada: `0xffffff`.

## Chamadas importantes
- `FUN_1002512d(0xffffff)`: rotina auxiliar chamada com constante `0xffffff` (semântica não determinável pelo trecho; inferência: possível configuração de cor/estado).
- `FUN_10026f2b(uVar2, 0)`: recebe o valor de `param_1[4]` e `0`.
- `FUN_10026dd0(uVar1, uVar2, uVar3)`: recebe o resultado anterior, o valor de `param_1[4]` e `0`; seu retorno é armazenado em `param_1[2]`.

## Pseudocódigo limpo
```c
undefined4 *FUN_1002daa3(undefined4 *self,
                         undefined4 p2, undefined4 p3, undefined4 p4,
                         undefined4 p5, undefined4 p6, undefined4 p7,
                         undefined4 p8, undefined4 p9, undefined4 p10)
{
    self[0] = p2;
    self[3] = p4;
    self[4] = p5;
    self[5] = p6;
    self[6] = p7;
    self[7] = p8;
    self[8] = p9;
    self[1] = p3;
    self[9] = p10;

    FUN_1002512d(0xffffff);

    {
        undefined4 v = self[4];
        undefined4 a = FUN_10026f2b(v, 0);
        self[2] = FUN_10026dd0(a, v, 0);
    }

    return self;
}
```