# Relatório de Análise: `FUN_100c2b5c`

## 1. Informações Gerais
*   **Endereço:** `0x100c2b5c`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (típico de Blitz3D/BB3D).
*   **Nome Provável:** `Object_SetMethod_54` ou `Entity_SetCallback_54` (inferência baseada no opcode `0x36` = 54 decimal).
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int *` | `pObject` / `pEntity` | Ponteiro para a estrutura do objeto/entidade (provavelmente vtable pointer). |
| `param_2` | `undefined4` (uint32_t / pointer) | `callbackPtr` / `userData` | Ponteiro para função de callback ou dado de usuário a ser associado ao método 54. |

## 3. Análise Passo a Passo
1.  **Desreferenciação do Objeto:** O código acessa `*param_1`, indicando que `param_1` é um ponteiro para um ponteiro (comum em C++ para objetos com vtable: `Class**` ou `Object*` onde o primeiro campo é a vtable).
2.  **Escrita no Offset `0x14` (20 decimal):** Escreve o valor constante `0x36` (54 decimal). Isso sugere a seleção de um **índice de método/evento** específico na estrutura do objeto (ex: `methodIndex` ou `eventType`).
3.  **Escrita no Offset `0x18` (24 decimal):** Escreve o valor de `param_2`. Isso sugere o armazenamento do **ponteiro da função de callback** ou dado associado ao método selecionado no passo anterior.
4.  **Chamada Virtual (VTable Call):** Executa `(*param_1)[0](param_1)` (chama o primeiro entry da vtable). Geralmente, em engines Blitz3D, o primeiro método da vtable é `AddRef`, `Release` ou um método genérico de `Process`/`Update` que processa a fila de comandos/mudanças de estado definidas nos offsets acima.

## 4. Globais, Estruturas e Offsets (Inferidos)
> **Nota:** A estrutura base é apontada por `*param_1`. `param_1` atua como `Object**`.

| Offset (Hex) | Offset (Dec) | Tamanho | Nome Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- | :--- |
| `0x00` | 0 | 4 bytes | `pVTable` | Ponteiro para a tabela de funções virtuais (usado na chamada final). |
| `0x14` | 20 | 4 bytes | `currentMethod` / `commandOpcode` | Recebe `0x36` (54). Identifica a operação a ser processada pela vtable. |
| `0x18` | 24 | 4 bytes | `methodParam` / `callbackPtr` | Recebe `param_2`. Argumento da operação (ex: ponteiro para função Lua/C++). |

**Constante Identificada:**
*   `0x36` (54): Opcode/ID do método "Set Callback" ou similar (inferência).

## 5. Chamadas Importantes
*   **`(** (code **) * param_1)(param_1)`**: Chamada virtual para o **método 0 da VTable**.
    *   Em contextos Blitz3D/BB3D, isso geralmente dispara o processamento interno do comando configurado nos offsets `0x14`/`0x18` (padrão Command Pattern ou State Machine interno da engine).

## 6. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida do objeto gerenciado pela engine
typedef struct _BBObject {
    void**       pVTable;        // 0x00
    // ... campos desconhecidos (0x04 - 0x10) ...
    uint32_t     commandOpcode;  // 0x14 - Opcode do comando a executar (ex: 0x36 = SetCallback)
    void*        commandParam;   // 0x18 - Parâmetro do comando (ex: ponteiro da callback)
    // ... resto da estrutura ...
} BBObject;

/**
 * @brief Configura o callback/método 54 (0x36) na entidade e dispara processamento.
 * 
 * @param ppObj Ponteiro duplo para o objeto (Object**), onde *ppObj aponta para a vtable.
 * @param pCallback Ponteiro para a função de callback ou dado de usuário.
 */
void Object_SetMethod54_Callback(BBObject** ppObj, void* pCallback)
{
    // Validação básica implícita na engine (assume ppObj e *ppObj válidos)
    BBObject* pObj = *ppObj;

    // 1. Define o opcode do comando (54 / 0x36)
    pObj->commandOpcode = 0x36; 

    // 2. Define o parâmetro do comando (ponteiro da callback)
    pObj->commandParam = pCallback;

    // 3. Chama o dispatcher principal da vtable (índice 0)
    //    Geralmente processa a fila de comandos ou executa a ação imediatamente.
    //    Assinatura típica: void (__thiscall *Dispatch)(BBObject* this);
    pObj->pVTable[0](pObj); 
}
```

## 7. Observações Finais
*   O padrão `*(undefined4 *)(*param_1 + offset) = value` seguido de chamada `vtable[0]` é característico da **Blitz3D/BlitzMax** para invocação de métodos internos via "Command Buffer" ou "Method Dispatcher".
*   O opcode `0x36` (54) mapeia internamente para uma funcionalidade específica (provavelmente registro de callback de colisão, animação, ou script). Sem o código do `vtable[0]` não é possível confirmar a semântica exata, mas a mecânica é de **configuração e execução imediata**.