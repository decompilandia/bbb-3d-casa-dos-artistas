# Relatório de Análise: `FUN_100bf2ae`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100bf2ae`
*   **Nome Provável:** `Entity_ReleaseReference` ou `Object_DestroyCallback` (inferência)
*   **Assinatura:** `int __cdecl FUN_100bf2ae(int pObject)`
*   **Convenção de Chamada:** `__cdecl` (caller cleanup, parâmetros na pilha/registradores padrão x86).

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` (ponteiro) | Ponteiro para a estrutura do objeto/entidade alvo (`pObject`). |

## 3. Estruturas e Offsets (Inferidos do Uso)
A função acessa `param_1` como uma estrutura (`struct Object`). Offsets observados:

| Offset | Tipo | Nome Provável | Uso Contexto |
| :--- | :--- | :--- | :--- |
| `+0x1c` | `int*` (ptr) | `pInternalData` / `pEntityData` | Ponteiro para sub-estrutura crítica. Verificado `!= 0`. |
| `+0x24` | `void (**)(void*, void*)` | `pfnDestructorCallback` | Ponteiro para função de callback de destruição. Verificado `!= 0`. |
| `+0x28` | `void*` | `pUserData` / `pContext` | Argumento 1 passado para o callback (`pUserData`). |
| `+0x14` (em `+0x1c`) | `int*` (ptr) | `pSubSystemData` | Acessado via `pInternalData[0x14/4]`. Passado para `FUN_100c41b7`. |

## 4. Chamadas Importantes
1.  **`FUN_100c41b7(int pSubSystemData, int pObject)`**
    *   Chamada se `pInternalData->pSubSystemData != 0`.
    *   Provavelmente notifica um subsistema (render, physics, script) sobre a destruição do objeto (inferência).
2.  **`**(code **)(param_1 + 0x24)` (Callback Dinâmico)**
    *   Invoca o ponteiro de função armazenado em `+0x24`.
    *   **Argumentos:** `(pUserData, pInternalData)`.
    *   Responsável pela liberação final de recursos específicos do tipo de objeto (inferência).

## 5. Passo a Passo (Lógica da Função)
1.  **Validação de Entrada:** Verifica se `pObject` não é nulo.
2.  **Validação de Estado Interno:** Verifica se `pObject->pInternalData` (offset `0x1c`) existe.
3.  **Validação de Callback:** Verifica se `pObject->pfnDestructorCallback` (offset `0x24`) existe.
    *   *Se qualquer uma falhar:* Retorna erro `0xFFFFFFFE` (-2).
4.  **Notificação de Subsistema (Opcional):**
    *   Lê `pSubSystemData = pInternalData->pSubSystemData` (offset `0x14` da sub-estrutura).
    *   Se não nulo, chama `FUN_100c41b7(pSubSystemData, pObject)`.
5.  **Execução do Destruidor Principal:**
    *   Chama o callback `pfnDestructorCallback(pUserData, pInternalData)`.
6.  **Limpeza de Referência:** Zera `pObject->pInternalData` (offset `0x1c`).
7.  **Sucesso:** Retorna `0`.

## 6. Pseudocódigo Limpo

```c
// Tipos inferidos para clareza
typedef struct InternalData_s {
    // ... outros campos ...
    void* pSubSystemData; // Offset 0x14
} InternalData;

typedef struct Object_s {
    // ... outros campos ...
    InternalData* pInternalData;      // Offset 0x1C
    void*         pUserData;          // Offset 0x28
    void (*pfnDestructorCallback)(void* pUserData, InternalData* pInternalData); // Offset 0x24
} Object;

// Retorno: 0 = Sucesso, -2 (0xFFFFFFFE) = Erro de parâmetro/estado inválido
int __cdecl Entity_ReleaseReference(Object* pObject)
{
    // 1. Validações básicas
    if (pObject == NULL) 
        return -2;
    
    if (pObject->pInternalData == NULL) 
        return -2;
        
    if (pObject->pfnDestructorCallback == NULL) 
        return -2;

    // 2. Notifica subsistema associado (se houver)
    // Inferência: FUN_100c41b7 gerencia remoção de listas de render/physics/script
    if (pObject->pInternalData->pSubSystemData != NULL) {
        FUN_100c41b7(pObject->pInternalData->pSubSystemData, pObject);
    }

    // 3. Executa callback de destruição específico do tipo de entidade
    // Passa contexto do usuário (0x28) e dados internos (0x1c)
    pObject->pfnDestructorCallback(pObject->pUserData, pObject->pInternalData);

    // 4. Invalida referência interna no objeto pai
    pObject->pInternalData = NULL;

    return 0; // Sucesso
}
```