## Relatório de Análise: `FUN_100a8e2f` (Provavelmente `Sound_Free` / `Sample_Destroy`)

### 1. Assinatura e Nome Provável
*   **Endereço:** `0x100a8e2f`
*   **Nome Sugerido:** `Sound_Free` ou `Sample_Destroy` (inferência)
*   **Protótipo:** `int __cdecl Sound_Free(SoundStruct *pSound)`
*   **Convenção de Chamada:** `__cdecl` (caller cleanup, parâmetro na stack/registrador `param_1`).
*   **Retorno:** `int` (sempre retorna `0` - código de sucesso/void).

### 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (ECX/EAX/Stack) | `pSound` | `SoundStruct *` | Ponteiro para a estrutura do objeto de som/amostra a ser liberado. |

### 3. Estrutura de Dados Inferida (`SoundStruct` - Tamanho `0x70` bytes)
Baseado nos offsets acessados, a estrutura gerenciada por esta função possui pelo menos **112 bytes (0x70)**.

| Offset | Tamanho | Nome Sugerido | Tipo | Descrição / Uso Observado |
| :--- | :--- | :--- | :--- | :--- |
| `+0x00` | 4 | `vtable` / `field_0` | `void *` | Provável ponteiro para vtable ou primeiro campo (zerado no final). |
| `+0x04` | 4 | `field_4` | `void *` | Passado para `FUN_100af29d` como `(pSound + 4)`. Possivelmente sub-objeto ou buffer. |
| `+0x40` | 4 | `pChannel` / `pFmodChannel` | `int *` | Ponteiro para canal de reprodução (FMOD?). Verificado se não nulo e desreferenciado. |
| `+0x44` | 4 | `hStream` / `hSample1` | `int` | Handle/ID de recurso (stream/sample). Passado para `FUN_10091bd9` para liberação. |
| `+0x68` | 4 | `hSample2` / `hDsp` | `int` | Segundo handle de recurso. Passado para `FUN_10091bd9` para liberação. |
| `+0x70` | - | `size` | - | Tamanho total da estrutura (usado no `memset`). |

### 4. Análise Passo a Passo
1.  **Verificação de Canal Ativo (`+0x40`):**
    *   Verifica se `pSound->pChannel` não é `NULL` **E** se o valor apontado (`*pChannel`) não é `0`.
    *   Se verdadeiro: Chama `FUN_100af29d(pSound + 0x4)`. Provavelmente para o canal, atualiza estado ou libera recursos específicos do canal ativo (inferência).
2.  **Limpeza Genérica / Estado Base:**
    *   Chama `FUN_100a8dae(pSound)`. Provavelmente reseta flags, contadores ou remove de listas globais de gerenciamento de som (inferência).
3.  **Liberação de Recurso 1 (`+0x44`):**
    *   Se `pSound->hStream` (ou `hSample1`) não for `0`:
    *   Chama `FUN_10091bd9(0, handle, "C:\\dev\\fmod360\\src\\ogg\\vorbis\\vor...", 0x9a)`.
    *   `FUN_10091bd9` é o wrapper de debug/liberação da engine (FMOD `FSOUND_Stream_Close` / `FSOUND_Sample_Free`).
    *   O caminho do arquivo fonte (`s_C__dev_fmod360src_ogg_vorbis_vor_100ef49c`) e linha (`0x9a` = 154) são passados para log/assert.
4.  **Liberação de Recurso 2 (`+0x68`):**
    *   Se `pSound->hSample2` não for `0`:
    *   Chama `FUN_10091bd9(0, handle, "C:\\dev\\fmod360\\src\\ogg\\vorbis\\vor...", 0x9d)`.
    *   Linha `0x9d` = 157. Libera um segundo handle (ex: sample vs stream, ou DSP unit).
5.  **Zerar Estrutura (Poisoning/Reset):**
    *   `_memset(pSound, 0, 0x70)`. Limpa toda a estrutura (112 bytes) para evitar use-after-free ou double-free.
6.  **Retorno:**
    *   Retorna `0`.

### 5. Chamadas Importantes (Callees)
| Endereço | Nome Provável | Descrição |
| :--- | :--- | :--- |
| `FUN_100af29d` | `Channel_Stop` / `Channel_Release` | Libera/para o canal ativo referenciado em `+0x4`. Recebe `pSound + 4`. |
| `FUN_100a8dae` | `Sound_Unlink` / `Sound_ResetState` | Limpeza de estado interno, remoção de listas globais, reset de flags. |
| `FUN_10091bd9` | `FMOD_ReleaseResource_Debug` | **Wrapper crítico da FMOD.** Libera handles (`hStream`, `hSample`) com rastreamento de arquivo/linha (`vorbis.c` linhas 154 e 157). |
| `_memset` | `memset` | CRT standard. Zera a struct. |

