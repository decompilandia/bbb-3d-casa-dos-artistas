# Relatório de Análise: `FUN_1009dec4`

## 1. Informações Gerais
*   **Endereço:** `0x1009DEC4`
*   **Nome Provável:** `CallEntityMethod` / `InvokeCallbackOnEntity` / `ExecuteEntityFunction` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB3D)
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Índice (handle/ID) usado para acessar um objeto/entidade na tabela global `DAT_101145a0`. (inferência) |

## 3. Globais e Estruturas (Offsets)

| Endereço | Símbolo (Ghidra) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x10100134` | `DAT_10100134` | `void (*)(void*)` | **Ponteiro de função global (Callback/Handler).** Aponta para a rotina a ser executada. (inferência) |
| `0x101145A0` | `DAT_101145A0` | `void*[]` / `Entity*[]` | **Tabela global de entidades/objetos (Entity Table).** Array de ponteiros indexado por `param_1`. (inferência) |

## 4. Chamadas Importantes
1.  **Chamada Indireta via `DAT_10100134`**:
    *   Chama a função apontada por `DAT_10100134`.
    *   Passa como argumento o ponteiro recuperado em `DAT_101145A0[param_1]`.
    *   **Risco:** Se `param_1` for inválido (fora dos limites) ou a entrada na tabela for `NULL`, ocorre *crash* (Access Violation). Se `DAT_10100134` for `NULL`, ocorre *crash*.

## 5. Passo a Passo (Lógica Reconstruída)
1.  **Calcula Endereço do Alvo:** Calcula o endereço do ponteiro do objeto alvo somando o base `DAT_101145A0` com o índice `param_1` (escalado pelo tamanho do ponteiro, geralmente 4 bytes em x86).
2.  **Recupera Ponteiro do Objeto:** Lê o valor armazenado nesse índice (`objectPtr = EntityTable[param_1]`).
3.  **Recupera Função de Callback:** Lê o ponteiro de função global armazenado em `DAT_10100134` (`callbackFunc`).
4.  **Executa Callback:** Chama `callbackFunc(objectPtr)`.
5.  **Retorno:** Retorna ao chamador (`void`).

## 6. Pseudocódigo Limpo

```c
// Tabela global de entidades/objetos (Endereço: 0x101145A0)
// Tamanho desconhecido, indexada por inteiro (handle/entity ID).
extern void* g_EntityTable[]; // DAT_101145A0

// Ponteiro de função global (Callback/Handler) (Endereço: 0x10100134)
// Assinatura inferida: recebe ponteiro para void (entidade), retorna void.
extern void (*g_EntityCallback)(void*); // DAT_10100134

void CallEntityMethod(int entityIndex)
{
    // 1. Validação implícita ausente no código original (inferência: perigoso)
    // if (entityIndex < 0 || entityIndex >= MAX_ENTITIES) return; 
    // if (g_EntityCallback == NULL) return;

    // 2. Recupera o ponteiro da entidade na tabela global
    void* pEntity = g_EntityTable[entityIndex];

    // 3. Invoca o callback global passando a entidade como contexto
    g_EntityCallback(pEntity);
}
```

## 7. Observações Finais
*   **Padrão "Dispatcher":** Esta função atua como um *dispatcher* genérico. O jogo provavelmente registra uma função específica em `DAT_10100134` (ex: `UpdateEntity`, `RenderEntity`, `FreeEntity`) e depois chama `FUN_1009dec4(index)` para executar essa ação em uma entidade específica.
*   **Blitz3D/BBB3D:** Compatível com a arquitetura de "Types" e "Handles" do Blitz, onde handles são índices em arrays globais gerenciados pelo runtime.
*   **Segurança:** A função **não possui verificações de bounds** (`bounds checking`) nem checagem de ponteiro nulo (`null check`). Qualquer índice inválido corrompe memória ou derruba o processo.