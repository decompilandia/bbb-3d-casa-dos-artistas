# Relatório de Análise: `FUN_100b28ed` (Interpolação Linear em Tabela)

## 1. Assinatura e Nome Provável
*   **Nome Original:** `FUN_100b28ed`
*   **Nome Sugerido:** `InterpolarTabelaLinear` / `LerpTableLookup`
*   **Assinatura:** `float10 InterpolarTabelaLinear(float indice_normalizado)`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, argumento na stack, retorno em `ST(0)`)

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `float` | Valor de entrada normalizado (geralmente entre `0.0` e `1.0`, mas pode extrapolar), representando a posição lógica na tabela. |

## 3. Globais e Estruturas de Dados (Offsets)
A função acessa três variáveis globais principais. Os endereços base sugerem um bloco de dados estáticos (`.data` ou `.bss`).

| Endereço | Símbolo Ghidra | Tipo Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100d3b58` | `_DAT_100d3b58` | `float` | **Fator de Escala (`g_TableScale`)**. Multiplica `param_1` para converter o índice normalizado no índice real da tabela (ex: `TamanhoTabela - 1`). |
| `0x100d3840` | `_DAT_100d3840` | `float` | **Offset Base (`g_TableOffset`)**. Subtraído do índice escalado (provavelmente `0.0` ou `0.5` para alinhamento de centro de texel/amostra). |
| `0x100f62e0` | `DAT_100f62e0` | `float[]` | **Tabela de Dados (`g_TableData`)**. Array de `float` contendo os valores a serem interpolados. Acessado com stride de 4 bytes (sizeof(float)). |

> **Nota sobre `DAT_100f62e4`**: Endereço base + 4 bytes. Acessa o elemento `i+1` da tabela.

## 4. Passo a Passo (Lógica Interna)
1.  **Escalonamento e Deslocamento:** Calcula `indice_real = param_1 * g_TableScale - g_TableOffset`.
2.  **Quantização (Índice Inteiro):** Arredonda `indice_real` para o inteiro mais próximo (`iVar1 = ROUND(indice_real)`). **Inferência:** Uso de `ROUND` (arredondamento padrão) em vez de `FLOOR` sugere que a tabela pode ser indexada pelo centro do intervalo ou que a lógica de `g_TableOffset` compensa para centralizar.
3.  **Cálculo do Peso Fracionário (`t`):** Calcula a parte fracionária como `t = indice_real - iVar1`. Como `indice_real` veio de um `ROUND`, `t` varia em `[-0.5, 0.5]`.
4.  **Busca de Vizinhos:** Carrega `v0 = g_TableData[iVar1]` e `v1 = g_TableData[iVar1 + 1]`.
5.  **Interpolação Linear (LERP):** Retorna `v0 + t * (v1 - v0)`.
6.  **Precisão Estendida:** Toda a aritmética final é feita em `float10` (80-bit x87) para precisão acumulada, embora os dados sejam `float` (32-bit).

## 5. Chamadas Importantes / Intrínsecos
*   `ROUND(float)`: Intrínseco do compilador / chamada para `_ftol` / `frndint` (arredonda para inteiro mais próximo, halfway cases away from zero ou to even dependendo do modo de arredondamento FPU).
*   Conversões `float` -> `float10` (carga na FPU) e `int` -> `float10` (`fild`).

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Globais (Endereços fixos do binário original)
extern float g_TableScale;      // 0x100D3B58
extern float g_TableOffset;     // 0x100D3840
extern float g_TableData[];     // 0x100F62E0 (Array de floats)

/**
 * Realiza interpolação linear (LERP) em uma tabela de floats usando índice normalizado.
 * A aritmética interna usa precisão estendida (80-bit / long double).
 * 
 * @param indice_normalizado Valor de entrada (ex: 0.0 a 1.0).
 * @return Valor interpolado (long double / float10).
 */
long double InterpolarTabelaLinear(float indice_normalizado)
{
    // 1. Converte índice normalizado para espaço de índice da tabela (float)
    //    Fórmula: idx_float = (input * Scale) - Offset
    float indice_real = (indice_normalizado * g_TableScale) - g_TableOffset;

    // 2. Obtém índice inteiro base via ARREDONDAMENTO (não truncamento/floor)
    //    (inferência: g_TableOffset provavelmente ajusta para que ROUND funcione como indexação centrada)
    int indice_base = (int)ROUND(indice_real); 

    // 3. Calcula peso fracionário (t) para interpolação
    //    Como usou ROUND, t varia em [-0.5, 0.5]
    float peso_fracionario = indice_real - (float)indice_base;

    // 4. Calcula offset em bytes (sizeof(float) = 4)
    int offset_bytes = indice_base * 4;

    // 5. Carrega valores vizinhos (v0 = atual, v1 = próximo)
    //    Acesso direto via ponteiro/array para clareza
    float v0 = g_TableData[indice_base];       // *(float*)(&g_TableData + offset_bytes)
    float v1 = g_TableData[indice_base + 1];   // *(float*)(&g_TableData + offset_bytes + 4)

    // 6. Interpolação Linear em precisão estendida (float10 / long double)
    //    resultado = v0 + t * (v1 - v0)
    long double resultado = (long double)v0 + 
                            (long double)peso_fracionario * 
                            ((long double)v1 - (long double)v0);

    return resultado;
}
```

## 7. Observações Finais e Inferências
*   **(inferência) Modo de Endereçamento:** O uso de `ROUND` implica que `g_TableOffset` é provavelmente `0.5` (ou `-0.5` dependendo da convenção) para mapear `[0.0, 1.0]` corretamente nos índices `[0, N-1]` centrando as amostras. Se `g_TableScale` for `TableSize - 1` e `Offset` for `0.5`, `param_1=0.0` -> `idx=-0.5` -> `ROUND=0` (clamp implícito necessário fora ou tabela com padding). Se `Offset=0.0`, `ROUND` comporta-se como "nearest neighbor" com transição suave.
*   **(inferência) Segurança:** **Não há verificação de limites (bounds checking)**. `indice_base + 1` pode estourar a tabela se `param_1` estiver fora da faixa esperada ou se `g_TableScale/Offset` não deixarem margem.
*   **(inferência) Uso Comum:** Típico para **Tabelas de Curvas (Animation Curves)**, **Lookup Tables (LUTs)** para funções matemáticas caras (ex: `sqrt`, `sin`, `pow`), **Rampas de Cor (Color Grading)**, ou **Envelopes de Áudio** em engines Blitz3D/BBB3D.