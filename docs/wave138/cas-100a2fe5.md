## Relatório de Análise: `FUN_100a2fe5`

### 1. Informações Gerais
*   **Endereço:** `0x100a2fe5`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (típico de Blitz3D/BBB3D), com argumentos mistos em pilha e registradores (float10 retornado em `ST(0)`).
*   **Tipo de Retorno:** `float10` (long double / 80-bit float FPU).
*   **Nome Provável:** `Entity_RayPick` ou `PickEntity` (inferência baseada no fluxo: validação de entidade, verificação de "pick", cálculo de colisão/raio, retorno de distância/fração).

---

### 2. Parâmetros (Inferidos)

| Ordem | Tipo Original | Nome Sugerido | Descrição (Inferência) |
| :--- | :--- | :--- | :--- |
| 1 | `undefined4` (ptr/handle) | `entityHandle` | Handle/ponteiro para a entidade alvo do "pick". |
| 2 | `undefined4` | `pickX` / `originX` | Coordenada X de origem ou direção do raycast. |
| 3 | `undefined8` (2x 32-bit) | `pickY` / `pickZ` / `dirVec` | Parâmetro de 64 bits: provavelmente dois floats (Y, Z) ou um vetor compactado. |
| 4 | `double` | `maxDist` / `param4` | Distância máxima do raycast ou parâmetro de saída/entrada modificado por referência. |
| 5 | `undefined4` | `flags` / `context` | Flags de colisão, máscara de layers ou ponteiro de contexto extra. |

> **Nota:** `param_3` é `undefined8` (ocupa 2 slots de 32 bits na pilha/registradores). `param_4` é `double` (64 bits). A função `FUN_100a33d5` recebe `&param_4`, sugerindo que `param_4` pode ser passado por referência (saída) ou validado/modificado.

---

### 3. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo Provável | Descrição (Inferência) |
| :--- | :--- | :--- |
| `DAT_101176a0` | `int` / `bool` | **Flag global de estado de "Pick" / Render / Sistema**. Se `0`, permite prosseguir para o cálculo de colisão (`FUN_100a35ec`). Se não-zero, pula o cálculo e vai para cleanup. Provavelmente `g_pickModeActive` ou `g_collisionSystemBusy`. |

---

### 4. Chamadas Importantes (Callees)

| Endereço | Nome Sugerido | Assinatura Inferida | Função (Inferência) |
| :--- | :--- | :--- | :--- |
| `FUN_100a33d5` | `Entity_ValidateAndSetupPick` | `int (entity, double* param4, context)` | Valida entidade, prepara contexto de pick, possivelmente clampa `param_4`. Retorna 0 se falha (entidade inválida). |
| `FUN_100a3122` | `Error_Throw_InvalidEntity` | `void ()` | Lança erro/exceção ou loga falha crítica (chamado se validação falha). **Não retorna** (ou retorna após handler). |
| `FUN_100a36c1` | `Entity_GetPickData` / `Collision_QueryStart` | `int (entity)` | Obtém estrutura de dados de colisão/pick da entidade. Retorna handle/ponteiro interno (`iVar1`) ou 0 se sem geometria. |
| `FUN_100a35ec` | `Collision_RayCast` / `Pick_Perform` | `float10 (pickData, x, yz, flag, maxDist, context)` | **Núcleo do raycast**. Calcula interseção. Retorna distância/fracao (`float10`). |
| `FUN_100a3674` | `Entity_ReleasePickData` / `Collision_QueryEnd` | `void (pickData)` | Libera recursos/trava da query de colisão (`iVar1`). |
| `FUN_100a3861` | `Pick_CleanupGlobalState` | `void ()` | Limpa estado global temporário de pick (matrizes, buffers). |

---

### 5. Passo a Passo (Lógica de Alto Nível)

1.  **Validação Inicial:** Chama `FUN_100a33d5` passando a entidade (`param_1`), endereço de `param_4` (distância máx/resultado) e `param_5` (flags).
    *   Se falhar (retorno `0`): Chama `FUN_100a3122` (Erro: Entidade inválida/inexistente).
