# Relatório de decompilação — `FUN_100e2fdc`

## Nome provável
`FUN_100e2fdc` — provável rotina de atualização de um parâmetro de canal/instância de som (pan, volume ou valor derivado de tabela), executada sem chamadas externas (inferência).

## Parâmetros
- `param_1`: ponteiro para uma estrutura/objeto que contém, em `+0x10`, um ponteiro para outra estrutura (`iVar1`), além de campos de estado em `+0x56`, `+0x57`, `+0x58` e `+0x72`.

## Estruturas e offsets observados

### Estrutura apontada por `param_1`
| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x10` | `int`/ponteiro | Ponteiro para a estrutura de canal/destino (`iVar1`) |
| `+0x56` | `byte`/`char` | Índice/estado de 6 bits: bits 0..4 usados como índice (`& 0x1f`); bit de sinal usado para ramificação |
| `+0x57` | `char` | Incremento aplicado ao campo `+0x56` |
| `+0x58` | `byte` | Fator de escala/multiplicador |
| `+0x72` | `byte` | Bits 4..5 selecionam o modo de cálculo (`& 0x30) >> 4` |

### Estrutura apontada por `iVar1 = *(int *)(param_1 + 0x10)`
| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x20` | `byte` | Flags; recebe `|= 2` ao final |
| `+0x28` | `short`/leitura de 4 bytes em um ponto | Valor base usado no ajuste/clamp |
| `+0x30` | `int`/`uint` | Valor calculado/destino final |

### Global/tabela
- `DAT_10123910`: tabela de bytes indexada por `bVar2` (0..31), usada nos modos 0 e 3.

## Passo a passo

1. Obtém `iVar1 = *(int *)(param_1 + 0x10)`.
2. Extrai `bVar2 = *(byte *)(param_1 + 0x56) & 0x1f`.
3. Extrai `uVar5 = (*(byte *)(param_1 + 0x72) & 0x30) >> 4`, ou seja, modo 0..3.
4. Calcula um valor inicial em `*(iVar1 + 0x30)`:
   - modo 0 ou 3: `*(iVar1 + 0x30) = DAT_10123910[bVar2]`;
   - modo 1: `*(iVar1 + 0x30) = bVar2 * 8`; se `*(char *)(param_1 + 0x56) < 0`, usa `bVar2 * -8 - 1`;
   - modo 2: `*(iVar1 + 0x30) = 0xff`.
5. Aplica escala: `*(iVar1 + 0x30) = (*(byte *)(param_1 + 0x58) * *(int *)(iVar1 + 0x30)) >> 6`.
6. Se `*(char *)(param_1 + 0x56) < 0`:
   - se `(short)(*(short *)(iVar1 + 0x28) - *(short *)(iVar1 + 0x30)) < 0`, atribui `*(iVar1 + 0x30) = *(iVar1 + 0x28)` (leitura de 4 bytes no decompilado; inferência de extensão/campo adjacente);
   - define `iVar4 = -*(int *)(iVar1 + 0x30)`.
7. Caso contrário:
   - se `iVar4 + *(int *)(iVar1 + 0x28) >= 0x41`, define `iVar4 = 0x40 - *(int *)(iVar1 + 0x28)`;
   - senão mantém `iVar4`.
8. Grava `*(int *)(iVar1 + 0x30) = iVar4`.
9. Atualiza o índice/estado: `*(char *)(param_1 + 0x56) += *(char *)(param_1 + 0x57)`.
10. Se o resultado for maior que `0x1f`, subtrai `0x40`.
11. Marca a estrutura de destino: `*(byte *)(iVar1 + 0x20) |= 2`.

## Chamadas importantes
- Nenhuma chamada de função externa/interna é visível no decompilado.
- Acesso importante à tabela global `DAT_10123910`.

## Pseudocódigo limpo

```c
void FUN_100e2fdc(int param_1)
{
    int *ch = *(int **)(param_1 + 0x10);

    unsigned char idx = *(unsigned char *)(param_1 + 0x56) & 0x1F;
    unsigned int mode = (*(unsigned char *)(param_1 + 0x72) & 0x30) >> 4;

    if (mode == 0 || mode == 3) {
        ch[0x30 / 4] = DAT_10123910[idx];
    } else if (mode == 1) {
        signed char v = idx * 8;
        if (*(signed char *)(param_1 + 0x56) < 0) {
            v = idx * -8 - 1;
        }
        ch[0x30 / 4] = v;
    } else if (mode == 2) {
        ch[0x30 / 4] = 0xFF;
    }

    int scaled = ((unsigned int)*(unsigned char *)(param_1 + 0x58) * ch[0x30 / 4]) >> 6;
    ch[0x30 / 4] = scaled;

    if (*(signed char *)(param_1 + 0x56) < 0) {
        if ((short)(*(short *)((char *)ch + 0x28) - *(short *)((char *)ch + 0x30)) < 0) {
            ch[0x30 / 4] = *(int *)((char *)ch + 0x28); /* conforme decompilado */
        }
        scaled = -ch[0x30 / 4];
    } else {
        if (scaled + *(int *)((char *)ch + 0x28) >= 0x41) {
            scaled = 0x40 - *(int *)((char *)ch + 0x28);
        }
    }

    ch[0x30 / 4] = scaled;

    *(signed char *)(param_1 + 0x56) += *(signed char *)(param_1 + 0x57);
    if (*(signed char *)(param_1 + 0x56) > 0x1F) {
        *(signed char *)(param_1 + 0x56) -= 0x40;
    }

    *(unsigned char *)((char *)ch + 0x20) |= 2;
}
```

Observação: a atribuição `*(undefined4 *)(iVar1 + 0x28)` no decompilado pode ser artefato de tipagem; o campo em `+0x28` é tratado como `short` na comparação (inferência).