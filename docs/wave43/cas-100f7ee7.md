# Relatório de tradução — `FUN_100f7ee7`

## Nome provável (inferência)
`AvaliarCanalAnimacao` / `ProcessarTrackDeAnimacao` — função que avalia um canal/track de animação e retorna um buffer de floats com valores processados, mais um valor final de progresso/interpolação.

## Assinatura observada
```c
int FUN_100f7ee7(int param_1, int param_2);
```
- `param_1`: ponteiro/objeto principal (contexto do objeto/mesh/animação).
- `param_2`: ponteiro para descritor do canal/track.
- Retorno: ponteiro para buffer alocado de `float` (ou `0` em falha).

## Parâmetros e campos usados

### `param_2`
- `param_2 + 0x04`: `count` — quantidade total de elementos/floats do track.
- `param_2 + 0x14`: ponteiro `D` para descritor auxiliar do canal.

### Descritor `D = *(param_2 + 0x14)`
- `D + 0x0c`: `bits` — usado como quantidade de bits para normalização: `(1 << (bits & 0x1f)) - 1`.
- `D + 0x10`: `scale` — fator de escala/máximo usado no valor final.
- `D + 0x14`: `sampleCount` — quantidade de amostras/entradas; também limite para índice encontrado.
- `D + 0x18 + iVar6 * 4`: índice de grupo/entrada na tabela de estruturas de tamanho `0x28`.

### `param_1`
- `param_1 + 0x04`: contexto passado para buscas/avaliações (`ctx`).
- `param_1 + 0x40`: ponteiro `A`.
- `A + 0x04`: ponteiro `B`.
- `B + 0x1c`: ponteiro `C`.
- `C + 0xb20`: base de array de estruturas de tamanho `0x28`.
- Estrutura em `C + 0xb20 + index * 0x28`:
  - offset `+0x00`: `groupCount` — quantidade de floats por grupo/bloco.

## Passo a passo

1. Obtém `D = *(param_2 + 0x14)`.
2. Define `ctx = param_1 + 4`.
3. Chama `FUN_100f53d0(ctx, D->bits)` e guarda em `iVar4`.
   - Se `iVar4 <= 0`, retorna `0`.
4. Lê `bits = D->bits` e `scale = D->scale`.
5. Converte `D->sampleCount` com `FUN_100f4a6c(D->sampleCount)`.
6. Busca índice com `FUN_100f53d0(ctx, valorConvertido)`.
   - Se índice for `-1` ou `>= D->sampleCount`, retorna `0`.
7. Seleciona estrutura de grupo:
   - `index = D->indices[iVar6]` (em `D + 0x18 + iVar6*4`);
   - `group = baseArray + index * 0x28`, onde `baseArray = C + 0xb20`.
8. Aloca buffer:
   - tamanho em bytes: `(*(param_2 + 4) + group->groupCount) * 4 + 4`;
   - ponteiro retornado em `buffer`.
9. Primeira passagem: preenche o buffer em blocos de `group->groupCount`.
   - Cursor `pos` inicia em `0`.
   - Enquanto `pos < count`:
     - chama `FUN_100f5a4b(group, buffer + pos, ctx, group->groupCount)`;
     - se retornar `-1`, retorna `0`;
     - `pos += group->groupCount`.
10. Segunda passagem: aplica deslocamento cumulativo por grupo.
    - `baseOffset = 0.0`.
    - Cursor `cur = 0`.
    - Enquanto `cur < count`:
      - se `group->groupCount > 0`:
        - para cada float do grupo:
          - `buffer[cur] = baseOffset + buffer[cur]`;
          - `cur++`;
      - `baseOffset = buffer[cur - 1]` (último float do grupo recém-processado).
11. Escreve valor final em `buffer[count]`:
    - `buffer[count] = (iVar4 / ((1 << (bits & 0x1f)) - 1)) * scale`.
12. Retorna `buffer`.

## Chamadas importantes

- `FUN_100f53d0(ctx, key)` — busca/avaliação de chave no contexto; retorno usado como índice/quantidade/progresso.
- `FUN_100f4a6c(value)` — conversão/quantização de `D->sampleCount` para chave de busca.
- `FUN_100f07bd(param_1, size)` — alocação de buffer de floats.
- `FUN_100f5a4b(group, dest, ctx, groupCount)` — preenchimento/avaliação de um bloco do track; `-1` indica falha.

## Globais/estruturas (offsets)

| Base | Offset | Significado inferido |
|---|---:|---|
| `param_2` | `+0x04` | quantidade total de floats do track |
| `param_2` | `+0x14` | ponteiro para descritor `D` |
| `D` | `+0x0c` | bits de normalização |
| `D` | `+0x10` | escala/máximo |
| `D` | `+0x14` | quantidade de amostras |
| `D` | `+0x18 + i*4` | índice de grupo na tabela `C + 0xb20` |
| `param_1` | `+0x04` | contexto de busca/avaliação |
| `param_1` | `+0x40` | ponteiro `A` |
| `A` | `+0x04` | ponteiro `B` |
| `B` | `+0x1c` | ponteiro `C` |
| `C` | `+0xb20` | base do array de estruturas de tamanho `0x28` |
| estrutura do array | `+0x00` | `groupCount` |

## Pseudocódigo limpo

```c
int AvaliarCanalAnimacao(void *obj, void *track)
{
    DescritorCanal *D = *(DescritorCanal **)((char *)track + 0x14);
    void *ctx = (char *)obj + 4;

    int iVar4 = BuscarNoContexto(ctx, D->bits);
    if (iVar4 <= 0)
        return 0;

    unsigned int bits = D->bits;
    int scale = D->scale;

    unsigned int chave = ConverterAmostras(D->sampleCount);
    int idx = BuscarNoContexto(ctx, chave);
    if (idx == -1 || idx >= D->sampleCount)
        return 0;

    Grupo *grupo = (Grupo *)(
        *(char **)(*(char **)(*(char **)(*(char **)((char *)obj + 0x40) + 4) + 0x1c) + 0xb20)
        + D->indices[idx] * 0x28
    );

    int count = *(int *)((char *)track + 4);

    float *buffer = (float *)AlocarBuffer(
        obj,
        (count + grupo->groupCount) * 4 + 4
    );

    int pos = 0;
    if (count > 0) {
        do {
            int r = AvaliarGrupo(grupo, buffer + pos, ctx, grupo->groupCount);
            if (r == -1)
                return 0;
            pos += grupo->groupCount;
        } while (pos < count);
    }

    float baseOffset = 0.0f;
    int cur = 0;
    if (count > 0) {
        do {
            int n = 0;
            if (grupo->groupCount > 0) {
                float *p = buffer + cur;
                do {
                    n++;
                    cur++;
                    *p = baseOffset + *p;
                    p++;
                } while (n < grupo->groupCount);
            }
            baseOffset = buffer[cur - 1];
        } while (cur < count);
    }

    buffer[count] = ((float)iVar4 / (float)((1u << (bits & 0x1f)) - 1)) * (float)scale;

    return (int)buffer;
}
```