# Relatório de Análise: `FUN_100c3bb9`

## 1. Informações Gerais
*   **Endereço:** `0x100c3bb9`
*   **Convenção de Chamada:** `cdecl` (sem parâmetros, retorna `int`/`undefined4`)
*   **Nome Provável:** `ShutdownAudioSystem` / `CleanupFMOD` (inferência baseada em strings e chamadas)
*   **Retorno:** Constante `1` (sucesso/verdadeiro).

## 2. Parâmetros
*   **Nenhum.** A função opera exclusivamente sobre estado global.

## 3. Variáveis Globais e Estruturas (Offsets)

| Endereço | Tipo/Nome (Inferido) | Descrição |
| :--- | :--- | :--- |
| `DAT_10137a88` | `void*` / `FMOD_SYSTEM*` | Handle principal do sistema de áudio (FMOD). Se não-nulo, indica sistema inicializado. |
| `DAT_10100274` | `void (*)(void*)` | Ponteiro para função de liberação/fechamento do sistema FMOD (ex: `FMOD_System_Release` ou `FMOD_System_Close`). |
| `DAT_10100270` | `void (*)(const char*, int)` | Ponteiro para função de registro/desregistro de callback ou debug (ex: `FMOD_Debug_SetLevel` ou `FMOD_System_SetCallback`). |
| `s_FMOD_CDROMNOTIFY_1011b908` | `const char*` | String literal: `"FMOD_CDROMNOTIFY"`. Provavelmente identificador de callback de notificação de CD-ROM. |
| `DAT_101337e8` | `struct AudioChannel[?]` | Início de um array/pool de estruturas de canais de áudio (ou objetos de som). |
| `0x10137a88` | `int` / `void*` | **Limite superior do loop** (endereço da variável global `DAT_10137a88`). (inferência: uso do endereço da variável como sentinela de fim de array é incomum; ver nota na seção Passo a Passo). |
| `FUN_100c4362` | `void (*)(void*)` | Função de limpeza individual por elemento do array (ex: `Channel_Stop` / `Sound_Release`). |

**Estrutura Inferida (Elemento do Array):**
*   Tamanho do passo: `0xA4` (164 bytes).
*   Início: `0x101337e8`.
*   Fim (Límite do loop): Endereço `0x10137a88` (valor do ponteiro, não o conteúdo).

## 4. Chamadas Importantes

1.  `(*DAT_10100274)(DAT_10137a88)`: Libera/Fecha o handle principal do FMOD.
2.  `(*DAT_10100270)("FMOD_CDROMNOTIFY", 0)`: Desregistra callback de notificação de CD-ROM ou define nível de debug para 0.
3.  `FUN_100c4362(puVar1)`: Limpa cada entrada no pool de canais/sons (iterado com stride `0xA4`).

## 5. Passo a Passo (Lógica Reconstruída)

1.  **Verificação de Inicialização:** Checa se `DAT_10137a88` (handle do sistema FMOD) é não-nulo.
2.  **Liberação do Sistema Principal:** Se inicializado, chama a função apontada por `DAT_10100274` passando o handle do sistema. Em seguida, zera a global `DAT_10137a88`.
3.  **Limpeza de Callback/CD-ROM:** Chama a função apontada por `DAT_10100270` com a string `"FMOD_CDROMNOTIFY"` e valor `0` (desabilita/desregistra).
4.  **Iteração do Pool de Canais/Sons:**
    *   Inicializa ponteiro `puVar1` com `DAT_101337e8` (início do array).
    *   **Loop:** Enquanto o endereço atual de `puVar1` for **menor que `0x10137a88`** (endereço da variável global do handle do sistema):
        *   Chama `FUN_100c4362(puVar1)` para limpar o elemento.
        *   Avança `puVar1` em `0xA4` bytes (tamanho da estrutura).
    *   *Nota Crítica:* A condição de parada `(int)puVar1 < 0x10137a88` usa o **endereço fixo da variável global** como sentinela, não o valor armazenado nela. Isso implica que o array de canais (`DAT_101337e8`) está fisicamente localizado na memória logo antes da variável `DAT_10137a88` no segmento `.bss`/`.data`. (inferência forte baseada no layout de memória estático).
5.  **Retorno:** Retorna `1`.

## 6. Pseudocódigo Limpo

```c
// Definições de tipos inferidas para clareza
typedef void (*FMOD_ReleaseFunc)(void* systemHandle);
typedef void (*FMOD_CallbackFunc)(const char* name, int value);
typedef void (*Channel_CleanupFunc)(void* channelStruct);

// Globais (Endereços originais mantidos)
extern void*           g_pFMODSystem;          // DAT_10137a88
extern FMOD_ReleaseFunc g_pfnFMODRelease;      // DAT_10100274
extern FMOD_CallbackFunc g_pfnFMODCallback;    // DAT_10100270
extern char*           g_strCDROMNotify;       // s_FMOD_CDROMNOTIFY_1011b908 ("FMOD_CDROMNOTIFY")
extern char            g_audioChannelPool[];   // DAT_101337e8 (Início do array)
extern Channel_CleanupFunc Channel_Cleanup;    // FUN_100c4362

// Tamanho da estrutura de canal (stride do loop)
#define CHANNEL_STRUCT_SIZE 0xA4 

// Endereço final do pool (Sentinela: endereço da variável g_pFMODSystem)
#define CHANNEL_POOL_END_ADDR ((int)&g_pFMODSystem) // 0x10137a88

int ShutdownAudioSystem(void)
{
    // 1. Verifica se o sistema foi inicializado
    if (g_pFMODSystem != NULL)
    {
        // 2. Libera o sistema FMOD principal
        g_pfnFMODRelease(g_pFMODSystem);
        g_pFMODSystem = NULL;

        // 3. Desregistra/Desabilita callback de CD-ROM
        g_pfnFMODCallback(g_strCDROMNotify, 0);

        // 4. Limpa pool de canais/sons (Array estático entre g_audioChannelPool e &g_pFMODSystem)
        //    Layout de memória inferido: [g_audioChannelPool ... (CHANNEL_STRUCT_SIZE) ... &g_pFMODSystem]
        void* pCurrentChannel = g_audioChannelPool;
        
        while ((int)pCurrentChannel < CHANNEL_POOL_END_ADDR)
        {
            Channel_Cleanup(pCurrentChannel);
            pCurrentChannel = (char*)pCurrentChannel + CHANNEL_STRUCT_SIZE;
        }
    }

    return 1; // Sucesso
}
```