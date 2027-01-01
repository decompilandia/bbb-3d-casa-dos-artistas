# Relatório de Tradução — `FUN_100affeb`

## 1. Identificação

| Campo | Valor |
|---|---|
| Endereço | `0x100affeb` (runtime Blitz3D, image base `0x10000000`) |
| Nome atual | `FUN_100affeb` (sem símbolo) |
| Nome provável | `CopiarTriplosSelecionadosPorMascaraDeBits` (inferência) |
| Alternativas plausíveis | `Mesh_CopiarElementosComFlag` / `PreencherBufferRGBPorMascara` (inferência) |
| Tipo | Função **folha** (não chama nenhuma outra função, não toca em globais) |
| Retorno | `void` |

**Resumo em uma linha:** percorre `param_3` elementos; para cada índice `i`, testa o bit `i` de uma máscara em `param_2` e copia 3 bytes da origem `param_4` (ou `param_4+4`, se o bit estiver ligado) para o destino `param_1`, avançando o destino de 3 em 3 bytes.

---

## 2. Parâmetros

| Parâmetro | Tipo Ghidra | Interpretação provável |
|---|---|---|
| `param_1` | `undefined1 *` | **Ponteiro de destino** (buffer de saída). Avança **3 bytes por iteração** → elementos de tamanho 3 bytes. |
| `param_2` | `int` | **Ponteiro para máscara de bits** (bitfield), 1 bit por elemento. |
| `param_3` | `int` | **Contagem de elementos** (número de itensões do laço). Comparado com sinal (`0 < param_3`). |
| `param_4` | `int` | **Ponteiro base da origem**, com registros de **stride 4 bytes** (seleção entre deslocamento `+0` e `+4`). |

> Observação: `param_2` e `param_4` aparecem como `int` apenas porque o decompilador não inferiu ponteiros; ambos são usados como endereços.

---

## 3. Passo a passo

1. **Inicializa o contador** `iVar2 = 0` (índice do elemento atual).
2. **Guarda de entrada:** `if (0 < param_3)`. Se `param_3 <= 0` (zero ou negativo), a função **não faz nada** e retorna — não há escrita em `param_1`.
3. **Laço** (Ghidra o transformou em `do/while`, mas é um `for (i = 0; i < param_3; i++)`):
   1. **Byte da máscara:** `param_2 + (iVar2 >> 3)` → byte número `i / 8` da máscara.
   2. **Máscara de bit:** `0x80 >> (iVar2 & 7)` → bit de **peso forte primeiro (MSB-first)**: bit 0 do índice = `0x80`, bit 7 = `0x01`.
   3. **Teste:** se `(byte_mascara & bit) != 0`, o resultado booleano vale `1`, senão `0`.
   4. **Cálculo do endereço de origem:** `param_4 + (bool * 4)` → ou seja, **`param_4 + 0`** se o bit estiver desligado, **`param_4 + 4`** se estiver ligado.
   5. **Copia 3 bytes**, um a um (load/store de byte, não de dword):
      - `param_1[0] = origem[0]`
      - `param_1[1] = origem[1]`
      - `param_1[2] = origem[2]`
   6. **Avança o destino:** `param_1 += 3` (aritmética de ponteiro para `undefined1`, portanto +3 bytes).
   7. **Incrementa o índice:** `iVar2 += 1`.
4. **Termina** quando `iVar2 >= param_3`.

---

## 4. Estruturas / offsets envolvidos

Nenhuma global ou struct nomeada é referenciada. Todos os offsets são relativos aos parâmetros:

| Offset / expressão | Significado |
|---|---|
| `param_1 + 0`, `+1`, `+2` | Os 3 bytes do elemento de saída (inferência: triplo RGB / vetor de 3 componentes) |
| `param_1` stride = **3** | Tamanho do elemento de destino |
| `param_2 + (i >> 3)` | Byte `i/8` da máscara de bits |
| bit `0x80 >> (i & 7)` | Bit `i` da máscara, ordem **MSB-first** |
| `param_4 + 0` | Candidato de origem A (bit desligado) |
| `param_4 + 4` | Candidato de origem B (bit ligado) |
| `param_4` stride = **4** | Tamanho do registro de origem (inferência: dword / RGBA / valor fixo 32 bits) |
| Bytes lidos da máscara | No máximo `ceil(param_3 / 8)` bytes |
| Bytes escritos no destino | Exatamente `3 * param_3` bytes |

---

## 5. Chamadas importantes

**Nenhuma.** A função é uma folha: não há `call`, não há leitura/escrita de variáveis globais, não há alocação. É puro processamento de memória — típica de rotina auxiliar de conversão/cópia de buffers no runtime do Blitz3D.

