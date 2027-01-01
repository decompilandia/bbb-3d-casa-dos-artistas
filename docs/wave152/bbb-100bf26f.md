# Relatório de Análise: `FUN_100bf26f`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100bf26f`
*   **Nome Provável:** `Entity_ResetState` ou `Object_ClearRuntimeData` (inferência)
*   **Assinatura:** `int __cdecl FUN_100bf26f(int pEntity)`
*   **Retorno:** `int` (Código de status: `0` = Sucesso, `0xFFFFFFFE` = Erro/Parâmetro Inválido)

## 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pEntity` | `int` (ponteiro) | Ponteiro para a estrutura da entidade/objeto do jogo. |

## 3. Estruturas e Offsets (Inferidos do Uso)
A função acessa offsets específicos em `param_1` e em uma subestrutura apontada por `offset 0x1C`.

### Estrutura Principal: `Entity` (Tamanho mínimo: 0x20 bytes)
| Offset | Tipo | Nome Provável | Uso na Função |
| :--- | :--- | :--- | :--- |
| `+0x08` | `int` / `void*` | `field_8` | Zerado. |
| `+0x14` | `int` / `float` | `field_14` | Zerado. |
| `+0x18` | `int` / `void*` | `field_18` | Zerado. |
| `+0x1C` | `uint*` / `SubStruct*` | `pRuntimeData` | Ponteiro para subestrutura de estado runtime. Verificado se não nulo. |

### Subestrutura: `RuntimeData` (Apontada por `Entity+0x1C`, Tamanho mínimo: 0x18 bytes)
| Offset | Tipo | Nome Provável | Uso na Função |
| :--- | :--- | :--- | :--- |
| `+0x00` | `uint` | `flags` / `state` | Recebe `0` ou `7` baseado em `field_C`. |
| `+0x0C` | `uint` | `field_C` / `conditionFlag` | Testado (`!= 0`) para definir flags. |
| `+0x14` | `int` / `void*` | `callbackParam` / `pUserData` | Passado como 1º argumento para `FUN_100c38aa`. |

## 4. Chamadas Importantes
| Endereço | Nome/Assinatura | Contexto |
| :--- | :--- | :--- |
| `0x100c38aa` | `FUN_100c38aa(int arg1, int pEntity, int arg3)` | Chamada com `(pRuntimeData->callbackParam, pEntity, 0)`. Provavelmente notifica um sistema de eventos, scripts ou física sobre o reset. |

## 5. Passo a Passo (Lógica da Função)
1.  **Validação de Entrada:** Verifica se `pEntity` (`param_1`) não é nulo.
2.  **Validação de Subestrutura:** Acessa `pRuntimeData` em `pEntity + 0x1C`. Se for nulo, falha.
3.  **Limpeza de Campos da Entidade:** Zera três campos da entidade principal: `+0x08`, `+0x14`, `+0x18`.
4.  **Cálculo de Flags (Subestrutura):**
    *   Lê `pRuntimeData[3]` (offset `+0x0C`).
    *   Se `pRuntimeData[3] != 0`: `flag = 7`.
    *   Se `pRuntimeData[3] == 0`: `flag = 0`.
    *   Escreve `flag` em `pRuntimeData[0]` (offset `+0x00`).
    *   *Nota:* A expressão `-(uint)(cond) & 7` resulta em `0xFFFFFFFF & 7 = 7` se verdadeiro, `0` se falso.
5.  **Callback/Notificação:** Chama `FUN_100c38aa` passando o valor de `pRuntimeData + 0x14`, o ponteiro da entidade original e `0`.
6.  **Retorno:** Retorna `0` (Sucesso).
7.  **Caminho de Erro:** Se validações falharem, retorna `0xFFFFFFFE` (-2).

## 6. Pseudocódigo Limpo

```c
// Definições de estrutura baseadas em offsets observados (inferência)
typedef struct RuntimeData_s {
    uint32_t flags;        // +0x00
    uint8_t  pad_04[8];    // +0x04 a +0x0B
    uint32_t conditionFlag;// +0x0C
    uint8_t  pad_10[4];    // +0x10 a +0x13
    void*    callbackParam;// +0x14
    // ... outros campos
} RuntimeData_t;

typedef struct Entity_s {
    uint8_t  pad_00[8];    // +0x00 a +0x07
    void*    field_8;      // +0x08
    uint8_t  pad_0C[8];    // +0x0C a +0x13
    int      field_14;     // +0x14
    void*    field_18;     // +0x18
    RuntimeData_t* pRuntimeData; // +0x1C
    // ... outros campos
} Entity_t;

// Protótipo da função externa (inferência)
void FUN_100c38aa(void* callbackParam, Entity_t* pEntity, int arg3);

int __cdecl Entity_ResetState(Entity_t* pEntity)
{
    // 1. Valida ponteiro da entidade
    if (pEntity == NULL) {
        return -2; // 0xFFFFFFFE
    }

    // 2. Valida ponteiro de dados runtime
    RuntimeData_t* pRuntime = pEntity->pRuntimeData; // Offset +0x1C
    if (pRuntime == NULL) {
        return -2; // 0xFFFFFFFE
    }

    // 3. Zera campos de estado da entidade
    pEntity->field_8  = NULL;  // +0x08
    pEntity->field_14 = 0;     // +0x14
    pEntity->field_18 = NULL;  // +0x18

    // 4. Atualiza flags na subestrutura runtime
    // Se conditionFlag (+0x0C) não for zero, seta flags (+0x00) para 7, senão 0.
    pRuntime->flags = (pRuntime->conditionFlag != 0) ? 7 : 0;

    // 5. Dispara callback/evento de notificação
    // Passa o userData da runtime (+0x14), a entidade, e 0.
    FUN_100c38aa(pRuntime->callbackParam, pEntity, 0);

    return 0; // Sucesso
}
```