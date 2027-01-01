# Relatório de tradução — `FUN_100afa83`

## Nome provável (inferência)
`MixarOuDecodificarBlocoAudioEmBuffersPorCanal` — função que parece consumir blocos de áudio de uma fonte/decoder e acumulá-los em buffers de saída separados por canal.

## Assinatura observada
```c
undefined4 FUN_100afa83(
    int *param_1,
    int param_2,
    int param_3,
    int param_4,
    undefined4 param_5,
    int param_6
);
```

## Parâmetros (inferências)
| Parâmetro | Uso observado | Interpretação provável |
|---|---|---|
| `param_1` | Estrutura acessada em `param_1[0]` e `param_1[4]`; passada para `FUN_100af6cb` | Fonte/decoder de áudio ou estrutura de stream |
| `param_2` | `*(int *)(param_2 + iVar5 * 4)` | Array de ponteiros para buffers `float` de saída, um por canal |
| `param_3` | Usado em `param_3 / param_4` e `(param_6 + param_3) / param_4` | Offset inicial em amostras intercaladas, convertido para índice por canal |
| `param_4` | Divisor do offset e quantidade de canais de saída | Número de canais de saída |
| `param_5` | Passado para `FUN_100af6cb(param_1, param_5)` | Parâmetro opaco de posição/estado/destino para obtenção do próximo bloco |
| `param_6` | Usado em `(param_6 + param_3) / param_4` | Quantidade de amostras a processar no intervalo |

## Estrutura/offsets observados
### Estrutura apontada por `param_1`
| Offset | Acesso | Significado provável |
|---:|---|---|
| `0x00` | `*param_1` | Quantidade de valores `float` por bloco retornado (inferência) |
| `0x10` | `param_1[4]` | Ponteiro base para os dados `float` do bloco (inferência) |

### Estrutura acessada por `param_2`
| Offset | Acesso | Significado provável |
|---:|---|---|
| `iVar5 * 4` | `*(int *)(param_2 + iVar5 * 4)` | Ponteiro para o buffer `float` do canal `iVar5` |

## Passo a passo
1. Calcula o índice inicial por canal: `iVar2 = param_3 / param_4`.
2. Inicializa o canal atual: `iVar5 = 0`.
3. Entra em loop infinito.
4. Verifica se o processamento do intervalo terminou:
   - se `(param_6 + param_3) / param_4 <= iVar2`, retorna `0`.
5. Chama `FUN_100af6cb(param_1, param_5)` para obter o índice do próximo bloco.
6. Se o retorno for `-1`, interrompe e retorna `-1` (`0xffffffff`).
7. Calcula o ponteiro para o bloco de floats:
   - `pfVar4 = param_1[4] + *param_1 * indice * 4`.
8. Percorre os `*param_1` floats do bloco:
   - obtém o ponteiro do buffer do canal atual: `iVar1 = param_2[iVar5]`;
   - incrementa `iVar5`;
   - acumula o valor do bloco no buffer de saída: `iVar1[iVar2] += *pfVar4`;
   - se `iVar5 == param_4`, reinicia `iVar5 = 0` e avança `iVar2++`;
   - avança para o próximo float do bloco.
9. Repete até terminar o intervalo ou não haver mais blocos.

## Chamadas importantes
- `FUN_100af6cb(param_1, param_5)` — provavelmente obtém o próximo bloco/índice de dados da fonte; retorna `-1` em fim de dados ou erro (inferência).

## Observações
- Não há referência direta a variáveis globais no trecho analisado.
- A função parece acumular (`+=`) amostras em buffers de saída, não sobrescrever.
- A distribuição dos floats do bloco ocorre em ordem round-robin entre os canais de saída.
- Os nomes e semânticas exatas são inferências, pois o código está decompilado e sem símbolos descritivos.

## Pseudocódigo limpo
```c
int MixarOuDecodificarBlocoAudioEmBuffersPorCanal(
    FonteAudio *fonte,
    int *buffersPorCanal,
    int offsetAmostras,
    int numCanais,
    void *paramPosicao,
    int qtdAmostras
) {
    int frameAtual = offsetAmostras / numCanais;
    int canalAtual = 0;

    while (true) {
        int frameFinal = (qtdAmostras + offsetAmostras) / numCanais;
        if (frameFinal <= frameAtual) {
            return 0; // intervalo concluído
        }

        int indiceBloco = ObterProximoBloco(fonte, paramPosicao);
        if (indiceBloco == -1) {
            return -1; // sem mais dados
        }

        float *bloco = (float *)(fonte->dadosBase + fonte->floatsPorBloco * indiceBloco * sizeof(float));

        for (int k = 0; k < fonte->floatsPorBloco; k++) {
            float *bufferCanal = (float *)buffersPorCanal[canalAtual];
            bufferCanal[frameAtual] += bloco[k];

            canalAtual++;
            if (canalAtual == numCanais) {
                canalAtual = 0;
                frameAtual++;
            }
        }
    }
}
```