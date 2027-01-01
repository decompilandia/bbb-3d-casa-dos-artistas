# Relatório de Análise: `FUN_100aba3f`

## 1. Informações Gerais
*   **Endereço:** `0x100aba3f`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), recebe argumento em `param_1` (stack/registrador).
*   **Tipo de Retorno:** `undefined2` (16 bits / `short` / `ushort`).

## 2. Nome Provável
*   **`GetEntityField_0xE`** ou **`GetObjectProperty_Short_0xE`** (inferência)
*   **Razão:** A função recupera um valor de 16 bits (`undefined2`) no offset `0xE` de uma estrutura apontada pelo resultado de `FUN_100abbd0`, dado um handle/ponteiro `param_1`.

## 3. Parâmetros
| Nome (Ghidra) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Handle ou ponteiro para um objeto/entidade do jogo. Se `0` (NULL), retorna `0`. |

## 4. Passo a Passo (Lógica da Função)
1.  **Inicialização:** Define o valor de retorno padrão como `0` (`uVar1 = 0`).
2.  **Validação de Entrada:** Verifica se `param_1` é diferente de zero (ponteiro/handle válido).
3.  **Resolução de Ponteiro Interno:** Chama `FUN_100abbd0(param_1)` para obter o endereço base da estrutura de dados real do objeto (inferência: `FUN_100abbd0` resolve handle para ponteiro ou faz lookup em tabela).
4.  **Leitura de Campo:** Se a resolução for bem-sucedida (retorno não nulo implícito), lê um valor de 16 bits (`undefined2`) no offset **`0xE`** (14 decimal) a partir do ponteiro retornado (`iVar2`).
5.  **Retorno:** Retorna o valor lido (ou `0` se `param_1` era nulo).

## 5. Globais, Estruturas e Offsets
*   **Estrutura Alvo (inferência):** `EntityStruct` / `ObjectStruct` / `BB3D_Entity`
*   **Offset `0xE` (14 bytes):**
    *   Tipo: `undefined2` (`short` / `unsigned short` / `uint16_t`).
    *   Significado: Desconhecido. Candidatos comuns em engines 3D: `flags` (bits de estado), `type_id`, `render_layer`, `collision_mask`, `health` (se curto), `script_index`.
*   **Função Auxiliar:** `FUN_100abbd0(int handle) -> int*`
    *   Provavelmente resolve um handle inteiro para um ponteiro de estrutura interna (TEntity * ou similar).

## 6. Chamadas Importantes
| Endereço | Nome (Ghidra) | Descrição Inferida |
| :--- | :--- | :--- |
| `0x100abbd0` | `FUN_100abbd0` | **ResolveHandle/GetEntityPtr**: Converte `param_1` (handle) em ponteiro para estrutura de dados (`iVar2`). Essencial para acesso aos dados. |

## 7. Pseudocódigo Limpo (C Style)

```c
// Tipos assumidos para clareza (inferência)
typedef unsigned short uint16_t;
typedef struct EntityStruct EntityStruct; // Estrutura opaca, offset 0xE acessado

// Protótipo da função auxiliar (inferência)
EntityStruct* FUN_100abbd0(int handle); // Retorna ponteiro para estrutura ou NULL

/**
 * Recupera o valor de 16 bits armazenado no offset 0xE da entidade.
 *
 * @param entity_handle Handle da entidade (0 = inválido/nulo).
 * @return Valor do campo no offset 0xE, ou 0 se handle inválido.
 */
uint16_t GetEntityField_0xE(int entity_handle)
{
    uint16_t result = 0;
    EntityStruct* entity_ptr = NULL;

    if (entity_handle != 0)
    {
        // Resolve handle para ponteiro de estrutura interna
        entity_ptr = FUN_100abbd0(entity_handle);
        
        // Assume-se que FUN_100abbd0 retorna ponteiro válido se handle != 0
        // Leitura direta do offset 0xE (14 bytes)
        result = *(uint16_t*)((char*)entity_ptr + 0xE);
    }

    return result;
}
```

## 8. Observações Finais
*   **Segurança:** Não há verificação de nulidade do retorno de `FUN_100abbd0` antes da desreferenciação em `iVar2 + 0xE`. Se `FUN_100abbd0` puder retornar `NULL` para handles válidos (ex: entidade marcada para deleção), isso causaria *Access Violation*. A lógica assume handle válido -> ponteiro válido.
*   **Endianness:** Little Endian (padrão x86).
*   **Contexto BBB3D:** Função típica de *getter* de propriedade de entidade exposta para scripts ou lógica de jogo.