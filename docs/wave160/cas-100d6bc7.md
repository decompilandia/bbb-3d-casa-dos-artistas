# Relatório de Análise: `FUN_100d6bc7`

## 1. Informações Gerais
*   **Endereço:** `0x100D6BC7`
*   **Convenção de Chamada:** `cdecl` (sem parâmetros, retorna `int` em `EAX`).
*   **Nome Provável:** `GetTimeMilliseconds` ou `Timer_GetMs` (inferência).
*   **Descrição Geral:** Retorna o tempo decorrido em milissegundos. Tenta usar um contador de alta precisão (Performance Counter) via ponteiros de função globais; se falhar ou não estiver disponível, cai para um fallback de menor resolução (provavelmente `timeGetTime` ou similar) multiplicando por 1000.

---

## 2. Parâmetros
*   **Nenhum.** A função não recebe argumentos na pilha ou registradores.

---

## 3. Variáveis Locais (Stack Frame)
| Offset (EBP) | Tipo | Nome (Decompilado) | Uso Provável |
| :--- | :--- | :--- | :--- |
| `-0x14` | `undefined4` (part of 64-bit) | `local_14` | Parte baixa da frequência do Performance Counter (`lpFrequency`). |
| `-0x10` | `undefined4` (part of 64-bit) | `local_10` | Parte alta da frequência do Performance Counter. |
| `-0xC` | `undefined4` (part of 64-bit) | `local_c` | Parte baixa do contador atual (`lpPerformanceCount`). |
| `-0x8` | `undefined4` (part of 64-bit) | `local_8` | Parte alta do contador atual. |

*Nota: As variáveis formam dois inteiros de 64 bits (`LARGE_INTEGER`) na pilha: Contador em `[EBP-0xC]` e Frequência em `[EBP-0x14]`.*

---

## 4. Globais e Estruturas (Offsets)
| Endereço | Símbolo (Ghidra) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x101000A4` | `DAT_101000a4` | `BOOL (__stdcall *)(LARGE_INTEGER *)` | Ponteiro para **`QueryPerformanceCounter`** (inferência). Chamado com endereço de `local_c`. |
| `0x101000A0` | `DAT_101000a0` | `BOOL (__stdcall *)(LARGE_INTEGER *)` | Ponteiro para **`QueryPerformanceFrequency`** (inferência). Chamado com endereço de `local_14`. |
| `0x10100330` | `DAT_10100330` | `DWORD (__stdcall *)(void)` | Ponteiro para função de fallback de tempo (ex: **`timeGetTime`** ou `GetTickCount`) (inferência). Retorna milissegundos ou ticks. |

*Observação: O uso de `DAT_` indica que são ponteiros de função resolvidos em tempo de execução (IAT ou carregamento dinâmico via `GetProcAddress`), prática comum no Blitz3D para compatibilidade.*

---

## 5. Chamadas Importantes
1.  **`(*DAT_101000A4)(&local_c)`** → `QueryPerformanceCounter(&liCount)`
    *   Obtém o valor atual do contador de alta resolução.
    *   Retorna `0` se falhar (hardware não suporta).
2.  **`(*DAT_101000A0)(&local_14)`** → `QueryPerformanceFrequency(&liFreq)`
    *   Obtém a frequência do contador (contagens por segundo).
    *   Assumido sucesso se `QueryPerformanceCounter` sucedeu.
3.  **`__allmul(local_c, local_8, 1000000, 0)`** → Multiplicação 64-bit: `Count * 1.000.000`
    *   Converte contagens para microssegundos (numerador da divisão).
4.  **`__alldiv(uVar2, local_14, local_10)`** → Divisão 64-bit: `(Count * 1.000.000) / Frequency`
    *   Resultado final em **microssegundos** (truncado para `int` 32-bit).
    *   *Atenção:* O nome da função sugere milissegundos, mas a constante `1000000` (1 milhão) indica cálculo em microssegundos. O retorno `int` estourará em ~35 minutos (inferência de limitação).
5.  **`(*DAT_10100330)()`** → Fallback Timer (ex: `timeGetTime()`)
    *   Chamado se o Performance Counter falhar.
    *   Retorno multiplicado por `1000` sugere que o fallback retorna **segundos** (ex: `timeGetTime` retorna ms, mas se fosse `GetTickCount` ms, multiplicar por 1000 daria µs. Se fallback retorna segundos, `*1000` dá ms. Dado o caminho principal calcular µs, há inconsistência de unidade entre caminhos). *Ver seção Passo a Passo.*

---

## 6. Passo a Passo (Lógica)

1.  **Tentativa de Alta Precisão:**
    *   Chama `DAT_101000A4` (`QueryPerformanceCounter`) passando o endereço de `local_c` (buffer para `LARGE_INTEGER`).
    *   **Se retorno != 0 (Sucesso):**
        1.  Chama `DAT_101000A0` (`QueryPerformanceFrequency`) passando endereço de `local_14` (buffer para frequência).
        2.  Calcula `Count * 1.000.000` via `__allmul` (promove contagem para microssegundos teóricos).
        3.  Divide o resultado de 64 bits pela Frequência (`local_14`/`local_10`) via `__alldiv`.
        4.  Retorna o quociente (parte baixa em `EAX`) como `int`. **Unidade: Microssegundos (µs)**.
    *   **Se retorno == 0 (Falha/Indisponível):**
        1.  Chama `DAT_10100330` (Fallback Timer).
        2.  Multiplica resultado por `1000`.
        3.  Retorna resultado. **Unidade: Depende do fallback.** Se fallback for `timeGetTime` (ms), resultado vira µs. Se fallback for segundos, resultado vira ms. *Inconsistência detectada: Caminho principal retorna µs, fallback parece ajustar para µs ou ms.*

---

## 7. Pseudocódigo Limpo (C)

```c
// Tipos auxiliares para clareza (inferência baseada no uso)
typedef long long int64;
typedef struct { unsigned int LowPart; int HighPart; } LARGE_INTEGER; // Simplificado

