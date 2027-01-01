# Relatório de Análise: `FUN_100ce91f`

## 1. Informações Gerais
*   **Endereço:** `0x100ce91f`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BB3D)
*   **Nome Provável:** `CreateEntityWithCollision` / `CreatePivotWithCollision` / `SetupEntityCollision` (inferência)
*   **Retorno:** `undefined4` (handle/ponteiro da entidade criada, ou código de erro/sucesso)

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` (float/int) | `x` / `posX` | Coordenada X (ou parâmetro genérico 1 passado para criação). |
| `param_2` | `undefined4` (float/int) | `y` / `posY` / `outHandle` | **Entrada:** Coordenada Y (ou parâmetro genérico 2). **Saída:** Ponteiro para receber handle auxiliar (passado por referência `&param_2` para `DAT_10100088`). |
| `param_3` | `int` | `collisionType` / `mode` | Define o tipo de colisão a ser aplicado à entidade criada. |

## 3. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo | Descrição |
| :--- | :--- | :--- |
| `PTR_DAT_1011b8c4` | `int *` | **Ponteiro para Contexto Global / Game State.** Offset `+4` verifica um estado/flag (valor `0xc`). |
| `PTR_DAT_1011b8c4 + 4` | `int` | **Estado do Sistema/Engine.** Se `== 0xC` (12), a função retorna `1` imediatamente (early exit). |
| `DAT_10100088` | `func *` | **Função de Criação de Entidade** (ex: `CreatePivot`, `CreateEntity`, `bbCreateEntity`). Assinatura provável: `int func(int, int, int, int, int, int *)`. |
| `DAT_10100084` | `func *` | **Função de Configuração de Colisão** (ex: `EntityCollision`, `SetEntityCollision`). Assinatura provável: `void func(int handle, int type)`. |

## 4. Mapeamento de `param_3` (Collision Type) → `uVar2` (Engine Collision Constant)

| `param_3` (Entrada) | `uVar2` (Passado para Engine) | Significado Provável (inferência baseada em constantes Blitz3D) |
| :--- | :--- | :--- |
| `-1` | `0xFFFFFFFF` (-1) | **Nenhuma / Desabilitada** / Default. |
| `0` | `1` | **Colisão Tipo 1** (ex: `COLLISION_BOX` / `1` = Box/Static). |
| `1` | `2` | **Colisão Tipo 2** (ex: `COLLISION_SPHERE` / `2` = Sphere/Polygon). |
| `2` | `0xF` (15) | **Colisão Tipo 3/Especial** (ex: `COLLISION_MESH` / `15` = Mesh/Polygon complexo). |
| *Outro* | *Não definido* | Retorna handle da entidade sem alterar colisão (fallback). |

## 5. Passo a Passo (Lógica da Função)

1.  **Verificação de Estado Global (Guard Clause):**
    *   Lê `*(int *)(PTR_DAT_1011b8c4 + 4)`.
    *   Se igual a `0xC` (12), retorna `1` imediatamente (sucesso/handle dummy ou erro controlado). Indica que o engine não está pronto ou em estado específico (ex: carregando, menu, paused).

2.  **Criação da Entidade Base:**
    *   Chama `DAT_10100088(0, 0, param_1, param_2, 0, &param_2)`.
    *   Argumentos `0, 0, ..., 0` sugerem criação na origem ou sem pai/parâmetros extras.
    *   `param_2` é passado por referência (`&param_2`), sugerindo que a função de criação retorna um handle secundário ou modifica o valor (ex: ID de mesh, pivot filho).
    *   Retorno salvo em `uVar1` (Handle da Entidade Principal).

3.  **Mapeamento do Tipo de Colisão (`param_3`):**
    *   `switch`/`if-else` converte `param_3` (lógica de script/gameplay) para `uVar2` (constantes nativas do engine Blitz3D).

4.  **Aplicação da Colisão (Condicional):**
    *   Se `param_3` for `-1, 0, 1, 2`: Chama `DAT_10100084(uVar1, uVar2)` para setar o modo de colisão na entidade recém-criada.
    *   Se `param_3` for outro valor: **Pula** a configuração de colisão.

5.  **Retorno:**
    *   Retorna `uVar1` (Handle da entidade criada).

## 6. Chamadas Importantes (Function Pointers)

1.  **`DAT_10100088` (Criação):**
    *   Provavelmente `bbCreatePivot` ou `bbCreateEntity`.
    *   Uso: `handle = func(0, 0, x, y, 0, &outParam);`
2.  **`DAT_10100084` (Colisão):**
    *   Provavelmente `bbEntityCollision` ou `bbEntityType` (se estiver setando tipo de resposta).
    *   Uso: `func(handle, collisionMode);`

## 7. Pseudocódigo Limpo (C Style)

```c
// Globals (inferidos do endereçamento)
extern int *g_pGameState;          // PTR_DAT_1011b8c4
extern int (*g_pfnCreateEntity)(int, int, int, int, int, int*); // DAT_10100088
extern void (*g_pfnSetEntityCollision)(int, int);                // DAT_10100084

// Constantes de Colisão do Engine (inferência baseada em valores 1, 2, 15)
#define ENGINE_COL_NONE     -1  // 0xFFFFFFFF
#define ENGINE_COL_BOX       1  // param_3 == 0
#define ENGINE_COL_SPHERE    2  // param_3 == 1
#define ENGINE_COL_MESH     15  // 0xF, param_3 == 2

// Estado Global que bloqueia criação (valor 12 / 0xC)
#define GAME_STATE_BLOCK_CREATE 0xC

int CreateGameEntity(int posX, int posY, int collisionMode, int *pOutSecondaryHandle)
{
    // 1. Early Exit: Verifica estado do engine/jogo
    // Offset +4 do ponteiro de estado global
    if (g_pGameState[1] == GAME_STATE_BLOCK_CREATE) { // *(int *)(ptr + 4)
        return 1; // Retorna handle dummy ou código de sucesso falso
    }

    // 2. Cria Entidade Base (Pivot/Entity)
    // param_2 é passado por referência para receber handle secundário (ex: mesh, child)
    int entityHandle = g_pfnCreateEntity(0, 0, posX, posY, 0, pOutSecondaryHandle);
    
    // 3. Determina constante de colisão nativa
    int engineCollisionType;
    
    switch (collisionMode) {
        case -1: engineCollisionType = ENGINE_COL_NONE;   break; // Desabilitado
        case  0: engineCollisionType = ENGINE_COL_BOX;    break; // Caixa
        case  1: engineCollisionType = ENGINE_COL_SPHERE; break; // Esfera
        case  2: engineCollisionType = ENGINE_COL_MESH;   break; // Malha/Polígono (0xF)
        default:
            // Modo desconhecido: retorna entidade sem setar colisão específica
            return entityHandle; 
    }

    // 4. Aplica configuração de colisão no Engine
    g_pfnSetEntityCollision(entityHandle, engineCollisionType);

    // 5. Retorna handle da entidade criada
    return entityHandle;
}
```