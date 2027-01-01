# Relatório de Análise: `FUN_100d3fe3` (Provavelmente `SoundSystem_Shutdown` / `FSOUND_Close`)

## 1. Assinatura e Nome Provável
*   **Nome Original:** `FUN_100d3fe3`
*   **Nome Provável:** `SoundSystem_Shutdown` ou `FSOUND_Close` (inferência)
*   **Retorno:** `int` (BOOL: `1` = Sucesso/Executado, `0` = Já desligado/Falha)
*   **Parâmetros:** Nenhum (`void`)
*   **Convenção de Chamada:** `cdecl` (padrão Blitz3D/BBB)

## 2. Variáveis Globais e Estruturas (Offsets)

| Endereço | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x1013aa20` | `char` / `int` | `g_SoundSystem_Initialized` | Flag global indicando se o sistema de som foi inicializado. Usado como **contador/tamanho do array** no loop (ver análise passo a passo). |
| `0x1013aa00` | `int[8]` (inferência) | `g_ActiveSoundHandles` | Array de handles/ponteiros para streams ou samples ativos (canais). Base do array. |
| `0x1013aa24` | `void*` | `g_MusicStream_Handle` | Handle do stream de música principal (provavelmente `FSOUND_STREAM*`). |
| `0x1013aa28` | `int` | `g_Sound_MasterVolume` (inferência) | Volume mestre ou estado relacionado. Zereado no final. |
| `0x1013aa2c` | `int` | `g_Sound_MusicVolume` (inferência) | Volume da música ou estado relacionado. Zereado no final. |
| `0x101000c8` | `void (*)(void*)` | `p_FSOUND_Stream_Close` | Function pointer para `FSOUND_Stream_Close` (da FMOD 3.7x). |

> **Nota Crítica sobre `0x1013aa20`:** A variável em `0x1013aa20` serve a **duplo propósito** (inferência baseada no padrão de código Blitz3D/FMOD):
> 1.  **Flag Booleana:** Testada no `if` inicial (`== 0` retorna 0).
> 2.  **Limite Superior do Loop:** Usada como endereço final `(int)piVar1 < 0x1013aa20`.
> Isso implica que o array `g_ActiveSoundHandles` (início em `0x1013aa00`) tem tamanho **fixo de 8 elementos** (`0x1013aa20 - 0x1013aa00 = 0x20` bytes / 4 = 8 `int`s). O valor `1` na inicialização provavelmente seta o endereço final do array, não apenas `true`.

## 3. Chamadas Importantes (Funções Internas/Externas)

| Endereço | Nome Provável | Descrição |
| :--- | :--- | :--- |
| `FUN_100d536f` | `Sound_Stop_Internal` / `FSOUND_StopSound` | Para a reprodução do handle passado como argumento. |
| `FUN_100d2588` | `Debug_Log_Release` / `SafeRelease` | Função de debug/liberação segura. Recebe `(int unk, int handle, char* file, int line)`. A string `s_F__dev_fmodsrc372win_src_fsound__1011ea48` confirma origem **FMOD 3.72** (arquivo `fsound.c`, linha `0x6c7` = 1735). |
| `*DAT_101000c8` | `FSOUND_Stream_Close` | Fecha o stream de música principal via function pointer da DLL FMOD. |
| `FUN_100d411d` | `SoundSystem_FreeResources` / `FSOUND_Close` | Libera recursos globais do mixer/FMOD (provavelmente chama `FSOUND_Close` internamente). |

## 4. Passo a Passo (Lógica da Função)

1.  **Verificação de Inicialização:** Checa `g_SoundSystem_Initialized` (`DAT_1013aa20`). Se `0` (falso/não inicializado), retorna `0` imediatamente.
2.  **Iteração sobre Canais/Handles Ativos:**
    *   Inicia ponteiro `piVar1` no início do array `g_ActiveSoundHandles` (`0x1013aa00`).
    *   Loop `do-while` enquanto o endereço do ponteiro for **menor que `0x1013aa20`** (fim do array fixo de 8 slots).
    *   Para cada slot não nulo (`*piVar1 != 0`):
        1.  Chama `FUN_100d536f(*piVar1)` para parar o som.
        2.  Chama `FUN_100d2588(0, *piVar1, "fsound.c", 1735)` para log/liberação segura do handle.
        3.  Zera o slot no array (`*piVar1 = 0`).
    *   Avança para o próximo slot (`piVar1++`).
3.  **Liberação do Stream de Música Principal:**
    *   Se `g_MusicStream_Handle` (`DAT_1013aa24`) não for nulo:
        1.  Chama o function pointer `p_FSOUND_Stream_Close` (`DAT_101000c8`) passando o handle.
        2.  Zera a global `g_MusicStream_Handle`.
4.  **Finalização Global do Sistema:**
    *   Chama `FUN_100d411d()` (provavelmente `FSOUND_Close` ou liberação do mixer).
    *   Zera variáveis de estado/volume: `DAT_1013aa28`, `DAT_1013aa2c`.
    *   Zera a flag de inicialização / limite do array `DAT_1013aa20 = 0`.
5.  Retorna `1` (Sucesso).

## 5. Pseudocódigo Limpo (C Anotado)

```c
// Globals (Inferidos da análise de offsets)
#define MAX_SOUND_CHANNELS 8

