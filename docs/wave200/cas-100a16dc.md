## Relatório de Análise: `FUN_100a16dc`

### 1. Nome Provável
`String_InsertAt` ou `MemMove_InsertBlock` (inferência)

### 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `char *` | Ponteiro para o buffer de string/dados de destino (modificado in-place). |
| `param_2` | `int` | Índice/offset (base 0) onde a inserção deve ocorrer. Se 0, a função retorna imediatamente sem alterações. |

### 3. Passo a Passo
1.  **Verificação de Índice**: Verifica se `param_2` é diferente de zero.
    *   Se for zero, a função termina imediatamente (nenhuma inserção necessária no início do buffer).
2.  **Cálculo do Tamanho**: Chama `_strlen(param_1)` para obter o comprimento atual da string (excluindo o terminador nulo).
3.  **Operação de Memória (Inserção)**: Chama `FUN_1009a1d0` (provavelmente `memmove`) para deslocar o conteúdo existente.
    *   **Destino**: `param_1 + param_2` (posição alvo após o espaço aberto).
    *   **Origem**: `param_1` (início do buffer original).
    *   **Tamanho**: `sVar1 + 1` (comprimento da string + terminador nulo).
    *   *Efeito*: Move a string original (incluindo o `\0`) para a direita, abrindo um "buraco" de `param_2` bytes no início do buffer para inserção posterior de dados.
4.  **Retorno**: A função não retorna valor (`void`). O buffer `param_1` agora tem os dados originais deslocados para a direita.

### 4. Globais / Estruturas (Offsets)
*   Nenhuma global ou estrutura acessada diretamente identificada neste trecho.
*   A função opera exclusivamente nos parâmetros da pilha/registradores.

### 5. Chamadas Importantes
| Endereço | Nome Original | Nome Provável / Descrição |
| :--- | :--- | :--- |
| `1009a1d0` | `FUN_1009a1d0` | `memmove` (inferência) / `bbMemMove` - Copia blocos de memória com suporte a sobreposição (essencial para deslocar dados para a direita no mesmo buffer). |
| `MSVCRT._strlen` | `_strlen` | Calcula o comprimento da string terminada em nulo. |

### 6. Pseudocódigo Limpo

```c
void String_InsertAt(char *buffer, int insertIndex)
{
    // Se o índice for 0, a inserção é no início; não há necessidade de mover dados existentes.
    if (insertIndex != 0)
    {
        size_t currentLen = strlen(buffer);
        
        // Move o conteúdo atual (incluindo terminador nulo) para a direita
        // para abrir espaço de 'insertIndex' bytes no início.
        // memmove(dest, src, size)
        memmove(buffer + insertIndex, buffer, currentLen + 1);
    }
}
```