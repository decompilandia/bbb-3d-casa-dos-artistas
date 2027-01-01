# Relatório de Análise: `__mbsnbicoll`

## 1. Identificação
*   **Nome Original:** `__mbsnbicoll`
*   **Nome Provável:** `strncmp_mbci` / `CompareStringMBCS_CaseInsensitive` (inferência)
*   **Origem:** Biblioteca de Tempo de Execução (CRT) do Visual Studio 2003 (v7.1), vinculada estaticamente ao executável do jogo (Blitz3D BBB3D/Casa dos Artistas).
*   **Convenção de Chamada:** `__cdecl`

## 2. Assinatura e Parâmetros
```c
int __cdecl __mbsnbicoll(
    unsigned char *_Str1,   // Ponteiro para a primeira string (MBCS)
    unsigned char *_Str2,   // Ponteiro para a segunda string (MBCS)
    size_t _MaxCount        // Número máximo de bytes a comparar
);
```

| Parâmetro | Tipo | Descrição |
| :--- | :--- | :--- |
| `_Str1` | `uchar *` | Primeira string terminada em null (ou buffer) a ser comparada. |
| `_Str2` | `uchar *` | Segunda string terminada em null (ou buffer) a ser comparada. |
| `_MaxCount` | `size_t` | Limite máximo de bytes a examinar em cada string. |

## 3. Variáveis Globais e Estruturas (Offsets)
A função acessa dois endereços de dados globais (provavelmente na seção `.data` ou `.rdata` do módulo do jogo) que representam o estado de locale/thread do CRT:

| Offset (VA) | Símbolo (Ghidra) | Tipo Provável | Descrição (inferência baseada no CRT VS2003) |
| :--- | :--- | :--- | :--- |
| `0x1012f7e4` | `DAT_1012f7e4` | `LCID` / `DWORD` | Handle/ID do Locale atual (ex: `___lc_handle_func()[LC_CTYPE]` ou `GetThreadLocale()`). |
| `0x1012f5b4` | `DAT_1012f5b4` | `DWORD` / `BOOL` | Flag de configuração do locale (ex: `__mb_cur_max` ou flag de "locale C" vs "locale específico"). |

> **Nota:** Estes offsets são endereços virtuais absolutos (VA) da imagem carregada (base `0x10000000` inferida).

## 4. Chamadas Importantes
*   **`FUN_1007b059`** (Endereço: `0x1007B059`)
    *   **Identificação:** Wrapper interno do CRT para `CompareStringA` (Windows API) ou lógica equivalente de comparação MBCS sensível a locale.
    *   **Assinatura Inferida:** `int FUN_1007b059(LCID Locale, DWORD dwCmpFlags, LPCSTR lpString1, int cchCount1, LPCSTR lpString2, int cchCount2, DWORD dwFlagsExtra);`
    *   **Argumentos Passados:**
        1.  `DAT_1012f7e4` (Locale ID)
        2.  `1` (Flag `NORM_IGNORECASE` - inferência: valor 1 corresponde a ignorar maiúsculas/minúsculas).
        3.  `_Str1`
        4.  `_MaxCount`
        5.  `_Str2`
        6.  `_MaxCount`
        7.  `DAT_1012f5b4` (Flags adicionais de locale/MBCS).

## 5. Passo a Passo (Lógica Reversada)
1.  **Verificação de Contagem Zero:** Se `_MaxCount == 0`, retorna `0` imediatamente (strings consideradas iguais por definição de limite zero).
2.  **Chamada de Comparação Nativa:** Invoca `FUN_1007b059` passando o locale global, a flag de *case-insensitive* (`1`), os dois buffers e o limite de contagem `_MaxCount` para ambos.
3.  **Tratamento de Erro da API:** Se a função interna retorna `0` (falha na API `CompareStringA` / erro de parâmetro), a função retorna `0x7FFFFFFF` (`INT_MAX`), indicando erro/indeterminado (comportamento padrão do CRT em falha de `CompareString`).
4.  **Normalização do Resultado:** A API `CompareString` retorna `1` (menor), `2` (igual), `3` (maior). O código subtrai `2` do resultado (`iVar1 - 2`) para mapear para a convenção padrão C `strcmp`:
    *   `< 0` se `_Str1 < _Str2`
    *   `== 0` se `_Str1 == _Str2` (até `_MaxCount` bytes)
    *   `> 0` se `_Str1 > _Str2`
5.  **Retorno:** Retorna o valor normalizado.

## 6. Pseudocódigo Limpo (C Anotado)

```c
#include <stddef.h>
#include <limits.h> // Para INT_MAX

// Globais do CRT (Endereços fixos na imagem do jogo)
extern DWORD DAT_1012f7e4; // Locale ID (LCID) ativo
extern DWORD DAT_1012f5b4; // Flags de configuração MBCS/Locale

// Forward declaration da função interna do CRT (Wrapper de CompareStringA)
// Offset: 0x1007B059
extern "C" int __cdecl __crtCompareStringMBCS(
    DWORD Locale, 
    DWORD dwCmpFlags, 
    const unsigned char *lpString1, 
    int cchCount1, 
    const unsigned char *lpString2, 
    int cchCount2, 
    DWORD dwExtraFlags
);

/*
 * Comparação de strings MBCS (Multi-Byte Character Set) 
 * Case-Insensitive, com limite de contagem (n bytes).
 * Retorno segue convenção strcmp: <0, 0, >0.
 * Em erro interno da API Windows, retorna INT_MAX (0x7FFFFFFF).
 */
int __cdecl __mbsnbicoll(
    const unsigned char *_Str1, 
    const unsigned char *_Str2, 
    size_t _MaxCount
) {
    // 1. Limite zero -> Iguais
    if (_MaxCount == 0) {
        return 0;
    }

    // 2. Delega para wrapper interno do CRT (VS2003)
    // Flag 1 = NORM_IGNORECASE (inferência baseada em valor constante)
    int apiResult = __crtCompareStringMBCS(
        DAT_1012f7e4,       // Locale global do processo/thread
        1,                  // NORM_IGNORECASE
        _Str1,              // String 1
        (int)_MaxCount,     // Contagem max bytes Str1
        _Str2,              // String 2
        (int)_MaxCount,     // Contagem max bytes Str2
        DAT_1012f5b4        // Flags extras (ex: __mb_cur_max > 1)
    );

    // 3. Tratamento de falha da API Windows (CompareString retorna 0 em erro)
    if (apiResult == 0) {
        return INT_MAX; // 0x7FFFFFFF
    }

    // 4. Mapeamento resultado API (1=Menor, 2=Igual, 3=Maior) -> CRT (-1, 0, +1)
    // apiResult - 2 resulta em: -1, 0, 1
    return apiResult - 2;
}
```