# Relatório de Análise: `FUN_100d46ed`

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100d46ed` |
| **Nome Provável** | `CheckInputState` / `ProcessInputEvent` (inferência) |
| **Retorno** | `bool` (True se `local_f == 1`) |
| **Convenção de Chamada** | `__cdecl` (limpeza de stack pelo chamador) |

### Parâmetros
| Ordem | Tipo | Nome | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| 1 | `undefined4` (provavelmente `int` ou `void*`) | `param_1` | Identificador do dispositivo/objeto de entrada ou ponteiro para contexto. |
| 2 | `undefined1` (provavelmente `char`/`byte`) | `param_2` | Código do evento/tecla a ser verificado ou tipo de consulta. |

---

## 2. Análise Passo a Passo

1.  **Inicialização da Estrutura Local (`local_10` a `local_d`)**:
    *   Zera 12 bytes (`0xC`) a partir de `&local_10` via `_memset`.
    *   Define `local_d = 0` (redundante devido ao memset, mas explícito).
    *   Atribui `param_2` a `local_e`.
    *   Atribui o **endereço de `param_1`** (`&param_1`) a `local_8` (ponteiro).
    *   Define `local_10 = 3` (provavelmente um **código de comando/tipo de mensagem** para o handler).

2.  **Chamada ao Handler Global**:
    *   Invoca o ponteiro de função armazenado em `DAT_1013aa2c` passando o endereço da estrutura local (`&local_10`).
    *   Espera-se que esse handler preencha o campo `local_f` (offset `0x5` relativo a `local_10` / índice 5 na struct).

3.  **Verificação de Resultado**:
    *   Retorna `true` (1) se `local_f == 1`, caso contrário `false` (0).

---

## 3. Globais e Estruturas (Offsets)

### Global: `DAT_1013aa2c`
*   **Tipo**: `void (*)(InputQueryStruct*)` (inferência)
*   **Descrição**: Ponteiro para função de callback/handler do sistema de entrada (Input System). Provavelmente registrada durante a inicialização do motor (Blitz3D `SetInputHandler` ou similar).

### Estrutura Local: `InputQueryStruct` (Tamanho: 12 bytes / `0xC`)
*   Localizada na stack em `[EBP-0x10]`.
*   Layout inferido pela ordem de escrita e acesso:

| Offset | Campo | Tipo | Tamanho | Valor Inicial / Uso |
| :--- | :--- | :--- | :--- | :--- |
| `0x0` | `command_id` | `undefined1` / `char` | 1 | `3` (Código da operação: "Query State" / "Get Key State") |
| `0x1` | `padding_1` / `flags` | `undefined1` | 1 | `0` (Zerado) |
| `0x2` | `padding_2` | `undefined1` | 1 | `0` (Zerado) |
| `0x3` | `padding_3` | `undefined1` | 1 | `0` (Zerado) |
| `0x4` | `event_code` / `key_code` | `undefined1` | 1 | `param_2` (Parâmetro 2 da função) |
| `0x5` | **`result_flag`** | `char` | 1 | **Saída**: Verificado no retorno (`== 1`). |
| `0x6` | `padding_4` | `undefined1` | 1 | `0` (Zerado) |
| `0x7` | `padding_5` | `undefined1` | 1 | `0` (Zerado) |
| `0x8` | `context_ptr` | `undefined1*` / `void*` | 4 | `&param_1` (Endereço do Parâmetro 1). |

> **Nota**: O `_memset(&local_10, 0, 0xc)` zera do offset `0x0` ao `0xB`. A escrita em `local_d` (offset `0x3`), `local_e` (`0x4`), `local_f` (`0x5`), `local_8` (`0x8`) confirma o layout acima. O tamanho total de 12 bytes (`0xC`) cobre até o final do ponteiro `local_8` (offset `0x8` a `0xB`).

---

## 4. Chamadas Importantes

| Endereço / Símbolo | Tipo | Descrição |
| :--- | :--- | :--- |
| `_memset` | CRT | Zera a estrutura de consulta. |
| `DAT_1013aa2c` | **Callback Global (Crítico)** | Handler do subsistema de entrada. Processa o comando `3` ("Get State") para o dispositivo/contexto em `context_ptr` e chave `event_code`, escrevendo o resultado em `result_flag`. |

---

## 5. Pseudocódigo Limpo (C Anotado)

```c
// Estrutura inferida baseada no layout da stack (0xC bytes)
typedef struct _InputQuery {
    char    command_id;      // +0x0: Fixo em 3 (Query State)
    char    padding_1[3];    // +0x1 a +0x3: Reservado/Zero
    char    event_code;      // +0x4: param_2 (ex: KeyCode, ButtonID)
    char    result_flag;     // +0x5: Saída (1 = Pressionado/Ativo, 0 = Solto/Inativo)
    char    padding_2[2];    // +0x6 a +0x7: Alinhamento/Reservado
    void*   context_ptr;     // +0x8: &param_1 (Ponteiro para ID do dispositivo/contexto)
} InputQuery; // Size: 0xC

// Ponteiro global para o handler de entrada do motor (Blitz3D)
extern void (*g_InputSystemHandler)(InputQuery* query); // DAT_1013aa2c

bool FUN_100d46ed(void* device_context, char key_code) // (inferência: nomes dos params)
{
    InputQuery query = {0};           // _memset(&local_10, 0, 0xc)
    
    query.command_id   = 3;           // local_10 = 3
    query.event_code   = key_code;    // local_e = param_2
    query.context_ptr  = &device_context; // local_8 = &param_1 (endereço do param 1)
    // query.result_flag (local_f) é zerado pelo memset/inicialização

    // Chama o handler do motor para popular 'result_flag'
    g_InputSystemHandler(&query);     // (*DAT_1013aa2c)(&local_10)

    // Retorna true se o flag de resultado for 1
    return query.result_flag == 1;    // return local_f == '\x01';
}
```