## Relatório de Análise: `FUN_100ac1dc`

### 1. Nome Provável
`FindEntityByName` / `GetEntityByName` / `FindNodeByName` (inferência)
*   **Justificativa:** A função itera sobre uma lista ligada (provavelmente a lista de entidades/nós da cena ou do mundo) comparando uma string armazenada no objeto (`_Str1`) com o parâmetro `param_2`. Retorna um ponteiro para a estrutura de dados do objeto encontrado (offset `+0x10` do nó da lista) ou 0 (NULL) se não encontrado.

### 2. Assinatura e Parâmetros
```cpp
// Convenção: __thiscall (ECX = param_1)
void* __thiscall FindEntityByName(void* pListHead, const char* szTargetName);
```
| Reg/Param | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `int*` / `ListHead*` | `pListHead` | Ponteiro para a estrutura cabeçalho da lista (contém ponteiro para o nó sentinela/primeiro em `+0x4`). |
| `Stack` / `param_2` | `char*` | `szTargetName` | String C (null-terminated) com o nome a ser buscado. |

### 3. Estruturas e Offsets (Inferidos do Uso)
> **Nota:** Nomes de estruturas são inferências baseadas no padrão de acesso. Offsets são reais relativos à base do ponteiro acessado.

#### `ListHead` (param_1)
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x04` | `ListNode*` | `pSentinel` | Ponteiro para o nó sentinela (ou cabeça da lista circular). |

#### `ListNode` (piVar1, piVar2)
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `ListNode*` | `pNext` | Ponteiro para o próximo nó (acessado via `*piVar1` e `piVar2[0]`). |
| `+0x10` | `Entity*` / `void*` | `pEntityData` | **Valor de retorno.** Ponteiro para a estrutura de dados da entidade/objeto (acessado via `piVar2[4]`). |

#### `Entity` / `ObjectData` (piVar2[4] / `pEntityData`)
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x08` | `VTable*` / `TypeInfo*` | `pTypeInfo` | Ponteiro para tabela virtual ou estrutura de tipo (usado para chamar getter de nome). |
| `+0x14` | `char*` | `pszName` | Ponteiro direto para o nome (string). Pode ser NULL. |

#### `TypeInfo` / `VTable` (pEntityData[+0x08])
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `func*` | `pfnGetName` | Ponteiro para função que retorna `char*` (getter de nome dinâmico). Chamada via `(*(code *)**(undefined4 **)(...))()`. |

### 4. Chamadas Importantes
| Endereço / Nome | Convenção | Descrição |
| :--- | :--- | :--- |
| `_strcmp` | `cdecl` | Comparação de strings case-sensitive. Retorna 0 se iguais. |
| `FUN_100ac970` | Desconhecida | **Chamada no loop de iteração.** Provavelmente `List_Next` ou `Iterator_Advance`. Move `piVar2` para o próximo nó. (inferência forte: a função não modifica `piVar2` visivelmente antes da chamada, mas `piVar1` é recarregado depois). |
| `*(code *)**(pTypeInfo)` | `thiscall` / `cdecl` | Getter dinâmico do nome (`GetName`). Chamado se `pszName` (offset `+0x14`) for NULL. |

### 5. Passo a Passo (Lógica do Algoritmo)
1.  **Inicialização:** Carrega o nó sentinela/cabeça da lista a partir de `param_1 + 0x4` (`piVar1`). Define `piVar2` como o primeiro nó real (`*piVar1` / `piVar1->pNext`).
2.  **Loop Principal:** Enquanto verdadeiro:
    a.  **Fim da Lista:** Se `piVar2 == piVar1` (voltou ao sentinela), retorna **0 (NULL)**.
    b.  **Obter Nome do Objeto Atual:**
        *   Acessa `pEntityData = piVar2[4]` (offset `+0x10` do nó).
        *   Tenta ler `pszName = pEntityData[+0x14]`.
        *   Se `pszName == NULL`: Chama o getter virtual `pEntityData->pTypeInfo->pfnGetName()` para obter o nome.
    c.  **Comparação:** Chama `_strcmp(pszName, param_2)`.
    d.  **Match:** Se resultado == 0 (strings iguais), **sai do loop**.
    e.  **Avançar:** Chama `FUN_100ac970()` (provavelmente avança iterador/ponteiro).
    f.  **Recarregar Cabeça:** Recarrega `piVar1 = *(int**)(param_1 + 4)` (defensivo: lista pode ter mudado?).
3.  **Retorno Sucesso:** Retorna `piVar2[4]` (ponteiro para `pEntityData` da entidade encontrada).

### 6. Pseudocódigo Limpo (C++ Estilizado)

