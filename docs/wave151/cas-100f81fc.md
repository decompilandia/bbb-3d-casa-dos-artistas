# Relatório de Análise: `FUN_100f81fc` (Interpolação Linear em Tabela)

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Nome Original** | `FUN_100f81fc` |
| **Nome Provável** | `InterpolarTabelaSeno` / `LerpTableLookup` / `GetWaveValue` (inferência) |
| **Endereço** | `0x100F81FC` |
| **Convenção de Chamada** | `__cdecl` (padrão x86, argumento na stack, retorno em `ST(0)`) |
| **Retorno** | `float10` (valor de ponto flutuante estendido 80-bit / `long double` no x87 FPU) |
| **Parâmetros** | `float param_1` (valor de entrada normalizado, ex: tempo, ângulo ou fase) |

---

## 2. Globais e Estruturas de Dados (Offsets)

> **Nota:** Endereços baseados na imagem carregada (base `0x10000000`). Offsets relativos ao módulo.

| Símbolo Ghidra | Endereço Absoluto | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `_DAT_10103c48` | `0x10103C48` | `float` | **Fator de Escala / Frequência** (`TableScale`). Multiplica `param_1` para converter unidade de entrada em índice da tabela. |
| `_DAT_101004b0` | `0x101004B0` | `float` | **Offset de Fase / Base** (`PhaseOffset`). Subtraído do índice escalado para deslocar a onda. |
| `DAT_1012a640` | `0x1012A640` | `float[]` | **Tabela de Valores Base** (`TableBase`). Array de `float` contendo os valores discretos da forma de onda (ex: seno pré-calculado). |
| `DAT_1012a644` | `0x1012A644` | `float[]` | **Tabela de Valores Seguintes** (`TableNext`). Array de `float` contendo o valor do *próximo* índice (`index + 1`). Permite interpolação sem lógica de wrap-around complexa no código. |

**Layout de Memória Inferido (inferência):**
As duas tabelas (`DAT_1012a640` e `DAT_1012a644`) são arrays paralelos de `float` (4 bytes).
O acesso é feito via `index * 4` (deslocamento em bytes).
`DAT_1012a644` está exatamente 4 bytes após `DAT_1012a640`, sugerindo uma struct `float[2]` ou dois arrays intercalados, mas o acesso via `iVar2` (mesmo offset para ambos) confirma arrays paralelos de mesmo tamanho.

---

## 3. Análise Passo a Passo

1.  **Escalonamento e Deslocamento da Entrada**
    *   Calcula `raw_index = param_1 * TableScale - PhaseOffset`.
    *   Converte para inteiro via `ROUND` (arredondamento para o mais próximo), obtendo `iVar1` (índice inteiro base).

2.  **Cálculo do Offset de Bytes**
    *   `iVar2 = iVar1 * 4` (tamanho de `float`).

3.  **Busca dos Pontos de Controle (Vizinhos)**
    *   Carrega `y0 = TableBase[iVar1]` (endereço `DAT_1012a640 + iVar2`).
    *   Carrega `y1 = TableNext[iVar1]` (endereço `DAT_1012a644 + iVar2`).
    *   *Observação:* `TableNext` armazena explicitamente o valor do índice `iVar1 + 1`, evitando verificação de limites ou aritmética de ponteiro extra.

4.  **Cálculo do Fator de Interpolação (Peso Fracionário)**
    *   Reconverte `iVar1` para `float10` (`(float10)iVar1`).
    *   Calcula `frac = (param_1 * TableScale) - iVar1`.
    *   *Nota:* Isso recupera a parte fracionária do índice *antes* do `ROUND`. Como `iVar1` foi arredondado, `frac` representa a distância do índice arredondado ao valor real escalado. **Correção:** O código faz `param_1 * Scale` (sem subtrair `PhaseOffset` novamente aqui). Como `iVar1 = ROUND(param_1 * Scale - Offset)`, a parte fracionária calculada é relativa ao valor *com* offset. A interpolação ocorre entre `TableBase[i]` e `TableNext[i]`.

