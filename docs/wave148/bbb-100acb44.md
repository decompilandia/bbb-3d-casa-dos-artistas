# Relatório de Análise: `FUN_100acb44`

## 1. Informações Gerais
*   **Endereço:** `0x100acb44`
*   **Convenção de Chamada:** `cdecl` (sem parâmetros, retorna `int` em `EAX`).
*   **Nome Provável:** `GetCurrentFrameIndex` ou `GetAnimationFrame` (inferência).
*   **Propósito Geral:** Obtém o índice do frame atual de uma animação/sequência gerenciada por um objeto COM/Interface, validando limites e aplicando um divisor de tempo/taxa.

## 2. Parâmetros
*   **Nenhum parâmetro explícito** na assinatura da função.
*   **Dependências Implícitas (Globais):**
    *   `DAT_1011e790`: Ponteiro para interface/objeto de animação (provavelmente `IUnknown*` ou vtable customizada).
    *   `DAT_1011e788`: Limite superior (contagem total de frames ou duração total).
    *   `DAT_1011e784`: Divisor/Taxa (frames por unidade de tempo, ou ticks por frame).
    *   `DAT_100feaf4`: Código de erro global / Flag de estado do motor.

## 3. Globais e Estruturas (Offsets)

| Endereço | Tipo Provável | Descrição | Uso na Função |
| :--- | :--- | :--- | :--- |
| `DAT_1011e790` | `void**` (VTable*) | Ponteiro para objeto de controle de animação/tempo. | Verificação de nulidade + Chamada virtual `GetCurrentTime`/`GetPosition` (offset `0x10`). |
| `DAT_1011e788` | `int` | Valor máximo permitido para `local_8` (Total Frames / Duração Max). | Validação de limite superior (`local_8 < DAT_1011e788`). |
| `DAT_1011e784` | `int` | Divisor / Fator de escala (ex: TicksPerFrame). | Cálculo final: `local_8 / DAT_1011e784`. Evita divisão por zero. |
| `DAT_100feaf4` | `int` | Variável global de erro/estado do motor (Error Code). | Setado como `0x11` (17 decimal) em caso de falha na chamada COM. |

**Estrutura da VTable (Inferida em `DAT_1011e790`):**
*   Offset `0x10` (16 bytes): Ponteiro para função `GetPosition`/`GetCurrentTime`/`GetFrameRaw`.
    *   Assinatura: `HRESULT (thiscall*)(void* this, int arg1, int* out_value)`.
    *   `arg1` passado como `0` (provavelmente flag de modo ou índice de track).

## 4. Chamadas Importantes
1.  **Chamada Virtual (Offset `0x10` na VTable):**
    *   `(** (code **) (*DAT_1011e790 + 0x10)) (DAT_1011e790, 0, &local_8)`
    *   Obtém valor bruto de tempo/posição (`local_8`).
    *   Retorna `HRESULT` (`0` = Sucesso / `S_OK`).

## 5. Passo a Passo (Lógica Interna)

1.  **Inicialização:** Define `local_8 = -1` (valor sentinela de erro/inválido).
2.  **Validação de Objeto:** Verifica se `DAT_1011e790` é nulo. Se sim, retorna `0` (frame 0 ou erro silencioso).
3.  **Chamada COM:** Invoca método no offset `0x10` da vtable do objeto, passando `0` e endereço de `local_8`.
4.  **Verificação de Sucesso (HRESULT):**
    *   **Se Falhou (`iVar1 != 0`):**
        *   Define erro global `DAT_100feaf4 = 0x11`.
        *   Retorna `-1` (erro crítico).
    *   **Se Sucesso (`iVar1 == 0`):**
        *   **Validação Mínima:** Se `local_8 < 0`, retorna `0`.
        *   **Validação Máxima:** Se `local_8 >= DAT_1011e788`, retorna `0` (clamping para 0 ou fim de animação).
        *   **Validação Divisor:** Se `DAT_1011e784 == 0`, retorna `0` (evita divisão por zero).
        *   **Cálculo Final:** Retorna `local_8 / DAT_1011e784` (divisão inteira).

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Globals (Endereços originais mantidos para referência)
extern void** g_pAnimationController;      // DAT_1011e790
extern int    g_nMaxFrameLimit;            // DAT_1011e788
extern int    g_nFrameDivisor;             // DAT_1011e784 (TicksPerFrame ou similar)
extern int    g_nEngineErrorCode;          // DAT_100feaf4

// Typedef para o método virtual no offset 0x10
// Inferência: GetRawPosition(int trackIndex, int* outRawValue)
typedef HRESULT (__stdcall *GetRawPos_t)(void* thisPtr, int trackIndex, int* outRawValue);

int GetCurrentFrameIndex(void)
{
    int rawValue = -1; // local_8

    // 1. Verifica se o controlador de animação existe
    if (g_pAnimationController == NULL) {
        return 0; // Sem animação ativa, assume frame 0
    }

    // 2. Chama método virtual [VTable + 0x10] para obter posição bruta (tempo/ticks)
    //    Passando 0 como índice de track/flag.
    GetRawPos_t pfnGetRawPos = (GetRawPos_t)g_pAnimationController[0x10 / sizeof(void*)];
    HRESULT hr = pfnGetRawPos(g_pAnimationController, 0, &rawValue);

    // 3. Tratamento de erro da chamada COM
    if (hr != S_OK) { // 0 == S_OK
        g_nEngineErrorCode = 0x11; // Código de erro específico: Falha ao ler tempo da animação
        return -1; // Indica falha crítica
    }

    // 4. Validações de sanidade no valor bruto retornado
    if (rawValue < 0) {
        return 0; // Valor inválido/negativo -> Frame 0
    }

    if (rawValue >= g_nMaxFrameLimit) {
        return 0; // Excedeu limite máximo (fim da animação ou loop) -> Frame 0
    }

    // 5. Conversão de Unidade Bruta -> Índice de Frame
    if (g_nFrameDivisor == 0) {
        return 0; // Prevenção de divisão por zero (taxa inválida)
    }

    // Retorna índice do frame atual (divisão inteira)
    return rawValue / g_nFrameDivisor;
}
```