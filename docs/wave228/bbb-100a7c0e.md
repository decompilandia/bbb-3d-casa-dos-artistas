## Relatório de Análise: `FUN_100a7c0e` (Getter de Campo Byte)

### 1. Nome Provável
*   **`GetObjectFlagByte`** ou **`GetEntityField8_Offset4`**
*   *Justificativa:* A função lê um byte (`undefined1`) no offset `+4` de uma estrutura apontada por `param_1`. Em engines Blitz3D (BBB3D), o offset 4 em objetos/entidades frequentemente armazena flags de estado, tipo, camada de renderização ou contadores pequenos (inferência).

### 2. Parâmetros
| Registro/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (ECX/Stack) | `int *` / `void **` | `pObject` | Ponteiro para a estrutura base do objeto/entidade (provavelmente `TEntity` ou `TObject` interno). |

### 3. Passo a Passo (Análise Estática)
1.  **Desreferenciação Primária:** Lê o valor no endereço apontado por `param_1` (`*param_1`). Isso sugere que `param_1` é um **ponteiro para ponteiro** (handle) ou que a convenção de chamada passa o endereço do ponteiro do objeto. *Alternativamente, se `param_1` for o próprio `this`, o código seria `*(param_1 + 4)`, mas o assembly mostra `*param_1` primeiro.*
2.  **Cálculo de Offset:** Soma `4` ao endereço base obtido (`*param_1 + 4`).
3.  **Leitura de Byte:** Lê 1 byte (`undefined1`) no endereço resultante.
4.  **Retorno:** Retorna o valor lido em `AL` (estendido para `EAX`/`int` pelo caller).

### 4. Globais, Estruturas e Offsets
| Offset | Tamanho | Tipo Provável | Descrição (Inferência) |
| :--- | :--- | :--- | :--- |
| **`+0x0`** | 4 bytes | `void *` / `vtable *` | Ponteiro para vtable ou próximo nó (se lista ligada). |
| **`+0x4`** | **1 byte** | `uint8_t` / `char` / `bool` | **Campo alvo desta função.** Flags, TypeID, Layer, RenderState, ou refcount baixo. |
| `+0x5`..`+0x7` | 3 bytes | `padding` | Preenchimento para alinhamento de 4 bytes (típico x86). |

> **Nota sobre `param_1` ser `int *`:** O Ghidra detectou `int *param_1`. O acesso `*param_1` indica que o argumento passado é um **ponteiro para o ponteiro do objeto** (ex: `TEntity **ppEntity`), comum em funções de callback ou listas de handles no BBB3D. Se fosse `thiscall` direto, o registrador `ECX` conteria o `this` e o acesso seria `[ECX+4]`.

### 5. Chamadas Importantes
*   **Nenhuma.** Função *leaf* (folha) puramente de acesso à memória.

### 6. Pseudocódigo Limpo (C99)

```c
#include <stdint.h>

// Estrutura inferida do objeto alvo (TEntity / TObject base)
typedef struct _BBObject {
    void *vtable_or_next; // Offset 0x0
    uint8_t field_0x4;    // Offset 0x4 - Flags / Type / Layer / State
    // char padding[3];    // Offset 0x5-0x7 (implícito)
    // ... outros campos ...
} BBObject;

/**
 * @brief Recupera o byte de estado/flag no offset 0x4 do objeto.
 * 
 * @param ppObject Ponteiro para o ponteiro do objeto (Handle indireto).
 * @return uint8_t Valor do byte no offset 0x4.
 * @note Assume que ppObject e *ppObject não são NULL. 
 *       Comum em iteradores de lista ou callbacks do engine.
 */
uint8_t GetObjectField_Offset4(BBObject **ppObject)
{
    // Validação defensiva (não presente no original, mas recomendada)
    if (ppObject == NULL || *ppObject == NULL) return 0; 

    BBObject *pObj = *ppObject;        // *param_1
    return pObj->field_0x4;            // *(undefined1 *)(*param_1 + 4)
}
```

---

**Resumo da Inferência:** A função é um **getter trivial** para um campo de 1 byte no offset `0x4` de uma estrutura de objeto do engine. A indireção dupla (`**ppObject`) sugere uso em contextos onde handles ou ponteiros de ponteiro são manipulados (ex: arrays de entidades, callbacks Lua/Blitz).