// 0x1013aa00: Array de handles ativos (streams/samples/canais)
int g_ActiveSoundHandles[MAX_SOUND_CHANNELS]; 

// 0x1013aa20: Duplo uso: Flag Init (bool) E Endereço Fim do Array (0x1013aa00 + sizeof(array))
// Se inicializado corretamente, vale 0x1013aa20.
int g_SoundSystem_Initialized; 

// 0x1013aa24: Handle do stream de música (FSOUND_STREAM*)
void* g_MusicStream_Handle;

// 0x1013aa28, 0x1013aa2c: Volumes/Estados diversos
int g_Sound_MasterVolume; 
int g_Sound_MusicVolume;

// 0x101000c8: Function Pointer -> FSOUND_Stream_Close (FMOD 3.72)
void (*p_FSOUND_Stream_Close)(void* stream);

// Protótipos das internals
void Sound_Stop_Internal(int handle);           // FUN_100d536f
void Debug_SafeRelease(int unk, int handle, const char* file, int line); // FUN_100d2588
void SoundSystem_FreeGlobalResources(void);     // FUN_100d411d

int SoundSystem_Shutdown(void)
{
    // 1. Checa se sistema foi inicializado
    // (inferência: g_SoundSystem_Initialized == 0x1013aa20 quando ligado)
    if (g_SoundSystem_Initialized == 0) 
    {
        return 0; // FALSE: Já desligado ou nunca iniciado
    }

    // 2. Limpa handles ativos nos slots fixos (0 a 7)
    // O loop usa o endereço final do array (0x1013aa20) como sentinela.
    for (int i = 0; i < MAX_SOUND_CHANNELS; i++)
    {
        int handle = g_ActiveSoundHandles[i];
        if (handle != 0)
        {
            // Para o som no canal/handle
            Sound_Stop_Internal(handle);
            
            // Libera/Log seguro (FMOD 3.72 src: fsound.c:1735)
            Debug_SafeRelease(0, handle, "F:\\dev\\fmodsrc372win\\src\\fsound.c", 1735);
            
            // Limpa slot
            g_ActiveSoundHandles[i] = 0;
        }
    }

    // 3. Fecha stream de música principal (se houver)
    if (g_MusicStream_Handle != NULL)
    {
        p_FSOUND_Stream_Close(g_MusicStream_Handle);
        g_MusicStream_Handle = NULL;
    }

    // 4. Desinicializa sistema global (FSOUND_Close)
    SoundSystem_FreeGlobalResources();

    // 5. Reseta estado global
    g_Sound_MasterVolume = 0;
    g_Sound_MusicVolume  = 0;
    g_SoundSystem_Initialized = 0; // Marca como desligado (e invalida sentinela do loop)

    return 1; // TRUE: Desligamento concluído
}
```

## 6. Observações Finais e Inferências

*   **(Inferência Forte)** O uso de `DAT_1013aa20` como **sentinela de fim de array** (`piVar1 < 0x1013aa20`) combinado com a base `0x1013aa00` define um array fixo de **8 inteiros** (32 bytes). Isso é padrão em engines Blitz3D para gerenciar canais de som (ex: `TChannel` array).
*   **(Inferência)** `FUN_100d2588` é uma wrapper de debug da engine para `FSOUND_Sample_Free` ou `FSOUND_Stream_Close` individual, dado o nome do arquivo fonte FMOD (`fsound.c`) e linha (`1735`) passados como parâmetros.
*   **(Inferência)** `FUN_100d411d` corresponde ao `FSOUND_Close` da API FMOD, pois é chamado após liberar todos os handles e streams individuais.
*   **(Inferência)** A string de caminho `F:\dev\fmodsrc372win\src\fsound.c` confirma compilação em ambiente Windows com **FMOD 3.72** (versão clássica usada em jogos Blitz3D ~2003-2005).