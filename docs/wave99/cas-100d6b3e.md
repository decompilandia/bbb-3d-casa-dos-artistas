# Relatório de tradução — `FUN_100d6b3e`

## Nome provável
`AtualizaValorSuavizado` / `InterpolaEstadoComTempo` (inferência). A função parece atualizar um estado numérico com base em um delta de tempo e em um valor obtido por `FUN_100d6bc7`.

## Assinatura
```c
float FUN_100d6b3e(uint *state, int param_2);
```

- `state`: ponteiro para estrutura/array de 6 `uint`, cujos campos são reinterpretados como `float` em várias operações.
- `param_2`: inteiro usado como fator de tempo/escala, convertido para `float`.
- Retorno: `float10`, mas efetivamente um `float` multiplicado por `(1 - fVar2)`.

## Passo a passo
1. Calcula `fVar2 = (float)param_2 * _DAT_10100614`.
2. Obtém `uVar4 = FUN_100d6bc7()`, provavelmente um contador/tempo atual (inferência).
3. Armazena `uVar4` em `state[1]` e `state[3]`.
4. Calcula a diferença entre `uVar4` e `state[2]`:
   - se `uVar4 < state[2]`, usa `0.0`;
   - caso contrário, usa `(float)(uVar4 - state[2])`.
5. Atualiza um acumulador em `state[5]`:
   - `fVar3 = fVar2 * (float)state[5] + diferença`;
   - `state[5] = (uint)fVar3`.
6. Guarda o valor antigo de `state[4]` em `fVar1`.
7. Define `state[4] = (uint)(fVar1 * fVar2)`.
8. Se `state[0] < uVar4`, recalcula `state[4]` com uma fórmula de correção/interpolação:
   - `state[4] = (uint)(((float)(uVar4 - state[0]) * _DAT_10103738) / ((1.0 - fVar2) * fVar3) + fVar1 * fVar2)`.
9. Atualiza `state[2] = uVar4`.
10. Retorna `(float)state[4] * (1.0 - fVar2)`.

## Globais e estruturas

### Globais
- `_DAT_10100614`: constante de escala usada para converter `param_2` em fator temporal (valor exato não identificado no trecho).
- `_DAT_10103738`: constante usada na correção quando `state[0] < uVar4` (valor exato não identificado no trecho).

### Estrutura apontada por `state` (`uint *`, 6 campos)
Offsets em bytes, considerando `uint` de 4 bytes:

| Índice | Offset | Uso observado |
|---|---:|---|
| `state[0]` | `0x00` | Limite/referência comparada com `uVar4`; usado na correção. |
| `state[1]` | `0x04` | Recebe `uVar4`. |
| `state[2]` | `0x08` | Valor anterior de `uVar4`; usado para diferença temporal. |
| `state[3]` | `0x0C` | Recebe `uVar4`. |
| `state[4]` | `0x10` | Valor principal/estado de saída, reinterpretado como `float`. |
| `state[5]` | `0x14` | Acumulador, reinterpretado como `float`. |

### Chamada importante
- `FUN_100d6bc7()`: retorna `uint`; sem argumentos visíveis no decompilado. Provável fonte de tempo/contador/posição atual (inferência).

## Pseudocódigo limpo
```c
float AtualizaValorSuavizado(uint *state, int param_2)
{
    float dt = (float)param_2 * C_10100614;
    uint now = FUN_100d6bc7();

    state[1] = now;
    state[3] = now;

    float delta = (now < state[2]) ? 0.0f : (float)(now - state[2]);

    float acc = dt * (float)state[5] + delta;
    state[5] = (uint)acc;

    float prevValue = (float)state[4];
    state[4] = (uint)(prevValue * dt);

    if (state[0] < now) {
        state[4] = (uint)(
            ((float)(now - state[0]) * C_10103738) /
            ((1.0f - dt) * acc) +
            prevValue * dt
        );
    }

    state[2] = now;

    return (float)state[4] * (1.0f - dt);
}
```

## Observações
- Os campos são `uint`, mas são tratados como `float` em cálculos; isso indica reinterpretação de bits ou armazenamento compactado (inferência).
- Os nomes semânticos dos campos e das constantes globais são inferências, pois o decompilado não fornece nomes simbólicos.
- `FUN_100d6bc7` não tem sua implementação mostrada; sua semântica exata não pode ser confirmada.