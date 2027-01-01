# Relatório de Análise: `FUN_10004fbc`

## 1. Informações Gerais
*   **Endereço:** `0x10004FBC`
*   **Convenção de Chamada:** `cdecl` (sem parâmetros, retorna `int`/`undefined4`)
*   **Nome Provável:** `ShutdownGameSystems` / `CleanupAndExit` / `Game_MainShutdown` (inferência)
*   **Retorno:** Constante `1` (sucesso/true).

## 2. Parâmetros
*   **Nenhum.** A função não recebe argumentos via pilha ou registradores.

## 3. Variáveis Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo Provável | Descrição / Uso no Código |
| :--- | :--- | :--- |
| `DAT_100fa860` | `void*` / `Node*` | Ponteiro para o **início (head)** de uma lista ligada ativa (provavelmente lista de entidades, objetos de jogo ou recursos). |
| `DAT_100fa850` | `void*` / `Node*` | **Sentinela / Marcador de fim** da lista (`&DAT_100fa850`). O loop principal itera até o head apontar para este endereço. |
| `DAT_100fa870` | `int` / `bool` / `Handle*` | Flag ou contador para um **segundo sistema/gerenciador** (ex: partículas, sons, UI). Loop executa enquanto != 0. |
| `DAT_100fa86c` | `StructA*` | Ponteiro para uma estrutura contendo ponteiro para outra estrutura (`StructB`). |
| `*(DAT_100fa86c + 4)` | `StructB*` | Campo `+0x4` de `StructA`. Aponta para `StructB`. |
| `*(StructB + 8)` | `void*` / `Handle` | Campo `+0x8` de `StructB`. Passado como argumento para `FUN_1000437d`. |

**Estrutura Inferida (inferência):**
```c
struct StructB { // Tamanho >= 0xC
    // +0x0 .. +0x7 desconhecido
    void* field_8; // Offset 8
};

struct StructA { // Tamanho >= 0x8
    // +0x0 desconhecido
    StructB* ptrStructB; // Offset 4
};
```

## 4. Chamadas Importantes (Funções Filhas)

| Endereço | Nome Provável (inferência) | Contexto de Uso |
| :--- | :--- | :--- |
| `FUN_10004083` | `Node_PreDelete` / `Entity_Cleanup` | Chamado **antes** de liberar o nó atual (`puVar1`). Preparação para destruição. |
| `FUN_10003f9a` | `List_RemoveNode` / `Mem_FreeNode` | Recebe o ponteiro do nó (`puVar1`). Remove da lista e/ou libera memória. Atualiza `DAT_100fa860` implicitamente. |
| `FUN_1000437d` | `System_ReleaseResource` / `Manager_DestroyItem` | Chamado no 2º loop. Recebe `StructB->field_8`. Libera recursos do sistema secundário. |
| `FUN_100054fb` | `Renderer_Shutdown` / `Graphics_Cleanup` | Finalização do subsistema gráfico/renderizador. |
| `FUN_10005875` | `Input_Shutdown` / `System_Finalize` | Finalização de input/sistema base. |

## 5. Passo a Passo (Lógica de Alto Nível)

1.  **Limpeza da Lista Principal (Loop 1):**
    *   Carrega o head da lista (`DAT_100fa860`).
    *   Enquanto o head **não for** o endereço da sentinela (`&DAT_100fa850`):
        *   Se o nó atual (`puVar1`) não for nulo:
            1.  Chama `FUN_10004083` (callback de pré-destruição/limpeza do objeto).
            2.  Chama `FUN_10003f9a(puVar1)` (remove o nó da lista e libera memória; assume-se que esta função atualiza `DAT_100fa860` para o próximo nó).
            3.  Recarrega `DAT_100fa860` para `puVar1` (próxima iteração).
    *   *Nota:* O padrão `do-while` com verificação de sentinela sugere uma **lista circular com nó cabeça (sentinela)** ou uma lista onde o último nó aponta para a sentinela estática.

2.  **Limpeza do Sistema Secundário (Loop 2):**
    *   Enquanto `DAT_100fa870` (contador/flag) for diferente de 0:
        *   Acessa `DAT_100fa86c` -> `+0x4` (ponteiro para `StructB`) -> `+0x8` (handle/recurso).
        *   Chama `FUN_1000437d(handle)` para liberar o recurso.
        *   *Assunção:* `FUN_1000437d` decrementa `DAT_100fa870` ou remove o item da estrutura, senão loop infinito.

3.  **Finalização Global:**
    *   Chama `FUN_100054fb` (Shutdown Gráfico/Render).
    *   Chama `FUN_10005875` (Shutdown Input/Sistema).
    *   Retorna `1`.

## 6. Pseudocódigo Limpo (C Style)

```c
// Globals (inferidos do endereçamento)
extern void* g_pMainListHead;        // DAT_100fa860
extern void* g_pListSentinel;        // DAT_100fa850 (Endereço fixo)
extern int   g_SecondarySystemCount; // DAT_100fa870
extern struct ManagerContext* g_pManagerCtx; // DAT_100fa86c

// Structs (inferência de layout)
struct ResourceHandle { void* data; /* ... */ }; // StructB
struct ManagerContext { 
    char pad_0[4]; 
    struct ResourceHandle* pResourceList; // Offset +4
}; // StructA

int ShutdownGameSystems(void)
{
    void* pCurrentNode = g_pMainListHead;

    // --- 1. Destruir todos os objetos da lista principal (Lista Circular c/ Sentinela) ---
    // Itera enquanto o head não apontar para o endereço da sentinela estática.
    if (pCurrentNode != g_pListSentinel) 
    {
        do 
        {
            if (pCurrentNode != NULL) 
            {
                // 1a. Notifica objeto para limpeza interna (virtual OnDestroy/PreDelete)
                Node_PreDelete();              // FUN_10004083
                
                // 1b. Remove nó da lista e libera memória. 
                //     Assume-se que esta função atualiza g_pMainListHead para o próximo nó.
                List_RemoveAndFreeNode(pCurrentNode); // FUN_10003f9a
                
                // Atualiza variável local para nova cabeça da lista
                pCurrentNode = g_pMainListHead;
            }
        } while (pCurrentNode != g_pListSentinel);
    }

    // --- 2. Liberar recursos do gerenciador secundário (Partículas/Sons/UI) ---
    // Loop continua enquanto houver itens (contador > 0)
    while (g_SecondarySystemCount != 0) 
    {
        // Pega o handle do primeiro recurso (offset +8 da struct apontada por +4 do contexto)
        void* resourceHandle = g_pManagerCtx->pResourceList->field_8; 
        
        // Libera o recurso (deve decrementar g_SecondarySystemCount internamente)
        Manager_ReleaseResource(resourceHandle); // FUN_1000437d
    }

    // --- 3. Shutdown dos Subsistemas Core ---
    Renderer_Shutdown();   // FUN_100054fb
    System_Finalize();     // FUN_10005875

    return 1; // Sucesso
}
```