# Relatório de Análise: `FUN_1001f5db`

## 1. Informações Gerais
*   **Endereço:** `0x1001f5db`
*   **Convenção de Chamada:** `cdecl` (padrão Blitz3D/BBB3D), sem parâmetros, sem retorno (`void`).
*   **Nome Provável:** `Game_Shutdown` ou `CleanupAndExit` (inferência). A função executa rotinas de finalização, reseta flags de estado e chama um ponteiro de função de "destruição" (`Release`/`Shutdown`) armazenado em uma estrutura global, sugerindo o encerramento do motor ou de um módulo principal.

## 2. Parâmetros
*   **Nenhum.** A função não acessa parâmetros da pilha (`[esp+...]`).

## 3. Variáveis Globais e Estruturas (Offsets)

| Endereço | Tipo/Definição (inferida) | Descrição / Uso na Função |
| :--- | :--- | :--- |
| `DAT_100fad74` | `int` (Global State Flag) | Verificado se igual a `3`. Possivelmente estado "Jogo Rodando" ou "Nível Carregado" (inferência). |
| `DAT_100d1278` | `void (*)(int)` (Function Pointer) | Ponteiro para função chamada com argumento `0` se `DAT_100fad74 == 3`. Provavelmente `SetGameState` ou `PauseEngine` (inferência). |
| `DAT_100fae06` | `char` / `bool` (Flag) | Setado para `1` (true) no início, resetado para `0` (false) no final. Flag de "Em Finalização" / "Shutdown In Progress" (inferência). |
| `DAT_100fae05` | `char` / `bool` (Flag) | Setado para `0` (false) no meio da execução. Flag de "Loop Ativo" / "Running Flag" (inferência). |
| `DAT_100fad60` | `void ***` / `IUnknown**` (Interface Pointer) | Ponteiro para uma **tabela de funções virtuais (vtable)**. Se não nulo, chama o **primeiro método** (`offset 0x0`). Padrão COM/Blitz3D: `Release()` ou `Shutdown()` (inferência). |

## 4. Chamadas Importantes (Sub-rotinas Internas)

| Endereço | Nome Provável | Contexto |
| :--- | :--- | :--- |
| `FUN_1001f538` | `Cleanup_Resources` / `FreeLevelData` | Limpeza de assets, malhas, texturas, sons do nível atual (inferência). |
| `FUN_1001f519` | `Cleanup_Entities` / `FreeEntityList` | Liberação de entidades/atores do mundo (inferência). |
| `FUN_1001f4fa` | `Cleanup_Renderer` / `ResetGraphics` | Reset do dispositivo gráfico, buffers, shaders (inferência). |

## 5. Passo a Passo (Lógica de Alto Nível)

1.  **Verificação de Estado Crítico:** Checa se `DAT_100fad74` é `3`.
    *   Se verdadeiro: Chama `DAT_100d1278(0)`. Provavelmente notifica o motor para parar loops de renderização/áudio ou mudar para estado "Menu/Desligado".
2.  **Sinalização de Início de Shutdown:** Seta `DAT_100fae06 = 1`. Impede reentrância ou sinaliza para outras threads/sistemas que o desligamento começou.
3.  **Cascata de Limpeza (Ordem Específica):**
    1.  Chama `FUN_1001f538` (Recursos/Level).
    2.  Chama `FUN_1001f519` (Entidades/Objetos).
    3.  Chama `FUN_1001f4fa` (Renderizador/Gráficos).
4.  **Finalização de Flags:** Seta `DAT_100fae05 = 0` (Para loop principal) e `DAT_100fae06 = 0` (Fim do shutdown).
5.  **Liberação da Interface Principal (COM Style):** Verifica se `DAT_100fad60` (ponteiro para vtable) não é nulo.
    *   Se válido: Executa **salto indireto** para `(*DAT_100fad60)[0]` (Primeiro método da vtable). Em Blitz3D/BBB3D, isso costuma ser `Release()` do objeto `BBEngine` ou `TGame`.
    *   **Nota:** O `return` após o salto indica que a função chamada **não retorna** (ex: `ExitProcess`, `longjmp`, ou loop infinito) ou que a pilha foi desfeita pela chamada virtual.
6.  **Retorno Padrão:** Se `DAT_100fad60` for nulo, retorna ao chamador (`ret`).

## 6. Pseudocódigo Limpo (C Style)

```c
// Globals (Endereços originais mantidos para referência)
extern int      g_GameState;          // 0x100fad74
extern void   (*g_StateCallback)(int); // 0x100d1278
extern char     g_bIsShuttingDown;    // 0x100fae06
extern char     g_bMainLoopActive;    // 0x100fae05
extern void   **g_pEngineVTable;      // 0x100fad60 (Ponteiro para VTable: void*** -> primeiro elemento é vtable)

// Protótipos das sub-rotinas (Nomes inferidos)
void Cleanup_LevelResources(void);    // FUN_1001f538
void Cleanup_Entities(void);          // FUN_1001f519
void Cleanup_Renderer(void);          // FUN_1001f4fa

void Game_Shutdown(void)
{
    // 1. Notifica mudança de estado se estiver no estado '3' (ex: IN_GAME)
    if (g_GameState == 3) {
        g_StateCallback(0); // Ex: PauseEngine(0) ou SetState(MENU)
    }

    // 2. Trava reentrância / Sinaliza Shutdown
    g_bIsShuttingDown = 1;

    // 3. Limpeza em cascata (Ordem: Recursos -> Entidades -> Renderer)
    Cleanup_LevelResources();
    Cleanup_Entities();
    Cleanup_Renderer();

    // 4. Desliga flags de execução principal
    g_bMainLoopActive = 0;
    g_bIsShuttingDown = 0;

    // 5. Libera Interface Principal (Padrão COM: VTable[0] == Release/Shutdown)
    //    AVISO: Esta chamada geralmente NÃO RETORNA (ExitProcess / longjmp)
    if (g_pEngineVTable != NULL) {
        // (*g_pEngineVTable)[0]()  == g_pEngineVTable[0][0]()
        // Equivalente a: g_pEngine->Release();
        ((void(*)())g_pEngineVTable[0])(); 
        // Não há retorno esperado aqui (inferência baseada no fluxo de controle do asm)
    }

    // 6. Fallback se engine não inicializada
    return;
}
```

## 7. Observações Finais
*   **Padrão Blitz3D/BBB3D:** O uso de `DAT_100fad60` como `void***` (ponteiro para ponteiro de vtable) e a chamada do offset `0` é a assinatura clássica de `IUnknown::Release` ou `TObject::Release` nesses engines. O fato de o código não esperar retorno (`jmp` indireto tratado como `call` + `return` imediato na função pai) sugere fortemente que o método destrói o contexto de execução ou chama `ExitProcess`.
*   **Ordem de Limpeza:** A ordem `Resources -> Entities -> Renderer` é lógica: entidades podem referenciar recursos; renderer deve ser o último a ser desligado pois as limpezas anteriores podem precisar emitir comandos de draw/flush.
*   **Flags `DAT_100fae05/06`:** Provavelmente usadas no `MainLoop` (`while(g_bMainLoopActive)`) e em callbacks de janela (`WM_CLOSE` checa `g_bIsShuttingDown` para ignorar).