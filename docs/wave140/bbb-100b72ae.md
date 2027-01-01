# Relatório de Tradução — `FUN_100b72ae`

## 1. Nome provável

**`DecodificarFlags1bpp_Paleta2Cores`** (inferência)

Alternativas coerentes com o mesmo papel: `ExpandirMascaraDeBits`, `UnpackBitmaskParaTabela`, `Decode1bppToRGB24` (inferência).

A função é uma **rotina folha de descompactação**: converte uma sequência de *flags* de 1 bit em uma sequência de registros de 3 bytes, usando uma tabela de apenas **2 entradas** como dicionário.

---

## 2. Assinatura reconstruída

```c
void DecodificarFlags1bpp_Paleta2Cores(
    uint8_t       *dst,   // param_1 — buffer de saída
    const uint8_t *bits,  // param_2 — buffer de flags (1 bit por item)
    int            n,     // param_3 — quantidade de itens a decodificar
    const uint8_t *tab    // param_4 — tabela de 2 entradas x 4 bytes
);
```

---

## 3. Parâmetros

| Parâmetro | Tipo real provável | Papel |
|---|---|---|
| `param_1` | `uint8_t *` | Ponteiro de **destino**. Avança **3 bytes por item** (`param_1 += 3`). |
| `param_2` | `const uint8_t *` | Ponteiro para o **buffer de bits**. Lido como bitmap empacotado, **MSB-first**. |
| `param_3` | `int` | **Contagem de itens** (= quantidade de bits consumidos). Se `<= 0`, nada é feito. |
| `param_4` | `const uint8_t *` | **Tabela de dicionário**: 2 entradas consecutivas de 4 bytes cada. Entrada `0` para bit limpo, entrada `1` para bit setado. |

---

## 4. Passo a passo

1. `iVar2 = 0` — inicializa o índice do item/bit em zero. **Atenção:** o índice sempre recomeça em 0, ou seja, os bits são lidos a partir do *início* de `param_2` (o chamador é responsável por posicionar/renovar o buffer).
2. `if (0 < param_3)` — guarda de contagem; `n <= 0` sai imediatamente (o `do/while` é protegido por esse teste).
3. Para cada `i` de `0` até `n-1`:
   1. **Localiza o byte do bit:** `param_2 + (i >> 3)` — o byte que contém o bit `i`.
   2. **Monta a máscara:** `0x80 >> (i & 7)` — bit de peso mais significativo primeiro dentro do byte (bit 0 → `0x80`, bit 7 → `0x01`).
   3. **Testa o bit:** `(byte_do_bit & mascara) != 0`.
   4. **Seleciona a entrada da tabela:** se o bit for **1**, usa `param_4 + 4`; se for **0**, usa `param_4 + 0`. (O `(uint)(...) * 4` do Ghidra é exatamente o `bit ? 4 : 0`.)
   5. **Copia 3 bytes** da entrada selecionada para `param_1`, byte a byte (`+0`, `+1`, `+2`).
   6. `param_1 += 3` — avança o destino.
   7. `iVar2++`.
4. Repete até `iVar2 >= param_3`; então retorna.

---

## 5. Globais / estruturas / offsets

Nenhuma variável global, nenhuma chamada a função externa e nenhum acesso a segmento estático — a rotina é **totalmente dependente dos parâmetros**.

| Offset / expressão | Significado |
|---|---|
| `param_2 + (i >> 3)` | Byte do buffer de flags que contém o bit `i` |
| `0x80 >> (i & 7)` | Máscara do bit `i` dentro do byte (ordem **MSB-first**) |
| `param_4 + 0` | Entrada da tabela quando o bit é **0** |
| `param_4 + 4` | Entrada da tabela quando o bit é **1** |
| `param_1 + 0`, `+1`, `+2` | Os 3 bytes gravados no destino |
| `param_1 += 3` | Stride de saída = **3 bytes** |
| stride de entrada na tabela = **4 bytes** | Entrada tem 4 bytes, mas só os 3 primeiros são copiados |

**Estruturas inferidas (inferência):**
- `tab` = paleta/dicionário de **2 entradas de 4 bytes**. Como só os 3 bytes de baixo são copiados, o formato mais provável é **RGBA/ARGB de 4 bytes na origem → RGB24 de 3 bytes no destino** (inferência).
- `bits` = bitmap de **1 bpp** (1 bit por item).
- `dst` = imagem/saída de **3 bytes por pixel/item** (RGB24) (inferência).

---

## 6. Chamadas importantes

**Nenhuma.** A função não chama nada: não há `memcpy`, não há chamadas de biblioteca, não há leitura de globals. É uma rotina de *unpack* em linha, provavelmente **inlined** ou usada como *helper* interno por um decodificador maior de textura/imagem/malha do Blitz3D (inferência).

---

## 7. Interpretação funcional

Trata-se do clássico **estouro de 1 bpp → 24 bpp** (ou, mais genericamente, *run* de flags indexando uma paleta de 2 cores). Cada bit da entrada escolhe uma das duas entradas da tabela, e o registro escolhido é despejado na saída com stride 3.

Cenários plausíveis (inferência):
- Expansão de **scanline de bitmap 1bpp** para RGB24 usando paleta de 2 cores;
- Decodificação de **máscara/brush** de 1 bit (transparente/opaco) em pares de valores de 3 bytes;
- Etapa final de um decodificador de textura comprimida do Blitz3D, onde a etapa anterior já montou o buffer de bits e a paleta de 2 entradas.

---

## 8. Riscos e pré-condições

- **Sem nenhuma verificação de limites.** É responsabilidade do chamador garantir:
  - `dst` com pelo menos `n * 3` bytes livres;
  - `bits` com pelo menos `ceil(n / 8)` bytes válidos;
  - `tab` com pelo menos **8 bytes** (2 × 4).
- `n <= 0` é tratado com segurança (loop não executa).
- O cast `(byte)iVar2` na máscara é inofensivo: o deslocamento é sempre `i & 7` (0..7), logo a máscara varia de `0x80` a `0x01`.
- O índice de bit **não é persistido entre chamadas** — sempre recomeça em 0. Se o chamador precisar de um fluxo contínuo de bits, ele deve passar um ponteiro já deslocado em `param_2` (inferência).

---

## 9. Pseudocódigo limpo

```c
// Decodifica 'n' flags de 1 bit (MSB-first) em registros de 3 bytes,
// usando uma tabela de 2 entradas de 4 bytes como dicionário.
//
//   dst  : saída  (escreve n * 3 bytes)
//   bits : buffer de flags (lê ceil(n/8) bytes, a partir do bit 0)
//   n    : quantidade de itens
//   tab  : tabela [2][4]; tab[0] p/ bit=0, tab[1] p/ bit=1
//
void DecodificarFlags1bpp_Paleta2Cores(uint8_t *dst,
                                       const uint8_t *bits,
                                       int n,
                                       const uint8_t *tab)
{
    for (int i = 0; i < n; i++) {
        // Bit i do buffer, ordem MSB-first dentro do byte
        int bit = (bits[i >> 3] >> (7 - (i & 7))) & 1;

        // bit == 0 -> entrada 0 ; bit == 1 -> entrada 1
        const uint8_t *src = tab + (bit ? 4 : 0);

        // Copia apenas os 3 bytes baixos do registro (4 -> 3)
        dst[0] = src[0];
        dst[1] = src[1];
        dst[2] = src[2];

        dst += 3;
    }
}
```

**Equivalência com o Ghidra:** `0x80 >> (i & 7)` ≡ `1 << (7 - (i & 7))`; e `(uint)(bit != 0) * 4` ≡ `bit ? 4 : 0`.