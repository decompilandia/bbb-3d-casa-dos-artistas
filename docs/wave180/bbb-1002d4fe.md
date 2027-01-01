# Relatório de Análise: `FUN_1002d4fe`

## 1. Informações Gerais
*   **Endereço:** `0x1002D4FE`
*   **Nome Provável:** `Array_GetElementAt` / `List_GetItem` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB)
*   **Tipo de Retorno:** `undefined4` (ponteiro genérico / `int` / `Object*`)

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `uint` | Índice base-0 do elemento a ser acessado. |

## 3. Variáveis Globais / Estruturas (Offsets)
| Endereço | Nome (Original) | Tipo Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100FB08C` | `DAT_100fb08c` | `uint*` / `void**` | Ponteiro para o **início do buffer de dados** do array/lista (inferência). |
| `0x100FB090` | `DAT_100fb090` | `uint*` / `void**` | Ponteiro para o **fim do buffer de dados** (após o último elemento) (inferência). |

**Estrutura Lógica do Array (inferência):**
```c
struct TBlitzArray {
    void** data_ptr;      // DAT_100fb08c
    void** data_end_ptr;  // DAT_100fb090
    // capacity = (data_end_ptr - data_ptr) / 4
    // count = capacity (assumindo array denso/packed)
};
```
*Nota: O cálculo `(DAT_100fb090 - DAT_100fb08c >> 2)` indica que os elementos têm tamanho de 4 bytes (ponteiros/inteiros de 32 bits).*

## 4. Passo a Passo (Lógica da Função)
1.  **Validação do Índice Negativo:** Verifica se `param_1` (interpretado como signed `int`) é menor que 0. Se verdadeiro, falha.
2.  **Validação de Array Inicializado:** Verifica se `DAT_100fb08c` (ponteiro base) é `NULL` (0). Se verdadeiro, falha.
3.  **Cálculo do Tamanho/Capacidade:** Calcula o número de elementos válidos: `(DAT_100fb090 - DAT_100fb08c) >> 2` (divisão por 4).
4.  **Validação de Limite Superior (Bounds Check):** Verifica se `param_1` >= quantidade de elementos calculada. Se verdadeiro, falha (estouro de buffer).
5.  **Falha:** Se qualquer validação falhar, retorna `0` (`NULL`).
6.  **Sucesso:** Calcula o endereço do elemento: `DAT_100fb08c + param_1 * 4`.
7.  **Retorno:** Retorna o valor de 4 bytes armazenado nesse endereço (dereferencia o ponteiro).

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa identificada.** Função puramente de acesso a memória/array.

## 6. Pseudocódigo Limpo

```c
// Acesso seguro a array global de ponteiros (Blitz3D TList/Array style)
// Retorna NULL se índice inválido ou array não inicializado.
void* Array_GetElementAt(int index) 
{
    // Globals (inferência de nomes)
    void** g_array_base     = (void**)DAT_100fb08c; // 0x100FB08C
    void** g_array_end_ptr  = (void**)DAT_100fb090; // 0x100FB090

    // 1. Check índice negativo
    if (index < 0) {
        return NULL;
    }

    // 2. Check array não inicializado (base pointer nulo)
    if (g_array_base == NULL) {
        return NULL;
    }

    // 3. Cálculo da contagem de elementos (tamanho do buffer / 4 bytes)
    //    (end_ptr - base_ptr) resulta em contagem de bytes, >> 2 divide por 4.
    size_t element_count = (size_t)(g_array_end_ptr - g_array_base);

    // 4. Check bounds (index >= count)
    if ((size_t)index >= element_count) {
        return NULL;
    }

    // 5. Retorna elemento
    return g_array_base[index];
}
```