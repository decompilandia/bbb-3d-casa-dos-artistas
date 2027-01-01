## Relatório de Análise: `FUN_1007eb8d` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Nome Provável
**`Entity_RayPick`** ou **`PickEntity`** (inferência)
*   **Justificativa:** A função recebe coordenadas de origem/direção (`param_3`, `param_4`, `param_5`), realiza um teste de colisão/raycast (`FUN_1007eee5`), verifica se acertou uma entidade (`FUN_1007f1d1`), obtém a fração de distância do impacto (`FUN_1007f0fc`) e limpa o estado de picking (`FUN_1007f385`). O retorno `float10` (double extendido) sugere a distância normalizada (0.0 a 1.0) ou distância absoluta do raio.

---

### 2. Parâmetros (Inferidos da Convenção de Chamada x86 cdecl/stdcall mista)

| Registro/Stack | Tipo Original | Nome Sugerido | Significado Provável |
| :--- | :--- | :--- | :--- |
| `param_1` (Stack) | `undefined4` (int) | `entity` / `self` | Ponteiro/Handle da entidade que realiza o pick (câmera ou entidade). |
| `param_2` (Stack) | `undefined4` (int) | `flags` / `collisionMask` | Máscara de colisão / flags de picking (ex: ignorar certos tipos). |
| `param_3` (Stack) | `undefined8` (double) | `origin_x` | Coordenada X da origem do raio. |
| `param_4` (Stack) | `undefined8` (double) | `origin_y` | Coordenada Y da origem do raio. |
| `param_5` (Stack) | `double` | `origin_z` | Coordenada Z da origem do raio. **Nota:** Também usado como valor de retorno padrão (distância max?). |
| `param_6` (Stack) | `undefined4` (int) | `max_dist` / `context` | Distância máxima do raio ou ponteiro para estrutura de contexto. |

> **Observação:** A passagem de `double` (`param_3`, `param_4`, `param_5`) por valor em stack 32-bit consome 8 bytes cada. O endereço `&param_5` passado para `FUN_1007eee5` sugere que a função interna espera um vetor `float[3]` ou `double[3]` contíguo na stack.

---

### 3. Globais e Estruturas (Offsets)

| Endereço | Tipo Provável | Nome Sugerido | Uso na Função |
| :--- | :--- | :--- | :--- |
| `DAT_100e8530` | `int` / `bool` | `g_pickingActive` / `g_ignorePick` | Flag global. Se **0 (falso)**, processa o resultado do pick. Se **1 (verdadeiro)**, pula a leitura da fração e vai direto para limpeza/retorno padrão. |

---

### 4. Chamadas Importantes (Análise de Fluxo)

| Endereço | Nome Sugerido | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_1007eee5` | `RayCast_Setup` / `Physics_RayTest` | `int (entity, vec3* origin, int context)` | Configura e executa o teste de raio (broadphase/narrowphase). Retorna `0` se falha crítica (ex: mundo não inicializado). |
| `FUN_1007ec32` | `Error_Raise` / `Debug_Break` | `void ()` | Chamado se `RayCast_Setup` falha (`iVar1 == 0`). Provavelmente lança exceção ou log de erro fatal. |
| `FUN_1007f1d1` | `RayCast_GetHitEntity` | `int (entity)` | Verifica se o raio acertou alguma entidade. Retorna handle/ponteiro da entidade atingida ou `0` (nada). |
| `FUN_1007f0fc` | `RayCast_GetHitFraction` | `double (hitEntity, flags, x, y, z, dist)` | Calcula/retorna a fração de distância (0.0 a 1.0) ou distância absoluta do impacto na entidade `hitEntity`. |
| `FUN_1007f184` | `RayCast_ClearHit` / `Entity_ReleasePickRef` | `void (hitEntity)` | Libera referência temporária da entidade atingida ou limpa estado de "hit" na entidade. |
| `FUN_1007f385` | `RayCast_ResetState` / `Pick_Cleanup` | `void ()` | Reseta estado global da engine de picking (pilha de hits, buffers temporários). |

---

### 5. Passo a Passo (Lógica de Alto Nível)

1.  **Executa Raycast:** Chama `FUN_1007eee5` passando a entidade (`param_1`), o vetor de origem (endereço de `param_5`, inferido como `vec3 {x,y,z}`) e `param_6`.
2.  **Trata Falha Crítica:** Se o setup falhar (`iVar1 == 0`), chama rotina de erro `FUN_1007ec32` (não retorna ou aborta).
3.  **Verifica Hit:** Chama `FUN_1007f1d1` para obter a entidade atingida (`hitEntity`).
4.  **Decisão Global (`DAT_100e8530`):**
    *   **Caso Normal (Global == 0 E Hit != 0):**
        *   Calcula fração/distância exata via `FUN_1007f0fc`.
        *   Retorna essa fração (`float10`).
    *   **Caso Ignorado (Global != 0 OU Hit == 0):**
        *   Se houve hit (`hitEntity != 0`), limpa referência da entidade (`FUN_1007f184`).
        *   Reseta estado global de picking (`FUN_1007f385`).
        *   Retorna `param_5` (valor original de Z ou distância máxima passada como parâmetro).

---

### 6. Pseudocódigo Limpo (C-style)

```c
// Inferência: float10 == long double (80-bit x87) ou double (64-bit) dependendo de ABI.
// Blitz3D costuma usar doubles para coordenadas.
typedef double float10; 

