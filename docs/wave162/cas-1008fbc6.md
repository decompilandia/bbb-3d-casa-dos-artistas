## Relatório de Análise: `FUN_1008fbc6`

### 1. Informações Gerais
*   **Endereço:** `0x1008FBC6`
*   **Convenção de Chamada:** `__cdecl` (limpeza de pilha pelo chamador, uso de `EBP` para frame pointer).
*   **Nome Provável:** `Game_Init` ou `Main_EntryPoint` (inferência: padrão de inicialização de motor Blitz3D, configuração de callbacks e estado global).
*   **Retorno:** `undefined4` (provavelmente `int` ou handle do objeto principal/jogo).

### 2. Parâmetros e Variáveis Locais (Stack Frame `EBP`)

| Offset (EBP) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+8` | `undefined4` | `param_1` / `hInstance` | Parâmetro de entrada (provavelmente `hInstance` do `WinMain` ou ponteiro de configuração). |
| `-4` | `undefined4` | `state_flag` / `cookie` | Variável local usada como flag de estado/cookie de exceção (SEH). Iniciada em `0`, finalizada em `-1`. |
| `-0xC` | `void **` | `prev_SEH` | Ponteiro para o registro anterior da lista de exceção (SEH frame). |

### 3. Globais e Estruturas Acessadas

| Endereço | Símbolo (Ghidra) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x101331C4` | `DAT_101331c4` | `undefined4` (Global) | **Variável Global Crítica.** Armazena o valor de `param_1` (`hInstance` ou contexto). Provavelmente `g_hInstance` ou `g_pGameContext`. |
| `N/A` | `ExceptionList` | `void **` (FS:[0]) | Cabeça da lista de exceção estruturada (SEH) do thread. Manipulada no epílogo. |

### 4. Chamadas Importantes (Import Calls / Internas)

| Endereço | Função | Nome Provável / Função | Análise |
| :--- | :--- | :--- | :--- |
| `0x10099A6C` | `FUN_10099a6c` | `System_Init` / `BB3D_Startup` | Inicialização baixa do motor (memória, subsistemas). |
| `0x1008CBAB` | `FUN_1008cbab` | `Game_PreInit` / `Resources_Load` | Inicialização específica do jogo (assets, config). |
| `0x1002C9E0` | `FUN_1002c9e0` | `Graphics_Init` / `BB3D_GraphicsStart` | Configuração do dispositivo gráfico (DirectX/OpenGL), janela, modo de vídeo. |
| `0x10099434` | `FUN_10099434` | `Event_SetCallback` / `BB3D_SetMainLoop` | **Registro do Loop Principal.** Recebe `FUN_1008FCFE` como ponteiro de função (callback). |
| `0x1008FCFE` | `FUN_1008fcfe` | `Game_MainLoop` / `MainLoopCallback` | Função de callback passada para o gerenciador de eventos (provavelmente o loop `Update/Render`). |
| `0x1008CC47` | `FUN_1008cc47` | `Game_PostInit` / `Cleanup_Init` | Finalização da fase de init / registro de rotinas de saída (`atexit`). |

### 5. Passo a Passo (Análise Lógica)

1.  **Prologo & SEH:** Função padrão com frame pointer (`EBP`). Configura frame de exceção (escrita em `FS:[0]` implícita pelo compilador, restaurada no final via `ExceptionList`).
2.  **Inicialização do Motor:** Chama `FUN_10099A6C` (inicialização core do Blitz3D).
3.  **Pré-Inicialização do Jogo:** Chama `FUN_1008CBAB` (carregamento de dados, scripts, config).
4.  **Armazenamento de Contexto:** Salva o parâmetro de entrada (`[EBP+8]`) na variável local `[EBP-4]` (inicialmente 0, depois sobrescrito) e **na global `DAT_101331C4`**. Isso torna o handle/contexto acessível globalmente.
5.  **Inicialização Gráfica:** Chama `FUN_1002C9E0` (cria janela, device 3D).
6.  **Registro do Loop Principal:** Chama `FUN_10099434` passando `FUN_1008FCFE` como argumento. **Ponto crucial:** Instala a função de callback que rodará o jogo (Update/Render).
7.  **Finalização da Init:** Seta flag local `[EBP-4] = -1` (marca init concluído/sucesso).
8.  **Pós-Inicialização:** Chama `FUN_1008CC47` (hooks de limpeza, registro de `atexit`).
9.  **Epílogo & Retorno:** Restaura `ExceptionList` (SEH), retorna o valor original do parâmetro (`uVar1` / `param_1`).

### 6. Pseudocódigo Limpo (Reconstruído)

```c
// Endereço: 0x1008FBC6
// Convenção: cdecl
// Inferência: Função principal de inicialização do jogo (equivalente a WinMain -> GameInit)

int Game_Init(void* hInstance_or_Context) // Parâmetro em [EBP+8]
{
    // Variáveis locais
    int init_cookie = 0;          // [EBP-4]
    void* prev_seh_handler;       // [EBP-0xC] (Gerenciado pelo compilador/SEH)

    // 1. Inicialização Core do Motor (Blitz3D Subsystems)
    System_Init();                // FUN_10099a6c

    // 2. Pré-Inicialização Específica do Jogo (Assets, Configs)
    Game_PreInit();               // FUN_1008cbab

    // 3. Armazena contexto global (hInstance ou ponteiro de config)
    //    Inferência: DAT_101331C4 é g_hInstance ou g_pGameContext
    g_GlobalContext = hInstance_or_Context; // DAT_101331c4 = uVar1
    init_cookie = (int)hInstance_or_Context;  // [EBP-4] = uVar1 (parece redundante, mas faz parte do frame)

    // 4. Inicialização Gráfica (Janela, Device, Modo Vídeo)
    Graphics_Init();              // FUN_1002c9e0

    // 5. REGISTRA O LOOP PRINCIPAL
    //    Inferência: FUN_10099434 registra callback de idle/frame.
    //    FUN_1008FCFE é o Game_MainLoop (Update + Render).
    Event_RegisterMainLoopCallback(Game_MainLoop); // FUN_10099434(FUN_1008fcfe)

    // 6. Marca inicialização completa (cookie = -1)
    init_cookie = -1;             // [EBP-4] = 0xFFFFFFFF

    // 7. Pós-Inicialização / Registro de Cleanup (atexit)
    Game_PostInit();              // FUN_1008cc47

    // 8. Restaura SEH e Retorna
    //    ExceptionList = prev_seh_handler; // Feito automaticamente no epílogo asm
    return (int)hInstance_or_Context;
}
```

### 7. Observações Finais
*   **Padrão Blitz3D:** O fluxo `System_Init -> Graphics_Init -> SetCallback(MainLoop)` é a assinatura clássica de entrada de executáveis Blitz3D (`.exe` compilados).
*   **Global `DAT_101331C4`:** É o anchor global mais importante desta função. Qualquer outra função que precise do `hInstance` ou contexto raiz provavelmente lê este endereço.
*   **Callback `FUN_1008FCFE`:** Deve ser analisada em seguida; ela contém o `while(!KeyHit(1)) { UpdateWorld(); RenderWorld(); }` típico.
*   **SEH:** A manipulação de `ExceptionList` no final indica compilação com `/EHsc` (C++ Exceptions) ou uso de `__try/__finally` no código fonte original (Blitz3D usa C++ backend).