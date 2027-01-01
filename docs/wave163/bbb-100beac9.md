# Relatório de Análise: `FUN_100beac9`

## 1. Informações Gerais
*   **Endereço:** `0x100beac9`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__thiscall` (recebe `this` em `param_1`).
*   **Nome Provável:** `ResetEntityState` / `ClearEntityRuntimeData` / `Entity_InitializeDefaults` (inferência)
*   **Retorno:** `void`

## 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pEntity` / `this` | `Entity*` | Ponteiro para a estrutura principal da entidade/objeto do jogo. |

## 3. Estruturas e Offsets Identificados
Offsets relativos a `param_1` (Estrutura Principal da Entidade - `Entity`):

| Offset | Tipo | Nome Sugerido | Contexto/Uso |
| :--- | :--- | :--- | :--- |
| `+0x7C` | `int` / `ptr` | `field_7C` | Zerado. Possível ponteiro para alvo, controller ou estado de movimento. |
| `+0xC4` | `int` / `ptr` | `field_C4` | Zerado. Possível timer, contador ou ponteiro para dados de IA. |
| `+0x17C` | `int` / `ptr` | `field_17C` | Zerado. Offset alto, possivelmente dados de animação ou física específica. |
| `+0x194` | `EntitySubStruct*` | `pSubStruct` | Ponteiro para uma subestrutura (acessada via `iVar1`). |

Offsets relativos a `pSubStruct` (`*(param_1 + 0x194)` - Estrutura Auxiliar):

| Offset | Tipo | Nome Sugerido | Contexto/Uso |
| :--- | :--- | :--- | :--- |
| `+0x0C` | `bool` / `char` | `flag_C` | Flag booleana zerada (ex: `isActive`, `isVisible`, `needsUpdate`). |
| `+0x0D` | `bool` / `char` | `flag_D` | Flag booleana zerada. |
| `+0x14` | `int` / `float` | `value_14` | Valor inteiro/ponteiro zerado (ex: `health`, `stateID`, `frameCount`). |
| `+0xA0` | `int` / `ptr` | `field_A0` | Ponteiro/inteiro zerado. Offset alto na subestrutura. |

## 4. Passo a Passo (Análise Lógica)
1.  **Recupera Subestrutura:** Lê o ponteiro no offset `0x194` da entidade principal e armazena em `iVar1` (`pSubStruct`).
2.  **Limpa Campos da Entidade Principal:**
    *   Zera `field_7C` (offset `0x7C`).
    *   Zera `field_C4` (offset `0xC4`).
    *   Zera `field_17C` (offset `0x17C`).
3.  **Limpa Campos da Subestrutura (`pSubStruct`):**
    *   Zera byte em `+0x0C` (`flag_C`).
    *   Zera byte em `+0x0D` (`flag_D`).
    *   Zera dword em `+0x14` (`value_14`).
    *   Zera dword em `+0xA0` (`field_A0`).
4.  **Retorno:** Função termina sem valor de retorno.

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`) identificada.** A função realiza apenas escrita direta em memória (stores).

## 6. Pseudocódigo Limpo

```c
// Estrutura auxiliar inferida (offset 0x194 da Entity principal)
typedef struct EntitySubStruct {
    char padding_0[0xC];   // 0x00 - 0x0B
    bool flag_C;           // 0x0C
    bool flag_D;           // 0x0D
    char padding_E[0x6];   // 0x0E - 0x13
    int  value_14;         // 0x14
    char padding_18[0x88]; // 0x18 - 0x9F
    int  field_A0;         // 0xA0
    // ... resto da estrutura
} EntitySubStruct;

// Estrutura principal da Entidade (parcial)
typedef struct Entity {
    char padding_0[0x7C];       // 0x00 - 0x7B
    int  field_7C;              // 0x7C
    char padding_80[0x44];      // 0x80 - 0xC3
    int  field_C4;              // 0xC4
    char padding_C8[0xB4];      // 0xC8 - 0x17B
    int  field_17C;             // 0x17C
    char padding_180[0x14];     // 0x180 - 0x193
    EntitySubStruct* pSubStruct; // 0x194
    // ... resto da estrutura
} Entity;

void ResetEntityState(Entity* pEntity)
{
    EntitySubStruct* pSub = pEntity->pSubStruct; // Offset 0x194

    // Zera campos na entidade principal
    pEntity->field_7C  = 0; // Offset 0x7C
    pEntity->field_C4  = 0; // Offset 0xC4
    pEntity->field_17C = 0; // Offset 0x17C

    // Verificação de segurança implícita (inferência): 
    // O código original não checa NULL, mas pSub deve ser válido.
    if (pSub != NULL) 
    {
        // Zera flags e valores na subestrutura
        pSub->flag_C    = false; // Offset 0x0C (byte)
        pSub->flag_D    = false; // Offset 0x0D (byte)
        pSub->value_14  = 0;     // Offset 0x14 (dword)
        pSub->field_A0  = 0;     // Offset 0xA0 (dword)
    }
}
```