5.  **Interpolação Linear (LERP)**
    *   `resultado = frac * (y1 - y0) + y0`.
    *   Retorna em `ST(0)` (`float10`).

---

## 4. Chamadas Importantes / Intrínsecos

| Instrução / Chamada | Função |
| :--- | :--- |
| `ROUND` (provavelmente `frndint` ou chamada a `_ftol`/`_ftol2` com modo de arredondamento) | Converte `float` para `int` arredondando (não truncando). |
| Conversões `float` <-> `float10` (x87) | `fild` (int->float10), `fld` (float->float10), `fstp` (store). |
| Aritmética x87 (`fmul`, `fsub`, `fadd`) | Executa a interpolação com precisão estendida (80-bit). |

---

## 5. Pseudocódigo Limpo (C Anotado)

```c
// Globais (Endereços fixos do módulo)
extern float g_TableScale;        // 0x10103C48
extern float g_PhaseOffset;       // 0x101004B0
extern float g_WaveTableBase[];   // 0x1012A640
extern float g_WaveTableNext[];   // 0x1012A644 (valor do índice + 1)

/**
 * Realiza lookup com interpolação linear em uma tabela de forma de onda pré-calculada.
 * Usado tipicamente para gerar seno/cosseno rápido ou envelopes de áudio/visual.
 *
 * @param input Fase/Tempo normalizado (ex: 0.0 a 1.0, ou radianos).
 * @return Valor interpolado da tabela (precisão estendida 80-bit).
 */
long double InterpolarTabelaOnda(float input)
{
    // 1. Converte entrada para índice de tabela (com escala e offset de fase)
    // ROUND arredonda para o inteiro mais próximo (ex: 2.3->2, 2.6->3)
    int index = (int)ROUND( (input * g_TableScale) - g_PhaseOffset );

    // 2. Calcula parte fracionária para interpolação
    // Usa precisão estendida (float10/long double) internamente
    long double scaled_input = (long double)input * (long double)g_TableScale;
    long double fractional_weight = scaled_input - (long double)index; 
    // Nota: 'index' já contém o offset de fase embutido via ROUND.
    // O peso é a distância do valor real (escalado) para o índice inteiro arredondado.

    // 3. Busca valores vizinhos na tabela (arrays paralelos)
    float y0 = g_WaveTableBase[index];
    float y1 = g_WaveTableNext[index]; // Equivale a g_WaveTableBase[index + 1] (inferência)

    // 4. Interpolação Linear (LERP) em precisão estendida
    long double result = fractional_weight * ( (long double)y1 - (long double)y0 ) 
                       + (long double)y0;

    return result;
}
```

---

## 6. Observações Finais e Inferências

1.  **Tabela "Lookahead" (inferência):** A existência de `g_WaveTableNext` (DAT_1012a644) separada de `g_WaveTableBase` sugere que a tabela foi pré-processada para armazenar `value[i+1]` ao lado de `value[i]`. Isso otimiza o acesso em cache e remove a necessidade de `index + 1` ou checagem de `wrap-around` (fim da tabela) no *hot path*.
2.  **Sem Clamping/Wrap (inferência):** A função **não** verifica limites de `index`. Assume-se que `param_1`, `g_TableScale` e `g_PhaseOffset` são gerenciados externamente para manter `index` dentro dos limites alocados das tabelas (ou a tabela tem *guard pages* / padding).
3.  **Precisão Estendida (float10):** O uso de `float10` (registradores x87 de 80 bits) para a matemática intermediária (`scaled_input`, `fractional_weight`, `result`) garante maior precisão na interpolação do que `float` (32 bits), evitando degeneração visual/sonora em animações longas.
4.  **ROUND vs TRUNC:** O uso de `ROUND` (arredondar) em vez de `FLOOR` (truncar) desloca a janela de interpolação. Com `FLOOR`, interpola-se entre `i` e `i+1`. Com `ROUND`, interpola-se entre `i-1` e `i` (se frac < 0.5) ou `i` e `i+1` (se frac > 0.5), centrando o erro no índice inteiro mais próximo. Isso é característico de síntese de onda baseada em fase acumulada.