```cpp
// Estruturas inferidas (layout de memória)
struct TypeInfo {
    // Offset 0x0: Função getter de nome (retorna const char*)
    // Assinatura provável: const char* __thiscall GetName(void* pEntityData);
    const char* (__thiscall *pfnGetName)(void*); 
};

struct EntityData {
    // ... outros campos (offsets 0x0 a 0x7) ...
    TypeInfo* pTypeInfo;      // Offset +0x08
    // ... outros campos ...
    const char* pszName;      // Offset +0x14 (Cache do nome, pode ser NULL)
    // ...
};

struct ListNode {
    ListNode* pNext;          // Offset +0x00
    // ... padding / prev / etc (offsets 0x4, 0x8, 0xC) ...
    EntityData* pEntityData;  // Offset +0x10 (piVar2[4])
};

struct ListHead {
    // ... outros campos (offset 0x0) ...
    ListNode* pSentinel;      // Offset +0x04
};

// ---------------------------------------------------------

/**
 * Busca uma entidade pelo nome na lista global/gerenciador.
 * 
 * @param pListHead   Ponteiro para o cabeçalho da lista (geralmente global).
 * @param szTargetName Nome a procurar (case-sensitive).
 * @return Ponteiro para EntityData se encontrado, NULL caso contrário.
 */
EntityData* __thiscall FindEntityByName(ListHead* pListHead, const char* szTargetName)
{
    // 1. Pega o nó sentinela (fim/cabeça da lista circular)
    ListNode* pSentinel = pListHead->pSentinel;  // *(int**)(param_1 + 4)
    
    // 2. Começa no primeiro nó real
    ListNode* pCurrentNode = pSentinel->pNext;   // *piVar1

    while (true)
    {
        // 2a. Verifica se completou o ciclo (lista vazia ou fim)
        if (pCurrentNode == pSentinel)
        {
            return nullptr; // Não encontrado
        }

        // 2b. Pega os dados da entidade anexados ao nó
        EntityData* pEntity = pCurrentNode->pEntityData; // piVar2[4]

        // 2c. Resolve o nome da entidade
        const char* pszCurrentName = pEntity->pszName;   // *(char**)(pEntity + 0x14)
        
        if (pszCurrentName == nullptr)
        {
            // Inferência: Chama getter virtual se nome não estiver em cache
            // pEntity->pTypeInfo está em pEntity + 0x08
            // pTypeInfo->pfnGetName está em pTypeInfo + 0x00
            pszCurrentName = pEntity->pTypeInfo->pfnGetName(pEntity);
        }

        // 2d. Compara strings (case-sensitive)
        if (strcmp(pszCurrentName, szTargetName) == 0)
        {
            break; // Encontrado! pCurrentNode aponta para o nó vencedor.
        }

        // 2e. Avança para o próximo nó
        // FUN_100ac970() provavelmente faz: pCurrentNode = pCurrentNode->pNext;
        // Mas como não vemos a atribuição direta, assumimos que a função modifica estado global
        // ou registra o próximo nó acessível via recarga do sentinela.
        FUN_100ac970(); // (inferência: Iterator_Next / List_Advance)

        // 2f. Recarrega sentinela (segurança contra modificação da lista durante iteração?)
        pSentinel = pListHead->pSentinel; 
        // Nota: pCurrentNode deve ser atualizado implicitamente por FUN_100ac970 
        // ou lido de um iterador global. O código original recarrega piVar1 mas não piVar2 explicitamente.
        // Assumimos que FUN_100ac970 atualiza o estado do iterador global/this.
    }

    // 3. Retorna o ponteiro para os dados da entidade (offset +0x10 do nó)
    return pCurrentNode->pEntityData; // piVar2[4]
}
```

---

### Observações Finais / Alertas
1.  **`FUN_100ac970` Side-Effects:** O pseudocódigo assume que `FUN_100ac970` avança o iterador global ou interno. No assembly original, `piVar2` não é reatribuído visivelmente antes do `continue` do `while`, o que sugere que `piVar2` aponta para uma estrutura de iterador global ou que `FUN_100ac970` modifica `piVar2` via ponteiro/registrador não rastreado pelo decompilador.
2.  **Recarga de `piVar1`:** A recarga de `piVar1` (sentinela) dentro do loop sugere que a lista pode ser modificada (nós adicionados/removidos) durante a iteração ou que o sentinela pode mudar.
3.  **Polimorfismo de Nome:** A verificação `if (_Str1 == 0) _Str1 = GetName()` indica que nem todas as entidades têm o nome pré-cacheado no offset `+0x14`; algumas exigem chamada virtual (ex: entidades scriptadas vs nativas).