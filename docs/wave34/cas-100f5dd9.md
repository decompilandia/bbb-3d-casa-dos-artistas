# Relatório de tradução — `FUN_100f5dd9`

## Nome provável
**Transformada rápida de Fourier (FFT) ou variante inversa/normalizada** sobre dados complexos armazenados em pares de `float` (inferência). A função usa tabelas de rotação (`param_2`), um buffer intermediário (`param_3`) e reordenação/combinação típica de borboletas FFT.

## Assinatura observada
```c
void FUN_100f5dd9(float *param_1, float *param_2, int param_3)
```

## Parâmetros
- `param_1`: ponteiro para uma estrutura/objeto de array complexo.
  - `param_1[0]` é usado como inteiro `N` (tamanho/quantidade de floats do bloco).
  - `param_1[2]` é usado como ponteiro para os dados `float` de entrada.
- `param_2`: tabela de fatores de rotação/twiddle factors (`float *`).
- `param_3`: buffer de saída/intermediário (`int` usado como endereço base de `float`).

## Estruturas e offsets observados

### Estrutura apontada por `param_1`
| Offset | Campo usado | Significado inferido |
|---|---:|---|
| `+0` bytes | `param_1[0]` como `int` | `N`, tamanho do bloco em floats |
| `+8` bytes | `param_1[2]` como `int`/ponteiro | ponteiro para dados `float` de entrada |

### Offsets em `param_3` (em floats)
| Expressão observada | Offset em floats |
|---|---:|
| `param_3 + 0` | `0` |
| `param_3 + 0xc` | `3` |
| `param_3 + iVar4 + 8` após `iVar4 *= 4` | `N/4 + 2` |
| `param_3 + iVar12 * 4` | `N/2` |
| `param_3 + (iVar4 + iVar12) * 4` inicial | `3N/4` |

### Offsets em dados de entrada (`param_1[2]`)
| Expressão observada | Offset em floats |
|---|---:|
| `param_1[2] + iVar4` após `iVar4 *= 4` | `N/4` |
| `param_1[2] + iVar12 * 4` | `N/2` |

### Offsets em `param_2`
| Expressão observada | Offset em floats |
|---|---:|
| `param_2 + iVar12 - 7` | `N/2 - 7` |
| `param_2 + iVar12 - 8` | `N/2 - 8` |

## Passo a passo

1. Lê `N = (int)param_1[0]`.
2. Calcula `N/4` e `N/2`.
3. Define ponteiro de saída intermediária em `param_3 + 3N/4` floats.
4. **Primeiro laço**: percorre `param_2` de trás para frente em blocos de 8 floats e os dados de entrada a partir de `N/4` floats, escrevendo 4 floats por iteração em `param_3 + 3N/4`, movendo o ponteiro de saída para trás.
5. **Segundo laço**: percorre novamente os dados a partir de `N/4` floats, mas agora decrementando o ponteiro de dados em 4 floats por iteração; percorre `param_2` de trás para frente em blocos de 8; escreve 4 floats por iteração em `param_3 + 3N/4`, movendo a saída para frente.
6. Chama `FUN_100f6014(param_1, param_3 + N/2 floats, N/2)`.
7. Chama `FUN_100f661b(param_1, param_3)`.
8. **Terceiro laço**: combina dados a partir de `N/2` floats com valores de `param_3 + 3` floats, escrevendo resultados simétricos em torno de `param_3 + 3N/4`: uma metade para trás e outra para frente. As expressões correspondem a multiplicações complexas com negação da parte imaginária (inferência).
9. **Quarto laço**: copia valores de `param_3 + 3N/4` para posições anteriores e escreve seus negativos em `param_3 + N/4 + 2`, avançando o destino negativo e recuando a origem.
10. **Laço final**: copia blocos de 4 floats de uma região de `param_3 + 3N/4` para uma região descendente, invertendo a ordem dentro de cada bloco de 4, até atingir `param_3 + N/2`.

## Chamadas importantes
- `FUN_100f6014(piVar3, param_3 + N/2 floats, N/2)`  
  Provável etapa de reordenação, normalização ou pós-processamento do buffer (inferência).
