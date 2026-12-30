# Relatório de decompilação — `FUN_100edbb0`

## Nome provável
`FUN_100edbb0` — provável rotina de **inicialização de tabelas/estruturas procedurais** (ruído + triples de vértices/coordenadas).  
*Inferência: nome original não disponível no binário; a função não recebe parâmetros e inicializa buffers globais.*

## Assinatura
```c
void FUN_100edbb0(void);
```
- **Parâmetros:** nenhum.
- **Retorno:** `void`.

## Visão geral
A função possui duas fases:

1. **Geração de triples float** a partir de grupos de 9 floats, gravando em buffers apontados por uma tabela de ponteiros.
2. **Geração de tabela de ruído/valores aleatórios escalados**, com 27 blocos de 64 floats cada.

---

## Fase 1 — Geração de triples

### Estruturas/globais envolvidas

| Endereço / símbodo | Tipo provável | Descrição |
|---|---:|---|
| `0x101231a8` | `float[27]` | Dados-fonte: 3 grupos de 9 floats. |
| `0x10123214` | `int[3]` | Contagens `n` usadas nos loops. |
| `0x10123220` | `void*[3]` / `float**` | Tabela de ponteiros para buffers de saída. |
| `0x10154f50` | `float**` | Ponteiro global para o buffer de saída atual. |
| `FUN_1009a9f0` | função | Não usada nesta fase. |

### Comportamento
- `local_1c` percorre os grupos de floats de `0x101231a8` até `0x10123214`, ou seja, **3 grupos** (incremento de 9 floats).
- `iVar5` é o deslocamento do grupo atual em floats (0, 9, 18).
- Para cada grupo:
  - `iVar1 = counts[block]` (valor não visível no decompilado; inferido como provavelmente `3`).
  - `DAT_10154f50 = outPtrs[block]`.
  - Executa três loops aninhados, gerando `n × n × n` triples:
    - 1º float: elemento avançado do grupo (`group[c]`);
    - 2º float: `group[b]`;
    - 3º float: `group[a]`.
- Cada triple ocupa 3 floats consecutivos no buffer de saída.

### Pseudocódigo da fase 1
```c
float *groups = (float*)0x101231a8;          // 3 grupos de 9 floats
int   *counts = (int*)0x10123214;           // 3 contagens
void **outTables = (void**)0x10123220;       // 3 buffers de saída
float **curOut = (float**)0x10154f50;

for (int block = 0, groupOffset = 0;
     (float*)(groups + groupOffset) < (float*)0x10123214;
     block++, groupOffset += 9)
{
    int n = counts[block];
    *curOut = (float*)outTables[block];

    float *g = groups + groupOffset;

    for (int a = 0; a < n; a++) {          // local_20
        for (int b = 0; b < n; b++) {      // local_18
            float *p = g;
            for (int c = 0; c < n; c++) {  // iVar4
                *(*curOut)++ = *p++;        // g[c]
                *(*curOut)++ = g[b];
                *(*curOut)++ = g[a];
            }
        }
    }
}
```

---

## Fase 2 — Geração de tabela de ruído/valores aleatórios

### Estruturas/globais envolvidas

| Endereço / símbodo | Tipo provável | Descrição |
|---|---:|---|
| `0x101230d0` | `double[27]` | Amplitudes usadas para escalar valores aleatórios. |
| `0x101231a8` | limite | Fim da tabela de doubles / início dos floats da fase 1. |
| `0x10158940` | `float[27*64]` | Tabela de saída: 27 blocos de 64 floats. |
| `FUN_1009a9f0` | função | Provável gerador de número aleatório em ponto flutuante. |

### Comportamento
- Percorre 27 doubles em `0x101230d0`.
- Para cada amplitude `dVar2`:
  - Escreve **63 valores** aleatórios escalados por `dVar2`.
  - Escreve um **64º valor igual a `0.0f`**.
- Avança o ponteiro de saída em 64 floats (`0x40` floats).
- Total gerado: `27 × 64 = 1728` floats.

### Pseudocódigo da fase 2
```c
float  *outNoise = (float*)0x10158940;
double *amps    = (double*)0x101230d0;

while (amps < (double*)0x101231a8) {
    double amp = *amps++;

    float *dst = outNoise;
    for (int i = 0; i < 63; i++) {          // iVar5 = 0x3f
        float r = (float)FUN_1009a9f0();    // provável Rnd()
        *dst++ = r * (float)amp;
    }
    *dst = 0.0f;                            // 64º elemento

    outNoise += 64;
}
```

---

## Pseudocódigo limpo completo
```c
void FUN_100edbb0(void)
{
    float *groups = (float*)0x101231a8;     // 3 grupos de 9 floats
    int   *counts = (int*)0x10123214;       // 3 contagens
    void **outTables = (void**)0x10123220;  // 3 buffers de saída
    float **curOut = (float**)0x10154f50;

    // Fase 1: gera n*n*n triples por grupo
    for (int block = 0, groupOffset = 0;
         (float*)(groups + groupOffset) < (float*)0x10123214;
         block++, groupOffset += 9)
    {
        int n = counts[block];
        *curOut = (float*)outTables[block];

        float *g = groups + groupOffset;

        for (int a = 0; a < n; a++) {
            for (int b = 0; b < n; b++) {
                float *p = g;
                for (int c = 0; c < n; c++) {
                    *(*curOut)++ = *p++;   // g[c]
                    *(*curOut)++ = g[b];
                    *(*curOut)++ = g[a];
                }
            }
        }
    }

    // Fase 2: gera 27 blocos de 64 floats
    float  *outNoise = (float*)0x10158940;
    double *amps    = (double*)0x101230d0;

    while (amps < (double*)0x101231a8) {
        double amp = *amps++;

        float *dst = outNoise;
        for (int i = 0; i < 63; i++) {
            float r = (float)FUN_1009a9f0(); // provável aleatório
            *dst++ = r * (float)amp;
        }
        *dst = 0.0f;

        outNoise += 64;
    }
}
```

---

## Observações e inferências
- A quantidade de grupos da fase 1 é inferida como **3**, com base na distância entre `0x101231a8` e `0x10123214` (108 bytes = 27 floats = 3 × 9).
- A quantidade de blocos da fase 2 é inferida como **27**, com base na distância entre `0x101230d0` e `0x101231a8` (216 bytes = 27 doubles).
- `FUN_1009a9f0` é tratado como provável gerador de número aleatório, mas sua semântica exata não pode ser confirmada apenas por este trecho.
- Os valores de `counts` e os ponteiros de saída são definidos estaticamente em dados globais; seus valores concretos não aparecem no decompilado fornecido.
- A função parece ser uma **rotina de inicialização global**, não uma função de gameplay chamada por frame.