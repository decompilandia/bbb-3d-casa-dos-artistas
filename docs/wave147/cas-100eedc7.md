# Relatório de Análise: `FUN_100eedc7`

## 1. Informações Gerais
*   **Endereço:** `0x100EEDC7`
*   **Convenção de Chamada:** `cdecl` (sem parâmetros, retorna `int`/`undefined4`).
*   **Nome Provável:** `ShutdownGameSystems` / `CleanupMainLoopResources` (inferência).
*   **Retorno:** Constante `1` (sucesso/verdadeiro).

## 2. Parâmetros
*   **Nenhum.** A função não recebe argumentos.

## 3. Variáveis Globais e Estruturas (Offsets)

| Endereço | Tipo (inferido) | Nome Proposto | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x1015875C` | `char` / `bool` | `g_bShutdownRequested` / `g_bCleanupActive` | Flag principal que guarda se a rotina de desligamento/limpeza deve rodar. |
| `0x1015875D` | `char` / `bool` | `g_bIsShuttingDown` | Sinaliza que o processo de desligamento foi iniciado (setado para `1` no início). |
| `0x1015875E` | `char` / `bool` | `g_bGameRunning` / `g_bMainLoopActive` | Flag verificada no loop de espera; se `0` (falso), interrompe a espera. |
| `0x101586D4` | `int[32]` (inferência) | `g_ResourceHandleArray` / `g_EntityList` | Array de 32 inteiros (ponteiros/handles) iniciando em `0x101586D4` e terminando antes de `0x10158754`. |
| `0x10158754` | `int *` | `g_ResourceArrayEnd` | Limite superior (exclusivo) para iteração do array em `0x101586D4`. Tamanho = `(0x10158754 - 0x101586D4) / 4 = 32` elementos. |

## 4. Chamadas Importantes

| Endereço | Nome Proposto | Contexto |
| :--- | :--- | :--- |
| `FUN_100d6c26` | `System_Yield` / `Sleep` / `ProcessMessages` | Chamada com argumento `10` (provavelmente milissegundos). Usada para ceder CPU enquanto aguarda `g_bGameRunning` ficar falso. |
| `FUN_100eef07` | `ReleaseResource` / `FreeEntity` / `CleanupObject` | Recebe o handle/ponteiro do array (`*piVar2`). Libera o recurso referenciado. |

## 5. Passo a Passo (Lógica da Função)

1.  **Verificação de Guarda:** Verifica `DAT_1015875C` (`g_bShutdownRequested`). Se for `0` (falso), pula toda a lógica e retorna `1`.
2.  **Inicialização do Desligamento:** Seta `DAT_1015875D` (`g_bIsShuttingDown`) = `1`.
3.  **Loop de Espera (Timeout):**
    *   Inicializa contador `iVar1 = 0`.
    *   Loop máximo `0x400` (1024) iterações.
    *   Condição de saída antecipada: `DAT_1015875E` (`g_bGameRunning`) == `0`.
    *   Corpo do loop: Chama `FUN_100d6c26(10)` (espera/processa eventos) e incrementa contador.
    *   *Objetivo:* Aguardar a thread principal/jogo sinalizar parada (`g_bGameRunning = 0`) por até ~10 segundos (1024 * 10ms).
4.  **Limpeza de Recursos (Array):**
    *   Percorre array de ponteiros iniciando em `0x101586D4` até `0x10158754` (32 slots).
    *   Para cada entrada não nula (`*piVar2 != 0`):
        *   Chama `FUN_100eef07(*piVar2)` para liberar o recurso.
        *   Zera a entrada no array (`*piVar2 = 0`).
5.  **Finalização:** Reseta `DAT_1015875C` (`g_bShutdownRequested`) = `0`.
6.  **Retorno:** Retorna `1`.

## 6. Pseudocódigo Limpo

```c
// Endereço: 0x100EEDC7
// Provável: ShutdownGameSystems / CleanupMainLoopResources
int ShutdownGameSystems(void)
{
    // Verifica se a limpeza foi solicitada
    if (g_bShutdownRequested != 0) 
    {
        // Sinaliza que está em processo de desligamento
        g_bIsShuttingDown = 1;

        // --- Fase 1: Aguardar Main Loop finalizar (com timeout) ---
        int timeoutCounter = 0;
        do 
        {
            // Se o jogo/main loop parou (flag zerada), sai da espera
            if (g_bGameRunning == 0) 
                break;

            // Cede tempo de CPU / Processa mensagens (10ms)
            System_Yield(10); // FUN_100d6c26
            timeoutCounter++;
        } while (timeoutCounter < 1024); // 0x400 -> ~10 segundos max

        // --- Fase 2: Liberar recursos do array global ---
        // Array de 32 handles/ponteiros: 0x101586D4 a 0x10158750 (limite 0x10158754)
        int* resourcePtr = &g_ResourceHandleArray[0]; // 0x101586D4
        int* arrayEnd    = &g_ResourceArrayEnd;       // 0x10158754

        while ((int)resourcePtr < (int)arrayEnd) 
        {
            if (*resourcePtr != 0) 
            {
                // Libera o recurso (entidade, textura, som, etc.)
                ReleaseResource(*resourcePtr); // FUN_100eef07
                
                // Limpa o slot no array
                *resourcePtr = 0;
            }
            resourcePtr++;
        }

        // Reseta flag de solicitação para permitir futuras chamadas
        g_bShutdownRequested = 0;
    }

    return 1; // Sucesso
}
```

## 7. Observações e Inferências
*   **Timeout Hardcoded:** O limite `0x400` (1024) iterações com `Sleep(10)` implica um timeout máximo de ~10.24 segundos para a thread principal responder.
*   **Array Fixo:** A estrutura de dados em `0x101586D4` comporta exatamente 32 entradas (4 bytes cada, limite `0x10158754`).
*   **Thread Safety (inferência):** O uso de `g_bIsShuttingDown` e `g_bGameRunning` sugere coordenação entre threads (ex: thread de renderização/logic vs thread de shutdown/WM_CLOSE).
*   **Idempotência:** A função zera `g_bShutdownRequested` no final, permitindo ser chamada múltiplas vezes sem efeito colateral após a primeira execução completa.