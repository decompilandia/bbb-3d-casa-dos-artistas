# Relatório de decompilação — `FUN_100a4ec0`

## Nome provável (inferência)
`InitProceduralNoiseAndLodGrids` — inicializa tabelas/grades procedurais usadas pelo jogo (ruído 3D + grades 3D por nível de detalhe).

## Assinatura
```c
void FUN_100a4ec0(void);
```
Sem parâmetros; opera sobre globais.

---

## Passo a passo

### Parte 1 — geração de grades 3D por LOD
1. Percorre 3 blocos de 9 `float` em `DAT_100ee8d0` (de `0x100ee8d0` até antes de `0x100ee93c`).
2. Para cada bloco:
   - Lê `n = DAT_100ee93c[lod]` (dimensão da grade).
   - Obtém ponteiro de saída em `PTR_DAT_100ee948[lod]`, armazenando em `DAT_1011a9f4`.
   - Gera `n³` triplas de floats:
     - 1º valor: `bloco[x]`
     - 2º valor: `bloco[base + y]`
     - 3º valor: `bloco[base + z]`
   - Avança para o próximo bloco de 9 floats.
3. Resultado: uma grade cartesiana 3D por LOD, com coordenadas derivadas do mesmo bloco de 9 floats.

### Parte 2 — geração de tabela de ruído/valores aleatórios
1. Percorre 27 `double` em `DAT_100ee7f8` (de `0x100ee7f8` até antes de `0x100ee8d0`).
2. Para cada amplitude `a`:
   - Gera 63 valores em `DAT_1011e920`:
     ```
     valor = FUN_10077090() * a
     ```
   - Define o 64º valor como `0.0`.
   - Avança 64 floats no destino.
3. Total gerado: `27 * 64 = 1728` floats, equivalente a um volume `12x12x12` (inferência).

---

## Globais e estruturas (offsets)

| Offset | Nome provável | Tipo inferido | Uso |
|---|---|---:|---|
| `0x100ee8d0` | `LOD_BLOCK_DATA` | `float[27]` | 3 blocos de 9 floats; amostras/parâmetros por LOD |
| `0x100ee93c` | `LOD_GRID_SIZES` | `int[3]` | dimensão `n` da grade para cada LOD |
| `0x100ee948` | `LOD_OUTPUT_BUFFERS` | `float*[3]` | buffers de saída por LOD |
| `0x1011a9f4` | `CURRENT_OUTPUT_PTR` | `float*` | ponteiro corrente de escrita |
| `0x100ee7f8` | `NOISE_AMPLITUDES` | `double[27]` | amplitudes/pesos para a tabela de ruído |
| `0x1011e920` | `NOISE_TABLE` | `float[1728]` | tabela gerada: 27 linhas de 64 floats |
| `FUN_10077090` | `RandomOrNoise()` | função sem args | provável gerador aleatório/ruído (inferência) |

---

## Chamadas importantes
- `FUN_10077090()` — chamada 63 vezes por linha de 64 valores; retorna `float10`, multiplicado pela amplitude `double` e convertido para `float`.

---

## Pseudocódigo limpo

```c
void FUN_100a4ec0(void)
{
    float *block = (float *)&DAT_100ee8d0;   // bloco atual de 9 floats
    int blockBase = 0;                      // base do bloco em floats
    int lod = 0;

    // Parte 1: grades 3D por LOD
    while ((int)block < 0x100ee93c) {
        int n = ((int *)&DAT_100ee93c)[lod];
        float **outPtr = ((float **)&PTR_DAT_100ee948)[lod];

        DAT_1011a9f4 = *outPtr;

        for (int z = 0; z < n; z++) {
            for (int y = 0; y < n; y++) {
                float *p = block; // reinicia leitura do bloco
                for (int x = 0; x < n; x++) {
                    *DAT_1011a9f4++ = *p++;                 // bloco[x]
                    *DAT_1011a9f4++ = block[blockBase + y]; // eixo Y
                    *DAT_1011a9f4++ = block[blockBase + z]; // eixo Z
                }
            }
        }

        block += 9;
        blockBase += 9;
        lod++;
    }

    // Parte 2: tabela de ruído/valores aleatórios
    float *dst = (float *)&DAT_1011e920;
    double *amp = (double *)&DAT_100ee7f8;

    while ((int)amp < 0x100ee8d0) {
        double a = *amp++;

        for (int i = 0; i < 63; i++) {
            float10 r = FUN_10077090();
            dst[i] = (float)(r * (float10)a);
        }

        dst[63] = 0.0f;
        dst += 64;
    }
}
```

---

## Observações de inferência
- Os nomes sugeridos são inferidos; o binário só expõe `FUN_100a4ec0`.
- `FUN_10077090` não tem semântica confirmada; provavelmente RNG ou função de ruído.
- A interpretação da primeira parte como "grade 3D cartesiana por LOD" é inferida a partir dos laços triplos e dos offsets.
- A interpretação da segunda parte como "volume de ruído 12x12x12" é inferida a partir de `27 * 64 = 1728` floats.