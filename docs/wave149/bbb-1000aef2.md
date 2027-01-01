# Relatório de Análise: `FUN_1000aef2`

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1000aef2` |
| **Nome Sugerido** | `FindObjectInListByType` / `GetObjectByTypeID` (inferência) |
| **Convenção de Chamada** | `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D) |
| **Retorno** | `void*` (ponteiro para objeto/entidade) ou `0` (NULL) se não encontrado |

### Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` (prov. `int`/`void*`) | `listHandle` / `context` | Handle da lista/coleção ou contexto global passado para `FUN_10008c6f`. |
| `param_2` | `int` | `targetTypeID` | ID do tipo (Type ID) a ser buscado na lista. |

---

## 2. Análise Passo a Passo

1.  **Inicialização/Validação do Contexto** (`FUN_10008c6f(param_1)`):
    *   Chama uma função auxiliar passando `param_1`. Provavelmente inicializa um iterador, valida a lista ou configura um estado global de "lista atual" usado pelas funções subsequentes (`FUN_10047600`, `FUN_100475c0`).

2.  **Obtenção dos Limites da Lista** (`FUN_10047600()`):
    *   Retorna um ponteiro para uma estrutura de controle de array/lista (inferência: `ListHeader*`).
    *   **Offset `+4`**: Ponteiro para o **início** do buffer de dados (`current` / `begin`).
    *   **Offset `+8`**: Ponteiro para o **fim** do buffer de dados (`end` / `limit`).

3.  **Loop de Iteração** (`while (true)`):
    *   **Condição de Fim**: Compara `puVar4` (iterador atual) com `*(iVar2 + 8)` (ponteiro de fim). Se iguais, a lista acabou -> **Retorna 0 (NULL)**.
    *   **Leitura do Elemento**: `puVar1 = *puVar4`. O iterador aponta para um ponteiro (`void**`). O elemento real (objeto/entidade) está em `*puVar4`.
    *   **Verificação de Tipo** (`FUN_100475c0()`):
        *   Chama função que retorna `int` (`iVar3`).
        *   Compara `iVar3` com `param_2` (`targetTypeID`).
    *   **Match Encontrado**: Se `iVar3 == param_2`, sai do loop (`break`).
    *   **Avanço**: `puVar4 = puVar4 + 1` (avança `sizeof(void*)` bytes, próximo slot do array de ponteiros).

4.  **Retorno**: Retorna `*puVar1` (o ponteiro para o objeto encontrado).

---

## 3. Globais, Estruturas e Offsets (Inferidos)

> **Nota:** Nenhum endereço global direto (`DAT_...`) é acessado explicitamente no corpo. As estruturas são acessadas via ponteiros retornados por funções.

### Estrutura: `ListHeader` (Retorno de `FUN_10047600`)
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `unknown` | `flags` / `count` / `vtable` | Não acessado diretamente no snippet. |
| `+0x4` | `void**` | `ppCurrent` / `ppBegin` | Ponteiro para o primeiro slot do array de ponteiros. |
| `+0x8` | `void**` | `ppEnd` / `ppLimit` | Ponteiro para o slot *após* o último válido (sentinela de fim). |

### Estrutura: `Entity` / `Object` (Apontado por `*puVar4`)
*   Acessado indiretamente via `puVar1`.
*   Passado/usado por `FUN_100475c0()` para extrair o Type ID.
*   Layout interno desconhecido neste escopo.

---

## 4. Chamadas Importantes (Imports/Internas)

| Endereço | Nome Original | Assinatura Inferida | Papel |
| :--- | :--- | :--- | :--- |
| `0x10008c6f` | `FUN_10008c6f` | `void SetupListContext(void* handle)` | Prepara estado global/thread-local para iteração na lista `handle`. |
| `0x10047600` | `FUN_10047600` | `ListHeader* GetActiveListHeader()` | Retorna cabeçalho da lista ativa (setada pela função acima). |
| `0x100475c0` | `FUN_100475c0` | `int GetObjectTypeID(void* object)` | Extrai o Type ID de um objeto (provavelmente lê offset `+0xC` ou similar do objeto). |

---

## 5. Pseudocódigo Limpo (C Style)

```c
/**
 * Busca o primeiro objeto em uma lista gerenciada pelo motor (Blitz3D/BBB3D)
 * que corresponda ao Type ID alvo.
 *
 * @param listHandle   Handle/Identificador da lista/coleção (contexto).
 * @param targetTypeID Type ID numérico a ser buscado (ex: tipo de entidade, mesh, etc).
 * @return Ponteiro para o objeto encontrado ou NULL (0) se não existir.
 */
void* FindObjectInListByType(void* listHandle, int targetTypeID)
{
    // 1. Configura contexto de iteração para a lista fornecida
    SetupListContext(listHandle);                 // FUN_10008c6f

    // 2. Obtém metadados da lista ativa (início/fim do array de ponteiros)
    ListHeader* pHeader = GetActiveListHeader();  // FUN_10047600
    void** ppCurrent = pHeader->ppBegin;          // Offset +4
    void** ppEnd     = pHeader->ppEnd;            // Offset +8

    // 3. Itera linearmente sobre o array de ponteiros (void**)
    while (ppCurrent != ppEnd)
    {
        // O array armazena ponteiros para objetos (void*)
        void* pObject = *ppCurrent;

        // 4. Verifica o Type ID do objeto atual
        int currentTypeID = GetObjectTypeID(pObject); // FUN_100475c0

        if (currentTypeID == targetTypeID)
        {
            // Encontrado: retorna o ponteiro do objeto
            return pObject;
        }

        // Avança para o próximo slot no array de ponteiros
        ppCurrent++;
    }

    // 5. Não encontrado
    return NULL;
}
```

---

## 6. Observações Finais (Inferências)

*   **Padrão de Array de Ponteiros**: A iteração `puVar4 + 1` e desreferenciação `*puVar4` indicam fortemente um **array de ponteiros** (`Entity**`), não um array de structs inline. Comum em engines para gerenciar listas heterogêneas ou pools de entidades.
*   **Estado Global Implícito**: `FUN_10047600` e `FUN_100475c0` não recebem argumentos. Isso implica **estado global ou TLS (Thread Local Storage)** setado por `FUN_10008c6f`. Típico de Blitz3D (variáveis globais `bb*`).
*   **`FUN_100475c0`**: Provavelmente lê um campo `type_id` fixo no início da struct do objeto (ex: offset `0x0` ou `0xC` dependendo de herança/vtable).
*   **Performance**: Busca linear O(N). Se listas forem grandes, pode ser gargalo.