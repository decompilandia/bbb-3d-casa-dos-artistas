## Relatório de Análise: `FUN_100ca3e0`

### 1. Informações Gerais
*   **Endereço:** `0x100ca3e0`
*   **Convenção de Chamada:** `cdecl` (padrão Blitz3D/BBB3D)
*   **Nome Provável:** `SetEntityUserData` ou `EntitySetCustomData` **(inferência)**
*   **Retorno:** `void`

### 2. Parâmetros
| Ordem | Tipo | Nome Original | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `undefined4` (provavelmente `int` ou ponteiro) | `param_1` | `userData` / `customValue` | Valor de 32 bits a ser armazenado na entidade ativa. |

### 3. Análise Passo a Passo
1.  **Chamada `FUN_1007b774()`**: Obtém o ponteiro para a **entidade ativa/current entity** do contexto interno do motor (provavelmente uma variável global de thread ou estado do interpretador).
2.  **Escrita no Offset `0x14`**: Armazena o valor recebido em `param_1` no offset `0x14` (decimal 20) da estrutura da entidade.
3.  **Retorno**: Finaliza a função.

### 4. Globais, Estruturas e Offsets
| Endereço/Offset | Tipo | Nome/Descrição | Contexto |
| :--- | :--- | :--- | :--- |
| `FUN_1007b774` | Função | `GetCurrentEntity` **(inferência)** | Retorna `int*` (ponteiro para struct `TEntity` ou similar). |
| `+0x14` | `int` / `void*` | `userData` / `customField` **(inferência)** | Campo genérico de 32 bits na estrutura da entidade, usado para dados de script/gameplay. |

> **Nota sobre Estrutura (Inferência):** Em Blitz3D, a estrutura base de entidade (`TEntity` / `BBEntity`) costuma ter ponteiros para próximo/anterior, tipo, pai, etc. O offset `0x14` (20 bytes) sugere um campo após os ponteiros básicos de lista ligada e tipo (ex: `next`, `prev`, `type`, `parent` = 16 bytes em x86).

### 5. Chamadas Importantes
*   **`FUN_1007b774`**: Acessor do estado global "Entidade Atual". Essencial para o paradigma "comando age na entidade atual" do Blitz3D.

### 6. Pseudocódigo Limpo (Estilo C)

```c
// Estrutura inferida da entidade (parcial)
typedef struct _TEntity {
    // ... campos anteriores (offsets 0x0 a 0x10) ...
    // Provavelmente: TEntity* next; TEntity* prev; int type; TEntity* parent;
    void* userData;        // Offset 0x14 - Dado customizado do usuário/script
    // ... demais campos ...
} TEntity;

// Função auxiliar (assinatura inferida)
TEntity* GetCurrentEntity(void); // FUN_1007b774

// Função analisada
void SetEntityUserData(void* userData) // FUN_100ca3e0
{
    TEntity* currentEntity = GetCurrentEntity();
    
    // Verificação de segurança comum no motor original omitida no snippet descompilado
    // if (currentEntity == NULL) return; 
    
    currentEntity->userData = userData;
}
```

### 7. Observações Finais
*   A função é um **setter** simples para um slot de dados genérico na entidade ativa.
*   Corresponde ao comando Blitz3D `EntityUserData entity, value` ou similar, onde a entidade é implícita (a atual).
*   O uso de `undefined4` indica que o motor trata esse dado como um inteiro genérico/ponteiro opaco (32 bits), podendo ser um handle, índice de array, ou ponteiro para estrutura de gameplay.