# Relatório de Análise: `FUN_1000a5ae`

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1000A5AE` |
| **Convenção** | `__fastcall` (provavelmente `param_1` em `ECX`/`EDX`) |
| **Retorno** | `float10` (ponto flutuante estendido 80-bit, `ST(0)` x87) |
| **Nome Sugerido** | `CalcularAnguloInclinadoNegativo` ou `GetNegativePitchAngle` **(inferência)** |
| **Parâmetro** | `float *param_1` — Ponteiro para vetor 3D (provavelmente `x, y, z`) **(inferência)** |

---

## 2. Parâmetros e Estruturas (Offsets)
A função acessa `param_1` como um array de 3 `floats`. Assume-se layout padrão de vetor 3D:

| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `float` | `x` | Componente X do vetor |
| `+0x04` | `float` | `y` | Componente Y do vetor (eixo vertical?) |
| `+0x08` | `float` | `z` | Componente Z do vetor |

> **Nota:** Nenhuma global é acessada diretamente neste trecho.

---

## 3. Chamadas Importantes (Imports/Internas)
| Endereço | Nome Genérico | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_10077514` | `sqrt` | `double sqrt(double)` | Raiz quadrada (provavelmente `sqrt` do CRT ou wrapper Blitz3D). |
| `FUN_100774e0` | `atan2` | `double atan2(double y, double x)` | Arco tangente de 2 argumentos (retorna ângulo em radianos). |

---

## 4. Passo a Passo (Lógica Matemática)
1.  **Calcula quadrados das componentes horizontais**:
    - `xx = param_1[0] * param_1[0]`  (`x²`)
    - `zz = param_1[2] * param_1[2]`  (`z²`)
2.  **Soma e raiz quadrada** → magnitude no plano XZ (distância horizontal):
    - `distXZ = sqrt(xx + zz)`
3.  **Calcula ângulo (atan2)** entre componente vertical (`y`) e distância horizontal:
    - `angulo = atan2(param_1[1], distXZ)`
    - Equivale ao **ângulo de elevação (pitch)** do vetor em relação ao plano XZ.
4.  **Inverte o sinal** e retorna:
    - `return -angulo`

---

## 5. Pseudocódigo Limpo (C-style)

```c
// Calcula o negativo do ângulo de elevação (pitch) de um vetor 3D
// em relação ao plano XZ. Retorna radianos em float10 (ST0).
float10 __fastcall CalcularAnguloInclinadoNegativo(const float *vetor)
{
    // Magnitude horizontal: sqrt(x^2 + z^2)
    double distXZ = sqrt( (double)(vetor[0] * vetor[0] + vetor[2] * vetor[2]) );

    // Ângulo entre Y (vertical) e o plano XZ: atan2(y, distXZ)
    double angulo = atan2( (double)vetor[1], distXZ );

    // Retorna negativo (inversão de convenção: ex.: olhar para cima = negativo)
    return - (float10)angulo;
}
```

---

## 6. Observações Finais
- A função é puramente matemática, sem efeitos colaterais ou acesso a estado global.
- O uso de `float10` (`long double`/`extended precision`) é típico do backend x87 do Blitz3D/BlitzMax.
- A inversão de sinal (`-fVar1`) sugere convenção de coordenadas onde **pitch positivo aponta para baixo** (comum em engines onde Y é "up" mas rotação de câmera inverte eixo). **(inferência)**