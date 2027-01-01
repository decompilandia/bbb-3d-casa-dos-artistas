## Relatório de Análise: `FUN_1000ac9b`

### 1. Nome Provável
**`CalculateDeltaTime`** ou **`GetFrameTimeScaled`** (inferência)
*   **Justificativa:** A função captura dois timestamps consecutivos (`FUN_1000a5ae`), calcula a diferença, aplica correção de limite (wrap/clamp) baseada em um threshold global (`DAT_100d147c`) e um valor de ajuste (`_DAT_100fa95c`), e finalmente escala o resultado por um fator global (`_DAT_100fa90c`). Padrão clássico de loop principal de jogo para obter o tempo decorrido do frame (delta time) em segundos ou milissegundos.

---

### 2. Parâmetros
**Nenhum** (void).
*   A função depende exclusivamente de estado global (variáveis globais e chamadas a funções que acessam estado interno do motor/timer).

---

### 3. Passo a Passo (Lógica Interna)

1.  **Sincronização/Inicialização do Timer (Chamada 1):**
    *   Chama `FUN_100449f0()`. Provavelmente força a atualização do contador de alta precisão ou sincroniza a thread com o timer do sistema (inferência).
2.  **Captura Timestamp Inicial (`t1`):**
    *   Chama `FUN_1000a5ae()` → Retorna valor numérico (convertido para `float10`).
    *   Armazena em `fVar1`.
3.  **Sincronização/Espera (Chamadas 2 e 3):**
    *   Chama `FUN_100449f0()` **duas vezes** consecutivas.
    *   *Hipótese:* A primeira chamada pode ser uma espera ativa (spin-wait) ou yield, e a segunda uma nova sincronização para leitura estável; ou simplesmente overhead de chamada de API de timer do Blitz3D (inferência).
4.  **Captura Timestamp Final (`t2`):**
    *   Chama `FUN_1000a5ae()` novamente → `fVar2`.
5.  **Cálculo do Delta Bruto:**
    *   `fVar2 = fVar2 - fVar1` (Diferença de tempo bruta).
6.  **Correção de Estouro/Wrap (Clamping):**
    *   Verifica se o delta absoluto excede o limite `DAT_100d147c`.
    *   **Se `fVar2 < -Limite`:** Adiciona `_DAT_100fa95c` (correção para wrap negativo / underflow).
    *   **Se `fVar2 > Limite`:** Subtrai `_DAT_100fa95c` (correção para wrap positivo / overflow).
    *   **Senão:** Mantém o delta calculado.
    *   *Nota:* `_DAT_100fa95c` provavelmente representa o período do timer (ex: frequência do contador ou valor máximo do contador de 32 bits).
7.  **Escala Final:**
    *   Multiplica o delta corrigido por `_DAT_100fa90c` (Fator de conversão: ex: `1.0 / Frequência` para segundos, ou `1000.0 / Frequência` para milissegundos).
8.  **Retorno:** Retorna o tempo do frame escalado (`float10`).

---

### 4. Globais e Estruturas (Offsets)

