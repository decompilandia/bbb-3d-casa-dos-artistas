# Relatório de Análise: `FUN_100e2d7a`

## 1. Informações Gerais
*   **Endereço:** `0x100e2d7a`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (padrão x86 32-bit).
*   **Nome Provável:** `GetEntityOrDefault` / `ResolveEntityPointer` (inferência)
*   **Retorno:** `undefined *` (Ponteiro genérico, provavelmente `TEntity *` ou `void *`)

## 2. Parâmetros
| Ordem | Tipo (Decompilado) | Nome Sugerido | Descrição (Inferência) |
| :--- | :--- | :--- | :--- |
| 1 | `undefined4` | `param_1` | Contexto/Parâmetro A (passado para `FUN_100ca74c`) |
| 2 | `undefined4` | `param_2` | Contexto/Parâmetro B (passado para `FUN_100ca74c`) |
| 3 | `undefined *` | `pEntity` | Ponteiro para entidade/objeto (pode ser nulo ou sentinela) |

## 3. Globais e Estruturas (Offsets)
| Endereço | Símbolo Ghidra | Descrição |
| :--- | :--- | :--- |
| `0x1015b1e0` | `DAT_1015b1e0` | **Sentinela Global** (inferência): Valor especial usado para indicar "entidade atual/padrão" ou "nenhuma entidade selecionada". Comparado diretamente com `param_3`. |

## 4. Chamadas Importantes
| Endereço | Função | Descrição (Inferência) |
| :--- | :--- | :--- |
| `0x100ca74c` | `FUN_100ca74c` | **Factory/Resolver**: Função que cria ou busca uma entidade válida baseada em `param_1` e `param_2`. Retorna ponteiro ou `NULL`. |

## 5. Passo a Passo (Lógica de Alto Nível)
1.  **Inicialização:** Define `puVar1` (variável de retorno) como `param_3` (ponteiro de entrada).
2.  **Verificação de Sentinela:** Verifica se `param_3` é igual ao endereço global `DAT_1015b1e0`.
    *   **Se Verdadeiro:** Chama `FUN_100ca74c(param_1, param_2)` para obter uma entidade válida. Atualiza `puVar1` com o resultado.
3.  **Verificação de Falha (Null Check):** Verifica se `puVar1` é `NULL` (0x0).
    *   **Se Verdadeiro:** Restaura `puVar1` para o valor original de `param_3` (fallback para o ponteiro original, mesmo que seja a sentinela ou nulo).
4.  **Retorno:** Retorna `puVar1`.

## 6. Pseudocódigo Limpo (C-style)

```c
// Inferência: TEntity * __cdecl ResolveEntityOrDefault(int contextA, int contextB, TEntity *pEntity)
undefined * ResolveEntityOrDefault(undefined4 contextA, undefined4 contextB, undefined *pEntity)
{
    undefined *pResult = pEntity;

    // Se o ponteiro passado é a sentinela global (ex: "entidade atual" ou "auto")
    if (pEntity == &DAT_1015b1e0) 
    {
        // Tenta resolver/criar a entidade real via factory
        pResult = FUN_100ca74c(contextA, contextB);
    }

    // Se a resolução falhou (retornou NULL), faz fallback para o ponteiro original
    if (pResult == NULL) 
    {
        pResult = pEntity;
    }

    return pResult;
}
```

## 7. Observações Finais
*   **Padrão "Null Object / Sentinel":** A função implementa um padrão onde um valor global específico (`DAT_1015b1e0`) atua como um token para "resolver automaticamente".
*   **Segurança:** Garante que nunca retorne `NULL` se a entrada original não era `NULL` (retorna a sentinela original se a fábrica falhar). Se a entrada era `NULL` e não era a sentinela, retorna `NULL`.
*   **Dependência:** A lógica real de criação/busca está delegada a `FUN_100ca74c`.