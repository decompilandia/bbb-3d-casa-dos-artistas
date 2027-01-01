# Relatório de função decompilada

## Nome provável (inferência)
`vorbis_window_init` / gerador de tabela de janela Vorbis (janela senoidal), possivelmente com caminho de liberação quando `param_1 != 0`.

## Assinatura observada
```c
float *FUN_100afed6(int param_1, int param_2)
```

## Parâmetros
- `param_1` (`int`): flag/modo observado; quando `0`, preenche a tabela; quando diferente de `0`, libera a alocação recém-criada e retorna `NULL`. Pode ser um parâmetro de modo/controle (inferência).
- `param_2` (`int`): quantidade de elementos `float` da tabela/janela (tamanho em floats).

## Retorno
- `float *`: ponteiro para array alocado de `param_2` floats, ou `NULL` no caminho `param_1 != 0`.

## Passo a passo
1. Aloca `param_2 * 4` bytes (`param_2 << 2`) usando `FUN_10091c33`, com origem de depuração `C:\dev\fmod360src\ogg_vorbis\vor...` e linha `0x18`.
2. Se `param_1 == 0`:
   - Reutiliza `param_1` como índice `i`, iniciando em `0`.
   - Enquanto `i < param_2`:
     - Calcula `x = (((float)i + _DAT_100d1490) / (float)param_2) * _DAT_100d3b38 * (float)_DAT_100d3840`.
     - Calcula `s = FUN_10077374(x)` (provável `sin`, inferência).
     - Calcula `w = FUN_10077374(s * s * _DAT_100d3b34)` (provável `sin`, inferência).
     - Armazena `w` em `array[i]`.
     - Incrementa `i`.
   - Retorna o array preenchido.
3. Se `param_1 != 0`:
   - Chama `FUN_10091bd9` sobre o array recém-alocado, com origem de depuração e linha `0x2b` (provável liberação, inferência).
   - Define o ponteiro de retorno como `NULL`.
   - Retorna `NULL`.

## Globais / constantes observadas
- `_DAT_100d1490`: constante usada no numerador do cálculo de `x` (provável `0.5`, inferência).
- `_DAT_100d3b38`: constante multiplicativa no cálculo de `x` (provável `π` ou fator angular, inferência).
- `_DAT_100d3840`: constante multiplicativa no cálculo de `x` (provável `1.0` ou fator de escala, inferência).
- `_DAT_100d3b34`: constante multiplicativa em `s * s * ...` (provável `π/2`, inferência).

## Chamadas importantes
- `FUN_10091c33(0, param_2 << 2, "C:\\dev\\fmod360src\\ogg_vorbis\\vor...", 0x18)`: provável alocador de memória com rastreamento de origem/linha (inferência).
- `FUN_10077374(...)`: provável função trigonométrica, usada duas vezes; comportamento compatível com `sin` na fórmula de janela Vorbis (inferência).
- `FUN_10091bd9(0, pfVar1, "C:\\dev\\fmod360src\\ogg_vorbis\\vor...", 0x2b)`: provável liberador de memória com rastreamento de origem/linha (inferência).

## Observações
- A fórmula resultante é compatível com uma janela Vorbis do tipo `sin((π/2) * sin²(π * (i + 0.5) / N))`, mas os valores exatos das constantes globais não estão visíveis no trecho (inferência).
- O caminho `param_1 != 0` aloca e imediatamente libera a tabela; isso pode indicar modo destrutivo/auxiliar ou comportamento específico do binário (inferência).

## Pseudocódigo limpo
```c
float *FUN_100afed6(int param_1, int param_2)
{
    float *window = (float *)alloc(0, param_2 * sizeof(float),
                                   "C:\\dev\\fmod360src\\ogg_vorbis\\vor...", 0x18);

    if (param_1 == 0) {
        int i = 0;
        while (i < param_2) {
            float x = (((float)i + DAT_100d1490) / (float)param_2)
                      * DAT_100d3b38
                      * (float)DAT_100d3840;

            float s = sin_like(x);                 // FUN_10077374, inferência
            window[i] = sin_like(s * s * DAT_100d3b34); // FUN_10077374, inferência

            i++;
        }
    } else {
        free_like(0, window,
                  "C:\\dev\\fmod360src\\ogg_vorbis\\vor...", 0x2b);
        window = NULL;
    }

    return window;
}
```