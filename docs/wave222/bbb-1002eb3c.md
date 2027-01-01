## Relatório de Análise: `FUN_1002eb3c`

### 1. Informações Gerais
*   **Endereço:** `0x1002eb3c`
*   **Convenção de Chamada:** `__fastcall` (parâmetro em registrador, geralmente `ECX` no x86)
*   **Nome Provável:** `ReleaseEntityHandle` / `FreeEntityReference` / `Entity_Release` (inferência)
*   **Tipo de Retorno:** `void`

### 2. Parâmetros
| Registrador/Stack | Nome (Decompilado) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `int *` | Ponteiro para uma estrutura ou bloco de memória contendo um **handle/ID de entidade** no primeiro campo (offset 0). |

### 3. Globais e Estruturas (Offsets)
| Endereço / Offset | Nome (Decompilado) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100d1110` | `DAT_100d1110` | `void (__fastcall *)(int)` | **Ponteiro de função global** (provavelmente importada do runtime Blitz3D `bb3d.dll` ou similar) responsável por liberar/destruir uma entidade dado seu handle. |
| `param_1 + 0x0` | `*param_1` | `int` | **Handle/ID da Entidade**. Valor `-1` indica handle inválido/nulo (sentinela). |

### 4. Chamadas Importantes
1.  **`(*DAT_100d1110)(*param_1)`**: Chama a função de liberação de entidade do engine (ex: `FreeEntity` do Blitz3D) passando o handle armazenado na estrutura apontada por `param_1`.

### 5. Passo a Passo (Lógica da Função)
1.  **Verificação de Validade:** Verifica se o valor inteiro apontado por `param_1` (offset 0) é **diferente de `-1`**.
    *   `-1` é o valor padrão/sentinela para "handle inválido" ou "entidade não atribuída" no Blitz3D.
2.  **Liberação Condicional:** Se o handle for válido (não `-1`):
    *   Chama a função global apontada por `DAT_100d1110` passando o handle (`*param_1`) como argumento.
    *   Isso delega a destruição real da entidade 3D (mesh, pivot, light, etc.) para o runtime do engine.
3.  **Retorno:** Retorna `void`. **Nota:** Não zera o handle na estrutura (não faz `*param_1 = -1`), o que pode deixar um "dangling pointer" (handle inválido residual) na estrutura chamadora se esta não for zerada externamente.

### 6. Pseudocódigo Limpo

```c
// Ponteiro global para a função de liberação de entidade do Engine (ex: FreeEntity)
// Endereço: 0x100d1110
typedef void (__fastcall *EntityFreeFunc_t)(int entityHandle);
EntityFreeFunc_t g_pEngineFreeEntity = (EntityFreeFunc_t)0x100d1110;

// Estrutura inferida para o parâmetro de entrada
typedef struct {
    int entityHandle; // Offset 0x0: Handle da entidade Blitz3D (-1 = nulo)
    // ... possíveis outros campos ...
} EntityWrapper_t;

/**
 * Libera a entidade 3D associada ao wrapper, se houver.
 * 
 * @param pWrapper Ponteiro para a estrutura contendo o handle da entidade (offset 0).
 */
void __fastcall EntityWrapper_Release(EntityWrapper_t *pWrapper)
{
    // Verifica se o handle é válido (diferente do sentinela -1)
    if (pWrapper->entityHandle != -1)
    {
        // Delega a liberação para o runtime do Blitz3D
        g_pEngineFreeEntity(pWrapper->entityHandle);
        
        // AVISO (inferência): O handle NÃO é zerado aqui (pWrapper->entityHandle = -1).
        // O chamador deve garantir a invalidação se necessário.
    }
}
```