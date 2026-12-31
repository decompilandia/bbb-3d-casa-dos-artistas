# Relatório de tradução — `FUN_100a99aa`

## Nome provável (inferência)
`CarregarSequenciaAnimacao` / `LerChunkANIM` — função que inicializa uma estrutura de sequência de animação a partir de um leitor/chunk de entrada e despacha para um handler específico conforme tipo detectado.

## Assinatura observada
```c
undefined4 FUN_100a99aa(int *param_1, undefined4 *param_2)
```

Interpretação provável:
```c
int CarregarSequenciaAnimacao(AnimSeq *seq, ChunkReader *src)
```

## Parâmetros
- `param_1` (`int *`): ponteiro para estrutura de sequência de animação/estado. O próprio objeto contém um leitor embutido a partir de `param_1 + 1`.
- `param_2` (`undefined4 *`): ponteiro para dados/chunk de entrada, com pelo menos 8 campos (`param_2[0..7]`).

## Retorno
- `0` provável sucesso (quando o handler final retornar `0`).
- `0xffffff79` (`-135`): erro na leitura inicial/validação.
- `0xffffff78` (`-136`): erro ao ler contagem/índice ou segundo valor associado.

## Passo a passo
1. Obtém `iVar2 = *(int *)(param_1[0x10] + 4)` — ponteiro/estrutura associada ao objeto principal.
2. Obtém `iVar6 = *(int *)(param_1[0x10] + 0x68)` — ponteiro para cabeçalho/estrutura auxiliar.
3. Obtém `iVar3 = *(int *)(iVar2 + 0x1c)` — tabela/estrutura de animação.
4. Chama `FUN_100a8dae(param_1)` — provável reset/limpeza da sequência.
5. Chama `FUN_100af2c2(param_1 + 1, *param_2, param_2[1])` — provável inicialização do leitor embutido com buffer/ponteiro e tamanho.
6. Lê um valor com `FUN_100af39e(param_1 + 1, 1)`; se diferente de `0`, retorna `-135`.
7. Lê outro valor com `FUN_100af39e(param_1 + 1, *(undefined4 *)(iVar6 + 0x2c))`; se for `-1`, retorna `-136`.
8. Armazena esse valor em `param_1[10]`.
9. Calcula `piVar1 = iVar3 + 0x20 + param_1[10] * 4`.
10. Lê `param_1[7] = *(int *)*piVar1`.
11. Se `param_1[7] == 0`, zera `param_1[6]` e `param_1[8]`.
12. Caso contrário, lê dois valores com `FUN_100af39e(param_1 + 1, 1)` para `param_1[6]` e `param_1[8]`; se o segundo for `-1`, retorna `-136`.
13. Copia campos da entrada:
    - `param_1[12] = param_2[4]`
    - `param_1[13] = param_2[5]`
    - `param_1[14] = param_2[6] - 3`
    - `param_1[15] = param_2[7] - (param_2[6] < 3)`
    - `param_1[11] = param_2[3]`
14. Define `param_1[9] = *(int *)(iVar3 + param_1[7] * 4)`.
15. Aloca `*param_1 = FUN_100a8d3c(param_1, *(int *)(iVar2 + 4) << 2)` — array com `*(iVar2+4)` ponteiros.
16. Para cada índice `iVar5` de `0` até `*(iVar2+4) - 1`, aloca `param_1[9] << 2` bytes e armazena em `(*param_1)[iVar5]`.
17. Obtém `iVar2 = *(int *)(*piVar1 + 0xc)`.
18. Despacha para função da tabela `PTR_LAB_100f5b4c`, indexada por `*(int *)(iVar3 + 0x120 + iVar2 * 4)`, chamando o ponteiro em `+0x10` com argumentos:
    - `param_1`
    - `*(undefined4 *)(iVar3 + 0x220 + iVar2 * 4)`
19. Retorna o resultado dessa chamada.

## Globais / estruturas e offsets

### `param_1` — estrutura de sequência/estado
| Offset (índice int) | Uso observado |
|---|---|
| `param_1[0]` | ponteiro para array alocado de frames/entradas |
| `param_1[1..?]` | área do leitor embutido, passada como `param_1 + 1` |
| `param_1[6]` | valor lido quando `param_1[7] != 0` |
| `param_1[7]` | valor obtido de `*(int *)*piVar1` |
| `param_1[8]` | segundo valor lido quando `param_1[7] != 0` |
| `param_1[9]` | `*(int *)(iVar3 + param_1[7] * 4)` |
| `param_1[10]` | valor lido no passo 7 |
| `param_1[11]` | `param_2[3]` |
| `param_1[12]` | `param_2[4]` |
| `param_1[13]` | `param_2[5]` |
| `param_1[14]` | `param_2[6] - 3` |
| `param_1[15]` | `param_2[7] - (param_2[6] < 3)` |
| `param_1[0x10]` | ponteiro para objeto principal/owner |

