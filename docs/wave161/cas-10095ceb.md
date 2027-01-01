## Relatório de Análise: `FUN_10095ceb`

### 1. Informações Gerais
*   **Endereço:** `0x10095CEB`
*   **Convenção de Chamada:** `__cdecl` (limpeza de stack pelo chamador, uso de `EBP` para frame pointer).
*   **Nome Provável:** `InicializarSistemaJogo` ou `GameStartup` (inferência baseada na sequência de inicialização de subsistemas e registro de callback principal).
*   **Retorno:** `undefined4` (provavelmente `int` ou handle/ponteiro de contexto, passado adiante de `arg_1`).

### 2. Parâmetros e Variáveis Locais (Stack Frame)
| Offset (EBP) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+8` | `undefined4 *` | `arg_contexto` | Parâmetro de entrada (provavelmente ponteiro para struct de configuração ou instância do engine). |
| `-4` | `undefined4` | `var_estado` | Variável local de controle de estado/escopo (inicializada com 0, finalizada com -1). |
| `-0xC` | `void **` | `var_exc_frame` | Ponteiro para o frame de exceção anterior (gerenciado pelo prologue/epilogue SEH do MSVC). |

### 3. Globais e Estruturas Acessadas
| Endereço | Símbolo | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x1013328C` | `DAT_1013328c` | `undefined4` (ponteiro/handle) | **Variável Global Crítica.** Armazena o valor de `arg_contexto` para acesso global pelo engine. |
| `ExceptionList` | (FS:[0]) | `void *` | Head da lista de exceções estruturadas (SEH) do thread. Manipulado no epílogo. |

### 4. Chamadas Importantes (Análise de Fluxo)
| Endereço | Função | Função Provável | Análise |
| :--- | :--- | :--- | :--- |
| `0x10099A6C` | `FUN_10099a6c` | `InicializarSubsistemaGrafico` / `VideoInit` | Primeira chamada. Provavelmente configura modo de vídeo, Direct3D/OpenGL, janela. |
| `0x1008CBAB` | `FUN_1008cbab` | `InicializarAudioInput` / `SistemaSom_Init` | Inicialização de áudio/mixer. |
| `0x1002C9E0` | `FUN_1002c9e0` | `CarregarAssetsIniciais` / `ResourceManager_Init` | Carregamento de recursos estáticos (texturas, modelos, scripts). |
| `0x10099434` | `FUN_10099434` | `RegistrarLoopPrincipal` / `SetMainLoopCallback` | **Ponto-chave.** Registra `FUN_10096135` como função de callback do loop principal (game loop). |
| `0x10096135` | `FUN_10096135` | `GameLoop_Tick` / `FrameUpdate` | Função passada como parâmetro (callback) para o loop principal. |
| `0x1008CC47` | `FUN_1008cc47` | `FinalizarInicializacao` / `StartupCleanup` | Limpeza pós-inicialização (liberação de buffers temporários, transição para estado "Running"). |

### 5. Passo a Passo (Lógica da Função)
1.  **Prologue / SEH Setup:** Configura frame pointer (`EBP`) e registra manipulador de exceção (implícito no `unaff_EBP - 0xC`).
2.  **Inicialização de Vídeo:** Chama `FUN_10099a6c` para configurar o dispositivo gráfico.
3.  **Inicialização de Áudio:** Chama `FUN_1008cbab` para preparar o sistema de som.
4.  **Armazenamento de Contexto Global:** Lê o parâmetro `arg_contexto` (`[EBP+8]`) e salva na global `DAT_1013328c`. Isso torna o contexto acessível a qualquer módulo sem passar ponteiros.
5.  **Marca Estado Inicial:** Define variável local `var_estado` (`[EBP-4]`) como `0` (sucesso/iniciado).
6.  **Carregamento de Recursos:** Chama `FUN_1002c9e0` para popular gerenciadores de assets.
7.  **Registro do Game Loop:** Chama `FUN_10099434` passando o endereço de `FUN_10096135`. Isso instala a função de update/render por frame.
8.  **Finalização da Fase de Init:** Define `var_estado` como `-1` (flag de "inicialização completa" ou "cleanup pendente").
9.  **Limpeza/Transição:** Chama `FUN_1008cc47` para finalizar a sequência de boot.
10. **Epílogo / SEH Teardown:** Restaura `ExceptionList` (desregistra frame SEH).
11. **Retorno:** Retorna o valor original de `arg_contexto` (em `EAX`).

### 6. Pseudocódigo Limpo (C-like)

```c
// Inferência: Assinatura baseada no uso de [EBP+8] e retorno em EAX
// Inferência: Nomes de funções baseados no fluxo de inicialização típico de engine Blitz3D
int __cdecl InicializarSistemaJogo(void* contextoEngine)
{
    // 1. Inicializa subsistemas basicos (Video, Janela)
    InicializarVideo();              // FUN_10099a6c()

    // 2. Inicializa Audio
    InicializarAudio();              // FUN_1008cbab()

    // 3. Torna o ponteiro de contexto globalmente acessivel
    g_pContextoGlobal = contextoEngine; // DAT_1013328c = uVar1

    // 4. Flag de estado local (inferencia: controle de escopo/cleanup)
    int estadoInit = 0;              // *(EBP - 4) = 0

    // 5. Carrega assets basicos / Configura engine
    CarregarRecursosIniciais();      // FUN_1002c9e0()

    // 6. Instala o callback do loop principal (Game Loop)
    //    FUN_10096135 eh a funcao 'Tick' ou 'UpdateAndRender'
    RegistrarCallbackLoopPrincipal(GameLoop_Tick); // FUN_10099434(FUN_10096135)

    // 7. Sinaliza fim da fase de init (inferencia: -1 == "pronto para rodar")
    estadoInit = -1;                 // *(EBP - 4) = 0xFFFFFFFF

    // 8. Limpeza final de estruturas temporarias de boot
    FinalizarFaseInicializacao();    // FUN_1008cc47()

    // 9. Retorna o handle/contexto para o chamador (entry point do EXE)
    return (int)contextoEngine;
}
```

### 7. Observações Finais
*   **Padrão Blitz3D:** O fluxo `Video -> Audio -> Resources -> SetCallback -> Run` é característico do runtime Blitz3D/BlitzPlus compilado para x86.
*   **Global `DAT_1013328c`:** Provavelmente corresponde à variável interna `bbSystem` ou similar, que mantém o estado global do runtime (janela, device, timers).
*   **SEH:** A manipulação de `ExceptionList` e `var_estado` (0 -> -1) sugere uso de `__try/__finally` ou escopo de objeto C++ no source original para garantir `FinalizarFaseInicializacao` mesmo em caso de exceção durante `CarregarRecursosIniciais`.
*   **`FUN_10096135`:** Deve ser analisada separadamente; é o coração do *game loop* (processa input, atualiza lógica, renderiza frame).