// Protótipos dos ponteiros globais (inferência)
typedef int (__stdcall *PFN_QueryPerformanceCounter)(LARGE_INTEGER *lpPerformanceCount);
typedef int (__stdcall *PFN_QueryPerformanceFrequency)(LARGE_INTEGER *lpFrequency);
typedef unsigned int (__stdcall *PFN_FallbackTimer)(void); // Ex: timeGetTime

// Globais (Endereços reais do binário)
extern PFN_QueryPerformanceCounter  g_pQueryPerformanceCounter;  // 0x101000A4
extern PFN_QueryPerformanceFrequency g_pQueryPerformanceFrequency; // 0x101000A0
extern PFN_FallbackTimer             g_pFallbackTimer;            // 0x10100330

int GetTimeMicrosOrFallback(void)
{
    LARGE_INTEGER liCount;
    LARGE_INTEGER liFrequency;
    int64 numerator;
    int result;

    // 1. Tenta obter contador de alta performance
    if (g_pQueryPerformanceCounter(&liCount) != 0)
    {
        // 2. Obtém frequência (assume sucesso se contador funcionou)
        g_pQueryPerformanceFrequency(&liFrequency);

        // 3. Calcula: (Count * 1.000.000) / Frequency
        // __allmul faz multiplicação 64-bit: (liCount.LowPart, liCount.HighPart) * (1000000, 0)
        numerator = (int64)liCount.QuadPart * 1000000LL; 
        
        // __alldiv faz divisão 64-bit por 64-bit (Frequency), retorna 32-bit em EAX
        // Nota: Trunca para 32 bits (estoura ~35 min se microssegundos)
        result = (int)(numerator / liFrequency.QuadPart);
        
        return result; // Retorna MICROSSEGUNDOS (µs) (inferência pela constante 1000000)
    }

    // 4. Fallback: Timer de baixa resolução
    // g_pFallbackTimer provavelmente é timeGetTime (retorna ms) ou similar.
    // Multiplicação por 1000 sugere conversão para microssegundos para igualar o caminho acima.
    return g_pFallbackTimer() * 1000; 
}
```

---

## 8. Observações e Inferências Finais
*   **Inconsistência de Unidades (Inferência Crítica):** O caminho principal (`QueryPerformanceCounter`) calcula **microssegundos** (`* 1.000.000`). O caminho fallback multiplica por `1000`. Se o fallback for `timeGetTime` (que já retorna **milissegundos**), o fallback retorna **microssegundos** (consistente). Se o fallback for `GetTickCount` (ms), idem. Se for um timer em segundos, retorna milissegundos (inconsistente). **Probabilidade alta: Fallback é `timeGetTime` e a função retorna microssegundos.**
*   **Nome da Função:** O nome `FUN_100d6bc7` não revela a unidade. O sufixo `Ms` seria enganoso se retorna µs. Sugestão: `Timer_GetMicroseconds` ou `Sys_GetTimeMicros`.
*   **Overflow de 32 bits:** O retorno `int` (32 bits signed) armazena até ~2.147.483.647.
    *   Em **microssegundos**: Estoura em **~35 minutos** de jogo.
    *   Em **milissegundos**: Estoura em **~24 dias**.
    *   Dado o uso de `1000000`, o estouro em 35 min é uma limitação real deste código (comum em timers de engine antigas para delta time curto).
*   **Blitz3D Context:** O Blitz3D usa `QueryPerformanceCounter` para `MilliSecs()` (ms) internamente, mas este código específico usa `1000000`. Pode ser uma função interna distinta (`Micros()`) ou uma versão modificada do runtime.