# Relatório de Análise de Função Descompilada

## 1. Identificação
- **Nome Provável**: `Entity_UpdatePlayback` ou `Entity_HandleStream`
- **Motivo**: O código gerencia estados de execução, lida com flags de status e interage com um objeto de fluxo (`stream`) provavelmente relacionado ao sistema de mídia/áudio do Blitz3D.

## 2. Parâmetros
- `param_1` (int): **Ponteiro para a Entidade/Objeto** (`This`). Estrutura principal contendo estado do jogo.
- `param_2` (byte): **Comando de Controle**. Determina a ação (0 = Atualização automática/Loop, Outros = Comando manual/play).

## 3. Globais e Estruturas (Offsets Inferidos)
- **Estrutura da Entidade (`param_1`)**:
    - `+0x3c`: **Flags de Estado 1** (uint). Contém flags de animação/play (bits 0x10, 0x100).
    - `+0x3d`: **Flags de Estado 2** (byte). Bit 0 controla estado ativo/inativo.
    - `+0x40`: **Modo/Config** (uint). Bits 1-2 usados para lógica de modo.
    - `+0x42`: **Flags de Callback** (byte). Bit 4 (0x10) dispara rotina de atualização ou erro.
    - `+0x5c`: **Ponteiro de Dados Internos**. Verificado para validar existência do objeto.
    - `+0xc4`: **Ponteiro para Interface/Stream** (`piVar1`). Objeto de controle de fluxo.
- **Objeto Stream (`piVar1`)**:
    - `+0x24`: Ponteiro de Função (Método `SetSource` ou `Queue`).
    - `+0x30`: Ponteiro de Função (Método `Process` ou `Play`).
    - `+0x48`: Ponteiro de Função (Método `Reset` ou `Release`).
- **Objeto em `+0x5c`**:
    - `+0x124`: Flags de atributos do stream (ex: Loop, Pause).
- **Variáveis Globais**:
    - `DAT_1011d6cc`: Contador ou Tempo global (comparado com 6).
    - `DAT_101337d8`: **Variável de Erro Global**. Define códigos de erro (0xC, 0xE).
    - `DAT_10138b94`: Condição de sistema (ex: Fullscreen).

## 4. Passo a Passo da Execução
1.  **Validação Inicial**:
    - Obtém o ponteiro da interface de stream (`+0xc4`).
    - Verifica se o stream existe e se o identificador interno (`+0x5c`) é válido.
    - Se inválido: Define Erro Global `0xE` e retorna falha (0).

2.  **Ramificação de Controle**:
    - **Se `param_2 == 0` (Modo Atualização Automática)**:
        - Verifica se flags de animação estão ativas (`0x10` e `0x100`). Se não, pula.
        - Calcula parâmetros de índice (`bVar3`) baseados em flags complexas do stream e tempo global.
        - Chama método `Process` (`+0x30`) do stream.
        - Se houver erro no retorno, classifica o código de erro (Erros de memória/handles detectados pela comparação com grandes negativos).
        - Limpa o bit 0 da flag de estado (`+0x3d`), indicando que não está "tocando" manualmente.
    - **Se `param_2 != 0` (Modo Manual/Comando)**:
        - Chama método `Setup` (`+0x24`) para configurar o parâmetro.
        - Se bem-sucedido, ativa o bit 0 da flag de estado (`+0x3d`).
        - Executa método `Reset/Refresh` (`+0x48`) no stream.

3.  **Finalização**:
    - Verifica flag de callback (`+0x42` & `0x10`). Se ativa, chama `FUN_100cd175` (provavelmente tratamento de evento ou limpeza de erro).
    - Retorna sucesso (1).

## 5. Chamadas Importantes
- `(*(code **)(*piVar1 + 0x30))`: **Stream_Process**. Executa a lógica do stream.
- `(*(code **)(*piVar1 + 0x24))`: **Stream_SetData**. Configura dados para o stream.
- `(*(code **)(... + 0x48))`: **Stream_Reset**. Atualiza estado interno.
- `FUN_100cd175`: Função auxiliar de callback ou atualização de estado da entidade.

## 6. Pseudocódigo Limpo

```c
bool Entity_HandleStream(Entity* this, byte command) {
    StreamInterface* stream = this->ptr_stream; // +0xc4
    bool success = true;

    // 1. Validação de existência
    if (stream == NULL || this->internal_data == NULL) {
        GlobalErrorCode = 0xE; // ERR_OBJECT_MISSING
        return false;
    }

    if (command == 0) {
        // ---- Loop de Atualização ----
        // Verifica flags de animação ativa
        if ((this->flags_state & 0x10) && (this->flags_state & 0x100)) {
            
            byte play_mode = 0;
            // Lógica complexa de definição de índice/modo
            if (GlobalTime > 6) {
                uint stream_attr = this->internal_data->attr_flags; // +0x124
                if ((stream_attr & 0x4000) == 0) {
                    // Lógica de prioridade ou fullscreen
                    play_mode = (stream_attr & 0x80000) ? 4 : 2 + (IsFullscreen ? 2 : 0);
                }
            }

            // Executa o stream
            int result = stream->Process(stream, 0, 0, (this->config & 6) != 0 | play_mode);

            if (result != 0) {
                // Tratamento de erros específicos de runtime
                if (result != MEM_ERROR_1 && result != MEM_ERROR_2 && ... ) {
                    GlobalErrorCode = 0xE; // Erro genérico
                } else {
                    GlobalErrorCode = 0xC; // Erro de memória/alocação
                }
                success = false;
            }
        }
        // Limpa flag "Manual Play"
        this->status_byte &= ~1; 

    } else {
        // ---- Comando Manual ----
        // Tenta enfileirar/comandar
        int result = stream->SetSource(stream, &command);
        
        if (result == 0 && (command & 1)) {
            this->status_byte |= 1; // Marca como ativo
        }
        // Atualiza/Reseta ponteiro interno
        stream->Refresh(stream);
    }

    // Callback de finalização
    if (this->callback_flags & 0x10) {
        Entity_UpdateCallback(this); // FUN_100cd175
    }

    return success;
}
```