// Globais
extern int g_pickingDisabled; // DAT_100e8530

// Protótipos das Internas (inferidos)
int  RayCast_Setup(int entity, double* originVec3, int context);
void Error_FatalRaycastFailure(void);
int  RayCast_GetHitEntity(int entity);
double RayCast_GetHitFraction(int hitEntity, int flags, double ox, double oy, double oz, double maxDist);
void RayCast_ClearHitEntity(int hitEntity);
void RayCast_ResetGlobalState(void);

/**
 * Realiza um Ray Pick (Line Pick) a partir de uma entidade.
 * 
 * @param entity       Entidade de origem (câmera/ator).
 * @param flags        Máscara de colisão / flags de filtro.
 * @param origin_x     Origem X do raio (espaço mundo).
 * @param origin_y     Origem Y do raio (espaço mundo).
 * @param origin_z     Origem Z do raio (espaço mundo) / Distância Máxima / Valor Default.
 * @param context      Contexto extra / Distância máxima (ambíguo na assinatura original).
 * 
 * @return Fração da distância (0.0 - 1.0) se acertou e picking ativo; 
 *         caso contrário retorna 'origin_z' (valor default/maxdist).
 */
float10 Entity_RayPick(int entity, int flags, double origin_x, double origin_y, double origin_z, int context)
{
    int hitEntity;
    double originVec[3]; // Inferido: FUN_1007eee5 espera ponteiro para 3 doubles contíguos
    
    // Montar vetor na stack para passar por referência (calling convention x86)
    originVec[0] = origin_x;
    originVec[1] = origin_y;
    originVec[2] = origin_z;

    // 1. Inicia teste de colisão
    if (RayCast_Setup(entity, originVec, context) == 0) {
        // Falha interna grave (ex: physics world null)
        Error_FatalRaycastFailure(); 
        // Se não abortar, continua para retorno default
    }

    // 2. Verifica se acertou algo
    hitEntity = RayCast_GetHitEntity(entity);

    // 3. Lógica principal: Processa hit apenas se picking global estiver habilitado (==0)
    if (g_pickingDisabled == 0 && hitEntity != 0) 
    {
        // Sucesso: Calcula fração exata do impacto
        // Passa parâmetros originais para cálculo preciso (reutiliza stack)
        float10 fraction = (float10)RayCast_GetHitFraction(
            hitEntity, flags, origin_x, origin_y, origin_z, context
        );
        return fraction;
    }

    // 4. Falha no Hit OU Picking Desabilitado Globalmente
    if (hitEntity != 0) {
        // Limpa referência temporária da entidade atingida
        RayCast_ClearHitEntity(hitEntity);
    }

    // 5. Limpeza obrigatória do estado global de picking
    RayCast_ResetGlobalState();

    // 6. Retorna valor padrão (geralmente distância máxima ou coordenada Z original)
    return (float10)origin_z;
}
```

---

### 7. Notas Finais e Inferências Críticas

1.  **Convenção de Vetor (`&param_5`):** A instrução `FUN_1007eee5(param_1, &param_5, param_6)` é a evidência mais forte de que `param_3`, `param_4`, `param_5` formam um `vec3` (origem) contíguo na stack. O compilador alinhou `double` em 8 bytes.
2.  **Retorno `param_5`:** No caminho de falha/limpeza, retorna `param_5` (o 3º double / coordenada Z). Em Blitz3D `LinePick`, se não acerta, retorna a distância máxima. Se `param_5` for a distância max, faz sentido. Se for coordenada Z, pode ser um bug ou uso específico (retornar Z da câmera?). Assumido **Distância Máxima / Valor Default** no pseudocódigo.
3.  **`DAT_100e8530` (Global):** Funciona como um "Pick Lock" ou "Ignore Raycast Results". Útil para picks internos da engine (ex: IA, som) que não devem interferir no pick do jogador/UI.
4.  **`float10`:** Indica uso de registradores FPU x87 (`st(0)`). O cast `(float10)` no retorno de `FUN_1007f0fc` sugere que essa função retorna `double` e o caller promove para `long double` ou mantém em `st(0)` como `double` (Ghidra às vezes confunde `double` vs `long double` em `float10`).
5.  **`FUN_1007ec32`:** Não recebe parâmetros. Provavelmente `longjmp`, `RaiseException` ou `exit`. O fluxo continua no decompilador, mas em runtime provavelmente não retorna.