---

## 6. Observações e riscos

- **Sem validação de ponteiros:** nenhum `NULL check` em `param_1`, `param_2` ou `param_4`.
- **Sem verificação de tamanho de buffer:** a função confia cegamente em que `param_1` tem `3 * param_3` bytes disponíveis e que a máscara em `param_2` tem `ceil(param_3/8)` bytes.
- **`param_3` com sinal:** valores negativos causam saída limpa (no-op), não loop infinito.
- **Cópia byte a byte:** os 3 stores separados sugerem que o elemento **não é alinhado** nem de tamanho potência de 2 — reforça a hipótese de registro de 3 bytes (RGB).
- **Ponto em aberto (importante):** o deslocamento da origem é **apenas `0` ou `4`**, e **não escala com `i`**. Isso significa que, na leitura literal do pseudocódigo, o mesmo par de bytes é copiado repetidamente, variando só entre duas posições. Isso é semanticamente estranho para uma rotina de "cópia de array". Duas hipóteses:
  1. **(inferência)** `param_4` realmente aponta para um par de registros de 4 bytes (ex.: duas cores/valores candidatos) e a máscara escolhe qual deles usar em cada slot de saída — padrão de *blend*/seleção entre dois valores.
  2. **(inferência)** O decompilador perdeu um escalonamento do índice (`param_4 + i*4`) e o correto seria indexar a origem pelo índice `i`, usando o bit apenas como flag. **Não há evidência no listing para confirmar isso**; a leitura literal é a de 0/4.

---

## 7. Pseudocódigo limpo

```c
/*
 * FUN_100affeb
 * -----------------------------------------------------------------------
 * Copia 'param_3' elementos de 3 bytes para 'param_1'.
 * Para cada indice i, o bit i de uma mascara em 'param_2' (ordem MSB-first)
 * escolhe qual dos dois registros de 4 bytes em 'param_4' sera a origem:
 *     bit desligado -> param_4 + 0
 *     bit ligado    -> param_4 + 4
 * (inferencia) Elemento de 3 bytes sugere triplo RGB / vetor de 3 componentes.
 * -----------------------------------------------------------------------
 */
void FUN_100affeb(undefined1 *param_1,   /* destino  (stride 3)          */
                  int         param_2,   /* mascara de bits (1 bit/elem) */
                  int         param_3,   /* contagem de elementos        */
                  int         param_4)   /* base da origem (stride 4)    */
{
    int i;

    if (param_3 <= 0)
        return;                          /* no-op para contagem <= 0 */

    for (i = 0; i < param_3; i = i + 1)
    {
        undefined1 *mascara_byte;        /* byte i/8 da mascara        */
        undefined1  bit;                 /* 0x80 >> (i % 8)            */
        undefined1 *origem;              /* param_4 + (bit ? 4 : 0)    */

        mascara_byte = *(undefined1 *)((int)param_2 + (i >> 3));
        bit          = (undefined1)(0x80 >> (i & 7));

        origem = (undefined1 *)param_4;
        if ((mascara_byte & bit) != 0)
            origem = origem + 4;

        /* copia exatamente 3 bytes, um a um */
        param_1[0] = origem[0];
        param_1[1] = origem[1];
        param_1[2] = origem[2];

        param_1 = param_1 + 3;
    }
}
```

### Equivalente em pseudo-Basic (Blitz3D) — apenas ilustrativo (inferência)

```basic
For i = 0 Until contagem
    ligado = (PeekB(mascara + i \ 8) And (128 Shr (i Mod 8))) <> 0
    If ligado Then src = base + 4 Else src = base
    PokeB dst+0, PeekB(src+0)
    PokeB dst+1, PeekB(src+1)
    PokeB dst+2, PeekB(src+2)
    dst = dst + 3
Next
```

---

## 8. Lista de inferências feitas

1. **Nome da função** — inventado a partir do comportamento; não há símbolo no binário.
2. **`param_1` = destino, `param_2` = máscara, `param_3` = contagem, `param_4` = origem** — deduzido do uso (escrita sequencial, teste de bit, comparação de laço, base de leitura).
3. **Elemento de 3 bytes = RGB / trio de componentes** — inferido do stride de saída e da cópia byte a byte.
4. **Registro de origem de 4 bytes = dword/RGBA/valor fixo** — inferido do deslocamento `+4`.
5. **Ordem MSB-first da máscara** — deduzida diretamente de `0x80 >> (i & 7)`.
6. **A ambiguidade do offset fixo `0/4`** — registrada como ponto em aberto na seção 6; **não** foi corrigida nem "suposta" no pseudocódigo, que preserva a leitura literal do decompilado.