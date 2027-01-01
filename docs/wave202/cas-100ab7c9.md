# Relatório de Análise: `FUN_100ab7c9`

## 1. Informações Gerais
*   **Endereço:** `0x100ab7c9`
*   **Convenção de Chamada:** `__cdecl` (inferência, padrão x86 32-bit)
*   **Tipo de Retorno:** `void`

## 2. Nome Provável
*   `FreeObjectAndHandle` / `ReleaseEntityWrapper` (inferência)
*   **Justificativa:** A função recebe um ponteiro para um inteiro (handle), verifica se é válido, chama uma rotina de liberação (`FUN_1009a7ab`) no valor apontado (o ID do objeto/entidade real) e depois libera o próprio ponteiro (o wrapper/handle container).

## 3. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` | Ponteiro para uma variável inteira que armazena o **ID/Handle do objeto Blitz3D** (ex: Entity, Mesh, Texture). Funciona como um "smart pointer" ou wrapper de handle. |

## 4. Análise Passo a Passo
1.  **Verificação de Ponteiro Nulo:** Testa se `param_1` é diferente de `NULL` (`0x0`). Se for nulo, a função retorna imediatamente sem fazer nada.
2.  **Verificação de Handle Válido:** Dereferencia `param_1` (`*param_1`) e testa se o valor (o ID do objeto real) é diferente de `0`. No Blitz3D, `0` geralmente representa um handle inválido/nulo.
3.  **Liberação do Objeto Real (1ª Chamada):** Se o handle for válido (`!= 0`), chama `FUN_1009a7ab(*param_1)`. Esta rotina provavelmente decrementa a contagem de referências ou libera o recurso nativo do motor (Entity, Mesh, etc.).
4.  **Liberação do Wrapper/Container (2ª Chamada):** Chama `FUN_1009a7ab(param_1)`. Isso sugere que o próprio ponteiro `param_1` (a estrutura que guarda o handle) foi alocado dinamicamente (ex: via `malloc` ou pool allocator) e precisa ser devolvido ao gerenciador de memória.
5.  **Retorno:** Fim da função.

## 5. Globais, Estruturas e Offsets
*   **Nenhum global acessado diretamente** no corpo desta função.
*   **Estrutura Inferida (Wrapper de Handle):**
    ```c
    // Inferência: Estrutura apontada por param_1
    struct HandleWrapper {
        int object_id; // Offset 0x0: ID do objeto Blitz3D (Entity, Mesh, etc.)
        // Possivelmente outros campos (refcount, flags), mas não acessados aqui.
    };
    ```
*   **Offsets Utilizados:**
    *   `+0x0` (Dereferenciação de `param_1` para obter `object_id`).

## 6. Chamadas Importantes
| Endereço | Nome (Original) | Função Provável | Observações |
| :--- | :--- | :--- | :--- |
| `0x1009a7ab` | `FUN_1009a7ab` | `bbFreeObject` / `MemFree` / `ReleaseResource` | **Rotina polimórfica de liberação.** Chamada duas vezes: 1. Para o recurso do jogo (`*param_1`). 2. Para a memória do wrapper (`param_1`). Provavelmente verifica tipo/tamanho ou usa pool allocator. |

## 7. Pseudocódigo Limpo

```c
// Libera um objeto gerenciado pelo motor (Entity, Mesh, etc.) e seu container de handle.
// Parâmetro: ppHandleWrapper -> Ponteiro para o wrapper alocado dinamicamente que guarda o ID do objeto.
void FreeObjectAndHandle(int *ppHandleWrapper)
{
    // 1. Valida se o wrapper existe
    if (ppHandleWrapper != NULL)
    {
        int objectId = *ppHandleWrapper; // Offset 0x0: ID do objeto real

        // 2. Se houver um objeto válido associado (ID != 0), libera o recurso do motor
        if (objectId != 0)
        {
            // Libera Entity/Mesh/Texture/etc. via motor Blitz3D
            FUN_1009a7ab(objectId); 
        }

        // 3. Libera a memória do próprio wrapper (o container do handle)
        // Inferência: FUN_1009a7ab atua como 'free()' genérico ou pool deallocator.
        FUN_1009a7ab(ppHandleWrapper);
    }
}
```