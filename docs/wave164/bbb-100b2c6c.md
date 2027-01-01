# Relatório de Análise: `FUN_100b2c6c`

## 1. Informações Gerais
*   **Endereço:** `0x100b2c6c`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), com parâmetros passados via pilha/registradores (`param_1` em `ECX`/`EAX` ou pilha, `param_2` na pilha).
*   **Nome Provável:** `Entity_SetTargetValue` ou `Entity_UpdateStateValue` (inferência baseada na lógica de verificação de tipo/estado antes de escrever no offset `0xC`).

## 2. Parâmetros
| Registro/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `entityPtr` | `int *` | Ponteiro para a estrutura da entidade/objeto (provavelmente `TEntity` ou similar do Blitz3D). |
| `param_2` | `newValue` | `undefined4` (provavelmente `int` ou `float` bits) | Valor a ser escrito no offset `0xC` da vtable/estrutura principal se as condições forem atendidas. |

## 3. Estruturas e Offsets Identificados
| Offset | Tipo | Nome Provável | Contexto |
| :--- | :--- | :--- | :--- |
| `*param_1` (Offset 0) | `int *` | `vtable` ou `typeInfo` | O primeiro DWORD da entidade aponta para uma tabela de funções ou estrutura de tipo. |
| `*param_1 + 0xC` | `undefined4` | `targetValue` / `stateValue` | Campo modificado pela função. Offset **0xC** (12 bytes) a partir do ponteiro base da vtable/info. |
| `FUN_100b2d3c` | `function` | `Entity_GetType` / `Entity_GetFlags` | Função chamada para verificar o tipo/estado da entidade. Retorna `int`. |

## 4. Chamadas Importantes
*   **`FUN_100b2d3c(param_1)`**: Chamada **duas vezes**.
    *   Retorna `8` ou `0x20` (32) para permitir a escrita.
    *   Provavelmente verifica *Type ID* ou *Flags* da entidade (inferência).

## 5. Lógica Passo a Passo
1.  **Validação de Ponteiro:** Verifica se `param_1` não é nulo. Se nulo, retorna imediatamente.
2.  **Primeira Verificação de Tipo/Estado:** Chama `FUN_100b2d3c(param_1)`.
    *   Se o retorno **for 8**, prossegue para a escrita (pula a segunda verificação).
    *   Se **não for 8**, executa a segunda verificação.
3.  **Segunda Verificação de Tipo/Estado:** Chama `FUN_100b2d3c(param_1)` novamente.
    *   Se o retorno **for 0x20 (32)**, prossegue para a escrita.
    *   Se **não for 0x20**, zera o campo no offset `0xC` e retorna.
4.  **Escrita do Valor:** Se qualquer uma das verificações passou (Tipo 8 OU Tipo 0x20), escreve `param_2` no offset `0xC` da estrutura apontada por `*param_1` (vtable/base).
5.  **Fim da Função:** Retorna.

## 6. Pseudocódigo Limpo

```c
// Inferência: Nomes de tipos e funções baseados no padrão Blitz3D/BBB3D
// A função FUN_100b2d3c provavelmente retorna um TypeID ou Flag bitmask.

void Entity_SetConditionalValue(Entity *entity, uint32_t newValue)
{
    // 1. Checagem de ponteiro nulo
    if (entity == NULL) 
        return;

    // 2. Obtém o ponteiro base (vtable ou TypeInfo) da entidade
    //    Em Blitz3D, entity[0] geralmente aponta para a vtable ou struct TypeInfo.
    void *basePtr = entity[0]; 

    // 3. Verifica se o tipo/estado é 8 (ex: Tipo Específico A)
    int typeOrFlag = Entity_GetTypeOrFlag(entity); // FUN_100b2d3c
    
    if (typeOrFlag != 8) 
    {
        // 4. Se não for 8, verifica se é 0x20 (32) (ex: Tipo Específico B ou Flag Específica)
        typeOrFlag = Entity_GetTypeOrFlag(entity); // Chamada repetida (pode ser side-effect ou apenas código não otimizado)
        
        if (typeOrFlag != 0x20) 
        {
            // 5. Falhou nas duas checagens: Zera o campo no offset 0xC e sai
            *(uint32_t *)((uintptr_t)basePtr + 0xC) = 0;
            return;
        }
    }

    // 6. Sucesso (Tipo 8 OU Tipo 0x20): Escreve o novo valor no offset 0xC
    *(uint32_t *)((uintptr_t)basePtr + 0xC) = newValue;
}
```

## 7. Observações e Inferências
*   **Dupla Chamada a `FUN_100b2d3c`:** A função é chamada duas vezes sequencialmente com o mesmo argumento. Como não há side-effects visíveis (não modifica `param_1` globalmente), isso sugere:
    *   Código não otimizado (Debug build).
    *   Ou a função lê um registrador de hardware/estado volátil (pouco provável para lógica de entidade).
    *   **Inferência:** Provotavelmente o compilador não otimizou a redundância.
*   **Offset `0xC` na VTable/Base:** Escrever em `*param_1 + 0xC` modifica um campo da **VTable** ou da **Struct de Tipo Compartilhada** (TypeInfo), não da instância da entidade em si (que seria `param_1 + offset`). Isso afeta **todas** as entidades daquele tipo. (Inferência forte baseada em `*param_1`).
*   **Valores Mágicos `8` e `0x20`:** Representam IDs de tipo ou flags específicas do motor (ex: `ENTITY_TYPE_CAMERA`, `ENTITY_TYPE_LIGHT`, `FLAG_SCRIPTED`). Necessita engenharia reversa em `FUN_100b2d3c` para confirmar.
*   **Zerar vs Escrever:** A lógica é "Permitir escrita apenas para Tipos X ou Y; caso contrário, resetar para 0".