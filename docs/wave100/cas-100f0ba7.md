# Relatório de função decompilada

## Nome provável
`FUN_100f0ba7` — provável rotina de inicialização/validação de estado de um objeto/entidade dependente de outra estrutura (inferência). O nome original não está disponível no decompilado.

## Assinatura inferida
```c
int FUN_100f0ba7(void *param_1);
```

- `param_1`: ponteiro para uma estrutura/objeto principal (inferência).
- Retorno: `0` em caso de sucesso; `0xFFFFFFFF` (`-1`) em caso de falha/validação inválida.

## Passo a passo
1. Lê o ponteiro armazenado em `param_1 + 0x68` para `iVar1`.
2. Verifica se `iVar1` é não nulo.
3. Verifica se `param_1 + 0x04` contém um ponteiro não nulo.
4. A partir desse ponteiro, lê o campo em `+0x1C`; verifica se é não nulo.
5. Se todas as validações passarem:
   - Lê o valor inteiro em `iVar2 + 0x04`, onde `iVar2` é o ponteiro obtido em `param_1 + 0x04 -> +0x1C`.
   - Zera `param_1 + 0x20`.
   - Divide esse valor por 2.
   - Armazena o resultado em `param_1 + 0x30` e em `param_1 + 0x14`.
   - Define vários campos de `param_1` como `-1` (`0xFFFFFFFF`).
   - Define os campos `+0xB0` e `+0xB4` da estrutura apontada por `param_1 + 0x68` como `-1`.
   - Retorna `0`.
6. Se alguma validação falhar, retorna `-1`.

## Globais / estruturas e offsets observados
Nenhuma global explícita é acessada; apenas campos via ponteiros.

### Estrutura principal apontada por `param_1`
| Offset | Uso observado | Interpretação |
|---|---|---|
| `+0x04` | ponteiro para outra estrutura | dependência/objeto associado (inferência) |
| `+0x14` | recebe `iVar2 / 2` | dimensão derivada, possivelmente largura/altura ou raio (inferência) |
| `+0x18` | definido como `-1` | sentinel/estado não inicializado (inferência) |
| `+0x20` | definido como `0` | contador/índice/estado zerado (inferência) |
| `+0x30` | recebe `iVar2 / 2` | mesma dimensão derivada armazenada em outro campo (inferência) |
| `+0x38` | definido como `-1` | sentinel/estado não inicializado (inferência) |
| `+0x3C` | definido como `-1` | sentinel/estado não inicializado (inferência) |
| `+0x40` | definido como `-1` | sentinel/estado não inicializado (inferência) |
| `+0x44` | definido como `-1` | sentinel/estado não inicializado (inferência) |
| `+0x68` | ponteiro para estrutura secundária | objeto associado/destino de atualização (inferência) |

### Estrutura secundária apontada por `param_1 + 0x04`
| Offset | Uso observado | Interpretação |
|---|---|---|
| `+0x1C` | ponteiro para outra estrutura | fonte da dimensão usada no cálculo (inferência) |

### Estrutura terciária apontada por `param_1 + 0x04 -> +0x1C`
| Offset | Uso observado | Interpretação |
|---|---|---|
| `+0x04` | inteiro lido e dividido por 2 | dimensão base, possivelmente largura/altura (inferência) |

### Estrutura apontada por `param_1 + 0x68`
| Offset | Uso observado | Interpretação |
|---|---|---|
| `+0xB0` | definido como `-1` | sentinel/estado não inicializado (inferência) |
| `+0xB4` | definido como `-1` | sentinel/estado não inicializado (inferência) |

## Chamadas importantes
Nenhuma chamada de função aparece no corpo da função. As operações são apenas leituras/escritas de memória, comparações e divisão inteira.

## Pseudocódigo limpo
```c
int FUN_100f0ba7(void *obj)
{
    void *p68 = *(void **)((char *)obj + 0x68);

    if (p68 != NULL &&
        *(void **)((char *)obj + 0x04) != NULL) {

        void *p1c = *(void **)(*(char **)((char *)obj + 0x04) + 0x1C);

        if (p1c != NULL) {
            int dim = *(int *)((char *)p1c + 0x04);

            *(int *)((char *)obj + 0x20) = 0;

            dim /= 2;

            *(int *)((char *)obj + 0x30) = dim;
            *(int *)((char *)obj + 0x14) = dim;

            *(int *)((char *)obj + 0x38) = -1;
            *(int *)((char *)obj + 0x40) = -1;
            *(int *)((char *)obj + 0x18) = -1;
            *(int *)((char *)obj + 0x3C) = -1;
            *(int *)((char *)obj + 0x44) = -1;

            *(int *)((char *)p68 + 0xB0) = -1;
            *(int *)((char *)p68 + 0xB4) = -1;

            return 0;
        }
    }

    return -1;
}
```