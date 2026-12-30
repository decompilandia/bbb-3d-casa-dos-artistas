# Relatório de Análise de Função Decompilada

### 1. Identificação
*   **Nome Provável:** `GetTouchpadInput` ou `UpdateJoystickAxes` (Inferido pelo contexto de Blitz3D e manipulação de dois eixos analógicos).
*   **Endereço:** `0x100d08ba`.
*   **Classe/Contexto:** Principalmente manipulação de estruturas de input do motor Blitz3D (provavelmente acessando `InputDevice` ou `JoyStick`).

### 2. Parâmetros
*   `param_1` (uint): **Handle/Identificador do dispositivo**. Se for 0, a função aborta com erro.
*   `param_2` (float*): **Ponteiro para Eixo X** (saída). Armazena o valor horizontal normalizado.
*   `param_3` (float*): **Ponteiro para Eixo Y** (saída). Armazena o valor vertical normalizado.

### 3. Passo a Passo da Execução
1.  **Validação Inicial**: Verifica se o handle do dispositivo (`param_1`) é nulo. Se for, define um código de erro global (`0xE` - *Invalid Device Handle*) e retorna 0.
2.  **Verificação de Estado**: Verifica uma flag global (`PTR_DAT_1011b8c4[8]` bit 3). Determina se o dispositivo está ativo ou em modo simulado.
3.  **Fallback (Modo Inativo)**: Se inativo, chama uma função auxiliar `FUN_100d0309` para simular dados ou obter valores padrão.
4.  **Captura de Dados (Modo Ativo)**:
    *   Acessa a estrutura do dispositivo em `PTR_DAT_1011b8c4 + 0x30`.
    *   Calcula um índice `iVar4` baseado em um contador de tempo/tick (`offset 0x28`) para ler um buffer circular de inputs.
    *   Lê valores brutos de `param_1 + 0x94` (ponteiro para buffer de dados). O cálculo `+ iVar4 * 8` sugere uma estrutura de 8 bytes por amostra (X e Y).
    *   Armazena os valores brutos nos ponteiros de saída.
5.  **Normalização**:
    *   Aplica um fator de escala global (`_DAT_10100554`).
    *   Clampeia (limita) os valores resultantes entre um mínimo (`_DAT_10100498`) e máximo (`_DAT_101004b8`). A lógica sugere que se o valor estiver abaixo do mínimo, vira 0.0; se acima do máximo, vira 1.0.

### 4. Globais e Estruturas (Offsets)
*   **`PTR_DAT_1011b8c4`**: Ponteiro global para a estrutura principal do gerenciador de input.
    *   `+0x08`: Flags de estado (ex: `DEVICE_ACTIVE`).
    *   `+0x30`: Ponteiro para sub-estrutura de dados do dispositivo.
    *   `+0x40` / `+0x48`: Variáveis de configuração de buffer (tamanho total/tamanho do slice).
*   **`param_1 + 0x94`**: Ponteiro para o array de dados brutos do joystick/eixo dentro da estrutura do dispositivo.
*   **Offset de leitura**: `+0x00` (Eixo X) e `+0x04` (Eixo Y) dentro da estrutura de 8 bytes no buffer.
*   **Constantes**:
    *   `_DAT_10100554`: Fator de escala (ex: `1/65535.0` ou similar para normalizar int para float).
    *   `_DAT_10100498`: Limite inferior (Deadzone).
    *   `_DAT_101004b8`: Limite superior.
    *   `0xE` (em `DAT_101337d8`): Código de erro do sistema Blitz.

### 5. Chamadas Importantes
*   `FUN_100d0309`: Chamada inferida como *Fallback de Input* ou *GetVirtualInput*, usada quando o dispositivo físico não está disponível ou ativo.

### 6. Pseudocódigo Limpo
```c
int GetTouchpadInput(uint device_handle, float* out_x, float* out_y) {
    // Constantes Globais inferidas
    struct DeviceManager* mgr = GlobalInputManager; // PTR_DAT_1011b8c4
    const float SCALE_FACTOR = GlobalScaleFactor;   // _DAT_10100554
    const float DEADZONE_MIN = GlobalDeadzoneMin;   // _DAT_10100498
    const float DEADZONE_MAX = GlobalDeadzoneMax;   // _DAT_101004b8

    // 1. Validação
    if (device_handle == 0) {
        LastErrorCode = 14; // ERR_DEVICE_NOT_FOUND
        return 0;
    }

    // 2. Verifica se o dispositivo está ativo
    if ((mgr->flags & DEVICE_ACTIVE) == 0) {
        // Modo simulação/fallback
        FUN_100d0309(device_handle, &raw_x, &raw_y);
        if (out_x) *out_x = (float)raw_x;
        if (out_y) *out_y = (float)raw_y;
    } 
    else {
        // 3. Leitura de buffer circular
        int tick_counter = mgr->data->counter + 1;
        // Lógica de rotação do buffer
        if (mgr->buffer_size / mgr->slice_size <= tick_counter) {
            tick_counter = 0;
        }

        // Lê dados brutos da estrutura do dispositivo
        DataBuffer* buffer = (DataBuffer*)device_handle->buffer_ptr; // +0x94
        uint raw_x_val = buffer[tick_counter].x; // offset 0
        uint raw_y_val = buffer[tick_counter].y; // offset 4

        if (out_x) *out_x = (float)raw_x_val;
        if (out_y) *out_y = (float)raw_y_val;
    }

    // 4. Normalização e Clamping (Eixo X)
    if (out_x) {
        float val = *out_x * SCALE_FACTOR;
        *out_x = val;
        
        if (val >= DEADZONE_MIN) {
            if (val > DEADZONE_MAX) *out_x = 1.0; // Limita a 1.0
        } else {
            *out_x = 0.0; // Deadzone handling
        }
    }

    // 5. Normalização e Clamping (Eixo Y)
    if (out_y) {
        float val = *out_y * SCALE_FACTOR;
        *out_y = val;

        if (val >= DEADZONE_MIN) {
            if (val > DEADZONE_MAX) *out_y = 1.0;
        } else {
            *out_y = 0.0;
        }
    }

    return 1; // Sucesso
}
```

*(Nota: Inferências baseadas em padrões comuns de motores gráficos da era Blitz3D, como tratamento de deadzone e buffers de input circulares).*