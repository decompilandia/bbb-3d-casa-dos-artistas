## Relatório de Análise: `FUN_1008cbab` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Nome Provável
**`WaitForResourceLoad`** / **`ProcessResourceLoadingState`** (inferência)
*   Função que gerencia um estado de carregamento assíncrono (provavelmente de mídia, texturas, sons ou nível), bloqueando a execução até que o estado atinja "Concluído" (valor 2).

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (fastcall) | `void*` / `int` | `context` / `param_1` | Ponteiro de contexto genérico (provavelmente `this` de um gerenciador de recursos ou estado do jogo). É apenas passado adiante no retorno. |

### 3. Variáveis Globais / Estruturas (Offsets)
Base de imagem assumida: `0x10000000`.

| Endereço | Offset (Relativo) | Tipo Provável | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `0x10133188` | `+0x133188` | `int` (estado) | `g_ResourceLoadState` | **Máquina de estados principal:** `0`=Inicial/Idle, `1`=Carregando/Processando, `2`=Concluído/Pronto. |
| `0x10133170` | `+0x133170` | `void*` / `struct` | `g_ResourceHandle` / `g_LoadContext` | Handle/Contexto passado para as APIs de carregamento (início/fim). |
| `0x1010012c` | `+0x10012c` | `int (*)(int*, int)` | `pfn_CheckLoadStatus` | Função que verifica status do carregamento. Recebe ponteiro para estado e flag (1). Retorna `0` (sucesso/iniciado), `2` (já pronto/erro específico). |
| `0x10100128` | `+0x100128` | `void (*)(void*)` | `pfn_StartLoad` | Inicia o carregamento assíncrono usando o handle em `g_ResourceHandle`. |
| `0x10099434` | `+0x99434` | `void (*)(void*)` | `pfn_RegisterCallback` / `pfn_SetCompletionHook` | Registra callback de conclusão (`LAB_1008cc29`). |
| `0x101000cc` | `+0x1000cc` | `void (*)(int)` | `pfn_PumpMessages` / `pfn_YieldCPU` | Processa mensagens do sistema / yield (argumento `1` = wait/processar). |
| `0x10100124` | `+0x100124` | `void (*)(void*)` | `pfn_EndLoad` / `pfn_FinalizeLoad` | Finaliza/limpa o carregamento (chamado quando estado == 2). |
| `0x1008cc29` | `+0x8cc29` | `void (*)()` | `Callback_OnLoadComplete` | Label/Endereço do callback chamado quando o carregamento termina (registrado via `FUN_10099434`). |

### 4. Passo a Passo (Lógica da Função)
1.  **Verificação Rápida (Fast Path):** Se `g_ResourceLoadState == 2` (Concluído), pula direto para finalização (LAB_1008cc1d).
2.  **Estado Inicial (0 - Idle):**
    *   Chama `pfn_CheckLoadStatus(&g_ResourceLoadState, 1)`.
    *   **Se retorno == 0 (Sucesso/Iniciado):**
        *   Chama `pfn_StartLoad(&g_ResourceHandle)` para iniciar efetivamente.
        *   Registra callback de conclusão via `FUN_10099434(&Callback_OnLoadComplete)`.
        *   Seta `g_ResourceLoadState = 2` (otimista? ou indica "iniciado com callback pendente").
        *   Vai para finalização.
    *   **Se retorno == 2 (Já pronto/Erro específico):** Seta `g_ResourceLoadState = 2` e vai para finalização.
3.  **Loop de Espera (Estado 1 - Carregando):**
    *   Enquanto `g_ResourceLoadState == 1`, chama `pfn_PumpMessages(1)` (bloqueia processando mensagens Windows/Blitz até callback mudar estado para 2).
4.  **Finalização (Estado 2):**
    *   Chama `pfn_EndLoad(&g_ResourceHandle)`.
    *   Retorna `param_1` inalterado.

### 5. Chamadas Importantes (Import Calls / Function Pointers)
*   **`pfn_CheckLoadStatus` (`DAT_1010012c`)**: Verifica se recurso pode ser carregado ou já está na fila.
*   **`pfn_StartLoad` (`DAT_10100128`)**: Dispara o load assíncrono (provavelmente `LoadMesh`, `LoadTexture`, `LoadSound` internos do Blitz3D).
*   **`FUN_10099434` (`pfn_RegisterCallback`)**: Hook de notificação assíncrona. Crucial para sair do loop `while(1)`.
*   **`pfn_PumpMessages` (`DAT_101000cc`)**: `PeekMessage`/`DispatchMessage` wrapper do Blitz3D (`System::ProcessEvents` ou similar). Mantém janela responsiva durante load.
*   **`pfn_EndLoad` (`DAT_10100124`)**: Libera handles temporários, incrementa refcounts, move recurso para pool ativo.
*   **`Callback_OnLoadComplete` (`LAB_1008cc29`)**: **(Inferência)** Provavelmente seta `g_ResourceLoadState = 2` internamente.

