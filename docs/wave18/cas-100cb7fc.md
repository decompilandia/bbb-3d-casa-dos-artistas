# Relatório de Análise de Função Descompilada (Blitz3D/FMOD)

## 1. Identificação
*   **Nome provável da função:** `SoundBuffer_Initialize` ou `CreateSampleBuffers` (Inferência baseada na alocação e preenchimento de buffers de áudio).
*   **Endereço:** `0x100CB7FC`.
*   **Retorno:** `uint` (Booleano подразумеваемый: 1 para sucesso, 0 para falha).

## 2. Parâmetros e Variáveis
*   **`param_1` (int):** Ponteiro para uma estrutura de objeto de som/amostra (provavelmente `struct Sample` ou `struct Sound`).
*   **Locais:**
    *   `iVar5`: Tamanho calculado do buffer de áudio.
    *   `iVar3`: Ponteiro/HANDLE do buffer alocado.
    *   `local_8`: Deslocamento (offset) iterativo dentro do buffer.

## 3. Estruturas de Dados e Offsets (Inferência)
A estrutura apontada por `param_1` parece conter:
*   **`+0x10C` (int):** Tamanho base da amostra (ex: `SampleLength`).
*   **`+0x124` (uint):** Flags de formato/qualidade.
*   **`+0x168` (int/ptr):** Ponteiro ou HANDLE para o buffer de memória alocado.

## 4. Passo a Passo da Execução
1.  **Leitura do Tamanho Base:** Lê o tamanho base do offset `0x10C`.
2.  **Cálculo de Multiplicadores (Flags):**
    *   Verifica o bit 4 (`0x10`) das flags. Se ativo, dobra o tamanho (provável inferência: **Som Estéreo**).
    *   Verifica o bit 6 (`0x40`) das flags. Se ativo, dobra o tamanho novamente (provável inferência: **16-bit** depth).
3.  **Alocação de Memória:** Chama `FUN_100d25e1` para alocar memória contígua com tamanho calculado. O ponteiro resultante é armazenado em `+0x168`.
4.  **Verificação de Falha:** Se a alocação falhar (`0`), define um erro global (`DAT_101337d8 = 12`) e retorna `0`.
5.  **Preenchimento de Estruturas (Loop):** Se a alocação foi bem-sucedida, entra em um loop `do-while` que preenche um array global de estruturas em `DAT_10137b2c`.
    *   O limite do loop é fixo (`0x10137b50`), sugerindo um pool estático de buffers (provavelmente 2 buffers, já que o passo do ponteiro `piVar6` é grande e o limite é próximo).
    *   Preenche metadados essenciais: offset do buffer, tamanho, flags padrão.
    *   Chama uma função registrada em `DAT_10100350` (inferido como `CreateBuffer` ou `InitializeDriverBuffer`). Se falhar, retorna erro `5`.
6.  **Retorno:** Retorna `1` (sucesso) se todos os buffers foram configurados.

## 5. Chamadas Importantes
*   **`FUN_100d25e1(0, size, source_file, line)`:** Wrapper de alocação de memória (como `malloc` ou `GlobalAlloc`). Inclui depuração de arquivo fonte (`s_F__dev_fmod...`).
*   **`(*DAT_10100350)(...)`:** Ponteiro de função (Callback). Suspeita-se ser a função de criação de buffer específica do driver de áudio (ex: `DSound_CreateSoundBuffer`).
*   **Variáveis Globais:**
    *   `DAT_101337d8`: Variável global de código de erro (Error Code).
    *   `DAT_10137b2c`: Array global de estruturas de buffer de som.

## 6. Pseudocódigo Limpo

```c
int CriarBuffersDeSom(SoundObject *som) {
    int tamanho = som->tamanho_base; // offset 0x10C
    void* ptr_buffer;

    // Inferência: Ajuste de tamanho por qualidade
    if (som->flags & FLAG_STEREO) {     // 0x10
        tamanho *= 2;
    }
    if (som->flags & FLAG_16BIT) {      // 0x40
        tamanho *= 2;
    }

    // Aloca memória contígua para o som
    ptr_buffer = AlocarMemoria(0, tamanho, "src/output...", 0x1C8);
    som->ptr_dados = ptr_buffer; // offset 0x168

    if (ptr_buffer == NULL) {
        GlobalErrorCode = ERR_MEMORIA_INSUFICIENTE; // 12
        return 0;
    }

    // Configura buffers estáticos (Ex: Buffer primário/secundário)
    // Inferência: Pool de buffers global em DAT_10137b2c
    BufferDescriptor* desc = &GlobalBufferPool;
    int offset_atual = 0;
    int buffer_id = 0;

    do {
        // Preenche estrutura do buffer
        desc->offset_dados = som->ptr_dados + offset_atual;
        desc->tamanho = tamanho; // Nota: pseudocódigo simplifica registradores
        desc->flags = 0xC;
        
        // Chama criação específica do driver (DSound, etc)
        uint resultado = Driver_CreateBuffer(desc);
        
        if (resultado != 0) {
            GlobalErrorCode = ERR_FALHA_DRIVER; // 5
            return 0;
        }

        buffer_id++;
        offset_atual += tamanho;
        desc++; // Avança para próxima estrutura no array
        
        // Limite hardcoded do array de buffers
    } while ((int)desc < 0x10137b50);

    return 1; // Sucesso
}
```