# Relatório de Análise: `FUN_100eeb99`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100eeb99`
*   **Nome Provável:** `String_CopyToBufferWithNullTerm` (inferência) / `StrCopySafe`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB)
*   **Retorno:** `int` (ponteiro para o buffer de destino `param_2`)

### Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` (void*) | `pSourceObj` | Ponteiro para objeto string/fonte (provavelmente `BBString*` ou similar). |
| `param_2` | `int` | `pDestBuffer` | Ponteiro para buffer de destino (pré-alocado pelo chamador). |
| `param_3` | `int` | `maxLen` | Tamanho máximo do buffer de destino (incluindo terminador nulo). |

---

## 2. Análise Passo a Passo

1.  **Validação Primária (`FUN_100eebec`):**
    *   Chama `FUN_100eebec(param_1)`.
    *   Se retorna não-zero (`iVar1 != 0`), assume que `param_1` já é um ponteiro válido para dados de string (ex: `char*`) e pula para a cópia (Passo 4).

2.  **Validação Secundária / Resolução de Objeto (`FUN_100aa34a`):**
    *   Se a validação primária falha (`iVar1 == 0`), chama `FUN_100aa34a(param_1)`.
    *   Provavelmente tenta resolver um handle/objeto Blitz3D para sua estrutura interna.
    *   Se retorna 0: **Falha crítica**. Retorna `0` (NULL) indicando erro/fonte inválida.

3.  **Extração do Ponteiro de Dados da String (Offset `0xC`):**
    *   Acessa `**(undefined4 **)(iVar1 + 0xc)`.
    *   **Estrutura Inferida (Offset `0xC`):** Ponteiro para ponteiro do buffer de caracteres real (`char**` ou `BBStringData*`).
    *   Passa esse ponteiro bruto para `FUN_100fab94`.

4.  **Normalização / Conversão (`FUN_100fab94`):**
    *   Chama `FUN_100fab94(rawStringPtr)`.
    *   Retorno atribuído a `param_1` (reutiliza variável local).
    *   **Hipótese:** Converte string interna (Unicode/UTF-16/Blitz format) para ANSI/ASCII simples (`char*`) ou incrementa refcount/retorna ponteiro estável.

5.  **Cópia Principal (`FUN_100d1c5b`):**
    *   Chama `FUN_100d1c5b(pDestBuffer, pNormalizedSource, maxLen)`.
    *   Provavelmente `strncpy` ou `strlcpy` customizada (copia até `maxLen-1` chars).

6.  **Garantia de Terminação Nula (Manual):**
    *   Escreve `0` (byte) em `pDestBuffer[maxLen - 1]` (`param_2 + -1 + param_3`).
    *   Garante que o buffer **sempre** termina em `\0`, mesmo se a fonte for maior que `maxLen`.

7.  **Retorno:**
    *   Retorna `pDestBuffer` (`param_2`).

---

## 3. Globais, Estruturas e Offsets

| Offset | Contexto | Descrição Provável |
| :--- | :--- | :--- |
| `+0xC` | Estrutura retornada por `FUN_100aa34a` | Campo `ppData` / `pStringData` : `void**` (Ponteiro para o buffer de caracteres real). |
| `N/A` | Variável Local `iVar1` | Ponteiro temporário para estrutura de objeto string resolvida. |

> **Nota:** Nenhuma variável global (`DAT_...`) acessada diretamente nesta função.

---

## 4. Chamadas Importantes (Callees)

| Endereço | Nome Provável | Função Presumida |
| :--- | :--- | :--- |
| `FUN_100eebec` | `String_IsRawPtr` / `IsDirectStringPtr` | Verifica se `param_1` já é um `char*` direto (ex: string literal ou buffer C). |
| `FUN_100aa34a` | `Object_ResolveHandle` / `BBString_GetStruct` | Resolve handle/objeto Blitz3D para ponteiro de estrutura interna (`BBString*`). |
| `FUN_100fab94` | `String_GetCStr` / `String_LockBuffer` | Obtém ponteiro `char*` utilizável (ANSI) a partir da estrutura interna. |
| `FUN_100d1c5b` | `memcpy_s` / `strncpy_internal` | Copia `maxLen` bytes de `src` para `dest`. Não garante terminação nula se truncar. |

---

## 5. Pseudocódigo Limpo (Reconstruído)

```c
/**
 * Copia uma string de origem (objeto Blitz3D ou ponteiro bruto) para um buffer de destino
 * com tamanho fixo, garantindo terminação nula.
 *
 * @param pSourceObj   Ponteiro para objeto string (BBString*) ou char* direto.
 * @param pDestBuffer  Buffer de destino pré-alocado.
 * @param maxLen       Tamanho total do buffer de destino (bytes).
 * @return             pDestBuffer se sucesso, 0 (NULL) se fonte inválida.
 */
char* String_CopyToBufferWithNullTerm(void* pSourceObj, char* pDestBuffer, int maxLen)
{
    // 1. Tenta tratar param_1 como ponteiro direto para dados (char*)
    void* pDirectData = FUN_100eebec(pSourceObj); // String_IsRawPtr
    
    char* pSourceStr = NULL;

    if (pDirectData == NULL) 
    {
        // 2. Não é ponteiro bruto: tenta resolver como objeto/handle Blitz3D
        void* pStringStruct = FUN_100aa34a(pSourceObj); // Object_ResolveHandle
        if (pStringStruct == NULL) 
        {
            return NULL; // Fonte inválida
        }

        // 3. Extrai ponteiro para buffer de chars da estrutura (Offset 0xC)
        //    *(void**)(pStringStruct + 0xC) -> char** ppCharData
        void* pRawStringData = *(void**)*(void**)( (char*)pStringStruct + 0xC );

        // 4. Normaliza/Converte para char* ANSI (ex: UTF16->ANSI ou Lock)
        pSourceStr = (char*)FUN_100fab94(pRawStringData); // String_GetCStr
    }
    else
    {
        // 5. Já era ponteiro bruto válido
        pSourceStr = (char*)pDirectData;
    }

    // 6. Copia conteúdo (strncpy-like, não garante \0 no final se truncar)
    FUN_100d1c5b(pDestBuffer, pSourceStr, maxLen); // memcpy_s / strncpy_internal

    // 7. Força terminação nula no último byte do buffer (Segurança)
    if (maxLen > 0) {
        pDestBuffer[maxLen - 1] = '\0';
    }

    return pDestBuffer;
}
```

---

## 6. Observações Finais
*   **Segurança:** A função é defensiva: valida fonte, resolve handles, e **força `\0` no final do buffer** (linha `*(undefined1 *)(param_2 + -1 + param_3) = 0;`), prevenindo buffer over-reads subsequentes.
*   **Gerenciamento de Memória:** Não aloca memória. O chamador deve gerenciar `pDestBuffer`. `FUN_100fab94` pode incrementar refcount ou alocar buffer temporário (inferência); se alocar, há vazamento (leak) pois não há `Free` correspondente visível aqui.
*   **Compatibilidade:** Suporta tanto strings "nativas" (C-strings) quanto objetos string gerenciados pelo motor (Blitz3D `String` type).