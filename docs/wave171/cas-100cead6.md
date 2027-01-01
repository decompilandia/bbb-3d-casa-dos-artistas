# Relatório de Análise: `FUN_100cead6`

## 1. Informações Gerais
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100cead6` |
| **Nome Provável** | `ProcessarFinalizacaoCena` / `HandleSceneShutdown` (inferência) |
| **Convenção de Chamada** | `cdecl` (sem parâmetros, sem retorno) |
| **Arquitetura** | x86 (32-bit) |
| **Engine** | Blitz3D (BBB3D / Casa dos Artistas) |

---

## 2. Parâmetros e Retorno
| Tipo | Nome | Descrição |
| :--- | :--- | :--- |
| `void` | — | A função não recebe parâmetros explícitos via pilha/registradores. |
| `void` | — | A função não retorna valor (`void`). |

---

## 3. Globais e Estruturas (Offsets)
A função acessa uma estrutura global ponteirada por `PTR_DAT_1011b8c4` (provavelmente o **Contexto Global do Jogo** ou `GameContext`).

| Offset (Hex) | Offset (Dec) | Tipo | Nome Sugerido | Uso na Função |
| :--- | :--- | :--- | :--- | :--- |
| `0x1560` | 5472 | `void*` / `int` | `ptrObjetoCenaAtual` / `activeSceneObject` | Ponteiro para um objeto/cena ativa. Verificado se não nulo; passado para `FUN_100ce996` e zerado ao final. |
| `0x1564` | 5476 | `char` / `byte` | `estadoProcessamentoCena` / `sceneProcessState` | Máquina de estados local. Setado para `1` (iniciando), loop espera virar `2` (concluído). |

> **Nota:** `PTR_DAT_1011b8c4` é um ponteiro global (provavelmente `g_gameContext` ou similar). Os offsets são relativos a esse ponteiro base.

---

## 4. Chamadas Importantes
| Endereço | Nome Provável | Descrição (inferência) |
| :--- | :--- | :--- |
| `FUN_100d6c26` | `ProcessarFrameJogo` / `GameLoopTick` | Executa um tick do loop principal (render, input, update). Recebe `1` (provavelmente `true` para "processar mensagens" ou "modo síncrono"). |
| `FUN_100ce996` | `LiberarRecursosCena` / `CleanupSceneResources` | Função de limpeza específica. Recebe o ponteiro do objeto/cena armazenado em `0x1560`. |

---

## 5. Passo a Passo (Lógica de Alto Nível)
1.  **Inicialização do Estado**: Define `estadoProcessamentoCena` (`0x1564`) como **1** (sinaliza "iniciando finalização/transição").
2.  **Verificação de Objeto Ativo**: Checa se `ptrObjetoCenaAtual` (`0x1560`) é não-nulo.
    *   Se **nulo**: Função retorna imediatamente (nada a fazer).
    *   Se **válido**: Entra no loop de processamento.
3.  **Loop de Espera Síncrona (`do-while`)**:
    *   Chama `FUN_100d6c26(1)` repetidamente (processa frames do jogo).
    *   **Condição de Saída**: Loop continua enquanto `estadoProcessamentoCena` **não for 2**.
    *   *Inferência*: Outra parte do código (callback, thread, ou lógica dentro de `FUN_100d6c26`) é responsável por mudar o estado para `2` quando a transição/descarregamento estiver pronta.
4.  **Limpeza Final**: Ao sair do loop (estado == 2), chama `FUN_100ce996(ptrObjetoCenaAtual)` para liberar recursos definitivos.
5.  **Zerar Referência**: Define `ptrObjetoCenaAtual` (`0x1560`) como `NULL` (0).
6.  **Retorno**.

---

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Estrutura inferida do contexto global (base: PTR_DAT_1011b8c4)
typedef struct GameContext {
    // ... outros campos ...
    // Offset 0x1560
    void*   activeSceneObject;      // Ponteiro para cena/objeto em transição
    // Offset 0x1564
    char    sceneProcessState;      // Máquina de estados: 0=Idle, 1=IniciandoFim, 2=ProntoParaLimpeza
    // ... outros campos ...
} GameContext;

extern GameContext* g_gameContext; // PTR_DAT_1011b8c4

// Protótipos das chamadas internas
void GameLoopTick(int processMessages);          // FUN_100d6c26
void CleanupSceneResources(void* sceneObject);   // FUN_100ce996

void ProcessarFinalizacaoCena(void)              // FUN_100cead6
{
    // 1. Sinaliza início do processo de finalização
    g_gameContext->sceneProcessState = 1; 

    // 2. Verifica se há objeto/cena ativa para processar
    if (g_gameContext->activeSceneObject != NULL)
    {
        // 3. Loop síncrono: roda o jogo até estado mudar para 2 (concluído)
        // Inferência: FUN_100d6c26 ou callbacks internos atualizam 'sceneProcessState'
        do 
        {
            GameLoopTick(1); // 1 = true (processar mensagens/frame completo)
        } 
        while (g_gameContext->sceneProcessState != 2);

        // 4. Estado 2 atingido: executa limpeza definitiva dos recursos
        CleanupSceneResources(g_gameContext->activeSceneObject);

        // 5. Invalida ponteiro para evitar double-free ou reuso indevido
        g_gameContext->activeSceneObject = NULL;
    }
    
    // 6. Retorno (estado permanece 2 até próxima transição reiniciá-lo para 1)
}
```

---

## 7. Observações e Inferências Críticas
*   **Bloqueio da Thread Principal**: A função **bloqueia a thread principal** (provavelmente a *main thread* do jogo) dentro do `do-while`. O jogo continua rodando (`GameLoopTick`), mas a execução não sai daqui até `sceneProcessState == 2`.
*   **Origem da Mudança de Estado (Inferência)**: A transição de `1` para `2` **não ocorre nesta função**. Deve ser disparada por:
    *   Um callback de término de animação/fade.
    *   Conclusão de *streaming* de assets (carregamento/descarregamento assíncrono).
    *   Lógica interna de `GameLoopTick` (`FUN_100d6c26`) ao detectar fim de transição.
*   **Padrão "Two-Phase Shutdown"**: O padrão `SetState(1) -> WaitForState(2) -> Cleanup()` sugere uma separação entre "Iniciar Desligamento" (fades, salvar, soltar referências lógicas) e "Liberar Memória/GPU" (texturas, meshes, buffers).
*   **Segurança**: O ponteiro em `0x1560` é zerado **após** a limpeza, prevenindo *use-after-free* se a função for chamada novamente acidentalmente.