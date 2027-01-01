# Relatório de Análise: `FUN_100f4e3f`

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100f4e3f` |
| **Nome Provável** | `Sound_Free` / `AudioSample_Destroy` / `BB3D_FreeSound` (inferência) |
| **Convenção de Chamada** | `__cdecl` (padrão Blitz3D/BB) |
| **Retorno** | `void` |

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `void *` / `TSound *` | `pSound` | Ponteiro para a estrutura de som/amostra a ser liberada. Tamanho aparente: **0x24 bytes (36 bytes)**. |

## 3. Estrutura de Dados Inferida (`TSound` / `AudioSample`)
Baseado nos offsets acessados em `param_1` (tamanho total 0x24 confirmado pelo `_memset`):

| Offset | Tipo | Campo Sugerido | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x00` | `int` / `void*` | `field_0` | Não acessado diretamente (possivelmente vtable ou flags). |
| `+0x04` | `int` / `void*` | `field_4` | Não acessado diretamente. |
| **+0x08** | **`int` (handle/ptr)** | **`fmodSoundHandle`** | Handle FMOD (provavelmente `FSOUND_SAMPLE*` ou stream). Liberado se != 0. |
| `+0x0C` | `int` | `field_C` | Não acessado. |
| `+0x10` | `int` | `field_10` | Não acessado. |
| `+0x14` | `int` | `field_14` | Não acessado. |
| `+0x18` | `int` | `field_18` | Não acessado. |
| **+0x1C** | **`int` (handle/ptr)** | **`fmodStreamHandle`** | Handle FMOD secundário (provavelmente stream de música/OGG). Liberado se != 0. |
| `+0x20` | `int` | `field_20` | Não acessado (fim da struct). |

> **Nota:** A string de debug `s_F__dev_fmodsrc372win_ogg_vorbis__10129eb4` sugere que o motor usa **FMOD 3.72** e que o offset `0x1C` está associado a streams **OGG/Vorbis**, enquanto `0x08` pode ser samples genéricos ou outro tipo de stream.

## 4. Chamadas Importantes
| Endereço | Nome Provável | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_100d2588` | `FMOD_ReleaseResource` / `Debug_FreeFMODHandle` | `void (int unk, int handle, char* debugFile, int debugLine)` | Função wrapper para liberar handles do FMOD com rastreamento de arquivo/linha. |
| `_memset` | `memset` | `void* (void* dest, int val, size_t count)` | Zera a estrutura inteira (0x24 bytes) após liberar recursos. |

**Parâmetros de Debug observados em `FUN_100d2588`:**
*   `debugFile`: `"F:\\dev\\fmodsrc372win\\ogg_vorbis.c"` (Caminho fonte do FMOD 3.72 OGG decoder).
*   `debugLine`: `0xFE` (254) para offset `0x1C`; `0xFF` (255) para offset `0x08`.

## 5. Passo a Passo (Lógica da Função)
1.  **Verifica Handle Secundário (Offset 0x1C):**
    *   Se `pSound->fmodStreamHandle != 0`:
        *   Chama `FUN_100d2588(0, handle, "ogg_vorbis.c", 254)` para liberar o recurso FMOD associado (provavelmente stream OGG).
2.  **Verifica Handle Primário (Offset 0x08):**
    *   Se `pSound->fmodSoundHandle != 0`:
        *   Chama `FUN_100d2588(0, handle, "ogg_vorbis.c", 255)` para liberar o recurso FMOD primário.
3.  **Limpeza da Estrutura:**
    *   Preenche toda a estrutura `pSound` (36 bytes) com zeros via `memset`.
4.  **Retorno:** `void`.

## 6. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida (Tamanho: 0x24 bytes)
typedef struct _TSound {
    int         field_0;           // +0x00
    int         field_4;           // +0x04
    int         fmodSoundHandle;   // +0x08  (Handle primário FMOD - Sample/Stream)
    int         field_C;           // +0x0C
    int         field_10;          // +0x10
    int         field_14;          // +0x14
    int         field_18;          // +0x18
    int         fmodStreamHandle;  // +0x1C  (Handle secundário FMOD - OGG/Vorbis Stream)
    int         field_20;          // +0x20
} TSound; // Total size 0x24

// Wrapper de liberação FMOD com debug (Endereço: 0x100d2588)
// Assinatura inferida: void FMOD_DebugFree(int unk, int handle, const char* srcFile, int srcLine);
extern void FMOD_DebugFree(int unk, int handle, const char* file, int line);

void Sound_Free(TSound* pSound) // FUN_100f4e3f
{
    if (!pSound) return; // (inferência: segurança padrão, não no asm original)

    // 1. Libera handle de stream OGG/Vorbis (Offset 0x1C)
    // Linha 254 no fonte fmodsrc372win/ogg_vorbis.c
    if (pSound->fmodStreamHandle != 0) {
        FMOD_DebugFree(0, pSound->fmodStreamHandle, 
                       "F:\\dev\\fmodsrc372win\\ogg_vorbis.c", 254);
    }

    // 2. Libera handle de som primário (Offset 0x08)
    // Linha 255 no mesmo fonte
    if (pSound->fmodSoundHandle != 0) {
        FMOD_DebugFree(0, pSound->fmodSoundHandle, 
                       "F:\\dev\\fmodsrc372win\\ogg_vorbis.c", 255);
    }

    // 3. Zera a estrutura completa (36 bytes)
    memset(pSound, 0, sizeof(TSound)); // 0x24 bytes
}
```