### 6. Strings Globais Referenciadas
*   `s_C__dev_fmod360src_ogg_vorbis_vor_100ef49c` (Offset `0x100ef49c`)
    *   Conteúdo: `"C:\\dev\\fmod360\\src\\ogg\\vorbis\\vor..."` (caminho do fonte FMOD/Vorbis usado para debug).
    *   Indica compilação com **FMOD 3.60** (ou 3.7x) com suporte a Ogg Vorbis.

### 7. Pseudocódigo Limpo (C Anotado)

```c
// Tamanho da estrutura: 0x70 (112 bytes)
typedef struct SoundStruct {
    // 0x00 - 0x03: Provável vtable ou campo genérico
    void*       field_0;          
    // 0x04 - 0x07: Passado para Channel_Release
    void*       channelContext;    // +0x04
    // ... (gap 0x08 - 0x3F) ...
    // 0x40 - 0x43: Ponteiro para handle do canal FMOD (FSOUND_CHANNEL*)
    int*        pFmodChannel;      // +0x40
    // 0x44 - 0x47: Handle do Stream/Sample primário (FSOUND_STREAM* ou FSOUND_SAMPLE*)
    int         hPrimaryResource;  // +0x44
    // ... (gap 0x48 - 0x67) ...
    // 0x68 - 0x6B: Handle do Sample/Recurso secundário
    int         hSecondaryResource;// +0x68
    // ... (até 0x6F) ...
} SoundStruct; // Size 0x70

// Wrapper de debug da FMOD (inferido de FUN_10091bd9)
// void FMOD_ReleaseResource_Debug(int unused, int handle, const char* srcFile, int srcLine);

int __cdecl Sound_Free(SoundStruct* pSound)
{
    // 1. Se há canal ativo associado, para/libera o canal primeiro
    // Checa ponteiro (pSound->pFmodChannel) E se o handle interno (*pFmodChannel) é válido
    if (pSound->pFmodChannel != NULL && *pSound->pFmodChannel != 0) {
        // Passa o contexto do canal (offset +0x4 da struct principal)
        Channel_Release(&pSound->channelContext); // FUN_100af29d
    }

    // 2. Limpeza de estado interno / remoção de listas globais
    Sound_Unlink(pSound); // FUN_100a8dae

    // 3. Libera recurso primário (Stream ou Sample) via wrapper debug FMOD
    // Linha 154 (0x9A) no fonte FMOD vorbis.c
    if (pSound->hPrimaryResource != 0) {
        FMOD_ReleaseResource_Debug(
            0, 
            pSound->hPrimaryResource, 
            "C:\\dev\\fmod360\\src\\ogg\\vorbis\\vor...", // s_C__dev_fmod360src_ogg_vorbis_vor_100ef49c
            154 // 0x9A
        );
    }

    // 4. Libera recurso secundário (Sample/DSP) via wrapper debug FMOD
    // Linha 157 (0x9D) no fonte FMOD vorbis.c
    if (pSound->hSecondaryResource != 0) {
        FMOD_ReleaseResource_Debug(
            0, 
            pSound->hSecondaryResource, 
            "C:\\dev\\fmod360\\src\\ogg\\vorbis\\vor...", 
            157 // 0x9D
        );
    }

    // 5. Zera toda a estrutura (Defesa contra Use-After-Free / Double Free)
    memset(pSound, 0, sizeof(SoundStruct)); // 0x70 bytes

    return 0; // Sucesso
}
```

---
**Observações Finais:**
*   A função implementa o padrão **RAII/Destrutor** manual típico de C/Blitz3D para recursos de áudio FMOD.
*   A presença de **dois handles distintos** (`+0x44` e `+0x68`) liberados em linhas diferentes do `vorbis.c` sugere que a estrutura gerencia um **Stream** (para música longa) e um **Sample** (para efeitos curtos), ou um **Sample** e uma unidade **DSP/FX**, ou ainda suporte a **duplo buffer**.
*   O `memset` final é uma prática defensiva comum em engines C antigas (Blitz3D, Torque, idTech) para capturar acessos inválidos pós-destruição.