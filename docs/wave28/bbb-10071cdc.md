# Relatório de tradução — `FUN_10071cdc`

## Nome provável (inferência)
**Busca/expansão em largura sobre rotas ou nós de navegação** (`PathFind`/`BFS` de waypoints), retornando um índice de rota/nó encontrado, `-1` ou `-2`.

## Convenção/assinatura observada
A função aparece como `undefined4 FUN_10071cdc(void)`, mas usa `unaff_EBP` e acessa argumentos em offsets positivos. Isso sugere convenção não padrão ou uso do frame do chamador (inferência).

### Parâmetros inferidos via `EBP`
| Offset | Uso | Interpretação provável |
|---|---|---|
| `EBP+0x08` | `iVar2` | Ponteiro para estrutura/objeto alvo; campos `+4` (char) e `+6` (short) |
| `EBP+0x0C` | passado a `FUN_10071fb3` | Contexto/estado/cancelamento da busca |
| `EBP+0x10` | contador, incrementado e usado como limite | Quantidade de entradas/rotas; também tamanho do buffer |
| `EBP+0x14` | `*(short **)` | Ponteiro para array de `short` com nós/rotas |
| `EBP+0x17` | byte copiado para `EBP-0x28` | Byte de configuração/flag (inferência) |

### Locais importantes
| Offset | Tipo | Uso |
|---|---|---|
| `EBP-0x04` | `int` | Inicializado com `0` |
| `EBP-0x0C` | `void *` | `ExceptionList` (SEH) |
| `EBP-0x0D` | `char` | Flag “encontrado nesta passada” |
| `EBP-0x14` | `int` | Passo/distância atual, inicia em `1` |
| `EBP-0x18` | `int` | Resultado, inicia em `-2` (`0xFFFFFFFE`) |
| `EBP-0x20` | `uint` | Tamanho/capacidade do buffer |
| `EBP-0x24` | `int` | Ponteiro para buffer de `char` (distâncias) |
| `EBP-0x28` | `unsigned char` | Cópia do byte em `EBP+0x17` |

### Globais/estruturas
- `DAT_100d1424`: buffer estático usado como fallback quando o buffer dinâmico é nulo ou o índice está fora do tamanho (inferência: string/buffer vazio).
- `ExceptionList`: variável global de tratamento de exceções (SEH).

## Passo a passo
1. Chama `FUN_1007622c()` (inicialização/contexto, inferência).
2. Obtém `psVar10 = *(short **)(EBP+0x14)`.
3. Conta quantas vezes o primeiro valor do array aparece; incrementa `*(int *)(EBP+0x10)` para cada ocorrência.
4. Copia o byte de `EBP+0x17` para `EBP-0x28`.
5. Chama `FUN_10001fd7(0)` (início de bloco/lock, inferência).
6. Chama `FUN_1000644c(count, 0)` para alocar/preparar buffer de tamanho `count`.
7. Inicializa `EBP-0x04 = 0`, resultado `-2`, passo `1`.
8. Entra em loop principal:
   - zera flag de encontrado;
   - se `count == 0`, sai;
   - para cada índice `uVar11` de `0` até `count-1`:
     - avança `iVar12` até encontrar o valor inicial do array ou zero;
     - acessa `buffer[uVar11]` com verificação de limites; se inválido, usa `DAT_100d1424`;
     - se a entrada do buffer for `0` (não visitada):
       - avança `iVar12 += passo`;
       - se chegou ao valor inicial ou zero:
         - grava distância limitada a `127` (`0x7F`);
         - define resultado como `uVar11`;
       - senão:
         - testa condição via `FUN_10071fb3(EBP+0x0C)`;
         - se falso, pode chamar `Peek()` quando `target+4 == 0`;
         - se o nó em `target+6` coincide com o nó atual, marca encontrado e sai da iteração;
         - grava distância limitada a `127`;
     - senão:
       - usa o valor já gravado como salto: `iVar12 += buffer[uVar11]`.
   - após a varredura:
     - se não encontrou ou `FUN_10071fb3(...)` for diferente de zero, encerra;
     - senão incrementa o passo, chama `FUN_10070ad3()` e define resultado `-1`.
9. Chama `FUN_10001fd7(1)`.
10. Restaura `ExceptionList`.
11. Retorna `EBP-0x18` (resultado).

