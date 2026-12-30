# Relatório de tradução/decompilação — `FUN_100a2cb0`

> **Inferência principal:** função de decodificação/transformação de áudio em modo de **blocos curtos** (ramo `param_4+0x10 == 2`). O trecho fornecido cobre apenas esse ramo; outros modos, se existirem, não estão no dump.

## Nome provável

`DecodificarBlocoCurto_Audio` / `IMDCT_Curto`  
*(inferência: a função escreve pares de floats com borboletas e strides 1/3, típico de IMDCT/janela curta)*

## Assinatura observada

```c
uint FUN_100a2cb0(
    void *state,        // param_1: na prática struct de leitura de bits (tratado como short*)
    float *pcmOut,      // param_2: buffer float de saída
    int *quantPtr,      // param_3: ponteiro para dados quantizados/escalas
    void *frameInfo,    // param_4: estrutura de frame/bloco
    int tableSet,       // param_5: seletor de tabelas
    int bitBudget       // param_6: orçamento/contador de bits
);
```

## Parâmetros e estruturas

### `state` (`param_1`, offsets usados)

| Offset | Tipo | Uso |
|---|---|---|
| `+0x4868` | `uint` | posição do bit atual dentro do byte (`0..7`) |
| `+0x486c` | `char **` / `char *` | ponteiro para byte atual do fluxo de bits |

### `frameInfo` (`param_4`, offsets usados)

| Offset | Uso |
|---|---|
| `+0x04` | base para `bitBudget = *(+0x04) - param_6` |
| `+0x08` | usado em `iVar22 = (0x120 - valor) >> 1` |
| `+0x10` | modo; ramo analisado exige `== 2` |
| `+0x14` | flag de seleção de tabelas (`0` ou `!=0`) |
| `+0x18` | array de índices para tabelas Huffman (`*local_2c`) |
| `+0x50` | byte/char usado em `bVar12 = valor + 1` (deslocamento de escala) |
| `+0x54` | índice da tabela secundária para a parte final |
| `+0x58 + k*4` | ponteiros para tabelas de escala para janelas não-tipo-3 |
| `+100 (0x64)` | ponteiro para tabela de escala para janela tipo 3 |

### Globais/tabelas importantes

| Global | Uso |
|---|---|
| `_DAT_100d1478` | constante float usada como fator base (`fVar1`) |
| `DAT_1010e04c / DAT_1010e050` | tabelas de codebooks selecionadas por `tableSet` |
| `DAT_10119bfc / DAT_10119c00` | tabelas auxiliares selecionadas por `tableSet` |
| `PTR_DAT_100ed56c` | tabela principal de decodificação Huffman por índice |
| `DAT_100ed568` | contagens/offsets extras para símbodo `0x0F` |
| `PTR_DAT_100ed66c` | tabela secundária para preenchimento final |
| `DAT_10111bb4` | coeficientes float para valores `1..14` |
| `DAT_10111bf0` | coeficientes float para valores estendidos (`0x0F`) |

## Passo a passo do ramo curto

1. Calcula `bVar12 = frameInfo[0x50] + 1` (deslocamento usado nas escalas).
2. Ajusta `bitBudget = frameInfo[0x04] - param_6`.
3. Define `iVar22 = (0x120 - frameInfo[0x08]) >> 1`.
4. Se `frameInfo[0x10] == 2`:
   - Inicializa contadores em `local_1c[3..6]`.
   - Seleciona codebooks conforme `frameInfo[0x14]`.
   - Define ponteiros iniciais:
     - `outHigh = pcmOut + 0x240`
     - `outLow = pcmOut`
   - Para 2 grupos (inferência de organização do dump):
     - Lê índice em `frameInfo[0x18 + grupo]`.
     - Decodifica símbodos Huffman da tabela `PTR_DAT_100ed56c[idx*2]`.
     - Cada símbodo tem dois nibbles:
       - `0`: cópia (`*outHigh = *outLow`);
       - `1..14`: lê bit de sinal e aplica coeficiente de `DAT_10111bb4`;
       - `15`: lê bits extras, obtém coeficiente de `DAT_10111bf0`, lê bit de sinal.
     - Aplica borboleta:
       - sem sinal: `outHigh = outLow - scale*coeff; outLow = outLow + scale*coeff`
       - com sinal: `outHigh = outLow + scale*coeff; outLow = outLow - scale*coeff`
     - Stride:
       - janela tipo 3: stride `1`
       - outras janelas: stride `3`
     - Atualiza contadores `local_1c[windowType+3]`.
   - Após os grupos principais, enquanto `iVar22 != 0` e `bitBudget > 0`:
     - Usa tabela secundária `PTR_DAT_100ed66c[frameInfo[0x54]*2]`.
     - Decodifica padrão de bits/sinais para preencher coeficientes restantes.
     - Copia ou aplica escala conforme bit lido.
     - Consome bits do fluxo.

