# Relatório de Análise: `FUN_100acd73`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100acd73`
*   **Nome Provável:** `FindObjectIndexByCriteria` / `FindMatchingEntityIndex` (inferência)
*   **Assinatura:** `int __cdecl FUN_100acd73(void* searchKey, int listHandle)`

## 2. Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` (provavelmente `void*` ou `int`) | `searchKey` | Chave/valor usado para comparação (ex: ID, ponteiro para nome, tipo). |
| `param_2` | `int` | `listHandle` | Identificador/ponteiro para a lista/coleção a ser percorrida. Se 0 (NULL), a busca é abortada. |

## 3. Variáveis Locais
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `iVar1` | `int` | `currentIndex` | Índice atual do loop (contagem regressiva). |
| `iVar2` | `int` | `matchResult` | Resultado da verificação de correspondência (0 = não achou, != 0 = achou). |

## 4. Passo a Passo (Lógica)
1.  **Validação de Entrada:** Verifica se `listHandle` (`param_2`) é diferente de zero. Se for zero, pula direto para o retorno de erro (-1).
2.  **Obtenção do Tamanho:** Chama `FUN_100ac745()` para obter a contagem total de itens (provavelmente `Count` ou `Size` da lista).
3.  **Loop Reverso:** Inicializa `currentIndex` com `count - 1` e itera enquanto `currentIndex >= 0` (ordem decrescente: do último para o primeiro).
4.  **Verificação de Correspondência:** Para cada índice, chama `FUN_100ac8ae(currentIndex, searchKey, listHandle)`.
5.  **Sucesso:** Se `FUN_100ac8ae` retornar não-zero (verdadeiro), a função retorna imediatamente o `currentIndex` encontrado.
6.  **Fim do Loop:** Se o loop terminar sem encontrar correspondência, retorna -1.

## 5. Globais, Estruturas e Offsets
*Nenhum acesso direto a globais ou offsets de estrutura identificado no corpo desta função.* A lógica depende inteiramente das funções auxiliares chamadas.

## 6. Chamadas Importantes (Callees)
| Endereço | Nome Original | Nome Sugerido | Propósito (inferência) |
| :--- | :--- | :--- | :--- |
| `0x100ac745` | `FUN_100ac745` | `GetListCount` / `ListSize` | Retorna o número de elementos na lista gerenciada pelo `listHandle`. |
| `0x100ac8ae` | `FUN_100ac8ae` | `CheckListItemMatch` / `CompareEntity` | Verifica se o item no `index` corresponde à `searchKey` dentro do `listHandle`. Retorna `bool` (int). |

## 7. Pseudocódigo Limpo

```c
/**
 * Busca reversa (do fim para o início) em uma lista gerenciada pelo motor.
 * Retorna o índice do primeiro item (partindo do final) que satisfaz a condição.
 *
 * @param searchKey   Critério de busca (ponteiro ou valor opaco).
 * @param listHandle  Handle da lista/array (0 = inválido).
 * @return            Índice do item encontrado (>= 0) ou -1 se não encontrado / lista inválida.
 */
int FindObjectIndexByCriteria(void* searchKey, int listHandle)
{
    // Validação básica: lista nula/inválida
    if (listHandle == 0) {
        return -1;
    }

    // Obtém contagem total de itens
    int count = GetListCount(); // FUN_100ac745()

    // Itera do último índice (count - 1) até 0
    for (int currentIndex = count - 1; currentIndex >= 0; currentIndex--)
    {
        // Verifica se o item no índice atual corresponde à chave
        // Params: index, searchKey, listHandle
        if (CheckListItemMatch(currentIndex, searchKey, listHandle) != 0) // FUN_100ac8ae
        {
            return currentIndex; // Encontrado: retorna índice
        }
    }

    return -1; // Não encontrado
}
```

## 8. Observações e Inferências
*   **Ordem da Busca:** A busca é **reversa** (LIFO - Last In, First Out). Isso sugere que a lista pode funcionar como uma *stack* ou que itens adicionados recentemente (índices maiores) têm prioridade/precisam ser encontrados primeiro (comum em engines para achar a instância "topmost" ou a mais recente).
*   **`FUN_100ac745` sem argumentos:** A chamada não passa `listHandle`. Isso implica que **(inferência)**:
    1.  A função opera sobre uma lista **global/estática** única.
    2.  Ou `listHandle` não é necessário para obter a contagem (ex: lista singleton).
    3.  Ou `param_1` (`searchKey`) na verdade *é* o contexto da lista (mas o nome `param_2` sugere ser o handle principal).
*   **Convenção de Chamada:** `__cdecl` (padrão Ghidra x86), limpeza de stack pelo chamador.
*   **Blitz3D Context:** Compatível com funções de gerenciamento de listas de entidades (`TList`), onde se itera links `succ`/`pred` ou array interno.