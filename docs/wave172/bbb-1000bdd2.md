# Relatório de Análise: `FUN_1000bdd2`

## 1. Informações Gerais
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1000BDD2` |
| **Nome Provável** | `CleanupLevelResources` / `UnloadCurrentLevel` (inferência) |
| **Convenção de Chamada** | `cdecl` / `stdcall` (sem parâmetros, sem retorno) |
| **Tipo** | `void` |

## 2. Parâmetros
**Nenhum parâmetro explícito.** A função opera exclusivamente sobre variáveis globais.

## 3. Variáveis Globais e Estruturas (Offsets)

| Endereço | Nome Genérico | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x100FA950` | `DAT_100fa950` | `int` / `Handle` | **Flag/Handle principal do nível/cena ativa.** Se não-zero, indica que há recursos carregados para limpar. Zerado ao final. |
| `0x100FA948` | `DAT_100fa948` | `int` / `Handle` | **Handle secundário (possivelmente câmera, player ou mundo físico).** Verificado antes de chamar limpezas específicas. Passado para `FUN_10069565`. |

## 4. Chamadas Importantes (Imported/Internal Functions)

| Endereço | Nome Genérico | Assinatura Provável | Contexto de Uso |
| :--- | :--- | :--- | :--- |
| `0x1000B9BC` | `FUN_1000b9bc` | `void (int, int, int)` | **Reset/Configuração de estado de renderização ou viewport.** Chamado com `(1, 1, 1)`. |
| `0x10040870` | `FUN_10040870` | `void ()` | **Limpeza de sistemas globais** (ex: pool de entidades, partículas, áudio). Sem argumentos. |
| `0x1000D565` | `FUN_1000d565` | `void ()` | **Liberação de buffers/memória temporária** ou reset de gerenciador de recursos. |
| `0x1000BE2B` | `FUN_1000be2b` | `void ()` | **Limpeza específica do objeto referenciado por `DAT_100fa948`** (ex: `FreeEntity`, `FreeCamera`). |
| `0x10069565` | `FUN_10069565` | `void (int handle)` | **Destruição/Descarregamento do handle principal do nível/mundo.** Recebe `DAT_100fa948`. |
| `0x10027AB0` | `FUN_10027ab0` | `void (int handle)` | **Liberação final do handle raiz da cena/nível (`DAT_100fa950`).** Provavelmente `FreeWorld` ou `FreeEntity` raiz. |

## 5. Passo a Passo (Lógica da Função)

1.  **Verificação de Guarda (Early Exit):** Verifica se `DAT_100fa950` (handle do nível ativo) é diferente de zero. Se for zero, a função retorna imediatamente (nada para limpar).
2.  **Reset de Estado Gráfico/Sistema:** Chama `FUN_1000b9bc(1, 1, 1)` para resetar parâmetros de viewport, câmera ou flags de renderização para um estado padrão seguro.
3.  **Limpeza de Sistemas Globais:** Executa `FUN_10040870` e `FUN_1000d565` para liberar listas globais, pools de objetos, partículas ou buffers de áudio associados à gameplay.
4.  **Limpeza do Objeto Secundário (Condicional):**
    *   Salva `DAT_100fa948` em variável local `iVar1`.
    *   Se `iVar1` não for zero:
        *   Chama `FUN_1000be2b()` (limpeza interna do objeto).
        *   Chama `FUN_10069565(iVar1)` (descarregamento/free do handle do objeto/mundo físico).
5.  **Liberação do Handle Raiz:** Chama `FUN_10027ab0(DAT_100fa950)` para destruir a entidade/mundo raiz da fase.
6.  **Marcação de Limpeza Concluída:** Zera `DAT_100fa950` para indicar que o nível foi descarregado e evitar double-free.

## 6. Pseudocódigo Limpo (Reconstruído)

```c
// Globals (inferidos do endereço)
extern int g_ActiveLevelRootHandle;     // 0x100FA950
extern int g_ActiveLevelSubHandle;      // 0x100FA948 (Camera/Player/PhysicsWorld)

void CleanupLevelResources(void)
{
    // 1. Guarda: Só executa se houver nível carregado
    if (g_ActiveLevelRootHandle == 0) {
        return;
    }

    // 2. Reset de estado de renderização/viewport para defaults seguros
    // Parâmetros (1,1,1) sugerem: EnableRender=1, ClearBuffers=1, ResetViewport=1 (inferência)
    ResetRenderState(1, 1, 1);              // FUN_1000b9bc

    // 3. Limpeza de sistemas globais do motor (partículas, entidades, audio)
    FlushGlobalEntityPools();               // FUN_10040870
    ReleaseTemporaryBuffers();              // FUN_1000d565

    // 4. Limpeza específica do sub-handle (ex: Player, Camera, Physics World)
    int subHandle = g_ActiveLevelSubHandle;
    if (subHandle != 0) {
        CleanupSubObjectInternal(subHandle); // FUN_1000be2b (inferência: usa global ou arg implícito)
        FreeSubObject(subHandle);            // FUN_10069565
    }

    // 5. Liberação do objeto raiz da cena/nível (Mundo/Root Entity)
    FreeRootLevelObject(g_ActiveLevelRootHandle); // FUN_10027ab0

    // 6. Marca nível como descarregado
    g_ActiveLevelRootHandle = 0;
}
```

## 7. Observações e Inferências Finais
*   **Padrão "Shutdown/Unload":** A função segue o padrão clássico de *teardown* de engines C/C++: verifica flag -> reseta estado -> limpa subsistemas -> libera objetos filhos -> libera objeto pai -> zera flag.
*   **`FUN_1000be2b` sem argumentos:** A chamada `FUN_1000be2b()` não recebe `iVar1` como parâmetro, sugerindo que ela opera sobre uma variável global implícita (provavelmente `DAT_100fa948` ou um ponteiro `this` global) ou apenas executa um "shutdown" genérico do módulo que gerencia esse sub-objeto. (Inferência forte).
*   **Ordem de Liberação:** O sub-handle (`DAT_100fa948`) é liberado *antes* do root handle (`DAT_100fa950`), sugerindo hierarquia (filho antes do pai) ou dependência (ex: câmera/player anexados ao mundo).
*   **Blitz3D Context:** Nomes como `FreeEntity`, `FreeWorld`, `FreeCamera` mapeiam bem para `FUN_10027ab0` e `FUN_10069565`. `FUN_1000b9bc` lembra `CameraViewport` ou `SetBuffer` com flags de limpeza.