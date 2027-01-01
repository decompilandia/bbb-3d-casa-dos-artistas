## Relatório de Análise: `FUN_1008dcbd`

### 1. Nome Provável
`GetEntityField_0x20_AndTriggerCallback` (inferência)  
*Alternativas:* `GetObjectDataAndNotify`, `Accessor_Field32_WithSideEffect`

### 2. Assinatura e Parâmetros
| Registrador/Stack | Tipo | Nome | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `int` (this) | `pObject` | Ponteiro para a instância do objeto (estrutura interna do Blitz3D). |
| `Stack[+4]` / `param_2` | `undefined4 *` | `pOutValue` | Ponteiro para buffer de saída (4 bytes) onde o valor do campo será armazenado. |
| **Retorno** | `undefined4 *` | - | Retorna `pOutValue` (padrão *fluent interface* / encadeamento). |

**Convenção de Chamada:** `__thiscall` (Método de instância C++).

### 3. Passo a Passo (Lógica da Função)
1.  **Leitura do Campo (Offset `0x20`):**  
    Lê o `DWORD` (4 bytes) localizado no offset `0x20` da estrutura do objeto (`param_1`) e escreve no endereço apontado por `param_2`.
2.  **Chamada de Efeito Colateral (Side Effect):**  
    Invoca a função global `FUN_1002c9e0` sem passar argumentos. O retorno é ignorado. Isso sugere notificação de mudança, atualização de estado global, contagem de referência ou trigger de script.
3.  **Retorno:**  
    Retorna o ponteiro de saída `param_2`.

### 4. Globais, Estruturas e Offsets
| Offset / Endereço | Tipo / Nome | Descrição |
| :--- | :--- | :--- |
| `param_1 + 0x20` | `DWORD` (inferência) | **Campo 0x20 da Entidade/Objeto.** Possíveis candidatos: `flags`, `parent_handle`, `script_data_ptr`, `collision_mask`, `user_data`. (inferência) |
| `FUN_1002c9e0` | `void __cdecl()` (inferência) | **Callback Global / Hook.** Função sem parâmetros. Pode ser `bbSystemPoll`, `UpdateScriptEngine`, `DebugHook` ou similar. (inferência) |

**Estrutura Parcial do Objeto (Inferida):**
```c
struct TBlitzObject { // Tamanho mínimo 0x24 bytes
    // ... (0x00 - 0x1C: VTable, refcount, type_id, etc.)
    DWORD field_0x20; // Offset 0x20: Valor lido por esta função
    // ...
};
```

### 5. Chamadas Importantes
| Endereço | Nome / Assinatura Inferida | Contexto |
| :--- | :--- | :--- |
| `0x1002c9e0` | `void GlobalCallback(void)` | Chamada **após** a leitura do campo. Sem argumentos. Efeito colateral obrigatório. |

### 6. Pseudocódigo Limpo (C Idiomático)

```c
// Definição da estrutura parcial baseada no offset acessado (inferência)
typedef struct _BlitzEntity {
    char _pad[0x20]; // Preenchimento até o offset 0x20
    DWORD field_20;  // Campo de interesse (flags, handle, user_data, etc.)
    // ... outros membros
} BlitzEntity;

// Protótipo da função global chamada (inferência)
void __cdecl Global_SideEffect_Callback(void);

/**
 * @brief Obtém o valor do campo no offset 0x20 da entidade e dispara callback global.
 * 
 * @param this Ponteiro para a instância da entidade (ECX).
 * @param pOutValue Ponteiro para DWORD de saída.
 * @return undefined4* Retorna pOutValue (permite encadeamento).
 */
DWORD* __thiscall Entity_GetField20_AndTriggerCallback(BlitzEntity* this, DWORD* pOutValue)
{
    // 1. Copia o campo 0x20 para o buffer de saída
    *pOutValue = this->field_20;

    // 2. Executa rotina global de notificação/atualização (Side Effect)
    Global_SideEffect_Callback();

    // 3. Retorna ponteiro de saída (padrão getter encadeável)
    return pOutValue;
}
```

---
**Observações Finais:**
*   A função **não é um getter puro**: possui efeito colateral observável (`FUN_1002c9e0`).
*   O offset `0x20` é relativamente alto para um campo de dados simples em objetos Blitz3D básicos (que costumam ter VTable + RefCount + TypeID nos primeiros 0xC/0x10 bytes), sugerindo que `param_1` pode ser uma estrutura derivada maior (ex: `TMesh`, `TEntity`, `TPivot`) ou um objeto de script/gameplay customizado ("Casa dos Artistas").
*   `FUN_1002c9e0` não recebe `this` nem o valor lido; logo, o callback provavelmente acessa estado global estático ou TLS (Thread Local Storage).