# Relatório de Análise: `FUN_100d0ef5`

## 1. Nome Provável
**`FMOD_Format_Create`** ou **`Format_Init`** (inferência)
*   **Justificativa:** A função recebe um ponteiro para estrutura, zera o primeiro campo, chama uma rotina de inicialização auxiliar (`FUN_100dace9`) e registra a origem via `FUN_100d2588` com caminho de arquivo fonte do FMOD (`format.c`, linha 263). Padrão típico de construtor/factory de objetos internos do FMOD 3.72.

---

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `Stack[0]` | `param_1` | `undefined4 *` (provavelmente `FMOD_FORMAT *` ou `void **`) | Ponteiro para estrutura alocada pelo chamador para ser inicializada. |

---

## 3. Passo a Passo
1.  **Validação de Ponteiro:** Verifica se `param_1` não é `NULL`.
2.  **Zerar Campo Principal:** Define o primeiro DWORD da estrutura (`*param_1`) como `0` (provavelmente ponteiro para vtable, buffer ou handle interno).
3.  **Inicialização Auxiliar:** Chama `FUN_100dace9(param_1)` para configurar o restante da estrutura (campos de estado, callbacks, etc.).
4.  **Rastreamento/Debug:** Chama `FUN_100d2588` passando:
    *   `0`: Código de severidade/tipo (provavelmente `LOG_INFO` ou `DEBUG_TRACE`).
    *   `param_1`: Contexto/objeto.
    *   `"F:\\dev\\fmodsrc372win\\src\\format.c"`: Caminho do arquivo fonte original do FMOD.
    *   `0x107` (263): Número da linha no fonte original.
5.  **Retorno:** Retorna `TRUE` (1) se o ponteiro era válido, `FALSE` (0) caso contrário.

---

## 4. Globais / Estruturas (Offsets)
| Offset | Tipo Provável | Descrição |
| :--- | :--- | :--- |
| `+0x0` | `void *` / `DWORD` | **Campo Principal** (zerado na linha `*param_1 = 0`). Provavelmente ponteiro para dados de formato de áudio, vtable ou handle de codec. |
| `+0x4`... | `...` | Demais campos inicializados por `FUN_100dace9` (desconhecidos sem análise dessa função). |

> **Nota:** A string de debug `s_F__dev_fmodsrc372win_src_format__1011dae4` confirma a origem: **FMOD 3.72** (build path `F:\dev\fmodsrc372win\src\format.c`).

---

## 5. Chamadas Importantes
| Endereço | Nome Atribuído | Assinatura Inferida | Papel |
| :--- | :--- | :--- | :--- |
| `FUN_100dace9` | `Format_InternalInit` | `void (undefined4 *ctx)` | Inicializa campos internos da estrutura de formato (codec, sample rate, channels, etc.). |
| `FUN_100d2588` | `FMOD_DebugLog` / `FLOG` | `void (int level, void *ctx, char *file, int line)` | Macro de log/assert do FMOD para rastreamento de alocação/criação de objetos. |

---

## 6. Pseudocódigo Limpo

```c
// Inferência: Construtor do objeto FMOD_FORMAT (codec/format handler)
// Origem: FMOD 3.72 - src/format.c:263
bool FMOD_Format_Create(FMOD_FORMAT *format_ctx)
{
    // 1. Valida ponteiro de saída
    if (format_ctx == NULL) {
        return false;
    }

    // 2. Zera campo principal (handle/vtable/data pointer)
    format_ctx->primary_handle = NULL; // Offset 0x0

    // 3. Inicialização completa da estrutura (codec specifics, buffers, etc.)
    Format_InternalInit(format_ctx);   // FUN_100dace9

    // 4. Log de criação para debug engine (level 0 = Trace/Info)
    FMOD_DebugLog(DEBUG_LEVEL_TRACE, format_ctx, 
                  "F:\\dev\\fmodsrc372win\\src\\format.c", 263); // FUN_100d2588

    return true;
}
```

---

## 7. Observações Finais
*   **Convenção de Chamada:** `__fastcall` (primeiro argumento em `ECX`), típica de builds otimizados do Blitz3D/FMOD.
*   **Padrão FMOD:** Funções de criação (`*_Create`, `*_Init`) retornam `bool`/`FMOD_RESULT` indicando sucesso da alocação/inicialização, não o ponteiro do objeto (que é *out parameter*).
*   **Dependência:** Requer análise de `FUN_100dace9` para definir layout completo de `FMOD_FORMAT`.