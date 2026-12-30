# Relatório de Análise de Código Decompilado (Blitz3D)

## 1. Identificação
*   **Nome Provável da Função:** `Audio_InitASIO` ou `SoundSystem_EnumerateDrivers`.
*   **Motivo:** O código chama `operator_new`, inicializa um singleton global (`DAT_10138bd8`), itera sobre dispositivos e referencia explicitamente "ASIO" na string de formato. O endian constante `0xAC44` (44100 Hz) confirma o contexto de áudio.

## 2. Parâmetros
*   **Tipo:** `void` (Sem parâmetros de entrada).
*   **Retorno:** `void` (Ação executada por efeito colateral na estrutura global).

## 3. Dependências e Globais
*   **`DAT_10138bd8` (Global):** Ponteiro estático para o gerenciador de áudio (provável Singleton). Verificado para evitar inicialização dupla.
*   **`PTR_DAT_1011b8c4` (Global):** Ponteiro para a estrutura principal do sistema de som (`SoundSystem`).
    *   *Offset `0xA4`*: Contador de dispositivos encontrados (`device_count`).
*   **`DAT_10138bb0` (Global/Config):** Limite de canais ou dispositivos suportados.
*   **String `s__s__Left___ASIO_...`**: `"%s (Left: ASIO CH %d, Right: ASIO CH %d)"`. Usada para formatar o nome dos canais estéreo.

## 4. Análise Passo a Passo
1.  **Inicialização Segura:** Chama uma rotina de preparação (`FUN_10099a6c`). Verifica se o sistema já foi inicializado (`DAT_10138bd8`). Se não, aloca memória (`operator_new(0x10)`) e chama o construtor (`FUN_100e8947`).
2.  **Contagem de Dispositivos:** Chama `FUN_100e882a` para obter o número de drivers/dispositivos ASIO disponíveis. Armazena em `iVar5` (limite do loop).
3.  **Limpeza de Lista:** Zera o contador de lista na estrutura principal (`puVar2 + 0xA4 = 0`).
4.  **Loop de Enumeração:** Itera de `0` até `device_count - 1`.
    *   **Coleta de Info:** Chama `FUN_100e88d4` para preencher uma estrutura temporária na stack (tamanho `0x50`) com dados do dispositivo `i`.
    *   **Verificação de Taxa:** Chama `FUN_100cdfdd` passando `0xAC44` (44100 Hz). Verifica se o dispositivo suporta a taxa de amostragem padrão do jogo.
    *   **Registro Estéreo (Inferência):** Se o dispositivo for válido (`cVar3 != 0`), entra em um loop interno. Esse loop parece "desdobrar" um dispositivo em canais estéreo (Left/Right).
        *   Usa `FUN_1009dd2f` (provável `sprintf` ou adição de lista) para nomear as entradas usando a string "Left: ASIO CH %d...".
        *   Incrementa o contador global da lista.
        *   Limita a lista a 32 dispositivos (`0x20`), protegendo contra overflow.
5.  **Finalização:** Restaura registros de exceção e retorna.

## 5. Pseudocódigo Limpo

```c
// Inferência: Estrutura de Sistema de Som
typedef struct {
    // ... outros campos ...
    int DeviceCount; // Offset 0xA4
    // ... campos de devices ...
} SoundSystem;

// Globais inferidas
SoundSystem* g_SoundSystem = (SoundSystem*)PTR_DAT_1011b8c4;
void* g_AudioSingleton = (void*)DAT_10138bd8;
int g_MaxChannelsConfig = DAT_10138bb0;

void Audio_InitASIO_EnumerateDrivers(void) {
    int i, channel_idx;
    char DriverInfo[0x50]; // Buffer temporário na stack
    int total_drivers;
    char is_supported;

    // 1. Garante inicialização do Singleton
    Audio_InitCore(); // FUN_10099a6c
    if (g_AudioSingleton == NULL) {
        void* new_inst = operator_new(0x10);
        if (new_inst) {
            g_AudioSingleton = Audio_Constructor(new_inst); // FUN_100e8947
        }
        if (g_AudioSingleton == NULL) goto cleanup;
    }

    // 2. Obtém lista de drivers
    total_drivers = Audio_GetDriverCount(); // FUN_100e882a
    g_SoundSystem->DeviceCount = 0; // Reset do contador

    if (total_drivers > 0) {
        for (i = 0; i < total_drivers; i++) {
            
            // Pega info do driver 'i'
            Audio_GetDriverInfo(i, DriverInfo, 0x50); // FUN_100e88d4

            // Verifica suporte a 44.1kHz (0xAC44)
            is_supported = Audio_CheckSampleRate(DriverInfo, 44100); // FUN_100cdfdd

            if (is_supported) {
                // Inferência: Loop de configuração de canais (Estéreo)
                // DAT_10138bb0 parece ser o número de canais a configurar (ex: 2 para estéreo)
                int limit = g_MaxChannelsConfig;
                
                // Aplica lógica para limitar channels ou registrar pares
                for (channel_idx = 0; channel_idx < limit - 1; channel_idx++) {
                    
                    // Limita enumeração a 9 dispositivos ou finais (check iVar6 < 9 no loop externo? Ou lógica interna?)
                    // Inferência: Prevenção de overflow hardcoded ou lógica de canais ASIO
                    if (i > 9) break; 

                    // Adiciona entrada formatada na lista
                    // Provável função: AddDeviceName(buffer, "FormatString", DriverInfo, idx, idx+1)
                    System_AddDriverName(
                        g_SoundSystem->DeviceList, 
                        "%s (Left: ASIO CH %d, Right: ASIO CH %d)", 
                        DriverInfo, 
                        channel_idx, 
                        channel_idx + 1
                    );

                    g_SoundSystem->DeviceCount++;

                    // Cap em 32 dispositivos
                    if (g_SoundSystem->DeviceCount > 32) {
                        g_SoundSystem->DeviceCount = 32;
                        goto cleanup;
                    }
                }
            }
        }
    }

cleanup:
    // Restaura SEH (Exception Handling)
    return;
}
```

## 6. Notas e Inferências
*   **Desdobramento de Canais:** A string formatada contém marcadores para dois inteiros (`%d`), mas a lógica passa `iVar5` e `iVar1 = iVar5 + 1`. Isso sugere fortemente que a função está registrando um dispositivo como um par estéreo (Canal Esquerdo e Direito) para o mixer do jogo.
*   **Constante 0xAC44:** Hexadecimal para 44100. Confirma que o jogo opera em sample rate padrão de CD/Blitz3D padrão.
*   **Ignorando `unaff_EBP`:** Como o Ghidra não resolveu o frame pointer, os acessos `unaff_EBP + offset` são tratados como variáveis locais na stack ou parâmetros da função chamadora, simplificados no pseudocódigo acima.