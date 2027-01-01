## Relatório de Análise: `__mbsnbicoll`

### 1. Identificação
| Item | Detalhe |
| :--- | :--- |
| **Nome Original** | `__mbsnbicoll` |
| **Nome Provável** | `strncasecmp_mb` / `_mbsnbicoll_l` (Comparação de strings multibyte *case-insensitive* com limite de contagem, sensível a *locale*) |
| **Arquivo/Biblioteca** | MSVC 2003 CRT (Runtime C) |
| **Convenção de Chamada** | `__cdecl` |
| **Endereço (Exemplo)** | Não especificado (Função de biblioteca) |

---

### 2. Assinatura e Parâmetros
```c
int __cdecl __mbsnbicoll(
    unsigned char *_Str1,   // Ponteiro para primeira string (multibyte)
    unsigned char *_Str2,   // Ponteiro para segunda string (multibyte)
    size_t _MaxCount        // Número máximo de bytes a comparar
);
```

| Parâmetro | Tipo | Descrição |
| :--- | :--- | :--- |
| `_Str1` | `uchar *` | Primeira string terminada em null (ou buffer de `_MaxCount` bytes). |
| `_Str2` | `uchar *` | Segunda string terminada em null (ou buffer de `_MaxCount` bytes). |
| `_MaxCount` | `size_t` | Limite máximo de **bytes** a serem comparados. |

**Retorno:** `int`
*   `< 0`: `_Str1` < `_Str2`
*   `= 0`: Iguais (até `_MaxCount` ou terminador null)
*   `> 0`: `_Str1` > `_Str2`
*   `0x7FFFFFFF` (INT_MAX): Erro interno na API de comparação do Windows.

---

### 3. Globais e Estruturas (Offsets Conhecidos)
Estes endereços são referências estáticas do binário analisado (provavelmente segmentos `.data` ou `.rdata` do CRT).

| Símbolo (Ghidra) | Endereço | Tipo Provável | Descrição (Inferência) |
| :--- | :--- | :--- | :--- |
| `DAT_1016a464` | `0x1016A464` | `UINT` / `DWORD` | **Code Page ID** (ex: `CP_ACP` ou `CP_THREAD_ACP`) usado para conversão/comparação multibyte. |
| `DAT_1016a234` | `0x1016A234` | `struct _locale_t *` / `void *` | Ponteiro para estrutura de **Locale** atual (`_getptd()->ptlocinfo` ou similar), contendo tabelas de ordenação (*sortkey*). |

> **(inferência)** Os offsets `0x1016A464` e `0x1016A234` são variáveis globais do CRT inicializadas no *startup* do processo.

---

### 4. Chamadas Importantes (Imports/Internas)

| Endereço / Símbolo | Nome Real Provável | Descrição |
| :--- | :--- | :--- |
| `FUN_1009e239` | `___crtCompareStringA` / `CompareStringA` (Wrapper CRT) | Função interna do CRT que invoca `CompareStringEx`/`CompareStringA` da `kernel32.dll`. Realiza a comparação linguística ponderada (*linguistically weighted*). |
| `kernel32.CompareStringA` | (Indireto via `FUN_1009e239`) | API do Windows para comparação de strings baseada em *Locale*. |

**Assinatura Inferida de `FUN_1009e239`:**
```c
int __cdecl FUN_1009e239(
    UINT CodePage,        // DAT_1016a464
    DWORD dwCmpFlags,     // 1 -> NORM_IGNORECASE
    LPCSTR lpString1,     // _Str1
    int cchCount1,        // _MaxCount
    LPCSTR lpString2,     // _Str2
    int cchCount2,        // _MaxCount
    void *LocaleInfo      // DAT_1016a234
);
```

---

### 5. Passo a Passo (Lógica Interna)

1.  **Validação de Contagem Zero**
    *   Se `_MaxCount == 0`, retorna `0` imediatamente (strings consideradas iguais por definição de limite zero).

