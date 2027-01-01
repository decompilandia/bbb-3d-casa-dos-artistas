## Relatório de Análise: `FUN_100ca40f`

### 1. Nome Provável
`GetElapsedTimeMs` ou `CalculateTimeDeltaMs` (inferência)

### 2. Parâmetros
**Nenhum** (função `void` sem argumentos).

### 3. Passo a Passo
1.  **Obtenção do Tempo Atual**: Chama a função apontada por `DAT_100d1098` (provavelmente `QueryPerformanceCounter` ou similar), passando o endereço de `local_c` (parte baixa). A parte alta é retornada em `local_8` (registrador `EDX`/`RDX`).
2.  **Conversão para 64 bits**: Combina `local_8` (high) e `0` (low) via `__allmul` multiplicando por 1 (efetivamente estendendo `local_8` para 64 bits no par `EDX:EAX`).
3.  **Cálculo do Delta**: Subtrai o valor global `_DAT_1011e8d0`/`_DAT_1011e8d4` (tempo base/inicial armazenado como `ULONGLONG`) do tempo atual (`local_8:local_c`).
4.  **Conversão para Milissegundos**: Divide o delta resultante (em contagens de *performance counter*) por `10000` via `__aulldiv`.
    *   *Nota*: Divisor `10000` sugere que o contador tem resolução de 100ns (padrão `QueryPerformanceCounter` no Windows) para converter para milissegundos (1ms = 10.000 * 100ns).
5.  **Retorno**: O resultado (tempo decorrido em ms) fica em `EAX`/`EDX` (par `EDX:EAX`), mas a função é `void` no decompilador, indicando que o retorno pode ser ignorado ou a assinatura está incompleta (inferência).

### 4. Globais e Estruturas (Offsets)
| Endereço | Símbolo Ghidra | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100d1098` | `DAT_100d1098` | `void (*)(uint*)` | **Ponteiro de função** para API de tempo (ex: `QueryPerformanceCounter`). |
| `0x1011e8d0` | `_DAT_1011e8d0` | `uint` (Low) | **Parte baixa** do timestamp base/inicial (64 bits). |
| `0x1011e8d4` | `_DAT_1011e8d4` | `uint` (High) | **Parte alta** do timestamp base/inicial (64 bits). |
| *Conjunto* | `_DAT_1011e8d0`/`d4` | `ULONGLONG` | **Variável Global**: `g_StartTime` ou `g_BaseTime` (inferência). |

### 5. Chamadas Importantes
| Endereço / Símbolo | Convenção | Descrição |
| :--- | :--- | :--- |
| `DAT_100d1098` | `stdcall`/`cdecl` | Obtém contador de performance atual. Recebe `uint*` (low part), retorna high part em `EDX`. |
| `__allmul` | Compiler Helper | Multiplicação de inteiros 64 bits (usado aqui para promoção de sinal/extensão). |
| `__aulldiv` | Compiler Helper | Divisão sem sinal de inteiros 64 bits (Delta / 10000). |

### 6. Pseudocódigo Limpo

```c
// Variáveis Globais (Inferidas)
ULONGLONG g_BaseTime;        // 0x1011e8d0 (Low), 0x1011e8d4 (High)
void (*g_pfnGetPerfCounter)(DWORD* lpLowPart); // 0x100d1098

// Retorno: ULONGLONG em EDX:EAX (Tempo decorrido em milissegundos)
// Assinatura original 'void' provavelmente incorreta no decompilador.
ULONGLONG GetElapsedTimeMs(void)
{
    DWORD dwCurrentLow;
    DWORD dwCurrentHigh;
    ULONGLONG ullCurrentTime;
    ULONGLONG ullDelta;

    // 1. QueryPerformanceCounter(&dwCurrentLow)
    //    Retorna High Part em EDX -> dwCurrentHigh
    g_pfnGetPerfCounter(&dwCurrentLow);
    dwCurrentHigh = (DWORD)__get_edx_return(); // Inferência: captura de EDX pós-chamada

    // 2. Monta ULONGLONG atual (High << 32 | Low)
    ullCurrentTime = ((ULONGLONG)dwCurrentHigh << 32) | dwCurrentLow;

    // 3. Calcula Delta (Tempo Atual - Tempo Base)
    ullDelta = ullCurrentTime - g_BaseTime;

    // 4. Converte para Milissegundos (Assumindo frequência 10MHz / resolução 100ns)
    //    1 ms = 10.000 * 100ns
    return ullDelta / 10000;
}
```