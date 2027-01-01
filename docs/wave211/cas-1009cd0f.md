## Relatório de Análise: `FUN_1009cd0f`

### 1. Informações Gerais
*   **Endereço:** `0x1009CD0F`
*   **Convenção de Chamada:** `__cdecl` (inferência padrão x86 32-bit)
*   **Nome Provável:** `ProcessarEntidadeOuIndice` / `DispatchEntidadeCallback` (inferência)
*   **Retorno:** `void`

### 2. Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` | `indiceOuID` | Índice de array ou identificador numérico da entidade. |
| `param_2` | `int` | `ptrContextoOuEntidade` | Ponteiro para estrutura de contexto, entidade ou dados de usuário (offset `0x20` acessado). |

### 3. Globais e Estruturas (Offsets)
| Endereço / Símbolo | Tipo | Descrição / Uso |
| :--- | :--- | :--- |
| `DAT_10100124` | `void (*)(int)` ** | **Ponteiro de função global (callback).** Aponta para rotina de processamento específico (ex: `EntityUpdate`, `RenderCallback`). Chamado com `param_2 + 0x20`. |
| `FUN_1009de63` | `void (int)` | Função auxiliar interna. Recebe `param_1 + 0x1c` (índice ajustado). Provavelmente acessa array global de entidades/pool. |

### 4. Lógica Passo a Passo
1.  **Verificação de Limite (Branch):**
    *   Compara `param_1` (índice/ID) com `0x14` (**20 decimal**).
    *   **Se `param_1 < 20` (Caminho Rápido/Array Interno):**
        *   Chama `FUN_1009de63(param_1 + 0x1c)`.
        *   `0x1c` (28 decimal) sugere offset base de uma tabela/array global indexada por `param_1`.
        *   Retorna imediatamente (`return`).
    *   **Se `param_1 >= 20` (Caminho Externo/Callback):**
        *   Recupera ponteiro de função em `DAT_10100124`.
        *   Executa callback: `(*DAT_10100124)(param_2 + 0x20)`.
        *   `param_2 + 0x20` indica acesso a campo específico (offset 32) dentro da estrutura apontada por `param_2`.
        *   Retorna.

### 5. Chamadas Importantes
| Endereço | Função | Tipo | Observações |
| :--- | :--- | :--- | :--- |
| `0x1009DE63` | `FUN_1009de63` | **Interna (Static/Module)** | Processamento para índices baixos (< 20). Recebe índice + offset base `0x1C`. |
| `DAT_10100124` | `(Callback)` | **Global (Function Pointer)** | Dispatch dinâmico para índices altos (>= 20). Espera assinatura `void func(int ptrOffset20)`. |

### 6. Pseudocódigo Limpo (C)

```c
// Ponteiro de função global (resolvido em tempo de execução/inicialização)
// Assinatura inferida: void (*)(int ptrDadosEntidade)
extern void (*g_pfnCallbackEntidadeExterna)(int); // DAT_10100124

// Forward declaration da rotina interna de array
void ProcessarEntidadeInterna(int indiceAjustado); // FUN_1009de63

void ProcessarEntidadeOuIndice(int indiceOuID, int ptrContextoEntidade)
{
    // Limite hardcoded: 20 entradas no pool/array interno (inferência)
    if (indiceOuID < 20) 
    {
        // Acessa tabela global base + 0x1C (28 bytes) por entrada? 
        // Ou passa índice ajustado para rotina que conhece a tabela.
        ProcessarEntidadeInterna(indiceOuID + 0x1C);
        return;
    }

    // Caminho para entidades "especiais", dinâmicas ou externas (ID >= 20)
    // Chama callback registrada passando campo +0x20 (32 bytes) do contexto
    if (g_pfnCallbackEntidadeExterna != NULL) // Verificação de segurança implícita (inferência)
    {
        g_pfnCallbackEntidadeExterna(ptrContextoEntidade + 0x20);
    }
}
```

### 7. Observações e Inferências
*   **Arquitetura Híbrida (inferência):** O código implementa um padrão *Small Object Optimization* ou *Static Pool* para as primeiras 20 entidades (indices 0-19), processadas via array interno (`FUN_1009de63` + offset `0x1C`). Entidades com ID >= 20 são delegadas a um sistema externo via callback (`DAT_10100124`).
*   **Estrutura `param_2` (inferência):** `param_2` aponta para uma estrutura (provavelmente `Entity` ou `Node`). O acesso `+ 0x20` sugere que o callback espera um sub-objeto específico (ex: `Mesh`, `PhysicsBody`, `UserData`) localizado no offset 32 dessa estrutura.
*   **Offset `0x1C` em `FUN_1009de63` (inferência):** Como `param_1` é somado a `0x1C` *antes* da chamada, `FUN_1009de63` provavelmente espera um ponteiro absoluto para a entrada da tabela, não o índice bruto. A tabela global de entidades internas provavelmente começa em `BaseAddr + 0x1C` ou cada entrada tem tamanho `0x1C` (menos provável dado o `add` simples).
*   **Blitz3D Context (inferência):** Comum em engines Blitz3D modificadas (BBB3D) onde hooks Lua/ASM registram callbacks para tipos de entidade customizados além do limite do engine base.