2.  **Início da Query:** Chama `FUN_100a36c1` para obter dados de colisão/pick da entidade (`iVar1`).
3.  **Verificação de Estado Global:** Checa `DAT_101176a0`.
    *   **Caminho Sucesso (Pick Ativo):** Se global `== 0` **E** `iVar1 != 0` (dados válidos):
        *   Executa o raycast real: `FUN_100a35ec(iVar1, param_2, param_3, 0, param_4, param_5)`.
        *   Retorna o resultado (`float10` = distância/fracao de interseção).
    *   **Caminho Falha/Cancelado:** Se global `!= 0` **OU** `iVar1 == 0`:
        *   Libera dados da query: `FUN_100a3674(iVar1)`.
        *   Limpa estado global: `FUN_100a3861()`.
        *   Retorna `param_4` original (convertido para `float10`) — valor padrão "sem hit" (geralmente distância máxima ou -1).

---

### 6. Pseudocódigo Limpo (C-style)

```c
// Inferência: Sistema de Picking/Raycasting de Entidades (Blitz3D/BBB3D)
// Retorna: Distância da interseção (float80) ou maxDist se nenhum hit.

typedef long double float10; // 80-bit FPU

// Global: Flag de estado do sistema de pick (0 = livre/ativo para query)
extern int g_pickSystemState; // DAT_101176a0

float10 Entity_RayPick(
    void* entityHandle,   // param_1
    float originX,        // param_2 (inferido: float)
    Vec2  originYZ,       // param_3 (inferido: undefined8 = 2 floats Y,Z)
    double maxDistance,   // param_4 (entrada/saída potencial)
    int   flags           // param_5 (máscara de colisão, etc)
) {
    int pickDataHandle = 0;
    float10 result;

    // 1. Valida entidade e prepara parâmetros (ex: clampa maxDistance)
    // Passa maxDistance por referência para possível ajuste interno.
    if (!Entity_ValidateAndSetupPick(entityHandle, &maxDistance, flags)) {
        // Entidade nula, morta ou tipo inválido para pick
        Error_Throw_InvalidEntity(); // Não retorna normalmente (longjmp/exception)
    }

    // 2. Adquire dados de colisão da entidade (mesh, bbox, matrix)
    pickDataHandle = Entity_GetPickData(entityHandle);

    // 3. Verifica se pode executar o teste de colisão
    // g_pickSystemState != 0 geralmente indica pick recursivo ou modo "camera pick" ativo
    if (g_pickSystemState == 0 && pickDataHandle != 0) {
        
        // 4. Executa Raycast real
        // param_3 (undefined8) expandido para Y, Z. 
        // O 4º arg (0) é inferido como flag interna (ex: ignoreTriggers=0).
        result = Collision_RayCast(
            pickDataHandle, 
            originX, 
            originYZ.y, originYZ.z, // Decomposição do undefined8
            0,                      // Flag interna hardcoded
            maxDistance, 
            flags
        );

        // Sucesso: Retorna distância do hit (ou maxDist se miss interno)
        return result;
    }

    // 5. Caminho de Falha / Cleanup (Sistema ocupado OU entidade sem geometria)
    if (pickDataHandle != 0) {
        Entity_ReleasePickData(pickDataHandle);
    }
    
    Pick_CleanupGlobalState(); // Reseta matrizes temporárias, etc.

    // Retorna valor original de maxDistance (sem hit)
    return (float10)maxDistance;
}
```

---

### 7. Observações Finais & Inferências Críticas

1.  **`param_3` como `undefined8`:** Quase certamente representa dois `floats` consecutivos (`Y`, `Z`) passados em registradores (`EDX:ECX` ou `XMM`) ou pilha alinhada a 8 bytes. O código nativo os passa diretamente para `FUN_100a35ec` sem desempacotar visível.
2.  **`param_4` (`double`) por Referência:** `FUN_100a33d5` recebe `&param_4`. Isso sugere que a validação pode **alterar a distância máxima** (ex: clamp para range válido do motor) ou retornar a distância do hit anterior.
3.  **`DAT_101176a0` (Reentrância):** O check `== 0` protege contra picks aninhados (recursão) ou garante que o sistema não está em modo "Camera Pick" global.
4.  **`FUN_100a3122` (Noreturn):** Em Blitz3D, erros de "Null object handle" geralmente disparam `longjmp` para o loop principal do VM. O código após a chamada assume que não volta.
5.  **Retorno `param_4` no Cleanup:** Se o pick falha (sem geometria ou sistema ocupado), a função devolve a distância máxima original, semântica padrão de "Miss" (retorna `maxDist` ou `-1` dependendo da convenção do motor; aqui `maxDist`).