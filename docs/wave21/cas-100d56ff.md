# Relatório de Análise de Função Descompilada

## 1. Identificação
*   **Nome Provável da Função:** `CD_OpenDevice` ou `CD_InitDrive`
*   **Descrição Geral:** Função de inicialização de dispositivo de mídia óptica (CD/DVD). Gerencia o acesso ao hardware via interface ASPI/NTSCSI, configura a unidade, analisa argumentos de string e trata erros de acesso, exibindo mensagens via sistema de logging da engine.

## 2. Parâmetros
*   `_param_1`: (Desconhecido) Possivelmente handle ou flag não utilizado diretamente.
*   `param_2` (char*): **String de configuração do dispositivo**. Contém a letra da unidade e modificadores (ex: `E:*`, `D:?`, `F:!`).
*   `param_3` (uint*): **Ponteiro para flags de estado**. Modificado para definir configurações de inicialização (mask `0xFFFFFF57` | `0x150`).
*   `param_4` (undefined4*): **Ponteiro para taxa de amostragem**. Definido fixamente para `44100` Hz (`0xAC44`).
*   `param_5`, `param_9` (undefined4*): Ponteiros de estado/inicialização. Zerados no início.
*   `param_7`, `param_8` (int*): Ponteiros para estrutura de dados. `param_7` recebe o ponteiro da estrutura alocada; `param_8` recebe o tamanho calculado.
*   `param_10`, `param_11`: Parecem ser parâmetros para funções de log (`param_11` muito provavelmente é o buffer de log global).
*   `unaff_EBX`: Registrador não inicializado usado como flags de controle (inferência de otimização do compilador).

## 3. Estruturas e Offsets (Inferidos)
A função aloca uma estrutura interna (provavelmente `struct CDDevice`) e a manipula frequentemente através de `iVar4`:
*   **Offset `+0x11`**: Flag de modo (Bool). Se `1`, força execução? Modificado por `!`.
*   **Offset `+0x39`**: Flag de interface (Bool). Se `0`, usa interface padrão? Modificado por `j/J`.
*   **Offset `+0x3C`**: Fator de multiplicação de tamanho/blocos.
*   **Offset `+0x64` (100)**: Contador de pistas ou status. Se `0`, indica "Sem pistas de áudio".
*   **Offset `+0x458`**: Ponteiro ou dado relacionado a NTSCSI.
*   **Offset `+0x460`**: Ponteiro ou dado relacionado a ASPI.
*   **Offset `+0x470`**: Diversos (provavelmente buffer de transferência).

## 4. Passo a Passo da Execução
1.  **Inicialização**: Zera variáveis de saída e define a taxa de áudio para 44.1kHz.
2.  **Verificação de Sistema**: Chama `FUN_100d3e0e` para verificar o sistema de I/O.
3.  **Falha de Sistema**: Se a verificação falhar, formata mensagens de erro ("Failed to initialise ASPI") e salta para o final.
4.  **Alocação**: Tenta alocar a estrutura do dispositivo (`FUN_100d56c5`).
5.  **Falha de Alocação**: Se falhar, loga "Couldn't access CD/DVD device".
6.  **Parsing de String**: Se `param_2` contiver `*`, entra em loop para parsear modificadores:
    *   `?`: Seta flag (via `unaff_EBX`).
    *   `!`: Seta flag de modo especial (Offset `+0x11 = 1`).
    *   `j/J`: Seta configuração de interface (Offset `+0x39 = 0`).
7.  **Configuração de Interface**: Detecta se o sistema usa ASPI ou NTSCSI (Comparação `DAT_1013aa28`).
8.  **Vetor de Funções**: Popula offsets `+0x458`, `+0x460`, `+0x470` com ponteiros de função ou estruturas derivadas da escolha da interface.
9.  **Verificação de Prontidão**: Chama `FUN_100d5233`. Se falhar, erro "Device not ready".
10. **Inicialização de Mídia**: Chama `FUN_100d4be1`. Em caso de erro, tenta recuperação (`FUN_100d4a65`).
11. **Verificação de Pistas**: Se Offset `+100` for `0`, erro "No audio tracks".
12. **Abertura de Pista**: Tenta abrir a pista (`FUN_100d5405`).
13. **Finalização**: Retorna `1` em caso de sucesso ou encerra com log de erro "CD_ERROR" / "CD_DEVICE_INFO".

