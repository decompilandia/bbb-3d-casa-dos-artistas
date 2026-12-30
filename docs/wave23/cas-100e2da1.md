# Relatório de Análise de Função Descompilada

## 1. Identificação
*   **Nome Provável:** `Sound_UpdateInstance` ou `Audio_UpdateVoice`
    *   *Inferência:* A função manipula estados de reprodução (play/pause/stop), controla volume/pitch (escala logarítmica) e limpa handles. O padrão de offsets corresponde a uma estrutura de "Som" ou "Canal" em motores de mídia (como BASS ou FMOD wrappers).
*   **Endereço:** `0x100e2da1`
*   **Convenção:** `__cdecl` (inferido pelo uso de variáveis locais e parâmetros na pilha).

## 2. Parâmetros
*   `param_1` (`int`): **Ponteiro da Entidade/Instância**.
    *   Estrutura complexa com offsets `0x10` a `0x90`. Provavelmente um objeto `TSound` ou `TChannel`.
*   `param_2` (`undefined4`): **Parâmetro de Callback/Handle**.
    *   Passado externamente para funções de configuração.
*   `param_3` (`int`): **Ponteiro do Contexto Global**.
    *   Contém configurações e contadores globais (`0x5fc`, `0x600`, `0x5c8`).

## 3. Estruturas e Offsets (Inferidos)

### Estrutura da Instância (`param_1` - `TSoundInstance`)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x10` | `int*` | `internal_handle` | Ponteiro para o objeto interno do motor de áudio. |
| `0x18` | `int` | `current_state` | Armazena o resultado de `FUN_100c4e35`. |
| `0x20` | `byte` | `flags` | Flags de estado (1: Ativo/Volume, 2: ?, 4: ?, 8: Update, 32: Stop). |
| `0x24` | `int` | `volume_base` | Componente base do volume. |
| `0x28` | `int` | `pitch_offset` | Componente de ajuste de pitch (somado a algo?). |
| `0x30` | `int` | `volume_offset` | Componente extra ao volume? |
| `0x34` | `int` | `pitch_base` | Componente base do pitch. |

### Contexto Global (`param_3`)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x5fc` | `int` | `master_timer` | Contador de tempo global. |
| `0x600` | `int` | `play_limit` | Limite para iniciar nova reprodução. |
| `0x5c8` | `byte` | `audio_config_flags` | Flag `& 1` indica modo de processamento diferenciado. |

## 4. Passo a Passo
1.  **Obtenção do Handle:** Acessa `param_1->0x10`. Se válido, pega o ponteiro interno em `offset 0x10`.
2.  **Verificação de Atividade:** Verifica se a soma dos componentes em `0x34` e `0x24` é zero. Se sim, desabilita o bit 0 da flag de estado (`0x20`), indicando inatividade.
3.  **Lógica de Início (`Start Logic`):**
    *   Verifica se o contador de tempo/limite permite reprodução.
    *   Compara tempo global (`param_3 + 0x5fc`) com tempo atual (`FUN_100c3b37`).
    *   Se permitido, marca a flag `0x20` (movimenta para estado ativo/início).
4.  **Processamento de Flags (Bitmask em `0x20`):**
    *   **Bit 8 (Atualização):** Chama `FUN_100c4e35` (provável `Channel_SetConfig`) e salva resultado.
    *   **Bit 2 (Ação A):** Realiza operação com `FUN_100c514a` (envolve conversão float para int `__ftol`).
    *   **Bit 4 (Ação B):** Realiza operação com `FUN_100c5311`.
    *   **Bit 1 (Volume/Pitch - *Principal*):**
        *   Calcula um valor baseado em `0x34 + 0x24`.
        *   Aplica fórmula matemática:
            *   Se `global_flag` (0x5c8) for 0: Usa divisão fixa `0xDA7600 / valor` (escala logarítmica aproximada para volume/Hz).
            *   Se `global_flag` for 1: Usa função complexa com banco de dados((_DAT_10101ad8), ajustando por fator `(_DAT_10103b00 - valor) * _DAT_10103afc`.
        *   Verifica flag em `internal_handle + 0x90` (se igual a 2, inverte o sinal do resultado).
        *   Aplica o valor calculado via `FUN_100c4f6b` (provável `SetFrequency` ou `SetVolume`).
    *   **Bit 32 (Stop):** Chama `FUN_100c4ec0` (provável `Stop`). Limpa o handle interno em `0x34`.

## 5. Chamadas Importantes
*   `FUN_100c3b37()`: Provável `Time_GetTicks` ou `System_GetTick`.
*   `__ftol()`: Função de runtime C para converter ponto flutuante em inteiro (usada em cálculos de áudio).
*   `FUN_100c4e35()`: Provável `Channel_Update` ou ` IDirectSoundBuffer_SetCurrentPosition`.
*   `FUN_100c4ec0()`: Provável `Channel_Stop`.
*   `FUN_100c4f6b()`: Provável `Channel_SetFrequency` (devido à escala de 14MHz/valor).

## 6. Pseudocódigo Limpo

```c
void Sound_UpdateInstance(TSoundInstance* instance, DWORD callback_param, GlobalContext* ctx) {
    int* internal_ptr;
    int handle = -1;
    int calc_value;
    int flags;

    internal_ptr = (int*)instance->internal_ptr; // offset 0x10
    
    // Obtém handle do motor de áudio se existir
    if (*internal_ptr != 0) {
        handle = *(int*)(*internal_ptr + 0x10);
    }

    // Desativa se soma de componentes for zero
    if ((instance->pitch_base + instance->volume_base) == 0) {
        instance->flags &= ~FLAG_ACTIVE; // Bit 0
    }

    // Lógica de início condicional
    if ((instance->volume_offset + instance->pitch_offset < ctx->play_limit) &&
        (GetTime() > ctx->master_timer)) {
        instance->flags = FLAG_START; // 0x20
    }

    flags = instance->flags;

    // Bit 8: Atualização/Config
    if (flags & FLAG_UPDATE) {
        handle = Audio_SetConfig(*(int*)(*internal_ptr + 0x10), callback_param);
        instance->last_state = handle; // offset 0x18
    }

    // Bit 2: Ação Desconhecida (Ajuste de atributo?)
    if (flags & FLAG_ACTION_A) {
        Audio_AdjustParamA(handle, __ftol());
    }

    // Bit 4: Ação Desconhecida
    if (flags & FLAG_ACTION_B) {
        Audio_AdjustParamB();
    }

    // Bit 1: Ajuste de Frequência/Volume Principal
    if (flags & FLAG_ACTIVE) {
        calc_value = instance->pitch_base + instance->volume_base;
        if (calc_value < 1) calc_value = 1;

        // Cálculo de escala (Linear vs Curva customizada)
        if (!(ctx->config_flags & FLAG_ADVANCED_MATH)) {
            // Escala fixa (provável Hz): ~14.3MHz / divisor
            calc_value = 0xDA7600 / calc_value;
        } else {
            // Cálculo por curva/dataset
            Audio_ApplyCurve(DataTable, (DataTarget - (float)calc_value) * DataFactor);
            calc_value = __ftol();
        }

        // Inversão de fase/direção baseada em propriedade do canal
        if (*(int*)(*internal_ptr + 0x90) == 2) {
            calc_value = -calc_value;
        }

        Audio_SetParameter(handle, calc_value);
    }

    // Bit 32: Stop
    if (flags & FLAG_STOP) {
        Audio_Stop(handle);
        *(int*)(*internal_ptr + 0x34) = 0; // Limpa referência interna
    }
}
```