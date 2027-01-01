# Relatório de Análise: `FUN_100af6ae`

## 1. Informações Gerais
*   **Endereço:** `0x100af6ae`
*   **Convenção de Chamada:** `__cdecl` (inferência, padrão x86 32-bit)
*   **Nome Provável:** `GetEntityComponentByIndex` / `GetListElementAt` (inferência)
*   **Tipo de Retorno:** `int` (provavelmente ponteiro para estrutura/entidade ou handle)

## 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pContainer` / `this` | `int*` | Ponteiro para estrutura container/gerenciador (offset `+0x18` aponta para array de ponteiros). |
| `param_2` | `searchKey` / `criteria` | `undefined4` | Critério de busca passado para a função auxiliar (ID, nome, índice lógico, etc.). |

## 3. Estruturas e Globais (Offsets)
*   **Estrutura Principal (`param_1`):**
    *   **Offset `+0x18`**: Ponteiro para **array de ponteiros** (`int** ppArray`).
        *   O índice para acessar este array é retornado por `FUN_100af6cb`.
*   **Estrutura Auxiliar (Retorno de `FUN_100af6cb`):**
    *   Retorna `int` (índice).
    *   Valor `>= 0` indica sucesso/índice válido.
    *   Valor `< 0` (ex: `-1`) indica falha/não encontrado.

## 4. Chamadas Importantes
| Endereço | Função | Descrição |
| :--- | :--- | :--- |
| `0x100af6cb` | `FUN_100af6cb` | **Busca/Resolução de Índice**. Recebe o container e o critério (`param_2`), retorna o índice no array interno. |

## 5. Passo a Passo (Lógica da Função)
1.  **Chama Busca:** Invoca `FUN_100af6cb(param_1, param_2)` para obter um índice (`iVar1`) baseado no critério `param_2`.
2.  **Valida Índice:** Verifica se o índice retornado é maior ou igual a zero (`-1 < iVar1`).
3.  **Acesso ao Array (Se Válido):**
    *   Lê o ponteiro base do array em `param_1 + 0x18` (`*(int *)(param_1 + 0x18)`).
    *   Calcula o offset do elemento: `base + iVar1 * 4` (tamanho de ponteiro 32-bit).
    *   Desreferencia para obter o valor final (`*(int *)(...)`).
4.  **Retorno:** Retorna o ponteiro/valor do elemento encontrado ou o valor negativo (erro) vindo da busca.

## 6. Pseudocódigo Limpo

```c
// Inferência: Retorna ponteiro para entidade/componente ou código de erro (< 0)
int GetEntityComponentByIndex(void* pContainer, int searchCriteria)
{
    // 1. Resolve o índice lógico para índice físico do array
    int index = FUN_100af6cb(pContainer, searchCriteria);
    
    // 2. Verifica se a busca foi bem-sucedida (índice válido)
    if (index >= 0) 
    {
        // 3. Acessa o array de ponteiros armazenado no offset +0x18 do container
        //    Estrutura: pContainer->ppArray[index]
        int** ppArray = *(int***)((char*)pContainer + 0x18);
        
        // 4. Retorna o ponteiro para o objeto/entidade real
        return ppArray[index];
    }

    // 5. Propaga código de erro (ex: -1 = não encontrado)
    return index;
}
```

## 7. Observações Finais
*   A função atua como um **wrapper de acesso seguro**: traduz uma chave de busca (`param_2`) em um índice via `FUN_100af6cb` e depois desreferencia o array interno (`+0x18`).
*   O uso de `param_1 + 0x18` sugere que `param_1` é uma estrutura de gerenciamento (Manager/Pool/List) que mantém um array dinâmico de ponteiros.
*   Não há verificação de limites (*bounds checking*) do array além da validação do índice retornado pela função de busca (inferência: a busca garante índice válido ou retorna erro).