### Objeto principal apontado por `param_1[0x10]`
| Offset | Uso |
|---|---|
| `+0x04` | `iVar2` — estrutura associada |
| `+0x68` | `iVar6` inicial — estrutura auxiliar/cabeçalho |

### Estrutura `iVar2`
| Offset | Uso |
|---|---|
| `+0x04` | quantidade usada para alocar `*param_1` |
| `+0x1c` | `iVar3` — tabela/estrutura de animação |

### Estrutura auxiliar `iVar6` inicial
| Offset | Uso |
|---|---|
| `+0x2c` | argumento para `FUN_100af39e` no passo 7 |

### Tabela/estrutura `iVar3`
| Offset | Uso |
|---|---|
| `+0x20 + id*4` | `piVar1` — ponteiro para entrada |
| `+param_1[7]*4` | origem de `param_1[9]` |
| `+0x120 + iVar2*4` | índice na tabela de dispatch |
| `+0x220 + iVar2*4` | argumento passado ao handler |

### Entrada apontada por `*piVar1`
| Offset | Uso |
|---|---|
| `+0x00` | dereferenciado para obter `param_1[7]` |
| `+0x0c` | `iVar2` usado no dispatch |

### `param_2`
| Índice | Uso |
|---|---|
| `0` | passado para inicialização do leitor |
| `1` | passado para inicialização do leitor |
| `3` | `param_1[11]` |
| `4` | `param_1[12]` |
| `5` | `param_1[13]` |
| `6` | usado em `param_1[14]` e borrow de `param_1[15]` |
| `7` | usado em `param_1[15]` |

### Global
| Símbolo | Uso |
|---|---|
| `PTR_LAB_100f5b4c` | tabela de ponteiros para estruturas de dispatch; o handler é obtido em `+0x10` |

## Chamadas importantes
- `FUN_100a8dae(param_1)` — reset/limpeza da sequência.
- `FUN_100af2c2(param_1 + 1, *param_2, param_2[1])` — inicialização do leitor embutido.
- `FUN_100af39e(param_1 + 1, ...)` — leitura/validação de valores.
- `FUN_100a8d3c(param_1, tamanho)` — alocação de memória/arrays.
- Chamada indireta via `PTR_LAB_100f5b4c[...] + 0x10` — handler final dependente do tipo.

## Pseudocódigo limpo
```c
int CarregarSequenciaAnimacao(AnimSeq *seq, ChunkReader *src)
{
    ObjetoPrincipal *obj = (ObjetoPrincipal *)seq->owner;          // seq[0x10]
    EstruturaAssociada *mesh = (EstruturaAssociada *)obj->campo04; // iVar2
    TabelaAnimacao *tab = (TabelaAnimacao *)mesh->campo1c;         // iVar3
    Auxiliar *aux = (Auxiliar *)obj->campo68;                      // iVar6 inicial

    ResetSequencia(seq);

    InicializarLeitor(&seq->leitor, src->campo0, src->campo1);

    if (LerValidar(&seq->leitor, 1) != 0)
        return -135;

    int id = LerValidar(&seq->leitor, aux->campo2c);
    if (id == -1)
        return -136;

    seq->campo10 = id;

    int **entradaPtr = (int **)(tab->entradas + id * 4); // iVar3 + 0x20 + id*4
    int boneCount = **entradaPtr;

    seq->campo07 = boneCount;

    if (boneCount == 0) {
        seq->campo06 = 0;
        seq->campo08 = 0;
    } else {
        seq->campo06 = LerValidar(&seq->leitor, 1);
        seq->campo08 = LerValidar(&seq->leitor, 1);
        if (seq->campo08 == -1)
            return -136;
    }

    seq->campo12 = src->campo4;
    seq->campo13 = src->campo5;
    seq->campo14 = src->campo6 - 3;
    seq->campo15 = src->campo7 - (src->campo6 < 3);
    seq->campo11 = src->campo3;

    seq->campo09 = tab->valores[seq->campo07]; // iVar3 + campo07*4

    seq->frames = Alocar(seq, mesh->quantidade * sizeof(void *));
    for (int i = 0; i < mesh->quantidade; i++) {
        seq->frames[i] = Alocar(seq, seq->campo09 * sizeof(int));
    }

    int tipo = (*entradaPtr)->campo0c;
    Handler handler = tabelaDispatch[tab->indices[tipo]].handler; // +0x10

    return handler(seq, tab->dados[tipo]); // iVar3 + 0x220 + tipo*4
}
```