| Endereço | Nome Ghidra | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x100d147c` | `DAT_100d147c` | `float` / `double` | **Threshold de Wrap (MaxDeltaExpected).** Limite máximo esperado para delta time válido. Se excedido, assume estouro de contador. |
| `0x100fa95c` | `_DAT_100fa95c` | `float` / `double` | **Valor de Período do Timer (TimerPeriod/MaxCounterValue).** Valor adicionado/subtraído para corrigir o wrap (ex: `2^32` para contador 32 bits, ou `1.0/Frequencia` dependendo da unidade de `FUN_1000a5ae`). |
| `0x100fa90c` | `_DAT_100fa90c` | `float` / `double` | **Fator de Escala (TimeScale/InvFrequency).** Converte unidades brutas do timer para unidade de jogo (segundos/ms). Geralmente `1.0 / FrequenciaTimer`. |

> **Nota:** O prefixo `_` em `_DAT_100fa95c` e `_DAT_100fa90c` no Ghidra indica que esses símbolos sobrepõem símbolos menores no mesmo endereço (ex: um `float` sobrepondo dois `shorts`), mas aqui são tratados como `float10` (80-bit) nas operações FPU.

---

### 5. Chamadas Importantes

| Endereço | Nome Ghidra | Convenção | Descrição Inferida |
| :--- | :--- | :--- | :--- |
| `0x100449f0` | `FUN_100449f0` | `void __cdecl()` | **`Timer_Sync` / `Timer_Update` / `Sleep(0)`**. Chamada 3x. Provavelmente atualiza o estado interno do timer de alta resolução (QueryPerformanceCounter / timeGetTime / RDTSC) ou força context switch. |
| `0x1000a5ae` | `FUN_1000a5ae` | `float __cdecl()` | **`Timer_GetRawTicks`**. Retorna o valor atual do contador bruto (ticks). Retorna `float` (convertido para `float10` na FPU). |

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Tipos: float10 == long double (80-bit x87)
// Globals renomeados para clareza (inferência)

extern float g_fMaxDeltaThreshold;      // DAT_100d147c
extern float g_fTimerPeriodWrapValue;   // _DAT_100fa95c
extern float g_fTimeScaleFactor;        // _DAT_100fa90c

// Protótipos das chamadas internas
void    Timer_Sync_Update(void);        // FUN_100449f0
float   Timer_GetRawTicks(void);        // FUN_1000a5ae

long double CalculateDeltaTime(void)
{
    long double rawTick1;
    long double rawTick2;
    long double delta;

    // 1. Prepara/Atualiza timer
    Timer_Sync_Update();                 // FUN_100449f0()

    // 2. Lê timestamp inicial
    rawTick1 = (long double)Timer_GetRawTicks(); // FUN_1000a5ae()

    // 3. Sincroniza/Espera frame (Duas chamadas suspeitas)
    Timer_Sync_Update();                 // FUN_100449f0()
    Timer_Sync_Update();                 // FUN_100449f0()

    // 4. Lê timestamp final
    rawTick2 = (long double)Timer_GetRawTicks(); // FUN_1000a5ae()

    // 5. Delta bruto
    delta = rawTick2 - rawTick1;

    // 6. Correção de Wrap/Overflow do contador
    // Se delta for negativo grande (underflow) ou positivo grande (overflow)
    if (delta <= -g_fMaxDeltaThreshold)  // -(float10)DAT_100d147c
    {
        // Underflow: contador voltou ao início (ex: 0 -> MAX)
        delta = delta + g_fTimerPeriodWrapValue; // + _DAT_100fa95c
    }
    else if (delta >= g_fMaxDeltaThreshold) // (float10)DAT_100d147c
    {
        // Overflow: contador estourou (ex: MAX -> 0) ou pausa longa (debug)
        delta = delta - g_fTimerPeriodWrapValue; // - _DAT_100fa95c
    }
    // else: delta dentro do esperado, sem correção

    // 7. Aplica escala (Ticks -> Segundos/MS)
    return delta * g_fTimeScaleFactor;   // * _DAT_100fa90c
}
```

---

### 7. Observações Finais (Inferências)

*   **Precisão `float10`:** O uso intensivo de `float10` (registradores `ST(x)` da FPU x87) sugere compilação para precisão estendida (padrão Blitz3D/BlitzMax em x86 32-bit), evitando perda de precisão em contadores de alta frequência (`QueryPerformanceCounter`).
*   **Dupla Chamada `FUN_100449f0`:** A chamada dupla entre as leituras (`t1` e `t2`) é atípica para um simples `GetTickCount`. Sugere fortemente que `FUN_100449f0` **é a função que avança o frame** (ex: `Flip`, `VWait`, `ProcessEvents` ou `Sleep(1)`), e a primeira chamada após `t1` inicia a espera, enquanto a segunda garante que o timer foi atualizado *após* a espera antes de ler `t2`. Ou `FUN_100449f0` faz `QueryPerformanceCounter` internamente e `FUN_1000a5ae` apenas lê um cache.
*   **Valores Globais Típicos (Blitz3D):**
    *   `g_fTimeScaleFactor` (`_DAT_100fa90c`) ≈ `1.0 / Frequency` (ex: `1.0 / 3579545` ou `1.0 / 10000000`).
    *   `g_fTimerPeriodWrapValue` (`_DAT_100fa95c`) ≈ `4294967296.0` (2^32) se o timer bruto for um DWORD, ou `1.0` se já estiver em segundos.
    *   `g_fMaxDeltaThreshold` (`DAT_100d147c`) ≈ `0.1` ~ `0.5` (segundos), para detectar travamentos/depuração.