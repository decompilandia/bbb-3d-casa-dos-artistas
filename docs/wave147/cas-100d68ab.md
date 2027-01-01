# Relatório de Análise: `FUN_100d68ab`

## 1. Identificação
*   **Endereço:** `0x100d68ab`
*   **Nome Provável:** `Audio_Shutdown` ou `SoundSystem_Cleanup` (inferência)
*   **Convenção de Chamada:** `cdecl` / `stdcall` (sem parâmetros, retorna `int`)
*   **Contexto:** Jogo Blitz3D (BBB3D/Casa dos Artistas) — rotina de liberação de recursos de áudio (FMOD).

---

## 2. Parâmetros
**Nenhum.** A função opera exclusivamente sobre variáveis globais.

---

## 3. Variáveis Globais / Estruturas (Offsets)

| Endereço | Nome Simbólico (Sugerido) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x1013aa40` | `g_pMusicStream` / `g_hBGM` | `FMUSIC_MODULE*` / `FSOUND_STREAM*` | Handle da música principal (stream/módulo). |
| `0x1013aa48` | `g_pSoundEffect1` / `g_hSFX_A` | `FSOUND_SAMPLE*` | Handle do primeiro efeito sonoro / banco de sons. |
| `0x1013aa4c` | `g_pSoundEffect2` / `g_hSFX_B` | `FSOUND_SAMPLE*` | Handle do segundo efeito sonoro / banco de sons. |

> **Nota:** Os offsets `0x1013aa40`, `0x1013aa48`, `0x1013aa4c` estão espaçados em 8 bytes (ponteiros de 32 bits + possível padding/align ou estrutura maior).

---

## 4. Chamadas Importantes (Imports/Internas)

| Endereço | Nome Simbólico (Sugerido) | Descrição |
| :--- | :--- | :--- |
| `FUN_100d2588` | `Audio_LogRelease` / `FMOD_ReleaseWithDebug` | Wrapper de liberação FMOD (`FSOUND_Stream_Close` / `FSOUND_Sample_Free` / `FMUSIC_FreeSong`) com logging de arquivo/linha (`s_F__dev_fmodsrc372win_src_fsound__1011ec20`). |
| `FUN_100eedc7` | `Audio_MixerShutdown` / `FSOUND_Close` | Finaliza o sistema de mixer/saída de áudio (FMOD). |
| `FUN_100eea73` | `Audio_EngineShutdown` / `Audio_FreeInternalBuffers` | Libera buffers internos, listas de canais ou estado global do motor de áudio do jogo. |

**String de Debug:** `s_F__dev_fmodsrc372win_src_fsound__1011ec20` → Caminho fonte FMOD: `F:\dev\fmodsrc372win\src\fsound\...` (usada para log de erro/assert na liberação).

---

## 5. Passo a Passo (Lógica da Função)

1.  **Verifica e Libera Música Principal (`DAT_1013aa40`)**
    *   Se o handle não for nulo:
        *   Chama `FUN_100d2588(0, handle, debug_str, 900)`.
        *   Zera a global `DAT_1013aa40`.
    *   *Linha 900 no fonte FMOD costuma corresponder a `FSOUND_Stream_Close` ou `FMUSIC_FreeSong`.*

2.  **Verifica e Libera Efeito Sonoro 1 (`DAT_1013aa48`)**
    *   Se o handle não for nulo:
        *   Chama `FUN_100d2588(0, handle, debug_str, 0x385)` (901 decimal).
        *   Zera a global `DAT_1013aa48`.
    *   *Linha 901 (`0x385`) no fonte FMOD costuma corresponder a `FSOUND_Sample_Free`.*

3.  **Verifica e Libera Efeito Sonoro 2 (`DAT_1013aa4c`)**
    *   Se o handle não for nulo:
        *   Chama `FUN_100d2588(0, handle, debug_str, 0x386)` (902 decimal).
        *   Zera a global `DAT_1013aa4c`.

4.  **Finaliza Subsistemas de Áudio**
    *   Chama `FUN_100eedc7()` → Desliga mixer/output (ex: `FSOUND_Close`).
    *   Chama `FUN_100eea73()` → Limpeza final de estado/buffers do wrapper do jogo.

5.  **Retorno**
    *   Retorna `1` (Sucesso / `TRUE`).

---

## 6. Pseudocódigo Limpo (C Style)

```c
// Retorna: 1 (Sucesso), 0 (Falha - não observado aqui)
int Audio_Shutdown(void)
{
    // 1. Libera Stream/Música de Fundo (BGM)
    if (g_pMusicStream != NULL) {
        // Linha 900: Provavelmente FSOUND_Stream_Close ou FMUSIC_FreeSong
        Audio_LogRelease(0, g_pMusicStream, "F:\\dev\\fmodsrc372win\\src\\fsound\\...", 900);
        g_pMusicStream = NULL;
    }

    // 2. Libera Sample/Banco SFX Primário
    if (g_pSoundEffect1 != NULL) {
        // Linha 901 (0x385): Provavelmente FSOUND_Sample_Free
        Audio_LogRelease(0, g_pSoundEffect1, "F:\\dev\\fmodsrc372win\\src\\fsound\\...", 901);
        g_pSoundEffect1 = NULL;
    }

    // 3. Libera Sample/Banco SFX Secundário
    if (g_pSoundEffect2 != NULL) {
        // Linha 902 (0x386): Provavelmente FSOUND_Sample_Free
        Audio_LogRelease(0, g_pSoundEffect2, "F:\\dev\\fmodsrc372win\\src\\fsound\\...", 902);
        g_pSoundEffect2 = NULL;
    }

    // 4. Desinicializa Hardware/Mixer FMOD (FSOUND_Close)
    Audio_MixerShutdown();        // FUN_100eedc7

    // 5. Libera estruturas internas do wrapper do jogo
    Audio_EngineShutdown();       // FUN_100eea73

    return 1; // TRUE
}
```

---

## 7. Observações Finais (Inferências)

*   **Ordem de Liberação:** A ordem (Streams → Samples → `FSOUND_Close`) segue a recomendação da API FMOD 3.x.
*   **Parâmetro `0` em `FUN_100d2588`:** Provavelmente indica "não é erro fatal" ou "canal padrão", já que a liberação esperada não deve falhar criticamente no shutdown.
*   **Blitz3D + FMOD:** O Blitz3D usa FMOD internamente. Esta função parece ser o *hook* de desligamento do motor ou de um wrapper customizado (`BBB3D`) para garantir limpeza explícita antes de sair do jogo ou trocar de nível.
*   **Globais Zeradas:** Essencial para evitar *double-free* se a rotina de shutdown for chamada múltiplas vezes (ex: mudança de nível).