- `FUN_100f661b(piVar3, param_3)`  
  Provável cópia/combinação do resultado intermediário de volta para a estrutura de entrada ou buffer final (inferência).

## Pseudocódigo limpo

```text
função FFT_ou_variante(param_1, param_2, param_3):
    N = (int)param_1[0]
    dados = (float*)param_1[2]
    quarto = N / 4
    metade = N / 2

    saida = param_3 + 3*N/4   // em floats

    // Laço 1
    pDados = dados + quarto
    pTw = param_2 + metade - 7
    pSaida = saida
    enquanto pTw - 8 >= param_2:
        pSaida[-4] = -(pTw[2]*pDados[3]) - pTw[0]*pDados[2]
        pSaida[-3] =  pTw[0]*pDados[3] - pTw[2]*pDados[2]
        pSaida[-2] = -(pDados[1]*pTw[6]) - pTw[4]*pDados[0]
        pSaida[-1] =  pDados[1]*pTw[4] - pDados[0]*pTw[6]
        pDados += 4
        pTw -= 8
        pSaida -= 4

    // Laço 2
    pDados = dados + quarto
    pTw = param_2 + metade - 8
    pSaida = saida
    enquanto pTw - 8 >= param_2:
        pSaida[0] = pDados[-2]*pTw[6] + pTw[4]*pDados[-1]
        pSaida[1] = pTw[4]*pDados[-2] - pDados[-1]*pTw[6]
        pSaida[2] = pTw[0]*pDados[-3] + pTw[2]*pDados[-4]
        pSaida[3] = pTw[0]*pDados[-4] - pDados[-3]*pTw[2]
        pDados -= 4
        pTw -= 8
        pSaida += 4

    FUN_100f6014(param_1, param_3 + metade, metade)
    FUN_100f661b(param_1, param_3)

    // Laço 3
    pDados = dados + metade
    pTw = param_3 + 3
    pEsq = saida
    pDir = saida
    enquanto houver blocos:
        pEsq[-1] = pDados[1]*pTw[-3] - pTw[-2]*pDados[0]
        pDir[0]  = -(pDados[1]*pTw[-2] + pTw[-3]*pDados[0])
        pEsq[-2] = pTw[-1]*pDados[3] - pTw[0]*pDados[2]
        pDir[1]  = -(pTw[-1]*pDados[2] + pTw[0]*pDados[3])
        pEsq[-3] = pTw[1]*pDados[5] - pTw[2]*pDados[4]
        pDir[2]  = -(pTw[1]*pDados[4] + pTw[2]*pDados[5])
        pEsq[-4] = pTw[3]*pDados[7] - pDados[6]*pTw[4]
        pDir[3]  = -(pTw[4]*pDados[7] + pDados[6]*pTw[3])
        pDados += 8
        pTw += 8
        pEsq -= 4
        pDir += 4

    // Laço 4
    pOrigem = saida
    pDestinoEsq = saida + (2 - metade)
    pTw = param_3 + quarto + 2
    enquanto houver blocos:
        x = pOrigem[-1]; pDestinoEsq[-3] = x; pTw[-2] = -x
        x = pOrigem[-2]; pDestinoEsq[-4] = x; pTw[-1] = -x
        x = pOrigem[-3]; pDestinoEsq[-5] = x; pTw[0]   = -x
        x = pOrigem[-4]; pDestinoEsq[-6] = x; pTw[1]   = -x
        pOrigem -= 4
        pTw += 4
        pDestinoEsq -= 4

    // Laço final
    pOrigem = saida
    pDestino = saida
    limite = param_3 + metade
    enquanto pDestino - 4 > limite:
        pDestino -= 4
        pDestino[0] = pOrigem[3]
        pDestino[1] = pOrigem[2]
        pDestino[2] = pOrigem[1]
        pDestino[3] = pOrigem[0]
        pOrigem += 4
```

Observação: os nomes de funções auxiliares e a classificação exata como FFT/IFFT são inferências, pois o código decompilado não fornece símbolos semânticos.