# Relatório de Análise: `FUN_100afe87`

## 1. Informações Gerais
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100afe87` |
| **Convenção de Chamada** | `cdecl` (inferência: padrão x86 32-bit, argumento em `param_1`/stack) |
| **Nome Provável** | `Sound_Free` / `AudioSample_Destroy` / `BB3D_FreeSound` (inferência: padrão de liberação de recurso de áudio FMOD) |
| **Retorno** | `void` |

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `void *` | Ponteiro para a estrutura do objeto de som/amostra (inferência: `TSound` ou struct interna de wrapper FMOD). |

## 3. Estruturas e Offsets (Inferidos do Uso)
A estrutura apontada por `param_1` tem tamanho mínimo de **12 bytes (0xC)**.

| Offset | Tamanho | Tipo Provável | Descrição | Evidência no Código |
| :--- | :--- | :--- | :--- | :--- |
| `+0x0` | 4 bytes | `int` / `void*` | Campo não verificado/limpo diretamente (possivelmente vtable, flags ou handle primário não-FMOD). | `_memset(param_1, 0, 0xc)` zera tudo. |
| `+0x4` | 4 bytes | `int` (Handle FMOD) | **Handle do Sample/Sound FMOD principal**. | `if (*(int *)((int)param_1 + 4) != 0)` -> `FUN_10091bd9(0, handle, ...)` |
| `+0x8` | 4 bytes | `int` (Handle FMOD) | **Handle secundário FMOD** (possivelmente Stream, Channel ou Sub-sample). | `if (*(int *)((int)param_1 + 8) != 0)` -> `FUN_10091bd9(0, handle, ...)` |

## 4. Chamadas Importantes
| Endereço | Nome Provável | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_10091bd9` | `FMOD_Sample_Free` / `FSOUND_Sample_Free` | `void __cdecl(int unk, int handle, char* file, int line)` | Função wrapper de liberação da API FMOD (v3.60 inferido pela string). Recebe handle, arquivo e linha para debug. |
| `_memset` | `memset` | `void *__cdecl(void *dst, int val, size_t count)` | Limpeza da estrutura local (zero-fill). |

**String de Debug Associada:**
*   `s__C__dev_fmod360src_ogg_vorbis_vo_100f5ccb + 1` -> Aponta para caminho de origem do FMOD 3.60 (`C:\dev\fmod360\src\ogg\vorbis\...`). O `+1` sugere remoção do drive letter ou caractere inicial (inferência).

## 5. Passo a Passo (Lógica da Função)
1.  **Validação de Ponteiro**: Verifica se `param_1` não é `NULL`. Se for, retorna imediatamente.
2.  **Liberação Handle Primário (Offset +0x4)**:
    *   Verifica se o inteiro no offset `+0x4` é não-zero.
    *   Se sim, chama `FUN_10091bd9` passando `0` (contexto/instância inferido), o handle, string de arquivo fonte e linha `0x4E2` (1250 decimal).
3.  **Liberação Handle Secundário (Offset +0x8)**:
    *   Verifica se o inteiro no offset `+0x8` é não-zero.
    *   Se sim, chama `FUN_10091bd9` com mesmos parâmetros, exceto linha `0x4E3` (1251 decimal).
4.  **Limpeza da Estrutura**: Preenche os **12 bytes (0xC)** da estrutura apontada por `param_1` com zeros (`_memset`).
5.  **Retorno**: Fim da função. **Nota:** A memória do próprio `param_1` **não** é liberada (ex: `free`/`delete` não chamado), apenas os handles internos e o conteúdo da struct.

## 6. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida baseada nos offsets acessados (0x4, 0x8, tamanho 0xC)
typedef struct SoundObject_t {
    int field_0x0;        // Offset 0x0 - Desconhecido (zerado no final)
    int fmod_handle_1;    // Offset 0x4 - Handle FMOD Sample/Sound primário
    int fmod_handle_2;    // Offset 0x8 - Handle FMOD secundário (Stream/Channel?)
    // Tamanho total: 0xC (12 bytes)
} SoundObject;

// Wrapper de debug da FMOD 3.60 (inferido de FUN_10091bd9)
// file: "C:\dev\fmod360\src\ogg\vorbis\..." (truncado)
void FMOD_Debug_Free(int context, int handle, const char* src_file, int src_line);

void Sound_Free(SoundObject* sound) // FUN_100afe87
{
    if (sound == NULL) {
        return;
    }

    // Libera handle primário se válido
    if (sound->fmod_handle_1 != 0) {
        // Linha 0x4E2 (1250) no fonte FMOD
        FMOD_Debug_Free(0, sound->fmod_handle_1, "C:\\dev\\fmod360\\src\\ogg\\vorbis\\vo_...", 0x4E2);
    }

    // Libera handle secundário se válido
    if (sound->fmod_handle_2 != 0) {
        // Linha 0x4E3 (1251) no fonte FMOD
        FMOD_Debug_Free(0, sound->fmod_handle_2, "C:\\dev\\fmod360\\src\\ogg\\vorbis\\vo_...", 0x4E3);
    }

    // Zera a estrutura inteira (12 bytes)
    memset(sound, 0, sizeof(SoundObject)); // sizeof = 0xC
}
```