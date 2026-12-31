# Relatório de análise: `FUN_100f4c9a`

## Nome provável (inferência)
`GerarBufferAudioFloat` / renderizador de buffer PCM float a partir de uma estrutura de configuração de canal/voz.

## Assinatura observada
```c
int FUN_100f4c9a(int *param_1, int param_2, int *param_3)
```

- `param_1`: ponteiro para estrutura de configuração (array de `int`).
- `param_2`: número de canais de destino no buffer alocado (inferência).
- `param_3`: ponteiro para array de índices de canais de destino, ou `NULL` (inferência).
- Retorno: ponteiro para buffer `float` alocado, ou `0` se o modo não for `1` nem `2`.

## Estrutura inferida em `param_1` (índices de `int`, offsets em bytes)

| Campo | Offset bytes | Uso observado | Significado provável |
|---|---:|---|---|
| `[0]` | 0 | `*param_1`, stride de saída, limite de amostras | amostras por canal |
| `[1]` | 4 | limite do laço externo | número de canais/vozes de origem |
| `[2]` | 8 | `piVar2[2] + índice` como `char *` | flags de ativação por canal de origem |
| `[4]` | 16 | argumento de `FUN_100f4a7c` | parâmetro de frequência/fase/base (inferência) |
| `[6]` | 24 | flag de acumulação/feedback | habilita acumulador `local_18`/`local_c` |
| `[7]` | 28 | `piVar2[7] + (amostras * canal + amostra) * 4` | array de entrada `int` no modo 2 |
| `[8]` | 32 | comparado com `1` e `2` | modo de geração |

## Passo a passo

1. Guarda `param_1` em `piVar2` e zera `local_8` (contador de canal de destino).
2. Só executa se `param_1[8]` for `1` ou `2`; caso contrário retorna `0`.
3. Calcula:
   - `fVar7 = FUN_100f4a7c()` (inferência: valor base/fase inicial).
   - `fVar8 = FUN_100f4a7c(param_1[4])` (inferência: ganho/frequência).
4. Aloca buffer com `FUN_100d25e1(0, *param_1 * param_2 * 4, arquivo_fonte, 0xbd)`:
   - tamanho em bytes = `campo0 * param_2 * 4`;
   - portanto `campo0 * param_2` floats.
5. **Modo 1** (`param_1[8] == 1`):
   - chama `FUN_100f4c2f()` (inferência: preparação/reset de estado).
   - itera `i` de `0` até `campo1 - 1` (canais de origem).
   - se `param_3 == NULL` ou a flag `*(char *)(campo2 + i)` for diferente de `'\0'`:
     - zera acumulador `local_18`;
     - itera `j` de `0` até `campo0 - 1` (amostras):
       - `fVar9 = FUN_100f8973()` (inferência: ruído/oscilador);
       - `fVar9 = fVar9 * fVar8 + local_18 + fVar7`;
       - se `campo6 != 0`, atualiza `local_18 = fVar9`;
       - calcula índice de destino:
         - se `param_3 == NULL`: `campo0 * local_8 + j`;
         - senão: `campo0 * (*local_c) + j`, onde `local_c` percorre `param_3`;
       - grava `*(float *)(buffer + índice * 4) = fVar9`;
     - incrementa `local_8` e avança `local_c`.
6. **Modo 2** (`param_1[8] == 2`):
   - itera `i` de `0` até `campo1 - 1`.
   - se canal ativo (mesma regra de flag):
     - `local_c = 0` (acumulador);
     - itera `j` de `0` até `campo0 - 1`:
       - lê entrada `*(int *)(campo7 + (campo0 * i + j) * 4)`;
       - `fVar9 = FUN_100f8973((double)entrada)`;
       - `fVar9 = fVar9 * fVar8 + local_c + fVar7`;
       - se `campo6 != 0`, atualiza `local_c = fVar9`;
       - índice de destino:
         - se `param_3 == NULL`: `campo0 * local_8 + j`;
         - senão: `campo0 * (*param_1_cursor) + j`;
       - grava float no buffer;
     - incrementa `local_8` e avança ponteiro em `param_3`.
7. Retorna `iVar3` (buffer) nos modos válidos.

## Chamadas importantes

- `FUN_100f4a7c()` / `FUN_100f4a7c(param_1[4])`: auxiliares desconhecidos; provável obtenção de base/frequência/ganho (inferência).
- `FUN_100d25e1(0, tamanho, fonte, 0xbd)`: alocador com metadados de depuração; retorna buffer.
- `FUN_100f4c2f()`: preparação/reset chamada apenas no modo 1 (inferência).
- `FUN_100f8973()` / `FUN_100f8973(double)`: transformação/gerador usado para calcular cada amostra (inferência).

## Pseudocódigo limpo

```c
float *GerarBufferAudioFloat(ConfigAudio *cfg, int canaisDestino, int *mapaDestino)
{
    int *p = cfg;
    int canalDestino = 0;

    if (cfg->modo != 1 && cfg->modo != 2)
        return NULL;

    float base = FUN_100f4a7c();
    float ganho = FUN_100f4a7c(cfg->parametro);

    float *buffer = (float *)FUN_100d25e1(
        0,
        cfg->amostrasPorCanal * canaisDestino * sizeof(float),
        "F:\\dev\\fmodsrc372win\\ogg_vorbis\\...",
        0xbd
    );

    if (cfg->modo == 1) {
        FUN_100f4c2f();

        for (int i = 0; i < cfg->numCanaisOrigem; i++) {
            if (mapaDestino == NULL || cfg->flags[i] != '\0') {
                float acumulador = 0.0f;

                for (int j = 0; j < cfg->amostrasPorCanal; j++) {
                    float v = FUN_100f8973();
                    v = v * ganho + acumulador + base;

                    if (cfg->feedback)
                        acumulador = v;

                    int idxDestino;
                    if (mapaDestino == NULL)
                        idxDestino = canalDestino;
                    else
                        idxDestino = mapaDestino[canalDestino];

                    buffer[cfg->amostrasPorCanal * idxDestino + j] = v;
                }

                canalDestino++;
                if (mapaDestino != NULL)
                    mapaDestino++;
            }
        }
    } else if (cfg->modo == 2) {
        for (int i = 0; i < cfg->numCanaisOrigem; i++) {
            if (mapaDestino == NULL || cfg->flags[i] != '\0') {
                float acumulador = 0.0f;

                for (int j = 0; j < cfg->amostrasPorCanal; j++) {
                    int entrada = cfg->entrada[cfg->amostrasPorCanal * i + j];
                    float v = FUN_100f8973((double)entrada);
                    v = v * ganho + acumulador + base;

                    if (cfg->feedback)
                        acumulador = v;

                    int idxDestino;
                    if (mapaDestino == NULL)
                        idxDestino = canalDestino;
                    else
                        idxDestino = *mapaDestino;

                    buffer[cfg->amostrasPorCanal * idxDestino + j] = v;
                }

                canalDestino++;
                if (mapaDestino != NULL)
                    mapaDestino++;
            }
        }
    }

    return buffer;
}
```