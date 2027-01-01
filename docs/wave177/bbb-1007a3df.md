## Relatório de Análise: `FUN_1007a3df`

### 1. Nome Provável
`ProcessarCallbacksEntidade` ou `ExecutarScriptsAnexados` (inferência)

### 2. Parâmetros
| Registro/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `void*` / `Entity*` | `contexto` / `entidade` | Provavelmente ponteiro para a entidade atual ou contexto de execução do script (passado adiante). |
| `param_2` | `int` / `StructEntidade*` | `ptrEntidade` | Ponteiro para uma estrutura de dados da entidade contendo offsets para strings de callback. |

### 3. Passo a Passo
1.  Chama `FUN_10076d50(contexto, ptrEntidade)` — rotina base de processamento/atualização da entidade.
2.  Verifica se o byte no offset `0x40` de `ptrEntidade` é não-nulo (verifica se string existe/não vazia).
    *   Se verdadeiro: Chama `FUN_1007a2ee(contexto, 2, &DAT_100de55c, ptrEntidade + 0x40)`.
    *   `DAT_100de55c` aparenta ser uma string de formato/tipo (ex: `"OnUpdate"`, `"ScriptA"`).
    *   `ptrEntidade + 0x40` é o ponteiro para a string do callback (nome da função/script).
3.  Verifica se o byte no offset `0x80` de `ptrEntidade` é não-nulo.
    *   Se verdadeiro: Chama `FUN_1007a2ee(contexto, 2, &DAT_100dec48, ptrEntidade + 0x80)`.
    *   `DAT_100dec48` aparenta ser outra string de formato/tipo (ex: `"OnCollide"`, `"ScriptB"`).
    *   `ptrEntidade + 0x80` é o ponteiro para a string do segundo callback.
4.  Retorna.

### 4. Globais / Estruturas (Offsets)

#### Estrutura: `EntidadeScriptavel` (inferência) — Ponteiro base: `param_2`
| Offset | Tamanho | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x40` | 1 byte (check) / `char*` | `callback1_ptr` | Ponteiro para string do primeiro callback (verificado se primeiro char != 0). |
| `+0x80` | 1 byte (check) / `char*` | `callback2_ptr` | Ponteiro para string do segundo callback (verificado se primeiro char != 0). |

#### Globais Referenciados (Data Section)
| Endereço | Símbolo Ghidra | Tipo Provável | Conteúdo Inferido |
| :--- | :--- | :--- | :--- |
| `0x100de55c` | `DAT_100de55c` | `const char*` | String identificadora do tipo de evento 1 (ex: `"Update"`, `"Main"`). |
| `0x100dec48` | `DAT_100dec48` | `const char*` | String identificadora do tipo de evento 2 (ex: `"Collision"`, `"Interact"`). |

### 5. Chamadas Importantes
| Endereço | Nome Ghidra | Assinatura Inferida | Propósito |
| :--- | :--- | :--- | :--- |
| `0x10076d50` | `FUN_10076d50` | `void (void* contexto, Entidade* e)` | Processamento padrão da entidade (física, IA base, etc). |
| `0x1007a2ee` | `FUN_1007a2ee` | `void (void* contexto, int tipoEvento, const char* nomeEvento, const char* nomeFuncaoScript)` | **Dispatcher de Script**: Registra/Executa uma função de script (Blitz3D/BlitzMax) associada à entidade para um evento específico. |

### 6. Pseudocódigo Limpo

```c
// Tipos inferidos
typedef struct EntidadeScriptavel {
    // ... outros campos (0x0 - 0x3F) ...
    char* callbackUpdate;   // Offset 0x40: Nome da função script para Update (ex: "MinhaFuncaoUpdate")
    // ... padding/campos intermediários (0x44 - 0x7F) ...
    char* callbackEvento;   // Offset 0x80: Nome da função script para Evento Específico (ex: "AoColidir")
    // ... resto da struct ...
} EntidadeScriptavel;

// Globais (strings constantes no .data)
extern const char* g_strEventoUpdate;     // 0x100DE55C
extern const char* g_strEventoCustom;     // 0x100DEC48

// Dispatcher de scripts (FUN_1007a2ee)
void ExecutarCallbackScript(void* contexto, int tipo, const char* nomeEvento, const char* nomeFuncao);

// Função Principal: FUN_1007a3df
void ProcessarCallbacksEntidade(void* contexto, EntidadeScriptavel* entidade)
{
    // 1. Lógica padrão da entidade (movimento, animação base, etc)
    AtualizarEntidadeBase(contexto, entidade); // FUN_10076d50

    // 2. Callback Primário (Offset 0x40) - Ex: Loop Principal / Update
    // Verifica se a string não é vazia (primeiro char != '\0')
    if (entidade->callbackUpdate != NULL && entidade->callbackUpdate[0] != '\0') {
        // Dispara o script associado ao evento "Update" (g_strEventoUpdate)
        ExecutarCallbackScript(contexto, 2, g_strEventoUpdate, entidade->callbackUpdate);
    }

    // 3. Callback Secundário (Offset 0x80) - Ex: Colisão / Interação / Evento Específico
    if (entidade->callbackEvento != NULL && entidade->callbackEvento[0] != '\0') {
        // Dispara o script associado ao evento "Custom/Event" (g_strEventoCustom)
        ExecutarCallbackScript(contexto, 2, g_strEventoCustom, entidade->callbackEvento);
    }
}
```

---
**Observações Finais:**
*   O valor constante `2` passado para `FUN_1007a2ee` sugere um **tipo de evento fixo** ou **prioridade** (inferência).
*   A estrutura tem um *gap* grande entre `0x40` e `0x80` (64 bytes), indicando que `callbackUpdate` e `callbackEvento` são campos distintos em uma struct grande, não um array contíguo.
*   `FUN_1007a2ee` provavelmente faz a ponte entre o engine C++ e o interpretador Blitz3D (compilado para bytecode ou DLL).