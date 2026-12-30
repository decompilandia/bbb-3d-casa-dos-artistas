# Relatório de análise da função `FUN_100ed0b0`

## Nome provável

**`imdct36`** — transformada cosseno discreta modificada inversa de tamanho 36 (IMDCT-36), com janelamento e overlap-add.

> Inferência: a função recebe 18 coeficientes, produz 36 amostras divididas em duas metades (18 em `param_3` e 18 em `param_5`), usa coeficientes de janela e overlap com bloco anterior. Esse padrão é típico de IMDCT-36, usada em codecs de áudio como MP3. Pode corresponder também a nomes como `dct36`, `III_imdct_l` ou equivalente na biblioteca de áudio do jogo.

## Assinatura

```c
void FUN_100ed0b0(float *param_1, float *param_2, float *param_3,
                   float *param_4, float *param_5);
```

## Parâmetros

| Parâmetro | Papel provável | Tamanho mínimo inferido |
|---|---|---:|
| `param_1` | Coeficientes de entrada da MDCT; é sobrescrito durante o cálculo | 18 floats (`0..0x11`) |
| `param_2` | Bloco anterior para overlap-add | 18 floats (`0..17`) |
| `param_3` | Saída das 18 amostras novas do bloco atual | 18 floats (`0..17`) |
| `param_4` | Tabela de janela / coeficientes de síntese | 36 floats (`0..0x23`) |
| `param_5` | Buffer de saída com stride de 32 floats; recebe as 18 amostras de overlap | 18 linhas × 32 floats |

Observação: `param_5` é acessado como `param_5[band * 0x20]`, ou seja, `band * 32`. Os índices usados vão de `0` até `0x220`, cobrindo as bandas `0..17`.

## Passo a passo

1. **Transformação in-place dos 18 coeficientes de entrada**  
   `param_1` passa por duas etapas de acumulação:
   - prefixos consecutivos do fim para o início;
   - depois acumulação em posições de mesma paridade.  
   Isso prepara os coeficientes para um núcleo equivalente a DCT-IV de 18 pontos.

2. **Mistura com constantes trigonométricas**  
   Os valores acumulados são combinados usando constantes globais (`_DAT_1014...`, `_DAT_1015...`), produzindo grupos intermediários (`fVar1`, `fVar3`, `fVar4`, etc.). Essas constantes são inferidas como cossenos/senos/twiddles da transformada.

3. **Borboletas finais**  
   São formados 9 pares de valores:
   - soma → usada para duas amostras novas em `param_3`;
   - diferença → usada para duas amostras de overlap em `param_5`, somadas ao bloco anterior de `param_2`.

4. **Janelamento**  
   Cada valor intermediário é multiplicado por dois coeficientes da tabela `param_4`, gerando duas saídas por par.

5. **Overlap-add**  
   As amostras de diferença são calculadas como:
   ```c
   param_5[band * 32] = diferenca * param_4[...] + param_2[band];
   ```
   As amostras de soma são gravadas diretamente em `param_3`.

6. **Permutação de saída**  
   A ordem de escrita não é linear simples. `param_3` recebe índices em ordem `9, 8, 10, 7, 11, 6, 12, 5, 13, 4, 14, 3, 15, 2, 16, 1, 17, 0`.  
   `param_5` recebe as bandas na ordem `8, 9, 7, 10, 6, 11, 5, 12, 4, 13, 3, 14, 2, 15, 1, 16, 0, 17`.

## Mapeamento de saída dos 9 pares

| Par intermediário | `param_3` (novas) | `param_5` (overlap, bandas) |
|---|---|---|
| `fVar7` / `fVar17` | `[9]`, `[8]` | `8`, `9` |
| `fVar5` / `fVar15` | `[10]`, `[7]` | `7`, `10` |
| `fVar3` / `fVar12` | `[11]`, `[6]` | `6`, `11` |
| `fVar8` / `fVar20` | `[12]`, `[5]` | `5`, `12` |
| `fVar14` / `fVar13` | `[13]`, `[4]` | `4`, `13` |
| `fVar9` / `fVar11` | `[14]`, `[3]` | `3`, `14` |
| `fVar4` / `fVar10` | `[15]`, `[2]` | `2`, `15` |
| `fVar6` / `fVar19` | `[16]`, `[1]` | `1`, `16` |
| `fVar1` / `fVar16` | `[17]`, `[0]` | `0`, `17` |

## Globais e estruturas

### Arrays de parâmetros

- `param_1`: 18 floats, offsets `0x00` a `0x44` bytes.
- `param_2`: 18 floats, offsets `0x00` a `0x44` bytes.
- `param_3`: 18 floats, offsets `0x00` a `0x44` bytes.
- `param_4`: pelo menos 36 floats, offsets `0x00` a `0x8C` bytes (`0x00` a `0x23` em índices float).
- `param_5`: buffer com stride de 32 floats; acessos em `band * 0x20`, offset `0` dentro da linha.

### Constantes globais usadas

Todas são floats estáticos em endereços fixos. Seus valores numéricos não aparecem no decompilado, mas são inferidos como constantes trigonométricas da DCT/MDCT:

- `_DAT_10147c24`
- `_DAT_10147c28`
- `_DAT_10154154`
- `_DAT_10154158`
- `_DAT_1015415c`
- `_DAT_10148f8c`
- `_DAT_10148f90`
- `_DAT_10148f94`
- `_DAT_10148f5c`
- `_DAT_10148f60`
- `_DAT_10148f64`
- `_DAT_10148f68`
- `_DAT_10148f70`
- `_DAT_10148f74`
- `_DAT_10148f78`
- `_DAT_10148f7c`

### Chamadas importantes

Nenhuma chamada de função aparece no corpo decompilado. A função é autocontida: apenas leituras/escritas em arrays e operações aritméticas em float, incluindo constantes globais.

## Pseudocódigo limpo

```c
void imdct36(float *in, float *prev, float *out, float *window, float *overlap)
{
    // in[0..17] é transformado in-place.
    // Etapa 1: acumulação prefixada.
    for (int i = 17; i >= 2; i--) in[i] += in[i - 1];
    float s01 = in[0] + in[1];
    in[1] = s01;

    // Etapa 2: acumulação por paridade.
    for (int i = 17; i >= 3; i -= 2) in[i] += in[i - 2];
    in[3] += s01;

    // Núcleo DCT-IV / borboletas com constantes trigonométricas.
    // Os nomes C* representam as constantes globais do binário.
    float a = in[0] + C1 * in[12];   // grupos pares
    float b = ...;                    // grupos ímpares
    // ... combinações adicionais com C2, C3, C4, etc.

    // 9 pares finais.
    // Cada par gera:
    //   out[...] = (soma) * window[...];
    //   overlap[band*32] = (diferenca) * window[...] + prev[band];

    // Exemplo do primeiro par:
    float sum  = fVar17 + fVar7;
    float diff = fVar7 - fVar17;

    out[9] = sum * window[0x1b];
    out[8] = sum * window[0x1a];

    overlap[8 * 32] = diff * window[8]  + prev[8];
    overlap[9 * 32] = diff * window[9]  + prev[9];

    // Repetir para os demais 8 pares, conforme tabela de mapeamento.
}
```

> Observação: o pseudocódigo acima é uma versão simplificada. A implementação original expande manualmente todas as borboletas e usa constantes globais não nomeadas no decompilado.<|im_end|>