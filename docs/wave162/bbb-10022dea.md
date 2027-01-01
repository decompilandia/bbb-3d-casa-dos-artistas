## Relatório de Análise: `FUN_10022dea` (Construtor/Inicializador de Timer/Sistema de Tick)

### 1. Assinatura e Nome Provável
*   **Endereço:** `0x10022DEA`
*   **Convenção:** `__thiscall` (Método de instância C++, `this` em `ECX`/`param_1`)
*   **Nome Sugerido:** `Timer_Init` ou `GameTimer_Constructor` (inferência)
*   **Retorno:** `undefined4 *` (Ponteiro para a instância inicializada, `this`)

### 2. Parâmetros
| Reg/Stack | Nome (Decompilado) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `this` | `Timer*` / `struct Timer*` | Ponteiro para a estrutura do objeto a ser inicializado. |
| `Stack[+4]` / `param_2` | `arg_config` | `undefined4` / `void*` | Valor de configuração passado externamente (armazenado no offset `+0x0`). |
| `EDI` (Registrador) | `unaff_EDI` | `int` / `float` | **Valor crítico para cálculo de intervalo.** Provavelmente representa **FPS alvo** ou **Taxa de Tick** (ex: 60, 30). (inferência) |

---

### 3. Análise Passo a Passo

1.  **Armazenamento de Configuração:** Salva `param_2` no offset `+0x0` da estrutura (`this[0]`).
2.  **Zerar Estado Interno:** Zera os offsets `+0xC` (`this[3]`) e `+0x10` (`this[4]`). Provavelmente contadores de tempo, frame atual, ou flags de estado. (inferência)
3.  **Criação de Recurso Base (Mutex/Evento/Handle):**
    *   Chama `DAT_100d10e4` (Ponteiro para função importada) com argumentos `(0, 0, 0, 0)`.
    *   Armazena o retorno (handle/ponteiro) no offset `+0x4` (`this[1]`).
    *   *Hipótese:* Criação de um **Evento de Sincronização** (`CreateEvent`), **Mutex** (`CreateMutex`), ou **Timer de Alta Resolução** (`timeBeginPeriod`/`CreateWaitableTimer`). (inferência)
4.  **Cálculo do Intervalo (Período):**
    *   Calcula `1000 / unaff_EDI` (aritmética de 64 bits `longlong`).
    *   Resultado = **Período em milissegundos** (ex: 1000/60 ≈ 16ms).
5.  **Configuração de Timer Periódico (Callback):**
    *   Chama `DAT_100d132c` (Ponteiro para função importada) com:
        *   `uPeriod`: Intervalo calculado acima.
        *   `0`: Resolução / Flags.
        *   `&LAB_10022e44`: **Endereço da Função de Callback** (Rotina de Tick).
        *   `param_1` (`this`): Parâmetro de usuário passado para o callback.
        *   `1`: Flag `TIME_PERIODIC` (inferência baseada em `timeSetEvent` Win32).
    *   Armazena o ID do Timer / Handle retornado no offset `+0x8` (`this[2]`).
6.  **Retorno:** Retorna `this`.

---

### 4. Globais e Estruturas (Offsets)

#### Globais (Ponteiros de Função Importados - IAT)
| Endereço Global | Nome Simbólico (Ghidra) | Função Provável (Win32 API) | Convenção |
| :--- | :--- | :--- | :--- |
| `DAT_100d10e4` | `ptr_CreateEvent` / `ptr_CreateMutex` | `CreateEventA/W`, `CreateMutexA/W`, ou `timeBeginPeriod` | `stdcall` |
| `DAT_100d132c` | `ptr_timeSetEvent` | **`timeSetEvent`** (winmm.dll) | `stdcall` |

#### Estrutura da Instância (`Timer` / `GameTimer`) - Tamanho Mínimo: 0x14 (20 bytes)
| Offset | Campo (Índice Array) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `field_0x0` / `this[0]` | `undefined4` | Armazena `param_2` (Configuração externa / User Data). |
| `+0x04` | `hResource` / `this[1]` | `HANDLE` / `undefined4` | Handle do recurso criado por `DAT_100d10e4` (Evento/Mutex/TimerBase). |
| `+0x08` | `uTimerID` / `this[2]` | `UINT` / `undefined4` | **ID do Timer Periódico** retornado por `timeSetEvent` (`DAT_100d132c`). |
| `+0x0C` | `counter_1` / `this[3]` | `int` / `DWORD` | Inicializado em 0. Contador de ticks / tempo acumulado. (inferência) |
| `+0x10` | `counter_2` / `this[4]` | `int` / `DWORD` | Inicializado em 0. Contador de frames / estado interno. (inferência) |

