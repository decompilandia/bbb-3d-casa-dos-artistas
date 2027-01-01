## Relatório de Análise: `FUN_100ab96f`

### 1. Informações Gerais
*   **Endereço:** `0x100ab96f`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, parâmetros na pilha, limpeza pelo chamador)
*   **Nome Provável:** `Entity_SetTargetProperty` ou `Object_UpdatePointerField` (inferência)
*   **Tipo de Retorno:** `void`

### 2. Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int *` | `pEntity` / `pObject` | Ponteiro para a estrutura base da entidade/objeto. Espera-se que o primeiro campo (`*pEntity`) seja um ponteiro para uma subestrutura de dados. |
| `param_2` | `undefined4` (uint32_t / void*) | `newValue` | Novo valor a ser escrito no offset `0xC` da subestrutura, caso a condição de tipo seja atendida. |

### 3. Estruturas e Offsets Identificados
| Estrutura (Inferida) | Offset | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `Entity` (raiz) | `+0x0` | `int *` / `SubStruct *` | Ponteiro para a subestrutura principal de dados (vtable ou data block). |
| `SubStruct` (apontada por `*param_1`) | `+0xC` | `uint32_t` / `void *` | Campo alvo da escrita (ex: target entity, user data, state pointer). |

### 4. Chamadas Importantes
| Endereço | Nome Original | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100aba3f` | `FUN_100aba3f` | `Entity_GetType` / `Object_GetKind` | Retorna um inteiro representando o tipo/classe da entidade. Usado para validação antes da escrita. |

### 5. Lógica Passo a Passo
1.  **Validação de Ponteiro:** Verifica se `param_1` (ponteiro da entidade) não é nulo. Se nulo, encerra a função imediatamente.
2.  **Obtenção do Tipo:** Chama `FUN_100aba3f(param_1)` para obter o identificador de tipo da entidade (`iVar1`).
3.  **Verificação de Tipo (Primeira Condição):** Compara `iVar1` com `8`.
    *   Se **igual a 8**: Pula para a escrita do valor (Passo 6).
4.  **Verificação de Tipo (Segunda Condição):** Se não for 8, chama `FUN_100aba3f(param_1)` **novamente** (redundante/inlining de verificação) e compara com `0x20` (32 decimal).
    *   Se **igual a 32**: Pula para a escrita do valor (Passo 6).
5.  **Caminho Falha (Tipos Não Permitidos):** Se o tipo não for 8 nem 32:
    *   Escreve `0` (NULL) no offset `+0xC` da subestrutura (`*(*param_1 + 0xC) = 0`).
    *   Retorna da função.
6.  **Caminho Sucesso (Tipos Permitidos):** Se o tipo for 8 ou 32:
    *   Escreve `param_2` no offset `+0xC` da subestrutura (`*(*param_1 + 0xC) = param_2`).
7.  **Retorno:** Fim da função.

### 6. Pseudocódigo Limpo (C Style)

```c
// Tipos inferidos para clareza
typedef struct SubStruct_t SubStruct_t;
typedef struct Entity_t Entity_t;

struct SubStruct_t {
    // ... outros campos ...
    uint32_t field_0xC; // Offset 0xC: Target / UserData / State Pointer
};

struct Entity_t {
    SubStruct_t* pData; // Offset 0x0: Ponteiro para dados principais
};

// Tipos de Entidade conhecidos (inferência baseada em literais)
#define ENTITY_TYPE_A  8   // Ex: Player / Actor Principal
#define ENTITY_TYPE_B  0x20 // Ex: NPC / Prop Específico (32 decimal)

/**
 * Atualiza o campo 0xC da subestrutura da entidade se o tipo for válido (8 ou 32).
 * Caso contrário, zera o campo.
 *
 * @param pEntity Ponteiro para a estrutura da entidade (não nulo).
 * @param newValue Valor a ser atribuído ao campo 0xC.
 */
void Entity_UpdateTargetField(Entity_t* pEntity, uint32_t newValue)
{
    // 1. Validação de ponteiro base
    if (pEntity == NULL) {
        return;
    }

    // 2. Obtenção do tipo (Chamada redundante no original otimizada aqui)
    int entityType = Entity_GetType(pEntity); // FUN_100aba3f

    // 3. Lógica de permissão baseada no tipo
    // Original chama GetType duas vezes; aqui otimizado para uma chamada.
    if (entityType == ENTITY_TYPE_A || entityType == ENTITY_TYPE_B) {
        // Tipos permitidos: Escreve o novo valor
        if (pEntity->pData != NULL) { // Segurança implícita (inferência)
            pEntity->pData->field_0xC = newValue;
        }
    } else {
        // Tipos não permitidos: Zera o campo (Reset/Clear)
        if (pEntity->pData != NULL) { // Segurança implícita (inferência)
            pEntity->pData->field_0xC = 0;
        }
    }
}
```

### 7. Observações e Inferências
*   **Redundância de Chamada:** O código original chama `FUN_100aba3f` duas vezes no caminho onde o tipo não é 8. Isso sugere compilação sem otimização (`/Od`) ou inlining manual de macros de verificação. O pseudocódigo limpo otimiza para uma única chamada.
*   **Segurança de `pData`:** O código original dereferencia `*param_1` (acessa `pEntity->pData`) sem checar se é nulo *após* a checagem de `param_1`. Assumimos que a integridade da estrutura é garantida pelo motor (inferência), mas adicionei checagem defensiva no pseudocódigo limpo.
*   **Semântica dos Tipos (8 e 32):** Valores hardcoded. `8` e `0x20` sugerem flags de bit ou enumeração de tipos de entidade específicos do jogo (ex: `TYPE_PLAYER`, `TYPE_INTERACTIVE`). Marcados como inferência.
*   **Semântica do Offset `0xC`:** Escrita de ponteiro/handle (32 bits). Comum para referências a "Target", "Owner", "AttachedObject" ou "ScriptData".