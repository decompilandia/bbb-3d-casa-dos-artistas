# Relatório de Análise: `FUN_1009cce0`

## 1. Informações Gerais
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1009CCE0` |
| **Convenção de Chamada** | Provavelmente `__cdecl` / `__stdcall` (registro `param_1` em `EAX`/`ECX` ou pilha) |
| **Nome Provável** | `HandleEntityMessage` / `DispatchEntityEvent` / `ProcessEntityCallback` (inferência) |
| **Retorno** | `void` |

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `entityHandle` / `objectId` | `uint32_t` | Identificador numérico da entidade/objeto a ser processado. |

## 3. Globais e Estruturas (Offsets)
| Símbolo | Endereço | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_10100124` | `0x10100124` | `void (*)(uint32_t)` | **Ponteiro de função global** (function pointer). Aponta para o manipulador padrão/fallback de eventos de entidade. |

## 4. Análise Passo a Passo
1.  **Verificação de Intervalo (Range Check):**
    *   Testa se `param_1` está estritamente entre `0x10114017` e `0x10114279`.
    *   **Intervalo válido:** `0x10114018` a `0x10114278` (inclusive).
    *   **Tamanho do intervalo:** `0x260` bytes (608 bytes decimal).
    *   *Inferência:* Este intervalo provavelmente representa um **pool de handles de entidades válidas** ou um array de estruturas de entidade gerenciadas pelo motor.

2.  **Cálculo de Índice/Offset (Branch `if`):**
    *   Se dentro do intervalo:
        *   Soma `0xEFEEBFE8` a `param_1`.
        *   Realiza *shift right* aritmético de 5 bits (`>> 5`), equivalente a divisão por 32 (tamanho provável da estrutura da entidade).
        *   Soma `0x1C` (28 decimal) ao resultado.
        *   Chama `FUN_1009DE63` passando o valor calculado.
        *   *Inferência:* `FUN_1009DE63` é o manipulador específico para entidades "internas/gerenciadas". O cálculo `(handle + magic) / 32 + 0x1C` sugere a conversão de um *handle* opaco para um **índice de array** ou **ponteiro relativo à base de dados da entidade** (+0x1C aponta para um campo específico dentro da struct, ex: vtable, state, ou callback pointer).

3.  **Fallback / Manipulador Padrão (Branch `else`):**
    *   Se fora do intervalo:
        *   Chama a função apontada por `DAT_10100124` passando `param_1 + 0x20`.
        *   *Inferência:* Entidades fora do pool principal (ex: entidades temporárias, scripts, UI, ou entidades de outro módulo) são delegadas a um sistema genérico. O `+0x20` sugere ajuste de ponteiro/handle para o formato esperado pelo callback global.

## 5. Chamadas Importantes
| Endereço | Nome / Símbolo | Tipo | Observações |
| :--- | :--- | :--- | :--- |
| `0x1009DE63` | `FUN_1009DE63` | `void (int)` | Manipulador interno de entidade (processa índice/offset calculado). |
| `0x10100124` | `DAT_10100124` | `void (*)(uint32_t)` | **Callback global** (indireto). Provavelmente registrado na inicialização do motor/módulo. |

## 6. Pseudocódigo Limpo

```c
// Ponteiro global para função de fallback (registrado em 0x10100124)
typedef void (*EntityCallback_t)(uint32_t adjustedHandle);
EntityCallback_t g_pDefaultEntityHandler = (EntityCallback_t)0x10100124;

// Constantes do Pool de Entidades (inferência baseada nos magic numbers)
#define ENTITY_POOL_START_HANDLE  0x10114017
#define ENTITY_POOL_END_HANDLE    0x10114279
#define ENTITY_STRUCT_SIZE        32          // (inferência: shift >> 5)
#define ENTITY_MAGIC_OFFSET       0xEFEEBFE8  // Constante para normalizar handle para base do array
#define ENTITY_FIELD_OFFSET       0x1C        // Offset do campo alvo dentro da struct da entidade
#define FALLBACK_HANDLE_ADJUST    0x20        // Ajuste para handles externos

void HandleEntityMessage(uint32_t entityHandle)
{
    // 1. Verifica se o handle pertence ao pool gerenciado internamente
    if ((ENTITY_POOL_START_HANDLE < entityHandle) && (entityHandle < ENTITY_POOL_END_HANDLE))
    {
        // 2. Converte handle opaco para offset/índice interno da estrutura
        //    Fórmula: ((handle + MAGIC) / STRUCT_SIZE) + FIELD_OFFSET
        int internalIndexOrOffset = ((entityHandle + ENTITY_MAGIC_OFFSET) >> 5) + ENTITY_FIELD_OFFSET;
        
        // 3. Despacha para manipulador interno especializado
        InternalEntityHandler(internalIndexOrOffset); // FUN_1009DE63
        return;
    }

    // 4. Fallback: Entidade externa ou handle especial
    //    Ajusta handle (+0x20) e chama callback global registrado
    if (g_pDefaultEntityHandler != NULL)
    {
        g_pDefaultEntityHandler(entityHandle + FALLBACK_HANDLE_ADJUST);
    }
}

// Declaração forward do manipulador interno (endereço 0x1009DE63)
void InternalEntityHandler(int entityInternalRef); 
```

## 7. Observações Finais (Inferências)
*   **Arquitetura de Handles:** O motor utiliza *handles* de 32 bits onde entidades "nativas" residem em um bloco contíguo de memória (array de structs de 32 bytes). A constante `0xEFEEBFE8` funciona como uma *bias* para transformar o handle absoluto em um índice base-0 do array (`(handle - pool_base_address) / sizeof(Entity)`).
*   **Campo `+0x1C`:** O acesso ao offset `0x1C` (28) dentro da struct da entidade (tamanho 32) sugere fortemente o acesso a um **ponteiro de função virtual (vtable entry)** ou um **ponteiro de script/estado** localizado no final da estrutura base da entidade.
*   **Callback Global (`DAT_10100124`):** Padrão clássico de *hook* do Blitz3D para permitir que módulos externos (DLLs, scripts Lua/Blitz) interceptem eventos de entidades não nativas.
*   **Origem:** Compatível com a engine **Blitz3D (BBB3D)** usada em "Casa dos Artistas", onde a gestão de memória de entidades é feita via pools fixos.