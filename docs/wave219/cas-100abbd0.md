## Relatório de Análise: `FUN_100abbd0`

### 1. Assinatura e Nome Provável
*   **Endereço:** `0x100ABBD0`
*   **Nome Original:** `FUN_100abbd0`
*   **Nome Provável:** `GetEntityTypePtr` / `GetEntityField_Offset280` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB)
*   **Retorno:** `int` (Endereço calculado / Ponteiro para campo da entidade)

### 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` | Ponteiro para a estrutura base da entidade/objeto (provavelmente `TEntity` ou similar). |

### 3. Análise Passo a Passo
1.  **Verificação de Nulo:** Verifica se `param_1` é diferente de `NULL` (`0x0`).
2.  **Cálculo de Offset (Caminho Verdadeiro):**
    *   Dereferencia `param_1` para obter o valor no offset `0x0` da estrutura apontada (geralmente o ponteiro para a vtable ou uma subestrutura principal).
    *   Adiciona a constante `0x114` (276 decimal) a esse valor base.
    *   Retorna o endereço resultante.
3.  **Caminho Falso:** Se `param_1` for nulo, retorna `0`.

### 4. Globais, Estruturas e Offsets
*   **Estrutura Principal (Param_1):** Ponteiro para objeto/entidade.
    *   **Offset `0x0`**: Ponteiro para estrutura interna (VTable ou `TEntity` core data). (inferência)
*   **Estrutura Interna (Dereferenciada):**
    *   **Offset `0x114`**: Campo alvo acessado pela função.
        *   *Contexto Blitz3D:* `0x114` (276) corresponde frequentemente ao campo **`type`** (tipo da entidade: Mesh, Pivot, Camera, Light, etc.) na estrutura `TEntity` ou similar, ou um ponteiro para `TEntityType`. (inferência baseada em engenharia reversa típica do motor).

### 5. Chamadas Importantes
*   **Nenhuma chamada de função externa identificada.** Função puramente de acesso a memória (getter).

### 6. Pseudocódigo Limpo

```c
// Retorna ponteiro para o campo 'type' (offset 0x114) da estrutura interna da entidade.
// param_1: Ponteiro para a entidade (ex: TEntity** ou similar).
int __cdecl GetEntityTypePtr(int *entityPtr)
{
    if (entityPtr != NULL) {
        // *entityPtr acessa a estrutura interna (offset 0x0).
        // + 0x114 acessa o campo 'type' ou similar nessa estrutura interna.
        return *entityPtr + 0x114;
    }
    return 0;
}
```

---
*(inferência: Nomes de estruturas `TEntity`, `TEntityType` e semântica do offset `0x114` baseados em padrões conhecidos do motor Blitz3D/BBB. Offset `0x114` confirmado no código assembly.)*