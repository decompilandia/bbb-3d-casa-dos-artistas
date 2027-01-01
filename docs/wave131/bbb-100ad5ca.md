# Relatório de Análise: `FUN_100ad5ca` (Blitz3D - BBB3D/Casa dos Artistas)

## 1. Informações Gerais
*   **Endereço:** `0x100ad5ca`
*   **Convenção de Chamada:** `__fastcall` (parâmetro `param_1` em `ECX`)
*   **Retorno:** `undefined4` (sempre retorna `1` / `TRUE`)
*   **Nome Provável:** `ShutdownDirectSound` ou `CleanupAudioResources` (inferência baseada na liberação de interfaces DirectSound e buffers).

## 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `undefined4` | Valor passado para notificação de parada (provavelmente `DSBSTATUS_STOPPED` ou similar), usado apenas se flag específica estiver ativa. |

## 3. Variáveis Locais
| Offset (EBP) | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `-0x8` | `local_8` | `undefined4` | Cópia de `param_1`; sobrescrita com `0xFFFFD8F0` se flag `0x20` ativa. |

## 4. Globais e Estruturas (Offsets Conhecidos)
> **Nota:** Endereços base `0x1011e000` (segmento `.data`/`bss` provável). Offsets relativos ao base do módulo (`0x10000000`).

| Endereço Absoluto | Offset Relativo | Nome Simbólico (inferido) | Tipo | Descrição / Uso no Código |
| :--- | :--- | :--- | :--- | :--- |
| `0x1011e79c` | `0x11e79c` | `g_AudioFlags` / `DAT_1011e79c` | `DWORD` (byte acessado) | Flags de estado do áudio. Bit `0x20` (bit 5) controla notificação de parada. |
| `0x1011e394` | `0x11e394` | `g_pPrimaryBuffer` / `DAT_1011e394` | `IDirectSoundBuffer*` (vtable ptr) | Buffer primário do DirectSound. Liberado via `Release` (offset vtable `+8`). |
| `0x1011e7a0` | `0x11e7a0` | `g_pDirectSound` / `DAT_1011e7a0` | `IDirectSound*` (vtable ptr) | Objeto principal DirectSound. Liberado via `Release` (offset vtable `+8`). |
| `0x1011e390` | `0x11e390` | `g_hNotifyEvent` / `DAT_1011e390` | `HANDLE` | Handle de evento de notificação (provavelmente `CreateEvent`). Fechado via `FUN_1008ac27` (wrapper `CloseHandle`). |
| `0x100d3960` | `0x0d3960` | `GUID_DSBPOSITIONNOTIFY` / `DAT_100d3960` | `GUID` (referência) | GUID passado para `SetNotificationPositions` (offset vtable `+0x10`). Provavelmente `GUID_DSBPOSITIONNOTIFY` ou similar para `IDirectSoundNotify`. |

### Estrutura de VTable (COM/DirectSound) - Inferência Padrão
```c
// IDirectSound / IDirectSoundBuffer VTable Layout (Padrão COM)
struct IVTable {
    void* QueryInterface;   // +0x00
    void* AddRef;           // +0x04
    void* Release;          // +0x08  <-- Usado em DAT_1011e394 e DAT_1011e7a0
    // ... outros métodos ...
    void* SetNotificationPositions; // +0x10 <-- Usado em DAT_1011e394 (via IDirectSoundNotify)
};
```

## 5. Chamadas Importantes (Import Calls / VCalls)
| Endereço / Offset | Função / Método | Convenção | Descrição |
| :--- | :--- | :--- | :--- |
| `VTable + 0x10` | `IDirectSoundNotify::SetNotificationPositions` | `thiscall` | Registra/Atualiza posições de notificação. Chamado com `dwFlags=5` (inferência: `DSBPN_OFFSETSTOP`), `lOffset=0`, `hEventNotify=0`, `lplpvContext=&local_8`, `dwSize=4`. |
| `VTable + 0x08` | `IUnknown::Release` | `thiscall` | Decrementa contagem de referência e libera objeto COM. Chamado para Buffer Primário e Objeto DirectSound. |
| `0x1008ac27` | `FUN_1008ac27` (Wrapper `CloseHandle`) | `stdcall` / `cdecl` | Fecha handle do kernel (`g_hNotifyEvent`). |

## 6. Análise Passo a Passo
1.  **Inicialização Local:** Copia `param_1` para `local_8`.
2.  **Verificação de Flag (`g_AudioFlags & 0x20`):**
    *   Se verdadeiro: Prepara notificação de parada.
    *   Define `local_8 = 0xFFFFD8F0` (valor sentinela / status específico, inferência: `DSBSTATUS_TERMINATED` ou código interno).
    *   Chama `SetNotificationPositions` no buffer primário (`g_pPrimaryBuffer`) via vtable `+0x10`.
    *   Parâmetros: `GUID` (data `0x100d3960`), `dwFlags=5`, `lOffset=0`, `hEventNotify=0`, `pvContext=&local_8`, `cbContext=4`.
