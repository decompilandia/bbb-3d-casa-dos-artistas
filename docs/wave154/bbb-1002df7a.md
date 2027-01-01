# Relatório de Análise: `FUN_1002df7a`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x1002df7a`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/x86)
*   **Retorno:** `bool` (inteiro 32-bit, 0 = falso, != 0 = verdadeiro)
*   **Nome Sugerido:** `bbStringCompare` ou `StrEquals` **(inferência)**
*   **Protótipo:**
    ```c
    bool FUN_1002df7a(int bbStringObj1, int bbStringObj2);
    ```

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Ponteiro para o **primeiro objeto string Blitz3D** (struct `BBString *`). |
| `param_2` | `int` | Ponteiro para o **segundo objeto string Blitz3D** (struct `BBString *`). |

## 3. Análise Passo a Passo
1.  **Carrega ponteiro de dados da String 2 (`param_2`):**
    *   Lê o campo no offset `+4` de `param_2` (`*(undefined1 **)(param_2 + 4)`). Este offset aponta para o buffer de caracteres (char *).
    *   **Tratamento de NULL:** Se o ponteiro do buffer for `NULL` (0x0), substitui pelo endereço global `DAT_100d1424` (provavelmente uma **string vazia global** `""` **(inferência)**).

2.  **Carrega ponteiro de dados da String 1 (`param_1`):**
    *   Lê o campo no offset `+4` de `param_1`.
    *   **Tratamento de NULL:** Mesma lógica: se `NULL`, usa `DAT_100d1424`.

3.  **Chama função de comparação:**
    *   Invoca o ponteiro de função armazenado em `DAT_100d1104` passando os dois buffers de caracteres (`puVar3`, `puVar1`) e um terceiro argumento `0`.
    *   A assinatura da função chamada é compatível com `strcmp(const char *, const char *, int)` ou `strncmp`, mas o `0` sugere comparação completa (sem limite de tamanho) ou flag de case-sensitivity **(inferência)**.

4.  **Retorno:**
    *   Retorna `true` (1) se o resultado da comparação for **diferente de 0** (strings **diferentes**).
    *   Retorna `false` (0) se o resultado for **0** (strings **iguais**).
    *   **Nota:** A lógica de retorno (`!= 0`) inverte o padrão C padrão do `strcmp` (onde 0 = igual). Esta função retorna **True se DIFERENTES, False se IGUAIS** **(inferência forte baseada no código)**.

## 4. Globais e Estruturas (Offsets)

### Estrutura `BBString` (Inferida)
Baseado no acesso `param + 4`:
```c
struct BBString {       // Tamanho mínimo: 8 bytes
    int  refCount;      // Offset +0: Contador de referências (padrão Blitz3D)
    char *data;         // Offset +4: Ponteiro para buffer char (null-terminated)
    // int  length;      // Offset +8: Provavelmente existe, mas não acessado aqui
};
```

### Variáveis Globais
| Endereço | Símbolo (Sugerido) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100d1424` | `g_emptyString` / `DAT_100d1424` | `char *` | Buffer de string vazia (`""`) usado como fallback para strings nulas/vazias. **(inferência)** |
| `0x100d1104` | `g_pfnStrCmp` / `DAT_100d1104` | `int (*)(char*, char*, int)` | Ponteiro para função de comparação de string (provavelmente `strcmp` ou wrapper Blitz3D `bbStrCmp`). **(inferência)** |

## 5. Chamadas Importantes
*   **`(*DAT_100d1104)(buf1, buf2, 0)`**: Comparação lexicográfica dos buffers de caracteres.
    *   Argumento `0`: Provavelmente indica "comparar até null-terminator" ou "case-sensitive". **(inferência)**

## 6. Pseudocódigo Limpo

```c
// Globals (Inferidos)
extern char *g_emptyString;        // 0x100d1424
extern int (*g_strCompareFunc)(const char *, const char *, int); // 0x100d1104

// Struct Inferida
typedef struct BBString {
    int refCount;   // +0
    char *data;     // +4
} BBString;

/**
 * Compara dois objetos string Blitz3D.
 * 
 * @param str1 Ponteiro para o primeiro BBString.
 * @param str2 Ponteiro para o segundo BBString.
 * @return true  se as strings forem DIFERENTES.
 * @return false se as strings forem IGUAIS (ou ambas nulas/vazias).
 * 
 * @note A lógica de retorno é invertida em relação ao strcmp padrão C.
 */
bool bbStringCompare(BBString *str1, BBString *str2)
{
    // 1. Obtém buffer da String 2 (fallback para string vazia global se NULL)
    char *buf2 = str2->data;
    if (buf2 == NULL) {
        buf2 = g_emptyString;
    }

    // 2. Obtém buffer da String 1 (fallback para string vazia global se NULL)
    char *buf1 = str1->data;
    if (buf1 == NULL) {
        buf1 = g_emptyString;
    }

    // 3. Chama função de comparação registrada (strcmp-like)
    // O terceiro argumento '0' sugere comparação completa sem limite de tamanho.
    int cmpResult = g_strCompareFunc(buf1, buf2, 0);

    // 4. Retorna TRUE se DIFERENTES (cmpResult != 0), FALSE se IGUAIS (cmpResult == 0)
    return cmpResult != 0;
}
```