## Chamadas importantes
- `FUN_1007622c()` — preparação inicial (inferência).
- `FUN_10001fd7(0/1)` — delimitação de bloco/alocação (inferência).
- `FUN_1000644c(count, 0)` — aloca/prepara buffer de distâncias.
- `FUN_10001fab()` — validação/acesso seguro ao buffer (inferência).
- `FUN_10071fb3(...)` — teste de continuação/cancelamento/estado.
- `Peek()` — bombeamento de mensagens quando `target+4 == 0`.
- `FUN_10070ad3()` — reset/limpeza entre passadas (inferência).

## Pseudocódigo limpo

```c
// Convenção observada via EBP do chamador (inferência)
int FUN_10071cdc(void)
{
    FUN_1007622c();

    short *nodes = *(short **)(EBP + 0x14);
    short first = nodes[0];

    // Conta ocorrências do primeiro valor
    for (short *p = nodes; *p != 0; ++p) {
        if (*p == first) {
            *(int *)(EBP + 0x10) += 1;
        }
    }

    *(unsigned char *)(EBP - 0x28) = *(unsigned char *)(EBP + 0x17);

    FUN_10001fd7(0);
    FUN_1000644c(*(int *)(EBP + 0x10), 0);

    *(int *)(EBP - 0x04) = 0;
    int result = -2;          // 0xFFFFFFFE
    int step = 1;

    while (1) {
        char found = 0;
        unsigned int i = 0;
        int idx = 0;

        if (*(int *)(EBP + 0x10) == 0) break;

        for (i = 0; i < *(unsigned int *)(EBP + 0x10); ++i) {
            short v = nodes[idx];
            short *p = nodes + idx;

            if (v != 0) {
                while (1) {
                    if (v == nodes[0]) break;
                    ++idx;
                    ++p;
                    v = *p;
                    if (v == 0) break;
                }
            }

            // Acesso seguro ao buffer
            char *buf;
            if (i >= *(unsigned int *)(EBP - 0x20) || *(int *)(EBP - 0x24) == 0) {
                buf = &DAT_100d1424;
            } else {
                FUN_10001fab();
                buf = (char *)(*(int *)(EBP - 0x24) + i);
            }

            if (*buf == 0) {
                idx += step;

                if (nodes[idx] == nodes[0] || nodes[idx] == 0) {
                    unsigned char dist = (step < 127) ? (unsigned char)step : 0x7F;

                    // grava dist em buffer[i]
                    if (i >= *(unsigned int *)(EBP - 0x20) || *(int *)(EBP - 0x24) == 0) {
                        buf = &DAT_100d1424;
                    } else {
                        FUN_10001fab();
                        buf = (char *)(*(int *)(EBP - 0x24) + i);
                    }
                    *buf = dist;

                    result = (int)i;
                } else {
                    void *target = *(void **)(EBP + 0x08);

                    if (FUN_10071fb3(*(void **)(EBP + 0x0C)) == 0) {
                        if (*(char *)((char *)target + 4) == 0) {
                            Peek();
                        }
                        if (*(short *)(*(int *)(EBP + 0x14) + idx * 2) ==
                            *(short *)((char *)target + 6)) {
                            found = 1;
                            goto end_iteration;
                        }
                    }

                    unsigned int dist = (unsigned int)step;
                    if (dist > 0x7E) dist = 0x7F;

                    if (i >= *(unsigned int *)(EBP - 0x20) || *(int *)(EBP - 0x24) == 0) {
                        buf = &DAT_100d1424;
                    } else {
                        FUN_10001fab();
                        buf = (char *)(*(int *)(EBP - 0x24) + i);
                    }
                    *buf = (char)dist;
                }
            } else {
                // reutiliza distância já calculada como salto
                if (i >= *(unsigned int *)(EBP - 0x20) || *(int *)(EBP - 0x24) == 0) {
                    buf = &DAT_100d1424;
                } else {
                    FUN_10001fab();
                    buf = (char *)(*(int *)(EBP - 0x24) + i);
                }
                idx += *buf;
            }
        }

    end_iteration:
        if (found == 0 || FUN_10071fb3(*(void **)(EBP + 0x0C)) != 0) {
            break;
        }

        ++step;
        FUN_10070ad3();
        result = -1; // 0xFFFFFFFF
    }

    FUN_10001fd7(1);
    ExceptionList = *(void **)(EBP - 0x0C);
    return result;
}
```