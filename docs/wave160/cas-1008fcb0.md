## Relatório de Análise: `FUN_1008fcb0`

### 1. Nome Provável
**`InicializarSistemaJogo`** / **`ConfigurarContextoGlobal`** (inferência)
*Função de inicialização principal que recebe um ponteiro de contexto, armazena globalmente, inicializa subsistemas e registra um callback de atualização/loop.*

---

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `[EBP + 0x8]` | `void*` / `struct ContextoJogo*` | `pContexto` | Ponteiro para estrutura de contexto/configuração passada pelo chamador (ex: instância do engine, parâmetros de vídeo, etc.). |

*Convenção de chamada: `__stdcall` / `__cdecl` (acesso via `EBP` relativo).*

---

### 3. Variáveis Locais (Stack Frame)
| Offset (EBP) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `-0x4` | `int` | `estadoInicializacao` | Flag de controle de escopo/SEH (0 = iniciado, -1 = finalizando/cleanup). |
| `-0xC` | `void*` | `prevExceptionHandler` | Ponteiro para o handler de exceção anterior (registro SEH `FS:[0]`). |

---

### 4. Globais e Estruturas Acessadas
| Endereço | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_101331d0` | `void*` | `g_pContextoGlobal` | **Variável Global Crítica.** Armazena o ponteiro de contexto recebido (`pContexto`) para acesso global pelo engine. |
| `ExceptionList` (FS:[0]) | `EXCEPTION_REGISTRATION*` | — | Cabeça da lista de handlers de exceção (SEH). Restaurada no epílogo. |

---

### 5. Chamadas Importantes (Resolvidas/Inferidas)
| Endereço | Nome Sugerido | Função Provável |
| :--- | :--- | :--- |
| `FUN_10099a6c` | `InicializarSubsistemaBase` | Inicialização de baixo nível (memória, config, DLLs). |
| `FUN_1008cbab` | `ConfigurarRecursosGraficos` | Setup de dispositivo gráfico, texturas, shaders (inferência pelo prefixo `1008c...` próximo a código gráfico). |
| `FUN_1002c9e0` | `InicializarSistemaEntrada` | Setup de teclado, mouse, joystick (inferência). |
| `FUN_10099434` | `RegistrarCallbackLoop` | **Registro de Callback Principal.** Recebe `FUN_1008fde5` como função a ser chamada a cada frame/tick. |
| `FUN_1008fde5` | `LoopPrincipalJogo` / `AtualizarFrame` | **Callback do Game Loop.** Lógica de update/render. |
| `FUN_1008cc47` | `LiberarRecursosIniciais` / `CleanupParcial` | Limpeza de recursos alocados em `FUN_1008cbab` se houver falha posterior (padrão RAII/SEH). |

---

### 6. Passo a Passo (Lógica de Alto Nível)
1.  **Prólogo SEH:** Configura frame de exceção (salva handler anterior em `EBP-0xC`).
2.  **Inicialização Base:** Chama `FUN_10099a6c` (setup core engine).
3.  **Setup Gráfico/Recursos:** Chama `FUN_1008cbab` (prepara renderer).
4.  **Captura Contexto:** Lê argumento `pContexto` (`[EBP+8]`) e armazena em `g_pContextoGlobal` (`DAT_101331d0`).
5.  **Marca Estado Inicializado:** Seta `estadoInicializacao = 0`.
6.  **Inicialização Entrada/Sistemas:** Chama `FUN_1002c9e0`.
7.  **Registra Game Loop:** Chama `FUN_10099434` passando ponteiro para `FUN_1008fde5` (função de tick/frame).
8.  **Prepara Cleanup:** Seta `estadoInicializacao = -1` (indica que inicialização completa, cleanup padrão ativo).
9.  **Finalização/Validação:** Chama `FUN_1008cc47` (possível verificação final ou liberação de temp buffers).
10. **Epílogo SEH:** Restaura `ExceptionList` (FS:[0]) com valor salvo em `EBP-0xC`.
11. **Retorno:** Retorna o ponteiro de contexto original (`pContexto`).

---

### 7. Pseudocódigo Limpo (C)

```c
// Estrutura opaca do contexto do jogo (inferência)
typedef struct ContextoJogo ContextoJogo;

// Callback do loop principal (assinatura inferida)
typedef void (__stdcall *GameLoopCallback)(void);

// Globais
ContextoJogo* g_pContextoGlobal = NULL; // DAT_101331d0

// Protótipos das funções chamadas (nomes inferidos)
void InicializarSubsistemaBase(void);           // FUN_10099a6c
void ConfigurarRecursosGraficos(void);          // FUN_1008cbab
void InicializarSistemaEntrada(void);           // FUN_1002c9e0
void RegistrarCallbackLoop(GameLoopCallback cb); // FUN_10099434
void LoopPrincipalJogo(void);                   // FUN_1008fde5
void LiberarRecursosIniciais(void);             // FUN_1008cc47

// ---------------------------------------------------------
// FUN_1008fcb0 -> InicializarSistemaJogo
// ---------------------------------------------------------
ContextoJogo* __stdcall InicializarSistemaJogo(ContextoJogo* pContexto)
{
    // --- Prólogo SEH Implícito (Ghidra mostra via unaff_EBP) ---
    // EXCEPTION_REGISTRATION* prevHandler = ...; // Salvo em EBP-0xC
    // FS:[0] = &currentHandler;

    int estadoInicializacao = -1; // EBP-0x4

    // 1. Inicialização Core
    InicializarSubsistemaBase();

    // 2. Setup Gráfico/Dispositivo
    ConfigurarRecursosGraficos();

    // 3. Armazena Contexto Global
    g_pContextoGlobal = pContexto;

    // 4. Marca que passou da alocação crítica
    estadoInicializacao = 0;

    // 5. Sistemas de Entrada/Outros
    InicializarSistemaEntrada();

    // 6. Instala Game Loop Principal
    //    FUN_10099434 recebe o endereço de FUN_1008fde5
    RegistrarCallbackLoop(LoopPrincipalJogo);

    // 7. Inicialização completa com sucesso
    estadoInicializacao = -1; // Flag para cleanup normal no unwind

    // 8. Finalização/Validação Pós-Loop-Register
    LiberarRecursosIniciais();

    // --- Epílogo SEH ---
    // FS:[0] = prevHandler; // Restaurado via ExceptionList = *(EBP-0xC)

    return pContexto; // Retorna o contexto original (EAX = uVar1)
}
```

---

### 8. Observações Finais
*   **Padrão SEH Explícito:** A manipulação direta de `ExceptionList` e `EBP-0xC`/`EBP-0x4` indica código compilado com **MSVC** (provavelmente VC6 ou VS .NET 2003) com `/EHs` ou `/EHa`, típico de engines Blitz3D/BBB3D da época.
*   **Propriedade do Contexto:** A função **não aloca** o contexto, apenas o **adota** (`g_pContextoGlobal = pContexto`). O ciclo de vida é externo.
*   **Registro de Callback:** `FUN_10099434` é o ponto de hook do loop principal. `FUN_1008fde5` é o endereço da função `Update/Render` do jogo.
*   **`FUN_1008cc47` no final:** Chamado *após* registrar o callback. Pode ser liberação de *loading screen*, buffers temporários de init, ou verificação de erro final antes de retornar ao chamador (que provavelmente entra no `RunGameLoop`).
*   **Offsets:** Não foram inventados offsets de estrutura para `pContexto` pois a função apenas o passa adiante. O offset `+8` é o parâmetro da stack frame padrão.