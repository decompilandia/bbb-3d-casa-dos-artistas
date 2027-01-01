# Relatório de Análise: `FUN_1009ea5b`

## 1. Informações Gerais
*   **Endereço:** `0x1009EA5B`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB3D), sem parâmetros formais.
*   **Nome Provável:** `ExecuteMainLoopCallback` ou `RunFrameCallback` (inferência).
*   **Tipo de Retorno:** `void`.

## 2. Parâmetros
*   **Nenhum parâmetro explícito** na assinatura.
*   Acessa estado global via `FUN_1009e954`.

## 3. Análise Passo a Passo

1.  **Configuração de Tratamento de Exceção (SEH):**
    *   Prepara um frame de exceção na pilha (`pvStack_14`, `puStack_10`, `puStack_c`).
    *   Registra o manipulador `LAB_100a119c` na `ExceptionList` (FS:[0]).
    *   Inicializa `local_8` (state variable do SEH) com `0`.

2.  **Obtenção do Contexto Global/Engine:**
    *   Chama `FUN_1009e954()` → Retorna ponteiro para uma estrutura global principal (provavelmente `BBRuntime` ou `GameState`).
    *   Armazena resultado em `iVar1`.

3.  **Verificação e Execução do Callback:**
    *   Verifica se o campo no **offset `0x60`** da estrutura global não é nulo (`*(int *)(iVar1 + 0x60) != 0`).
    *   Se válido:
        *   Atualiza `local_8 = 1` (indica estado "dentro do callback" para o SEH).
        *   Chama `FUN_1009e954()` novamente (redundante, talvez por otimização desligada ou volatilidade).
        *   Executa a função apontada por `*(code **)(iVar1 + 0x60)` via call indireto: `(**(code **)(iVar1 + 0x60))()`.

4.  **Finalização e Limpeza:**
    *   Define `local_8 = 0xFFFFFFFF` (estado "finalizando/fora do callback").
    *   Chama `FUN_1009c7fb()` (provavelmente rotina de limpeza de frame, `bbEndFrame` ou similar).
    *   Remove o frame SEH da lista (`ExceptionList = pvStack_14` implícito no epílogo padrão).
    *   Retorna.

## 4. Globais, Estruturas e Offsets (Inferidos)

| Endereço/Offset | Nome Inferido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_1009e954()` | `GetRuntimeContext` / `GetGlobalState` | `struct Runtime* ()` | Retorna ponteiro para estrutura global do motor. |
| `+0x60` | `frameCallback` / `mainLoopFunc` | `void (*)()` | **Offset 0x60**: Ponteiro para função de callback do loop principal (ex: `AppMain` do usuário Blitz3D). |
| `FUN_1009c7fb()` | `EndFrame` / `ProcessFrameEnd` | `void ()` | Rotina de finalização de frame (swap buffers, input, timers). |
| `LAB_100a119c` | `SEH_Handler_Frame` | `EXCEPTION_DISPOSITION` | Manipulador de exceção estruturada (SEH) para proteger o callback do usuário. |
| `DAT_10101690` | `SEH_ScopeTable` | `SCOPE_TABLE` | Tabela de escopo para o SEH (bloco `try`/`finally` implícito). |

**Estrutura Inferida (Parcial):**
```c
struct RuntimeContext { // Tamanho mínimo > 0x60
    // ... outros campos (0x00 - 0x5C) ...
    void (*frameCallback)(void); // Offset 0x60
    // ...
};
```

## 5. Chamadas Importantes

1.  **`FUN_1009e954`**: Acessa o singleton/global do motor. Chamada 2x (inferência: falta de otimização ou `volatile`).
2.  **`**(code **)(iVar1 + 0x60)`**: **Execução do código do jogo/usuário** (Ponto de entrada do loop lógico por frame).
3.  **`FUN_1009c7fb`**: Limpeza/sincronização de fim de frame (Apresentação, Input polling, GC).

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Estrutura inferida do contexto global (parcial)
typedef struct RuntimeContext {
    char _pad[0x60];             // Offset 0x00 - 0x5F
    void (*frameCallback)(void); // Offset 0x60: Callback principal do jogo (definido pelo usuário via AppMain/Loop)
    // ...
} RuntimeContext;

// Protótipos das internas do motor
RuntimeContext* GetRuntimeContext(void); // FUN_1009e954
void EndFrameProcessing(void);           // FUN_1009c7fb
EXCEPTION_DISPOSITION SEH_Handler_Frame(...); // LAB_100a119c

void ExecuteMainLoopCallback(void)
{
    // Variável de estado para o manipulador SEH (Scope Table)
    // 0 = Iniciando, 1 = Dentro do Callback, -1 = Finalizando/Limpando
    int sehState = 0; 

    // --- Bloco SEH (Try/Finally implícito) ---
    // __try {
        RuntimeContext* ctx = GetRuntimeContext();
        
        // Verifica se há um callback de frame registrado
        if (ctx->frameCallback != NULL) 
        {
            sehState = 1; // Marca: "Executando código de usuário"
            
            // Chama o loop principal do jogo (ex: Update/Render do Blitz3D)
            // Nota: GetRuntimeContext() chamado novamente (provavelmente redundante)
            ctx = GetRuntimeContext(); 
            ctx->frameCallback();
        }

        sehState = -1; // Marca: "Saindo do callback / Limpando"
        
        // Processa fim de frame (Swap buffers, Poll Input, Timers, GC)
        EndFrameProcessing(); 
    // } __finally (handler: LAB_100a119c usa 'sehState' para saber onde parou)
    // Epílogo SEH automático restaura ExceptionList
}
```