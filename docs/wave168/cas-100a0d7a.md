# Relatório de Análise: `FUN_100a0d7a`

## 1. Informações Gerais
*   **Endereço:** `0x100a0d7a`
*   **Convenção de Chamada:** `__cdecl` (padrão Ghidra x86)
*   **Nome Provável:** `ProcessarEventoEntradaJogador` / `AcumularInputEVerificarCombo` (inferência)
*   **Arquivo/Modulo:** BBB3D / Casa dos Artistas (Blitz3D compiled)

---

## 2. Assinatura e Parâmetros

```c
void FUN_100a0d7a(int ctx_ptr, int event_id, byte *input_state_ptr);
```

| Parâmetro | Tipo | Descrição (inferência) |
| :--- | :--- | :--- |
| `ctx_ptr` | `int` | Ponteiro para estrutura de contexto do jogador/sistema de entrada (base address). |
| `event_id` | `int` | Identificador bruto do evento/tecla (valor absoluto, ex: scancode ou ID interno). |
| `input_state_ptr` | `byte *` | Ponteiro para byte de estado da tecla (0=solto, >0=pressionado). É **zerado** após leitura. |

---

## 3. Estruturas e Globais (Offsets)

### Estrutura de Contexto (`ctx_ptr` / `param_1`)
| Offset | Tipo | Descrição (inferência) |
| :--- | :--- | :--- |
| `+0x10` | `int` | **Base ID** (valor de referência para normalizar `event_id`). |
| `+0x18` | `Entry[?]` | Início de **array de entradas** (tamanho do elemento = 8 bytes). |
| `+0x18 + index*8 + 0` | `int` | **Contador/Acumulador** da entrada (soma dos estados). |
| `+0x18 + index*8 + 4` | `int` | **Flag/Timer/Estado Interno** (setado para `0xF1` a cada processamento). |

> **Cálculo do Índice:** `index = (event_id - ctx->base_id) >> 12` (divisão por 4096). Sugere que `event_id` agrupa blocos de 4096 IDs por entrada.

### Variáveis Globais
| Endereço | Nome (Ghidra) | Tipo | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| `0x10133538` | `DAT_10133538` | `int` | **Contador global de acertos/completude** (incrementado quando acumulador atinge `0xF0`). |
| `0x100a0c61` | `FUN_100a0c61` | `func(void)` | Callback disparado ao atingir **32 acertos** (`0x20`). Recebe `0x10` como argumento (inferência: ID de fase/bônus). |

---

## 4. Passo a Passo (Lógica)

1.  **Calcular Índice da Entrada:**
    *   Subtrai `ctx_ptr[0x10]` (Base ID) de `event_id` (`param_2`).
    *   Desloca 12 bits à direita (`>> 0xc` ≡ `/ 4096`).
    *   Multiplica por 8 (tamanho da struct `Entry`).
    *   Soma ao offset base `0x18` → Obtém ponteiro `piVar1` para a `Entry` correspondente.

2.  **Acumular Estado:**
    *   Lê `*input_state_ptr` (byte), estende para `uint` e soma em `piVar1[0]` (acumulador).

3.  **Consumir Input:**
    *   Zera `*input_state_ptr` (edge detection / single-frame processing).

4.  **Atualizar Flag Interna:**
    *   Define `piVar1[1] = 0xF1` (marcador de "processado neste frame" ou timer resetado).

5.  **Verificar Condição de Sucesso (Threshold):**
    *   Se `piVar1[0] == 0xF0` (240):
        *   Incrementa global `DAT_10133538`.
        *   Se `DAT_10133538 == 0x20` (32):
            *   Chama `FUN_100a0c61(0x10)` (trigger de evento global: fim de fase, combo completo, etc.).

---

## 5. Chamadas Importantes

*   **`FUN_100a0c61(0x10)`**
    *   Endereço: `0x100a0c61`
    *   Contexto: Chamada apenas quando o contador global atinge 32 (`0x20`).
    *   Argumento `0x10` (16 decimal): Provavelmente ID de sequência, nível de bônus ou flag de "missão completa" (inferência).

---

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Estrutura inferida para uma entrada no array do contexto
typedef struct {
    int accumulator;  // Offset 0: Soma dos estados de input (threshold 0xF0)
    int flags;        // Offset 4: Setado para 0xF1 a cada frame processado
} InputEntry;

// Estrutura inferida do Contexto Principal (param_1)
typedef struct {
    // ... outros campos ...
    int base_event_id;        // Offset 0x10
    InputEntry entries[];     // Offset 0x18 (Array dinâmico, stride 8 bytes)
    // ...
} InputContext;

// Global: Contador de "acertos completos" (threshold atingido)
extern int g_combo_success_count; // DAT_10133538

// Callback externo (0x100a0c61)
void TriggerGlobalEvent(int event_id); // FUN_100a0c61

void ProcessarInputJogador(InputContext* ctx, int raw_event_id, uint8_t* key_state_ptr)
{
    // 1. Normaliza ID para índice do array (blocos de 4096 IDs)
    int relative_id = raw_event_id - ctx->base_event_id;
    int index = relative_id >> 12; // Divide por 4096

    // 2. Ponteiro para a entrada específica (stride 8 bytes)
    InputEntry* entry = &ctx->entries[index];

    // 3. Acumula valor do input (geralmente 1 se pressionado)
    entry->accumulator += (uint)*key_state_ptr;

    // 4. Consome o estado da tecla (evita reprocessamento no mesmo frame)
    *key_state_ptr = 0;

    // 5. Marca entrada como ativa/processada neste tick (0xF1 = 241)
    entry->flags = 0xF1;

    // 6. Verifica se atingiu o threshold de "segurar/acumular" (0xF0 = 240)
    if (entry->accumulator == 0xF0)
    {
        // Incrementa contador global de sucessos
        g_combo_success_count++;

        // 7. Verifica condição de vitória/combo final (32 sucessos)
        if (g_combo_success_count == 0x20) // 32
        {
            // Dispara evento global (ex: Fim de Fase, Cutscene, Power-up)
            TriggerGlobalEvent(0x10); 
        }
    }
}
```

---

## 7. Observações Finais
*   **Magic Numbers:** `0xF0` (240) e `0xF1` (241) são adjacentes. `0xF0` é o threshold de acumulação; `0xF1` parece ser uma flag de "ativo/recém-completo" escrita *após* a verificação.
*   **Lógica de Array:** O shift `>> 12` implica que o sistema suporta muitos IDs brutos mapeados para poucas entradas de processamento (ex: teclado + joystick + rede mapeados para ~N slots lógicos).
*   **Side Effects:** A função modifica estado global (`g_combo_success_count`) e o ponteiro de estado da tecla (`key_state_ptr`), além da estrutura de contexto. Não é pura.