2.  **Invocação da Comparação Nativa (Windows API)**
    *   Chama `FUN_1009e239` (Wrapper CRT para `CompareStringA`) passando:
        *   *CodePage* global (`DAT_1016a464`).
        *   *Flag* `1` (`NORM_IGNORECASE`) → **Ignora maiúsculas/minúsculas**.
        *   Ponteiros `_Str1` e `_Str2`.
        *   Contagem `_MaxCount` para **ambas** as strings (limite de bytes).
        *   Contexto de *Locale* global (`DAT_1016a234`).

3.  **Tratamento de Erro da API**
    *   `CompareStringA` retorna `0` em caso de falha (ex: *locale* inválido, ponteiros ruins).
    *   Se `iVar1 == 0`: Retorna `0x7FFFFFFF` (`INT_MAX`) como código de erro padrão do CRT para esta função.

4.  **Normalização do Resultado**
    *   `CompareStringA` retorna:
        *   `1` = Menor que (`<`)
        *   `2` = Igual (`==`)
        *   `3` = Maior que (`>`)
    *   A função subtrai `2` (`iVar1 - 2`) para mapear para a convenção C padrão (`<0`, `0`, `>0`).

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
#include <limits.h> // Para INT_MAX
#include <mbstring.h> // Definição padrão

// Globais do CRT (Endereços fixos no binário analisado)
extern UINT      __mb_code_page;      // 0x1016A464 (DAT_1016a464)
extern void     *__mb_locale_info;    // 0x1016A234 (DAT_1016a234)

// Wrapper interno do CRT para CompareStringA (0x1009E239)
extern int __cdecl __crtCompareStringA(
    UINT CodePage, DWORD Flags, 
    const char *Str1, int Cnt1, 
    const char *Str2, int Cnt2, 
    void *LocaleInfo
);

int __cdecl __mbsnbicoll(const unsigned char *_Str1, const unsigned char *_Str2, size_t _MaxCount)
{
    // 1. Limite zero -> Iguais
    if (_MaxCount == 0) {
        return 0;
    }

    // 2. Chamada para API de comparação linguística (Case Insensitive)
    //    Flag 1 = NORM_IGNORECASE
    int api_result = __crtCompareStringA(
        __mb_code_page,       // DAT_1016a464
        1,                    // NORM_IGNORECASE
        (const char *)_Str1,  // String 1
        (int)_MaxCount,       // Max bytes Str1
        (const char *)_Str2,  // String 2
        (int)_MaxCount,       // Max bytes Str2
        __mb_locale_info      // DAT_1016a234
    );

    // 3. Tratamento de erro da API Windows (Retorno 0 = Falha)
    if (api_result == 0) {
        return INT_MAX; // 0x7FFFFFFF
    }

    // 4. Mapeamento resultado Windows (1,2,3) -> Padrão C (-1, 0, +1)
    //    1 (CSTR_LESS_THAN)    -> -1
    //    2 (CSTR_EQUAL)        ->  0
    //    3 (CSTR_GREATER_THAN) -> +1
    return api_result - 2;
}
```

---

### 7. Observações Finais / Inferências
*   **Comportamento Multibyte:** A função compara **bytes**, não caracteres largos (`wchar_t`). O limite `_MaxCount` é em bytes. Caracteres multibyte (ex: DBCS, UTF-8 em codepages específicas) podem ser cortados no meio se `_MaxCount` cair no meio de uma sequência.
*   **Dependência de Locale:** O resultado depende **inteiramente** do *Locale* ativo no momento da chamada (configurado via `setlocale` e refletido em `DAT_1016a234`/`DAT_1016a464`). Não é uma comparação binária simples (`memcmp`).
*   **Código de Erro `INT_MAX`:** Retornar `0x7FFFFFFF` em erro é um comportamento documentado do CRT antigo para `_mbsnbicoll`/`_mbsnicoll` quando a API de sistema falha.
*   **Blitz3D / BBB3D:** O jogo utiliza o CRT estático linkado (MSVC 2003), daí a presença dos símbolos internos (`FUN_1009e239`, `DAT_...`) no executável final.