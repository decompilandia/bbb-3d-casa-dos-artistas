# Relatório de Análise: `FUN_100af29d`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100af29d`
*   **Nome Provável:** `LiberarRecursoOggVorbis` / `DestruirObjetoSom` (inferência)
*   **Convenção de Chamada:** `cdecl` (padrão Ghidra x86)
*   **Retorno:** `void`

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `void *` | Ponteiro para uma estrutura de controle de som/stream (tamanho 0x14 bytes). Provavelmente representa um `TSound` ou `TStream` interno do Blitz3D/FMOD. |

## 3. Estruturas e Globais (Offsets)
A estrutura apontada por `param_1` tem tamanho **0x14 (20 bytes)**.

| Offset | Tamanho | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | 4 bytes | `void*` / `int` | Campo desconhecido (zerado). |
| `+0x04` | 4 bytes | `void*` / `int` | Campo desconhecido (zerado). |
| `+0x08` | 4 bytes | `void*` / `FMOD_SOUND*` | **Handle/Referência do recurso FMOD** (passado para `FUN_10091bd9`). |
| `+0x0C` | 4 bytes | `int` / `float` | Campo desconhecido (zerado). |
| `+0x10` | 4 bytes | `int` / `float` | Campo desconhecido (zerado). |

**Strings Globais Referenciadas:**
*   `s_C__dev_fmod360src_ogg_vorbis_ogg_100f5bd4` (Caminho de arquivo fonte do FMOD/Ogg Vorbis, usado como contexto de debug/log na chamada de liberação).

## 4. Chamadas Importantes
| Endereço | Nome (Original) | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x10091bd9` | `FUN_10091bd9` | `FMOD_Sound_Release` / `LiberarRecursoFMOD` | Função wrapper para liberar o handle do FMOD (provavelmente `FMOD_Sound_Release` ou similar). Recebe: flag (0), handle (offset 0x8), string de debug, linha (0x5e / 94). |
| `_memset` | `_memset` | `memset` | Limpeza da estrutura local (zero-fill). |

## 5. Passo a Passo (Análise Lógica)
1.  **Validação Implícita:** A função assume que `param_1` é válido e não nulo (não há checagem de `NULL` visível).
2.  **Liberação do Recurso Externo (FMOD):**
    *   Lê o ponteiro/handle armazenado no **offset `+0x8`** da estrutura.
    *   Chama `FUN_10091bd9(0, handle, "C:\\dev\\fmod360\\src\\ogg_vorbis\\ogg...", 94)`.
    *   O primeiro argumento `0` sugere uma flag de modo ou índice de driver.
    *   A string e o número de linha (94) indicam uma chamada de debug/assert interna do motor FMOD (build de debug).
3.  **Limpeza da Estrutura Local:**
    *   Preenche os **20 bytes (0x14)** da estrutura apontada por `param_1` com zeros (`memset`).
    *   Isso invalida o handle (offset 0x8 torna-se NULL) e zera flags/estado.
4.  **Retorno:** A função não retorna valor.

## 6. Pseudocódigo Limpo

```c
// Estrutura inferida para o objeto de som/stream (tamanho 0x14)
typedef struct _SomBlitz {
    int         campo_0x0;      // +0x00
    int         campo_0x4;      // +0x04
    void*       handle_fmod;    // +0x08 - Handle do recurso FMOD (Sound/Stream)
    int         campo_0xc;      // +0x0C
    int         campo_0x10;     // +0x10
} SomBlitz; // Tamanho total: 0x14 bytes

// Wrapper de liberação do FMOD (assinatura inferida da chamada)
// Provavelmente: void FMOD_ReleaseWrapper(int flags, void* handle, const char* debug_file, int debug_line)
void FUN_10091bd9(int flags, void* handle, const char* debug_file, int debug_line);

void LiberarRecursoOggVorbis(SomBlitz* som) // FUN_100af29d
{
    // 1. Libera o recurso nativo do FMOD associado a este objeto
    // A string "C:\\dev\\fmod360\\src\\ogg_vorbis\\ogg..." e linha 94 (0x5E)
    // são metadados de build do FMOD para debug.
    if (som->handle_fmod != NULL) // (inferência: proteção padrão, não vista no asm)
    {
        FUN_10091bd9(
            0,                          // Flags / Driver Index
            som->handle_fmod,           // Handle do som (offset +0x8)
            "C:\\dev\\fmod360\\src\\ogg_vorbis\\ogg...", // Arquivo fonte FMOD (debug)
            94                          // Linha no fonte FMOD (debug)
        );
    }

    // 2. Zera a estrutura inteira (20 bytes) para evitar use-after-free
    // e marcar o objeto como "não inicializado / vazio".
    memset(som, 0, sizeof(SomBlitz)); // 0x14 bytes
}
```