## 5. Chamadas Importantes
*   `FUN_100d56c5`: **AllocCDStruct** - Aloca e inicializa a estrutura do dispositivo.
*   `FUN_100d3e0e`: **CheckSystemASPI** - Verifica disponibilidade do subsistema de CD.
*   `FUN_100ce793`: **InitInterface** - Configura a interface de comunicação selecionada.
*   `FUN_100d5233`: **IsDeviceReady** - Testa se a unidade está pronta.
*   `FUN_100d1c30`: **LogOutput** - Função de formatação de string para log.
*   `FUN_100d9369`: **DisplayError** - Exibe mensagem de erro fatal (Box ou Console).
*   Strings chave: `"NTSCSI"`, `"ASPI"`, `"CD_DEVICE_INFO"`, `"ERROR: Device not ready..."`.

## 6. Pseudocódigo Limpo

```c
int CD_OpenDevice(int unused, char *config_string, uint *out_flags, int *out_rate, int *out_state, int *out_handle, int *out_size, int unused2, void *log_buffer) {
    
    // Estrutura inferida (sizes offset)
    struct CDDevice {
        char padding[17];
        char flag_force_mode; // +0x11
        char padding2[39];
        char interface_flag;  // +0x39
        int  block_factor;    // +0x3C
        // ...
        int  track_count;     // +100 (0x64)
        void* ntscsi_ptr;     // +0x458
        void* aspi_ptr;      // +0x460
        void* buffer_ptr;     // +0x470
    };

    char buffer_msg[2000];
    CDDevice *dev;
    int status;
    char modifier;

    *out_rate = 44100; // 0xAC44
    *out_state = 0;
    *out_flags = (*out_flags & 0xFFFFFF57) | 0x150; // Configura flags
    
    // Verifica subsistema
    status = CheckSystemASPI();
    if (status != 0) {
        LogError("Failed to initialise ASPI...", log_buffer);
        return 1;
    }

    // Tenta alocar estrutura
    dev = AllocCDStruct();
    if (dev == NULL) {
        LogError("Couldn't access CD/DVD device", log_buffer);
        return 1;
    }

    // Configura handles de saída
    *out_handle = (int)dev;
    *out_size = dev->block_factor * 2352; // 0x930 é tamanho de setor raw

    // Parse de modificadores (ex: "D:*")
    if (*config_string == '*') {
        config_string++;
        while ((modifier = *config_string) != 0) {
            config_string++;
            switch (modifier) {
                case '?': /* Seta flags interna (optimização) */ break;
                case '!': dev->flag_force_mode = 1; break;
                case 'j':
                case 'J': dev->interface_flag = 0; break;
            }
        }
    }

    // Configura Interface (ASPI vs NTSCSI)
    InitInterface(dev);
    
    if (GetSystemType() == INTERFACE_NTSCSI) {
        dev->ntscsi_ptr = GetNTSCSIPointers();
    } else {
        dev->aspi_ptr = GetASPIPointers();
    }

    // Verifica Device Ready
    if (!IsDeviceReady(dev)) {
        LogError("Device not ready", log_buffer);
        goto final_error;
    }

    // Inicia leitura da mídia
    if (!InitMedia(dev)) {
        ResetDevice(dev); // Tenta recuperação
    }

    // Validação de Pistas
    if (dev->track_count == 0) {
        LogError("No audio tracks", log_buffer);
        goto final_error;
    }

    // Se modo especial '!', retorna sucesso sem abrir pista
    if (dev->flag_force_mode) return 1;

    // Abre a pista de áudio
    if (!OpenTrack(dev)) {
        LogError("Couldn't open track 0", log_buffer);
        goto final_error;
    }

    return 1; // Sucesso

final_error:
    DisplayError("CD_ERROR", log_buffer);
    return 1; // Retorna 1 mesmo em erro (comportamento específico da engine)
}
```