3.  **Liberação do Buffer Primário (`g_pPrimaryBuffer`):**
    *   Verifica se ponteiro não é nulo.
    *   Chama `Release` (vtable `+0x08`).
    *   Zera global `g_pPrimaryBuffer`.
4.  **Liberação do Objeto DirectSound (`g_pDirectSound`):**
    *   Verifica se ponteiro não é nulo.
    *   Chama `Release` (vtable `+0x08`).
    *   Zera global `g_pDirectSound`.
5.  **Fechamento do Handle de Evento (`g_hNotifyEvent`):**
    *   Verifica se handle não é nulo/zero.
    *   Chama `FUN_1008ac27` (provavelmente `CloseHandle`).
    *   Zera global `g_hNotifyEvent`.
6.  **Retorno:** Retorna `1` (Sucesso).

## 7. Pseudocódigo Limpo (C Anotado)

```c
// Definições de tipos inferidas para clareza
typedef struct IDirectSound       IDirectSound;
typedef struct IDirectSoundBuffer IDirectSoundBuffer;
typedef void* HANDLE;
typedef unsigned long DWORD;
typedef long HRESULT;

// Flags inferidas
#define AUDIO_FLAG_NOTIFY_STOP  0x20 // Bit 5 de g_AudioFlags
#define DSBPN_OFFSETSTOP        0x05 // Inferido para dwFlags=5 em SetNotificationPositions
#define DSBSTATUS_TERMINATED    0xFFFFD8F0 // Inferido para local_8 (0xFFFFD8F0)

// Globais (Endereços reais mantidos para referência)
extern BYTE   g_AudioFlags;        // 0x1011e79c
extern IDirectSoundBuffer* g_pPrimaryBuffer; // 0x1011e394
extern IDirectSound*       g_pDirectSound;   // 0x1011e7a0
extern HANDLE              g_hNotifyEvent;   // 0x1011e390
extern GUID                GUID_DSBPOSITIONNOTIFY; // 0x100d3960 (Dados no .rdata)

// Wrapper CloseHandle inferido
void CloseHandleWrapper(HANDLE hHandle); // 0x1008ac27

// VTable Offsets Padrão COM
#define VTABLE_RELEASE               0x08
#define VTABLE_SETNOTIFICATIONPOS    0x10 // IDirectSoundNotify::SetNotificationPositions

int __fastcall ShutdownDirectSound(DWORD dwStopContext)
{
    DWORD dwNotifyContext = dwStopContext; // local_8

    // 1. Notificação de parada condicional
    if (g_AudioFlags & AUDIO_FLAG_NOTIFY_STOP)
    {
        // Define contexto especial para notificação de "parada forçada/fim"
        dwNotifyContext = DSBSTATUS_TERMINATED; // 0xFFFFD8F0

        // Chama IDirectSoundNotify::SetNotificationPositions no Buffer Primário
        // Parâmetros: (this, pGuid, dwFlags, lOffset, hEventNotify, pvContext, cbContext)
        // dwFlags=5 (DSBPN_OFFSETSTOP?), hEventNotify=0 (usa contexto direto?)
        HRESULT hr = g_pPrimaryBuffer->lpVtbl->SetNotificationPositions(
            g_pPrimaryBuffer,
            &GUID_DSBPOSITIONNOTIFY, // DAT_100d3960
            DSBPN_OFFSETSTOP,        // 5
            0,                       // lOffset
            NULL,                    // hEventNotify
            &dwNotifyContext,        // pvContext (aponta para local_8 modificado)
            sizeof(DWORD)            // 4
        );
        // (Retorno de hr ignorado no original)
    }

    // 2. Libera Buffer Primário (IDirectSoundBuffer::Release)
    if (g_pPrimaryBuffer != NULL)
    {
        g_pPrimaryBuffer->lpVtbl->Release(g_pPrimaryBuffer); // Offset +8
        g_pPrimaryBuffer = NULL;
    }

    // 3. Libera Objeto DirectSound Principal (IDirectSound::Release)
    if (g_pDirectSound != NULL)
    {
        g_pDirectSound->lpVtbl->Release(g_pDirectSound); // Offset +8
        g_pDirectSound = NULL;
    }

    // 4. Fecha Handle de Evento de Notificação
    if (g_hNotifyEvent != NULL)
    {
        CloseHandleWrapper(g_hNotifyEvent); // FUN_1008ac27
        g_hNotifyEvent = NULL;
    }

    return 1; // TRUE / Sucesso
}
```

## 8. Observações Finais
*   A função realiza **limpeza completa do subsistema DirectSound** (Objeto principal, Buffer Primário, Evento de Sync).
*   O bloco condicional (`0x20`) sugere um caminho de **desligamento "gracioso" ou notificado** (ex: fim de música, troca de nível), onde o jogo avisa o buffer para parar em posição específica (`OFFSETSTOP`) antes de liberar.
*   `0xFFFFD8F0` é um valor negativo grande (`-10000` decimal), típico de códigos de status internos ou `HRESULT` personalizados para "Stopped/Terminated" (inferência).
*   `FUN_1008ac27` é assumido como wrapper de `CloseHandle` por contexto de limpeza de `HANDLE`.