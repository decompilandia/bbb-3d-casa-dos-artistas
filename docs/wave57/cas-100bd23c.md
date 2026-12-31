# Relatório de tradução — `FUN_100bd23c`

## Nome provável (inferência)
Função de configuração de retângulo/viewport em uma estrutura alvo: valida dois ponteiros, marca um flag e grava 8 valores inteiros brutos mais suas versões convertidas para `float` por um fator global.

## Parâmetros
| Parâmetro | Uso observado |
|---|---|
| `param_1` | Apenas verificado contra `0`; não é usado depois. Inferência: contexto/objeto associado ou validação de chamada. |
| `param_2` | Ponteiro para estrutura alvo; recebe flags, inteiros e floats. |
| `param_3` … `param_10` | Inteiros armazenados diretamente e convertidos para `float` com `_DAT_101031b0`. Inferência: coordenadas/dimensões de um retângulo. |

## Passo a passo
1. Se `param_1 == 0` ou `param_2 == 0`, a função não faz nada.
2. Lê o global `_DAT_101031b0` como `float` em `fVar1`.
3. Em `param_2 + 0x08`, ativa o bit `4` (`|= 4`).
4. Grava `param_3` … `param_10` como inteiros em `param_2 + 0x100` … `param_2 + 0x11c`.
5. Grava `param_3` … `param_10` convertidos para `float` e multiplicados por `fVar1` em `param_2 + 0x80` … `param_2 + 0x9c`.

## Globais / estrutura (offsets)
| Offset em `param_2` | Tipo | Valor gravado |
|---:|---|---|
| `+0x08` | `uint` | flags com bit `4` ativado |
| `+0x80` | `float` | `param_3 * _DAT_101031b0` |
| `+0x84` | `float` | `param_4 * _DAT_101031b0` |
| `+0x88` | `float` | `param_5 * _DAT_101031b0` |
| `+0x8c` | `float` | `param_6 * _DAT_101031b0` |
| `+0x90` | `float` | `param_7 * _DAT_101031b0` |
| `+0x94` | `float` | `param_8 * _DAT_101031b0` |
| `+0x98` | `float` | `param_9 * _DAT_101031b0` |
| `+0x9c` | `float` | `param_10 * _DAT_101031b0` |
| `+0x100` | `int` | `param_3` |
| `+0x104` | `int` | `param_4` |
| `+0x108` | `int` | `param_5` |
| `+0x10c` | `int` | `param_6` |
| `+0x110` | `int` | `param_7` |
| `+0x114` | `int` | `param_8` |
| `+0x118` | `int` | `param_9` |
| `+0x11c` | `int` | `param_10` |

Global usado:
- `_DAT_101031b0`: lido como `float`; inferência: fator de escala/conversão de inteiro para float.

## Chamadas importantes
Nenhuma chamada de função observada no corpo. Apenas acesso a memória e conversão de tipos.

## Pseudocódigo limpo
```c
void FUN_100bd23c(void *ctx, void *target,
                   int v3, int v4, int v5, int v6,
                   int v7, int v8, int v9, int v10)
{
    if (ctx == NULL || target == NULL)
        return;

    float scale = (float)_DAT_101031b0;

    *(unsigned int *)((char *)target + 0x08) |= 4;

    *(int *)((char *)target + 0x100) = v3;
    *(int *)((char *)target + 0x104) = v4;
    *(int *)((char *)target + 0x108) = v5;
    *(int *)((char *)target + 0x10c) = v6;
    *(int *)((char *)target + 0x110) = v7;
    *(int *)((char *)target + 0x114) = v8;
    *(int *)((char *)target + 0x118) = v9;
    *(int *)((char *)target + 0x11c) = v10;

    *(float *)((char *)target + 0x80) = (float)v3 * scale;
    *(float *)((char *)target + 0x84) = (float)v4 * scale;
    *(float *)((char *)target + 0x88) = (float)v5 * scale;
    *(float *)((char *)target + 0x8c) = (float)v6 * scale;
    *(float *)((char *)target + 0x90) = (float)v7 * scale;
    *(float *)((char *)target + 0x94) = (float)v8 * scale;
    *(float *)((char *)target + 0x98) = (float)v9 * scale;
    *(float *)((char *)target + 0x9c) = (float)v10 * scale;
}
```