#### Callback Externo
*   **Endereço:** `LAB_10022e44` (Função estática/Global)
*   **Assinatura Provável:** `void CALLBACK TimerCallback(UINT uTimerID, UINT uMsg, DWORD_PTR dwUser, DWORD_PTR dw1, DWORD_PTR dw2)`
*   **Contexto:** `dwUser` recebe `this` (ponteiro para a estrutura acima).

---

### 5. Chamadas Importantes (Resumo)

1.  **`(*DAT_100d10e4)(0,0,0,0)`** -> Cria objeto de sincronização base (Evento/Mutex). **Crítico para sincronização do callback.**
2.  **`(*DAT_100d132c)(interval, 0, Callback, this, 1)`** -> **Inicia Loop de Jogo / Tick Periódico**.
    *   `interval = 1000 / FPS` (ms).
    *   Flag `1` == `TIME_PERIODIC` (inferência forte).
    *   Callback: `LAB_10022e44`.

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida (Tamanho: 0x14 bytes)
typedef struct Timer_s {
    void*       config_ptr;      // +0x00: param_2
    HANDLE      hSyncObject;     // +0x04: Retorno de DAT_100d10e4 (Evento/Mutex)
    UINT        uTimerID;        // +0x08: ID do timeSetEvent
    DWORD       tick_count;      // +0x0C: Zerado (contador interno)
    DWORD       frame_state;     // +0x10: Zerado (estado/flags)
} Timer;

// Protótipos das Importações (Inferidos)
typedef HANDLE (WINAPI *PFN_CREATE_SYNC)(LPSECURITY_ATTRIBUTES, BOOL, BOOL, LPCSTR); // CreateEvent/CreateMutex
typedef MMRESULT (WINAPI *PFN_TIME_SETEVENT)(UINT uDelay, UINT uResolution, LPTIMECALLBACK lpTimeProc, DWORD_PTR dwUser, UINT fuEvent); // timeSetEvent

// Globais (IAT)
extern PFN_CREATE_SYNC    g_pfnCreateSync;     // DAT_100d10e4
extern PFN_TIME_SETEVENT  g_pfnTimeSetEvent;   // DAT_100d132c

// Callback do Timer (Endereço: 0x10022E44)
void CALLBACK Timer_TickCallback(UINT uTimerID, UINT uMsg, DWORD_PTR dwUser, DWORD_PTR dw1, DWORD_PTR dw2);

// Construtor / Inicializador
// this: Ponteiro para estrutura Timer alocada (0x14 bytes)
// config: Parâmetro opaco passado pelo criador
// target_fps: Valor em EDI (ex: 60) definindo a taxa de tick
Timer* __thiscall Timer_Init(Timer* this, void* config, int target_fps) // target_fps vem em EDI
{
    // 1. Configuração Básica
    this->config_ptr = config;
    this->tick_count = 0;
    this->frame_state = 0;

    // 2. Cria Objeto de Sincronização (Evento Manual/Automático ou Mutex)
    // Argumentos (0,0,0,0) sugerem: Sem segurança, Auto-reset/Manual-reset FALSE, Estado inicial FALSE, Sem nome.
    this->hSyncObject = g_pfnCreateSync(NULL, FALSE, FALSE, NULL); 

    // 3. Calcula Período em Milissegundos (Precisão 64-bit para divisão)
    // Ex: 1000 / 60 = 16ms
    UINT period_ms = (UINT)(1000 / (long long)target_fps); 

    // 4. Inicia Timer Multimídia Periódico (winmm.dll -> timeSetEvent)
    // FuEvent = 1 (TIME_PERIODIC) -> Chama callback repetidamente a cada 'period_ms'.
    // dwUser = this (permite acessar a instância no callback).
    this->uTimerID = g_pfnTimeSetEvent(
        period_ms,           // uDelay
        0,                   // uResolution (0 = default)
        Timer_TickCallback,  // lpTimeProc (LAB_10022e44)
        (DWORD_PTR)this,     // dwUser
        TIME_PERIODIC        // fuEvent (Valor 1)
    );

    return this;
}
```

### 7. Observações Finais
*   **Dependência:** Requer `winmm.lib` (`timeSetEvent`, `timeKillEvent` provável no destrutor).
*   **Precisão:** `timeSetEvent` tem resolução ~1ms a 15ms dependendo de `timeBeginPeriod`. O uso de `longlong` para `1000 / EDI` evita overflow se `EDI` for pequeno, mas sugere que `EDI` é um `int` padrão.
*   **Sincronização:** O handle em `+0x4` (`hSyncObject`) é quase certamente usado dentro de `LAB_10022e44` (Callback) para sinalizar a thread principal do jogo (Game Loop) que um tick ocorreu (padrão *Producer-Consumer* com `WaitForSingleObject`).
*   **Limpeza:** Espera-se um `Timer_Destroy` chamando `timeKillEvent(this->uTimerID)` e `CloseHandle(this->hSyncObject)`.