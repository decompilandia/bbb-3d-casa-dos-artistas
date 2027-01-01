## Relatório de Análise: `FUN_1007cdc3`

### 1. Nome Provável
**`CheckProcessorFeatureOrFallback`** (inferência)  
*Verifica se a feature de processador `PF_FLOATING_POINT_PRECISION_ERRATA` (valor 0) está presente via `IsProcessorFeaturePresent`. Se a API não estiver disponível ou falhar, chama rotina de fallback.*

---

### 2. Parâmetros
**Nenhum** (`void`).  
A função opera exclusivamente sobre estado global (ponteiros de função da `KERNEL32.dll`).

---

### 3. Passo a Passo
1.  **Carrega `KERNEL32.dll`**  
    Chama o ponteiro global `DAT_100d107c` (aponta para `LoadLibraryA`) com a string `"KERNEL32"` (`s_KERNEL32_100d2a34`).  
    *Se falhar (retorno 0), pula para o fallback.*

2.  **Obtém endereço de `IsProcessorFeaturePresent`**  
    Chama o ponteiro global `DAT_100d10dc` (aponta para `GetProcAddress`) com o handle do módulo e a string `"GAIsProcessorFeaturePresent"` + 2 → `"IsProcessorFeaturePresent"` (`s_GAIsProcessorFeaturePresent_100d2a16 + 2`).  
    *Se a função não for encontrada (retorno NULL), pula para o fallback.*

3.  **Executa verificação da feature**  
    Chama `IsProcessorFeaturePresent(0)`.  
    *Constante `0` corresponde a `PF_FLOATING_POINT_PRECISION_ERRATA` (inferência baseada em SDKs da época). O retorno é ignorado.*

4.  **Fallback**  
    Se qualquer etapa acima falhar, chama `FUN_1007cd85` (rotina alternativa de verificação de CPU / configuração de FPU).

---

### 4. Globais / Estruturas (Offsets)

| Endereço | Símbolo (Ghidra) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100d107c` | `DAT_100d107c` | `FARPROC` (*) | Ponteiro para **`LoadLibraryA`** (resolvido no startup do motor Blitz3D). |
| `0x100d10dc` | `DAT_100d10dc` | `FARPROC` (*) | Ponteiro para **`GetProcAddress`** (resolvido no startup). |
| `0x100d2a34` | `s_KERNEL32_100d2a34` | `char[]` | String literal `"KERNEL32"` (ou `"KERNEL32.DLL"`). |
| `0x100d2a16` | `s_GAIsProcessorFeaturePresent_100d2a16` | `char[]` | String literal `"GAIsProcessorFeaturePresent"`. O código usa offset `+2` para pular o prefixo `"GA"` (inferência: convenção interna do motor para strings de API). |

> (*) Em binários Blitz3D (BBB3D), a IAT costuma ser resolvida manualmente para um array de ponteiros na seção `.data` (aquí `0x100d107c` e `0x100d10dc`).

---

### 5. Chamadas Importantes

| Endereço / Símbolo | Função Real | Propósito |
| :--- | :--- | :--- |
| `DAT_100d107c` | `LoadLibraryA` | Carrega `KERNEL32.dll` (handle necessário para `GetProcAddress`). |
| `DAT_100d10dc` | `GetProcAddress` | Resolve endereço de `IsProcessorFeaturePresent`. |
| `pcVar2` (resolvido) | `IsProcessorFeaturePresent` | API Win32: verifica se feature de CPU (índice 0) está presente. |
| `FUN_1007cd85` | *(interno)* | Fallback: provavelmente checa CPUID / configura FPU / seta flags globais de compatibilidade. |

---

### 6. Pseudocódigo Limpo

```c
// Tipos auxiliares para clareza
typedef HMODULE (WINAPI *PFN_LoadLibraryA)(LPCSTR);
typedef FARPROC (WINAPI *PFN_GetProcAddress)(HMODULE, LPCSTR);
typedef BOOL  (WINAPI *PFN_IsProcessorFeaturePresent)(DWORD);

// Globais resolvidos no init do motor (inferência)
extern PFN_LoadLibraryA           g_pLoadLibraryA;        // 0x100d107c
extern PFN_GetProcAddress         g_pGetProcAddress;      // 0x100d10dc
extern const char                 g_szKernel32[];         // 0x100d2a34 -> "KERNEL32"
extern const char                 g_szIsProcFeaturePresent[]; // 0x100d2a16 -> "GAIsProcessorFeaturePresent"

void CheckProcessorFeatureOrFallback(void)
{
    HMODULE hKernel32 = g_pLoadLibraryA(g_szKernel32);
    if (hKernel32 != NULL)
    {
        // Pula prefixo "GA" (offset +2) -> "IsProcessorFeaturePresent"
        PFN_IsProcessorFeaturePresent pfnIsProcFeaturePresent = 
            (PFN_IsProcessorFeaturePresent)g_pGetProcAddress(hKernel32, &g_szIsProcFeaturePresent[2]);

        if (pfnIsProcFeaturePresent != NULL)
        {
            // 0 = PF_FLOATING_POINT_PRECISION_ERRATA (inferência)
            pfnIsProcFeaturePresent(0); 
            return; // Sucesso: API nativa usada
        }
    }

    // Fallback: LoadLibrary falhou, GetProcAddress falhou, ou OS antigo (NT 3.51/95 Gold sem a API)
    FallbackCpuCheck_FUN_1007cd85();
}
```

---

### Observações Finais
*   **Técnica de "Delay Load" manual**: O motor não usa a IAT padrão do PE para `IsProcessorFeaturePresent`; resolve em tempo de execução para rodar em Windows 95/NT 4.0 onde a API pode não existir.
*   **Prefixo `"GA"`**: Comum em strings do motor Blitz3D (provavelmente **"G**ame **A**pi" ou **"G**raphics **A**pi") para ofuscar/identificar strings de sistema.
*   **Feature 0 (`PF_FLOATING_POINT_PRECISION_ERRATA`)**: Indica errata do Pentium (FDIV bug) ou precisão de FPU. O motor provavelmente ajusta flags de rendering/física se verdadeiro.
*   **`FUN_1007cd85`**: Deve conter detecção via `CPUID` inline assembly ou checagem de registradores de controle FPU (`_controlfp`).