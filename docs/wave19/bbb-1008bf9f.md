# Relatório de Análise: Função de Gerenciamento de Áudio (Blitz3D/FMOD)

### 1. Nome Provável
**Inferência:** `CreateAudioStream` ou `InitializeSoundChannel`
**Justificativa:** A função aloca/configura uma estrutura de dados complexa (provavelmente um objeto "Channel" ou "Sound"), associa-a a um sample de streaming e inicializa dezenas de campos de estado (flags, contadores, ponteiros).

### 2. Parâmetros (Inferidos)
*   `param_1` (int): **Ponteiro para a estrutura do objeto** (Channel/Instância de Som). Se NULL, uma nova estrutura é alocada internamente.
*   `param_2` (undefined4): **Handle ou ID do som** (Sound ID). Armazenado em `+0x38`.
*   `param_3` (int): **Taxa de Amostragem** (Sample Rate). Valor padrão passado é 44100. Sofre ajustes baseados em flags.
*   `param_4` (uint): **Flags de Formato/Modo** (ex: Canais, Bits, Modo de Loop). Valor padrão usa bits como `0x4000`.
*   `param_5` (int): **Tamanho do Buffer** (em bytes ou blocos). Mínimo forçado para 1.
*   `param_6` (undefined4): **Callback ou Param Genérico**. Armazenado em `+0x78`.

### 3. Passo a Passo
1.  **Verificação de Thread/Contexto:** Verifica se a execução está no thread principal (offset `0x1c` de `PTR_DAT_100e885c`). Se não, limpa uma flag global (`DAT_100feaf4`).
2.  **Alocação Condicional:** Se `param_1` (o objeto alvo) é nulo, chama uma função de alocação (`FUN_10091c33`) para criar o objeto.
3.  **Validação de Buffer:** Garante que o tamanho do buffer (`param_5`) seja pelo menos 1.
4.  **Ajuste de formato:**
    *   Seta o bit `0x4000` nas flags.
    *   Aplica divisões na taxa de amostragem (`param_3`) dependendo das flags (bits `0x10`, `0x40`, `0x800000`). Isso sugere ajustes de qualidade ou downmixing (ex: estéreo para mono, 16-bit para 8-bit).
5.  **Criação do Recurso de Áudio:** Chama `FUN_1008ab90` (provavelmente `FSOUND_Sample_Alloc` ou similar) com os parâmetros calculados.
6.  **Falha:** Se a criação falhar, retorna 0 (objeto nulo).
7.  **Inicialização da Estrutura:**
    *   Define um nome interno ("Streamer_Sample").
    *   Reseta campos de controle (vol, flags, playback position).
    *   Configura defaults (ex: volume `0xFF`).
    *   Inicializa listas ligadas (circular) nos offsets `+0x00` e `+0x08`.
    *   Zera dezenas de campos de estado (contadores, flags booleanas).
8.  **Finalização:** Retorna o ponteiro do objeto (`param_1`).

### 4. Globais e Estruturas (Offsets Detectados)
A estrutura principal manipulada parece ter aproximadamente **0x1C8 bytes (456 bytes)**.

**Estrutura Inferida (Channel/Stream):**
*   `+0x00` a `+0x0C`: Ponteiros de lista ligada (prev/next).
*   `+0x10`: Ponteiro para o Sample/Handle interno (retorno de `FUN_1008ab90`).
*   `+0x38`: ID do Som/Handle original (`param_2`).
*   `+0x64` (100): Flags de modo (`param_4`).
*   `+0x68`, `+0x6C`, `+0xA4`: Handles ou índices inválidos (-1).
*   `+0x78`: Parâmetro genérico/callback (`param_6`).
*   `+0x98`: Dados temporários/rádio (tamanho * 2).
*   `+0x1B4` a `+0x1C6`: Campos de status e flags booleanas.

**Globais:**
*   `PTR_DAT_100e885c`: Ponteiro para a classe/estrutura principal do motor de áudio (Global Manager).
    *   `+0x1c`: ID do Thread principal.
    *   `+0x3c`: Dados para cálculo de offset (loop?).
*   `DAT_100e8920`: Constante de tamanho de bloco (provavelmente 256 ou similar).

### 5. Chamadas Importantes
*   `FUN_10091c33`: **MemoryAlloc** (Aloca estrutura de objeto).
*   `FUN_1008f084`: **GetCurrentThreadId** (Verificação de segurança).
*   `FUN_1008ab90`: **CreateSampleBuffer** (Wrapper para FMOD `FSOUND_Sample_Alloc`). Argumentos: (-2, taxa*2, flags, tamanho, ...).
*   `FUN_10076d50`: **SetSampleName** (Define nome de debug "Streamer_Sample").
*   `FUN_1008b299`: **SetLoopRange** (Configura loop de -1 até tamanho-1).

### 6. Pseudocódigo Limpo
```c
int CreateAudioStream(int pObject, int soundID, int sampleRate, uint modeFlags, int bufferSize, int userParam) {
    uint adjustedRate = sampleRate;
    int sampleHandle;

    // Verificação de Thread Principal
    if (*(int *)(AudioManager + 0x1c) != GetCurrentThreadId()) {
        GlobalFlag = 0;
    }

    // Alocação do objeto se inexistente
    if (pObject == NULL) {
        pObject = AllocObject(0, sizeof(AudioObject), "C:/dev/.../fsound_str.c", 0x42c);
        if (pObject == NULL) return NULL;
    }

    // Garantia de buffer mínimo
    if (bufferSize < 1) bufferSize = 1;

    // Ajuste de Flags
    modeFlags |= 0x4000;

    // Ajuste de Sample Rate baseado nas flags de formato
    if ((modeFlags & FLAG_OFF_DECODE) == 0) { // Inferido 0x800000
        if ((modeFlags & FLAG_HALF_RATE) != 0) { // Inferido 0x10
            adjustedRate >>= 1;
        }
    } else {
        adjustedRate = (adjustedRate * 28) / 16;
    }

    if ((modeFlags & FLAG_FORCE_MONO) != 0) { // Inferido 0x40
        adjustedRate >>= 1;
    }

    // Criação do Sample Interno
    sampleHandle = CreateSampleBuffer(-2, adjustedRate * 2, modeFlags, bufferSize, 255, 
                                      (modeFlags & FLAG_FORCE_MONO) ? 0 : 128, 255);

    if (sampleHandle == 0) return 0;

    // Configuração Inicial
    SetSampleName(sampleHandle, "Streamer_Sample");
    *(sampleHandle + 0x142) = 0;
    *(sampleHandle + 0x138) = 0xFF; // Volume inicial
    *(sampleHandle + 0x13c) = (*(sampleHandle + 0x13c) & 0xFFFFFFFA) | 2; // Status flags
    *(sampleHandle + 0x144) = bufferSize;
    SetLoopPoints(sampleHandle, 0, *(sampleHandle + 0x10c) - 1);

    // Inicialização do Objeto Principal
    *(pObject + 0x68) = -1;
    *(pObject + 0x6C) = -1;
    *(pObject + 0xA4) = -1;
    *(pObject + 0x38) = soundID;
    *(pObject + 100)  = modeFlags;
    *(pObject + 0x10) = sampleHandle;
    
    // Zera dezenas de campos de estado
    memset(pObject + 0x1B4, 0, ...); 

    // Preenche lista ligada circular
    pObject->prev = pObject;
    pObject->next = pObject + 8;
    (pObject + 8)->prev = pObject + 8;
    
    return pObject;
}
```