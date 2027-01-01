# Relatório de Análise: `FUN_100b2e2f`

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100b2e2f` |
| **Nome Original** | `FUN_100b2e2f` |
| **Nome Provável (inferência)** | `CalcularOffsetIndiceArray` ou `GetElementAddress` |
| **Convenção de Chamada** | `__cdecl` (padrão x86 32-bit) |
| **Retorno** | `int` (offset calculado / endereço relativo) |

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `[esp+4]` | `param_1` | `int` | Ponteiro/Handle para estrutura de array/lista (provavelmente `TArray*` ou similar). Se `0`, retorna `0`. |
| `[esp+8]` | `param_2` | `int` | Índice do elemento desejado (base 0). |

## 3. Chamadas Importantes (Callees)
| Endereço | Nome Original | Nome Provável (inferência) | Propósito |
| :--- | :--- | :--- | :--- |
| `0x100b2d7f` | `FUN_100b2d7f` | `GetElementSize` / `GetStride` | Retorna o tamanho em bytes de um único elemento do array. |
| `0x100b2dad` | `FUN_100b2dad` | `GetDataPointer` / `GetBaseOffset` | Retorna o offset base (ou ponteiro) para o início dos dados do array. |

## 4. Estruturas e Globais Acessados
*Nenhuma global ou acesso direto a offset de estrutura identificado no corpo desta função específica.*  
A lógica delega acesso a estrutura para `FUN_100b2d7f` e `FUN_100b2dad` (provavelmente leem campos como `stride` e `data_ptr` da estrutura passada em `param_1`).

## 5. Passo a Passo (Análise Lógica)
1.  **Inicialização**: Define `iVar1` (resultado) como `0`.
2.  **Validação de Ponteiro**: Verifica se `param_1` (ponteiro da estrutura do array) é **diferente de zero**.
    *   Se **nulo (0)**: Pula o cálculo e retorna `0`.
3.  **Obtenção do Stride (Tamanho do Elemento)**: Chama `FUN_100b2d7f(param_1)`. Armazena resultado em `iVar2`.
4.  **Obtenção do Base Offset**: Chama `FUN_100b2dad(param_1)`. Armazena resultado em `iVar1`.
5.  **Cálculo do Offset Final**: Calcula `iVar1 = iVar1 + (iVar2 * param_2)`.
    *   Fórmula: `BaseOffset + (ElementSize * Index)`.
6.  **Retorno**: Retorna o offset/endereço calculado em `iVar1`.

## 6. Pseudocódigo Limpo (C-style)

```c
/**
 * Calcula o endereço/offset de um elemento específico dentro de um array dinâmico.
 * 
 * @param arrayHandle Ponteiro para a estrutura de controle do array (TArray*). Se NULL, retorna 0.
 * @param index       Índice do elemento (base 0).
 * @return Offset/Endereço do elemento, ou 0 se arrayHandle for NULL.
 */
int CalcularOffsetElementoArray(int arrayHandle, int index)
{
    int baseOffset = 0;
    
    if (arrayHandle != 0) 
    {
        // (inferência) Obtém o tamanho em bytes de cada elemento (stride)
        int elementSize = GetElementSize(arrayHandle);       // FUN_100b2d7f
        
        // (inferência) Obtém o offset base do buffer de dados
        baseOffset = GetDataPointer(arrayHandle);            // FUN_100b2dad
        
        // Aritmética de ponteiros: Base + (Stride * Índice)
        baseOffset = baseOffset + (elementSize * index);
    }
    
    return baseOffset;
}
```

## 7. Observações Finais
*   A função implementa a indexação padrão de arrays contíguos em C (`base + index * sizeof(element)`).
*   O uso de `int` para ponteiros/offsets confirma arquitetura **32-bit**.
*   A verificação de nulo (`param_1 != 0`) sugere que a engine permite handles de array inválidos/nulos sem crash imediato, retornando offset 0 (provavelmente tratado como erro pelo chamador).
*   Nomes `GetElementSize` e `GetDataPointer` são **inferências** baseadas no padrão de uso (stride e base).