## Chamadas importantes

- **Nenhuma chamada de função explícita aparece no trecho.**
- Operações relevantes são inline:
  - leitura de bits do fluxo (`state+0x4868`, `state+0x486c`);
  - consultas a tabelas globais;
  - aritmética de ponteiros em `pcmOut`.

## Pseudocódigo limpo (inferido)

```c
uint DecodeShortBlock(void *state, float *pcm, int *q, FrameInfo *fi,
                     int tableSet, int bitsIn) {
    uint bitPos = *(uint *)((char*)state + 0x4868);
    char **bitPtr = (char **)((char*)state + 0x486c);

    uint bShift = (unsigned char)fi->field_50 + 1;
    int budget = fi->field_04 - bitsIn;
    int remaining = (0x120 - fi->field_08) >> 1;

    if (fi->field_10 != 2) return ...; // não coberto pelo dump

    // seleção de tabelas
    int *codebook;
    int *aux;
    if (fi->field_14 == 0) {
        codebook = GLOBAL_1010e050[tableSet];
        aux = GLOBAL_10119c00[tableSet];
        counters[3..5] = -1;
    } else {
        codebook = GLOBAL_1010e04c[tableSet];
        aux = GLOBAL_10119bfc[tableSet];
        counters[3..5] = 2;
    }
    counters[6] = -1;

    float *outHigh = pcm + 0x240;
    float *outLow = pcm;
    float scale = GLOBAL_100d1478;

    // grupos principais
    for (int g = 0; g < 2; g++) {
        int idx = fi->indices[g];
        short *huff = GLOBAL_PTR_100ed56c[idx * 2];
        short sym = *huff;

        while (sym != 0) { // simplificado
            // decodificação Huffman com saltos por bits
            ...
            int high = sym >> 4;
            int low  = sym & 0x0F;

            // processa high
            if (high == 0x0F) {
                int extra = GLOBAL_100ed568[idx * 2]; // inferência de layout
                int extVal = (extra == 0) ? 0 : readBits(extra);
                int sign = readBit();
                float coeff = GLOBAL_10111bf0[extVal];
                butterfly(outHigh, outLow, scale, coeff, sign);
            } else if (high == 0) {
                *outHigh = *outLow;
            } else {
                int sign = readBit();
                float coeff = GLOBAL_10111bb4[high];
                butterfly(outHigh, outLow, scale, coeff, sign);
                budget--;
            }

            outHigh += stride;
            outLow += stride;

            // processa low de forma análoga
            ...
        }
    }

    // preenchimento final dos coeficientes restantes
    while (remaining != 0 && budget > 0) {
        short *huff2 = GLOBAL_PTR_100ed66c[fi->field_54 * 2];
        short run = *huff2;
        // decodificação de run/sinal
        ...
        // copia ou aplica escala conforme bits
        ...
    }

    return ...; // valor não determinado no trecho
}
```

### Função auxiliar inferida

```c
void butterfly(float *high, float *low, float scale, float coeff, int sign) {
    if (!sign) {
        *high = *low - scale * coeff;
        *low  = *low + scale * coeff;
    } else {
        *high = *low + scale * coeff;
        *low  = *low - scale * coeff;
    }
}
```

## Observações finais

- O dump está **truncado**, especialmente na parte final; detalhes exatos de incremento de ponteiros/contadores podem diferir.
- `param_1` é declarado como `short *`, mas é usado como estrutura de estado de bits; isso é inconsistência típica de decompilação.
- A interpretação como áudio/IMDCT é **inferência** baseada no padrão de borboletas, strides e tabelas.