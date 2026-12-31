# Relatório de tradução — `FUN_100dff7a`

## Nome provável
`AtualizarTrilhaDeAnimacao` / `AvancarKeyframesDeTrilha`  
*(inferência: função avança uma trilha de keyframes de 3 bytes, interpola valor e atualiza estado)*

## Assinatura
```c
void FUN_100dff7a(
    uint *estado,          // param_1
    void *objeto,          // param_2
    int quantidade,        // param_3
    void *keyframes,       // param_4
    byte flags,            // param_5
    uint indiceSaltoA,     // param_6
    int limiarA,           // param_7
    uint indiceSaltoB,     // param_8
    uint limiarB,          // param_9
    byte flagSaida         // param_10
);
```

## Estruturas inferidas

### Estado (`param_1`, array de `uint`)
| Offset em bytes | Campo | Uso |
|---|---|---|
| `+0` | `tempo` | tempo/posição atual da trilha |
| `+4` | `indiceKeyframe` | índice do keyframe atual |
| `+8` | `acumulador` | valor interpolado em ponto fixo 16.16 |
| `+12` | `valorSaida` | valor final interpolado, em 8 bits |
| `+16` | `passo` | delta por unidade de tempo |
| `+20` | `finalizado` | byte de estado, escrito como `1` em caso de fim |

### Keyframe (`param_4`, registros de 3 bytes)
| Offset no registro | Campo |
|---|---|
| `+0` | `valor` (`char`, 8 bits) |
| `+1` | `tempo` (`ushort`, 16 bits) |

### Objeto (`param_2`)
| Offset | Campo |
|---|---|
| `+0x20` | byte de flags, recebe `param_10` via OR |
| `+0x94` | `char` usado como condição de controle |

## Parâmetros
- `param_1`: estado mutável da trilha.
- `param_2`: objeto associado; recebe flag de saída em `+0x20` e é consultado em `+0x94`.
- `param_3`: quantidade de keyframes *(inferência)*.
- `param_4`: base do array de keyframes de 3 bytes.
- `param_5`: flags de controle; bit 1 (`0x02`) e bit 2 (`0x04`) ativam saltos especiais.
- `param_6`: índice de salto A.
- `param_7`: limiar A para ativar salto A.
- `param_8`: índice de salto B.
- `param_9`: limiar B para ativar salto B.
- `param_10`: byte ORado em `objeto->flags` ao final.

## Passo a passo
1. Se `indiceKeyframe < quantidade` e `tempo == keyframes[indiceKeyframe].tempo`:
   - entra em laço de processamento de keyframes no mesmo instante.
2. No laço:
   - lê keyframe atual e o próximo.
   - Se não estiver no modo de salto B (`flags & 2` desligado, ou índice abaixo de `limiarB`, ou `objeto[0x94] != 0`):
     - Se não estiver no modo de salto A (`flags & 4` desligado, ou índice abaixo de `limiarA`):
       - avança normalmente para o próximo keyframe.
       - Se for o último keyframe: grava seu valor em `valorSaida`, marca `finalizado = 1` e retorna.
       - Calcula `deltaTempo = proximo.tempo - atual.tempo`.
       - Calcula `passo = ((proximo.valor - atual.valor) << 16) / deltaTempo`, ou `0` se `deltaTempo == 0`.
       - `acumulador = atual.valor << 16`.
       - `indiceKeyframe++`.
       - Se `tempo != keyframes[indiceKeyframe].tempo`, sai para o incremento final.
       - Caso contrário, continua o laço.
     - Caso contrário, modo de salto A:
       - `indiceKeyframe = indiceSaltoA`.
       - Se `limiarA <= indiceSaltoA`: grava `keyframes[indiceSaltoA].valor` em `valorSaida` e retorna.
       - Caso contrário: `tempo = keyframes[indiceSaltoA].tempo - 1` e continua o laço.
   - Caso contrário, modo de salto B:
     - `indiceKeyframe = indiceSaltoB`.
     - Se `limiarB == indiceSaltoB`: grava `keyframes[indiceAtual].valor` em `valorSaida` e retorna.
     - Caso contrário: `tempo = keyframes[indiceSaltoB].tempo - 1` e continua o laço.
3. Se não houve processamento de keyframe no instante atual, ou se `indiceKeyframe >= quantidade`:
   - `acumulador += passo`.
   - Se `acumulador < 0`, zera `acumulador`.
4. `tempo++`.
5. `valorSaida = acumulador >> 16`.
6. `objeto->flags |= flagSaida`.

## Globais / estruturas
- Não há globais explícitas no decompilado; todo acesso é indireto por ponteiros.
- Aritmética de ponto fixo 16.16 é usada para interpolação.
- Não há chamadas de função identificáveis no trecho.

## Chamadas importantes
- Nenhuma chamada de função externa no decompilado.
- Operações relevantes: leitura/escrita de memória, divisão inteira, deslocamentos de bits, OR de flags.

## Pseudocódigo limpo
```c
void AtualizarTrilhaDeAnimacao(
    EstadoTrilha *e, Objeto *obj, int qtd, Keyframe *kf,
    byte flags, uint saltoA, int limiarA, uint saltoB, uint limiarB, byte flagSaida)
{
    if (e->indiceKeyframe < qtd && e->tempo == kf[e->indiceKeyframe].tempo) {
        for (;;) {
            uint u = e->indiceKeyframe;
            int valorAtual = kf[u].valor;
            Keyframe *prox = &kf[u + 1];

            int modoB = (flags & 2) && (int)u >= (int)limiarB && obj->campo94 == 0;
            if (!modoB) {
                int modoA = (flags & 4) && (int)u >= limiarA;
                if (!modoA) {
                    if (u == (uint)qtd - 1) {
                        e->valorSaida = valorAtual;
                        e->finalizado = 1;
                        return;
                    }

                    int dt = prox->tempo - kf[u].tempo;
                    e->passo = (dt == 0)
                        ? 0
                        : ((prox->valor - valorAtual) << 16) / dt;

                    e->acumulador = valorAtual << 16;
                    e->indiceKeyframe = u + 1;

                    if (e->tempo != kf[u + 1].tempo)
                        break;

                    continue;
                }

                e->indiceKeyframe = saltoA;
                if (limiarA <= (int)saltoA) {
                    e->valorSaida = kf[saltoA].valor;
                    return;
                }
                e->tempo = kf[saltoA].tempo - 1;
                continue;
            }

            e->indiceKeyframe = saltoB;
            if (limiarB == saltoB) {
                e->valorSaida = valorAtual;
                return;
            }
            e->tempo = kf[saltoB].tempo - 1;
            continue;
        }
    } else if (e->indiceKeyframe < qtd) {
        e->acumulador += e->passo;
        if (e->acumulador < 0)
            e->acumulador = 0;
    }

    e->tempo++;
    e->valorSaida = e->acumulador >> 16;
    obj->flags |= flagSaida;
}
```