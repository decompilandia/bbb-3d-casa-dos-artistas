# Relatório de Análise de Função Descompilada

### 1. Identificação
*   **Nome Provável:** `Audio_StreamUpdate` ou `Audio_HandleBuffering`
*   **Motivo:** O código manipula ponteiros de função virtuais, offsets típicos de estruturas de som (buffers, posições) e realiza aritmética de ponteiros reminiscente de manipulação de blocos de memória de streaming de áudio.

### 2. Parâmetros
*   `param_1` (int): **Ponteiro para o Objeto de Áudio/Player**. Contém o estado do player (em `0x9fc` aponta para o buffer, `0x5ab` flag de status).
*   `param_2` (int): **Modo de Operação**.
    *   `0`: Modo de Leitura/Processamento (Load Buffer).
    *   `!= 0`: Modo de Escrita/Atualização (Play/Stop/Callback).

### 3. Globais e Estruturas Inferidas
*   **Globais:**
    *   `DAT_1010b570`: **Interface de Som (SoundInterface)**. Tabela de funções virtuais (vtable) para o sistema de áudio.
    *   `DAT_1010b574`: **Flag do Sistema de Som**. Indica se o sistema foi inicializado.
    *   `DAT_100feaf4`: **ErrorCode** ou **Estado Global**. Define status de erro (0xB parece ser erro de "Objeto Nulo", 2 parece ser erro de "Sistema Desligado").
*   **Estrutura `param_1` (AudioPlayer):**
    *   `+0x5ab` (char): Flag `isPlaying` ou `isActive`.
    *   `+0x9fc` (ptr): Ponteiro para a estrutura `AudioStreamBuffer`.
*   **Estrutura `puVar3` (AudioStreamBuffer):**
    *   `+0x00`: Ponteiro para objeto VTable ou Base.
    *   `+0x04` (uint): Posição atual do cursor/Leitura Baixo.
    *   `+0x08` (uint): Posição atual do cursor/Leitura Alto (ou reservado).
    *   `+0x10` (offset 4): Buffer de dados.
    *   `+0x14`: Tamanho ou Metadados.
    *   `+0x18`: (Não diretamente acessado, mas implícito gaps).
    *   `+0x24`: Offset/Acumulador de tempo ou posição.

### 4. Passo a Passo da Execução
1.  **Verificação de Sistema:** Checa se o sistema de som global (`DAT_1010b574`) está ativo. Se não, define erro 2 e retorna.
2.  **Verificação de Buffer:** Obtém o ponteiro do buffer interno (`puVar3`). Se nulo, define erro 0xB (Erro Crítico) e retorna.
3.  **Verificação de Atividade:** Checa se a flag interna em `param_1 + 0x5ab` indica que o player está ativo.
4.  **Ramificação por Modo (`param_2`):**
    *   **Caso 0 (Leitura/Processamento):**
        *   Chama a função da interface em offset `0x10` (provavelmente `Read` ou `FillBuffer`) para preencher o buffer em `puVar3 + 1`.
        *   Se a leitura for bem sucedida (`iVar6 >= 0`):
            *   Chama função em offset `0x14` do objeto interno para processar o buffer.
            *   Chama função em offset `0x30` para atualizar a posição ou commitar dados.
    *   **Caso != 0 (Atualização/Callback):**
        *   Chama função em `0x14` (Reset ou Stop).
        *   Chama `FUN_10093009` (Função auxiliar de limpeza).
        *   Executa uma rotina complexa de aritmética de ponteiros e inteiros. Atualiza contadores de posição (variáveis `local_c`, `local_8` inferidos).
        *   Realiza soma com "carry" (`CARRY4`) para atualizar um contador de 64 bits da posição do stream.
        *   Chama função em offset `0x54` para atualizar a posição global do stream.
        *   Chama função em offset `0x08` (provavelmente `Release` ou `Unlock`).
        *   Zera o ponteiro do buffer secundário.

### 5. Chamadas Importantes
*   `(**(code **)(*DAT_1010b570 + 0x10))(...)`: Inferida como **`Sound_Read`** ou **`Sound_FillBuffer`**.
*   `(**(code **)(*DAT_1010b570 + 0x30))(...)`: Inferida como **`Sound_CommitBuffer`**.
*   `(**(code **)(*(int *)*puVar3 + 0x54))(...)`: Inferida como **`Stream_SetPosition`**.
*   `FUN_10093029`: Função auxiliar de limpeza ou reset de estado.

### 6. Pseudocódigo Limpo (Inferido)

```c
int Audio_StreamUpdate(AudioPlayer* player, int mode) {
    // Verifica se o sistema de som está inicializado
    if (!GlobalSoundSystemActive) {
        GlobalErrorCode = ERR_SOUND_SYSTEM_OFF;
        return 0;
    }

    AudioStream* stream = player->stream_ptr; // offset 0x9fc

    if (stream == NULL) {
        GlobalErrorCode = ERR_NULL_OBJECT;
        return 0;
    }

    if (player->is_active) { // offset 0x5ab
        if (mode == 0) {
            // MODO: Processamento de Buffer (Leitura)
            int result = SoundInterface_Read(GlobalSoundInterface, stream->base_ptr, 0x1000, 0, 0, &stream->buffer_ptr);
            
            if (result >= 0) {
                // Processa o buffer lido
                AudioObject_Process(stream->buffer_ptr, stream->data_offset);
                // Atualiza estado do buffer
                SoundInterface_Update(GlobalSoundInterface, stream->data_offset, stream->read_pos);
            }
        } else {
            // MODO: Callback de Evento/Audio Out (Escrita)
            SoundInterface_Reset(GlobalSoundInterface, 0, 0, 0, 0);
            Audio_ClearAuxData(player); // FUN_10093029

            uint current_pos, buffer_size;
            SoundInterface_GetPosition(GlobalSoundInterface, &current_pos, &buffer_size);

            // Aritmética de atualização de posição (Stream Position 64-bit)
            stream->position_low += (buffer_size - stream->prev_pos);
            
            uint delta = current_pos - stream->base_pos;
            uint carry = (current_pos < stream->base_pos); // Checagem de underflow
            
            stream->position_high += (delta_word - stream->prev_high) - carry;
            // Cálculo de carry para 64 bits inferido da instrução CARRY4
            // ... (lógica complexa de Pointers Math simplificada)

            // Atualiza posição no objeto principal
            AudioBase_SetPosition(stream->base_ptr, stream->time_offset);
            
            // Libera o buffer processado
            AudioObject_Release(stream->buffer_ptr);
            stream->buffer_ptr = NULL;
        }
        return 1;
    }
    return 0;
}
```