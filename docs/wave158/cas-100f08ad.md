# Relatório de Análise: `FUN_100f08ad`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100f08ad`
*   **Nome Provável:** `Sound_Destroy` / `AudioSample_Free` / `CleanupSoundObject` (inferência)
*   **Convenção de Chamada:** `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D)
*   **Retorno:** `int` (`undefined4`), retorna `0` (sucesso/void).

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `void *` | Ponteiro para a estrutura do objeto de som/áudio (provavelmente `TSound` ou `TSample` interno). Tamanho mínimo: **0x70 bytes** (112 bytes). |

## 3. Análise Passo a Passo
1.  **Chama rotina de limpeza auxiliar:** Executa `FUN_100f082f(param_1)`. Provavelmente para canais ativos, remove da lista de gerenciamento ou libera recursos de nível superior (inferência).
2.  **Verifica e libera recurso no offset `0x44`:**
    *   Se `*(int*)(param_1 + 0x44) != 0` (ponteiro/handle válido):
    *   Chama `FUN_100d2588(0, handle_0x44, "F:\\dev\\fmodsrc372win\\ogg_vorbis.c", 0x91)`.
    *   **Interpretação:** Libera o buffer de dados de áudio principal (stream/sample data) via FMOD (inferência baseada no path string).
3.  **Verifica e libera recurso no offset `0x68`:**
    *   Se `*(int*)(param_1 + 0x68) != 0` (ponteiro/handle válido):
    *   Chama `FUN_100d2588(0, handle_0x68, "F:\\dev\\fmodsrc372win\\ogg_vorbis.c", 0x94)`.
    *   **Interpretação:** Libera um recurso secundário (possivelmente header OGG, stream decoder, ou segundo buffer) via FMOD (inferência).
4.  **Zera a estrutura:** `memset(param_1, 0, 0x70)`. Limpa todos os 112 bytes da estrutura para evitar *use-after-free* ou *double-free*.
5.  **Retorna 0.**

## 4. Globais, Estruturas e Offsets (Estrutura `SoundObject` inferida)
Tamanho total: **0x70 (112 bytes)**.

| Offset | Tipo | Nome Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `+0x00` ... `+0x43` | `?` | `fields_0_43` | Campos desconhecidos (provavelmente flags, volume, pitch, ponteiros para canais FMOD, lista ligada, etc.). |
| **+0x44** | `int` / `void*` | **`pSampleData` / `hSound`** | Handle/ponteiro para o dado de som principal (FMOD Sample/Stream). Liberado na linha 91 do fonte FMOD. |
| `+0x48` ... `+0x67` | `?` | `fields_48_67` | Campos desconhecidos. |
| **+0x68** | `int` / `void*` | **`pOggVorbisData` / `hStream`** | Handle/ponteiro para recurso OGG/Vorbis específico (decoder/stream). Liberado na linha 94 do fonte FMOD. |
| `+0x6C` ... `+0x6F` | `?` | `padding_end` | Preenchimento/fim da estrutura. |

> **Nota sobre `FUN_100d2588`**: A string de debug `s_F__dev_fmodsrc372win_ogg_vorbis__101238dc` indica que o motor usa **FMOD 3.72** (build customizado com suporte OGG Vorbis). A função `FUN_100d2588` é um wrapper de debug para `FSOUND_Sample_Free` / `FSOUND_Stream_Close` / `ov_clear` (inferência).

## 5. Chamadas Importantes (Import Thunks / Internas)
| Endereço | Nome / Assinatura | Função Provável |
| :--- | :--- | :--- |
| `0x100f082f` | `FUN_100f082f(void *this)` | Limpeza prévia / Desanexar do mixer / Parar canais. |
| `0x100d2588` | `FUN_100d2588(int a1, int handle, char *file, int line)` | **Wrapper FMOD Debug Free**. Libera recurso nativo FMOD logando arquivo/linha do fonte C original do FMOD. |
| `memset` | `void *memset(void *ptr, int value, size_t num)` | CRT Standard. Zera memória. |

## 6. Pseudocódigo Limpo (C)

```c
// Estrutura inferida baseada nos offsets acessados (tamanho 0x70)
typedef struct SoundObject {
    char            unknown_0x00[0x44]; // +0x00
    void*           pMainSoundResource; // +0x44 (Handle FMOD Sample/Stream)
    char            unknown_0x48[0x20]; // +0x48
    void*           pOggVorbisResource; // +0x68 (Handle FMOD OGG Stream/Decoder)
    char            unknown_0x6C[0x4];  // +0x6C
} SoundObject; // Size: 0x70

// Wrapper de debug do FMOD (inferido da string de caminho)
void FMOD_Debug_FreeResource(int unused, void* handle, const char* src_file, int src_line);

// Rotina auxiliar de limpeza (inferido)
void Sound_PreDestroyCleanup(SoundObject* snd);

/**
 * @brief Destrói e libera completamente um objeto de som, zerando sua estrutura.
 * 
 * @param snd Ponteiro para a estrutura SoundObject (0x70 bytes).
 * @return int Sempre retorna 0.
 */
int Sound_Destroy(SoundObject* snd)
{
    // 1. Limpeza lógica (parar, desregistrar, etc.)
    Sound_PreDestroyCleanup(snd);

    // 2. Libera recurso principal do som (Sample/Stream FMOD)
    // Fonte: F:\dev\fmodsrc372win\ogg_vorbis.c : linha 145 (0x91)
    if (snd->pMainSoundResource != NULL) {
        FMOD_Debug_FreeResource(0, snd->pMainSoundResource, 
                                "F:\\dev\\fmodsrc372win\\ogg_vorbis.c", 0x91);
    }

    // 3. Libera recurso específico OGG/Vorbis (Decoder/Stream handle)
    // Fonte: F:\dev\fmodsrc372win\ogg_vorbis.c : linha 148 (0x94)
    if (snd->pOggVorbisResource != NULL) {
        FMOD_Debug_FreeResource(0, snd->pOggVorbisResource, 
                                "F:\\dev\\fmodsrc372win\\ogg_vorbis.c", 0x94);
    }

    // 4. Zera toda a estrutura (112 bytes) para segurança
    memset(snd, 0, sizeof(SoundObject)); // 0x70

    return 0;
}
```