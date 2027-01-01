## Relatório de Análise: `FUN_10009bbf`

### 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x10009BBF` |
| **Nome Provável** | `GetEntityFloatProperty` / `GetVectorComponent` (inferência) |
| **Convenção de Chamada** | `__cdecl` (padrão x86, pilha limpa pelo chamador) |
| **Retorno** | `float10` (provavelmente `float` promovido para registrador FPU ST(0) de 80-bit) |

### 2. Parâmetros
| Reg/Pilha | Tipo | Nome Sugerido | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| `[esp+4]` | `undefined4` | `entityHandle` / `thisPtr` | Handle/ponteiro para a entidade/objeto alvo. |
| `[esp+8]` | `undefined4` | `arg2` | Parâmetro de contexto (passado para `FUN_10009aa0`). |
| `[esp+C]` | `undefined4` | `arg3` | Parâmetro de contexto (passado para `FUN_10009aa0`). |
| `[esp+10]` | `undefined4` | `arg4` | Parâmetro de contexto (passado para `FUN_10009aa0`). |

> **Nota:** `undefined4` indica inteiro de 32 bits (ponteiro ou handle) sem tipo definido pelo descompilador.

### 3. Análise Passo a Passo
1.  **Inicialização/Validação (`FUN_10009a01`)**:
    *   Chama `FUN_10009a01(param_1)`.
    *   Provavelmente valida o handle da entidade, atualiza estado interno ou garante que a estrutura de dados está pronta para consulta. Não há verificação de retorno visível (pode assumir sucesso ou crash interno).

2.  **Consulta de Dados (`FUN_10009aa0`)**:
    *   Prepara um buffer local na stack (`local_10`, 12 bytes).
    *   Chama `FUN_10009aa0(&local_10, param_1, param_2, param_3, param_4)`.
    *   A função retorna um ponteiro (`int iVar1`), provavelmente apontando para uma estrutura de resultado preenchida no buffer `local_10` ou para um objeto interno encontrado.

3.  **Extração do Valor**:
    *   Acessa o offset `+4` do ponteiro retornado (`iVar1 + 4`).
    *   Faz cast para `float *` e desreferencia (`*(float *)`).
    *   Retorna o valor como `float10` (carregado na FPU).

### 4. Globais, Estruturas e Offsets
Nenhuma variável global acessada diretamente no corpo desta função.

**Estrutura Inferida (Resultado de `FUN_10009aa0`):**
```c
struct ResultStruct { // Tamanho mínimo: 8 bytes
    // Offset 0x00: Desconhecido (possivelmente tipo, flags, ou próximo ponteiro)
    float value;      // Offset 0x04: Valor float retornado (ex: coordenada X, Y, Z, escala, ângulo)
};
```
*   **Offset `+4`**: Campo `float` lido para retorno.
*   **Buffer Local (`local_10`)**: 12 bytes (`undefined1[12]`). Provavelmente usado como estrutura de saída temporária (out parameter) para `FUN_10009aa0`.

### 5. Chamadas Importantes
| Endereço | Nome | Função Provável (inferência) |
| :--- | :--- | :--- |
| `0x10009A01` | `FUN_10009a01` | `ValidateEntity` / `PrepareEntityContext` |
| `0x10009AA0` | `FUN_10009aa0` | `QueryEntityProperty` / `GetVectorData` (Preenche buffer local, retorna ponteiro para dado) |

### 6. Pseudocódigo Limpo (C Style)

```c
// Inferência: Retorna um componente float de uma entidade (ex: posX, scaleY, etc.)
float GetEntityFloatComponent(EntityHandle entity, int arg2, int arg3, int arg4)
{
    // 1. Valida/Prepara contexto da entidade
    ValidateEntityContext(entity); // FUN_10009a01

    // 2. Buffer temporário na stack (12 bytes) para receber resultado da query
    //    Estrutura interna exata desconhecida, mas FUN_10009aa0 retorna ponteiro para dado válido.
    char queryBuffer[12]; 
    
    // 3. Executa query: passa entity + 3 args de contexto (ex: índice de componente, frame, espaço de coordenadas)
    //    Retorna ponteiro para estrutura contendo o float no offset +4.
    ResultStruct* resultPtr = QueryEntityData(queryBuffer, entity, arg2, arg3, arg4); // FUN_10009aa0

    // 4. Extrai e retorna o float no offset 0x04
    return resultPtr->value; 
}

// Definição da estrutura apontada pelo retorno de QueryEntityData (inferência baseada no offset +4)
struct ResultStruct {
    char padding_or_header[4]; // Offset 0x00
    float value;               // Offset 0x04
};
```