### 6. Pseudocódigo Limpo (C Style)

```c
// Definições de Estado (Inferência)
#define LOAD_STATE_IDLE       0
#define LOAD_STATE_LOADING    1
#define LOAD_STATE_DONE       2

// Protótipos das funções de ponteiro global (Inferência de assinatura)
typedef int  (__fastcall *PFN_CHECK_STATUS)(int* pState, int flag);
typedef void (__fastcall *PFN_START_LOAD)(void* pHandle);
typedef void (__fastcall *PFN_REGISTER_CB)(void* pCallback);
typedef void (__fastcall *PFN_PUMP_MSGS)(int bWait);
typedef void (__fastcall *PFN_END_LOAD)(void* pHandle);

// Globais (Endereços fixos do binário)
int*       g_ResourceLoadState   = (int*)0x10133188;
void*      g_ResourceHandle      = (void*)0x10133170;
PFN_CHECK_STATUS  pfn_CheckLoadStatus  = (PFN_CHECK_STATUS)0x1010012C;
PFN_START_LOAD    pfn_StartLoad        = (PFN_START_LOAD)0x10100128;
PFN_REGISTER_CB   pfn_RegisterCallback = (PFN_REGISTER_CB)0x10099434;
PFN_PUMP_MSGS     pfn_PumpMessages     = (PFN_PUMP_MSGS)0x101000CC;
PFN_END_LOAD      pfn_EndLoad          = (PFN_END_LOAD)0x10100124;
void*       Callback_OnLoadComplete = (void*)0x1008CC29; // LAB_1008cc29

void* __fastcall WaitForResourceLoad(void* context)
{
    // 1. Fast Path: Já carregado?
    if (*g_ResourceLoadState == LOAD_STATE_DONE) {
        goto FINALIZE;
    }

    // 2. Estado Inicial: Iniciar carregamento
    if (*g_ResourceLoadState == LOAD_STATE_IDLE) 
    {
        // Verifica se pode iniciar (ex: arquivo existe, não está em uso)
        // flag=1 pode significar "async" ou "create_if_missing"
        int status = pfn_CheckLoadStatus(g_ResourceLoadState, 1);

        if (status == 0) // Sucesso: Iniciou assíncrono
        {
            pfn_StartLoad(g_ResourceHandle);           // Dispara I/O
            pfn_RegisterCallback(Callback_OnLoadComplete); // Seta hook para mudar estado p/ 2
            *g_ResourceLoadState = LOAD_STATE_DONE;    // (Inferência) Estado otimista ou "Iniciado com Callback"
            goto FINALIZE;
        }
        
        if (status == 2) // Já carregado / Erro controlado / Cache hit
        {
            *g_ResourceLoadState = LOAD_STATE_DONE;
        }
        // Se status == 1 (ou outro), cai no loop abaixo? 
        // Nota: O código original não trata status==1 explicitamente aqui, 
        // mas se CheckLoadStatus retorna 1, o estado global provavelmente já virou 1 (LOADING).
    }

    // 3. Loop de Bloqueio (Spin-wait com Pump de Mensagens)
    // Processa mensagens Windows enquanto o callback assíncrono não seta DONE (2)
    while (*g_ResourceLoadState == LOAD_STATE_LOADING) 
    {
        pfn_PumpMessages(1); // 1 = Wait/Block até msg chegar (GetMessage/PeekMessage loop)
    }

    // 4. Verificação final de segurança
    if (*g_ResourceLoadState != LOAD_STATE_DONE) 
    {
        return context; // Falha/Timeout/Cancelado? Retorna sem finalizar.
    }

FINALIZE:
    // 5. Limpeza/Commit do recurso
    pfn_EndLoad(g_ResourceHandle);
    
    return context;
}
```

---

### Observações Finais (Inferências)
1.  **Arquitetura Assíncrona:** O Blitz3D (BBB3D) usa carregamento assíncrono nativo para assets grandes. Esta função é o *gatekeeper* síncrono: "Não prossiga até este asset estar pronto".
2.  **Estado `2` Duplo:** O código seta `State = 2` logo após `StartLoad` **E** o callback provavelmente seta `2` novamente. Isso sugere que `State=2` significa "Requisição Processada (Sucesso ou Falha conhecida)", não necessariamente "Bytes no VRAM". `EndLoad` faz o commit real.
3.  **`param_1` Inalterado:** Padrão `__fastcall` onde `ECX` é `this` ou contexto. A função atua como método `void* Manager::SyncLoad(void* ctx)`.
4.  **`DAT_101000cc` (PumpMessages):** Essencial em single-threaded games para não travar a janela (WM_PAINT, WM_QUIT) durante loads longos.
5.  **`LAB_1008cc29`:** Endereço imediato após o fim desta função (`FUN_1008cbab` termina em `1008cc27` aprox). Provavelmente um `thunk` ou `stub` assembly: `mov [g_ResourceLoadState], 2; ret`.