## Relatório de Análise: `FUN_100bd33c` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Nome Provável
**`Entity_ReleaseResources`** ou **`Entity_CleanupState`** (inferência)
*   A função zera ponteiros e contadores em offsets específicos (`+0x220`, `+0x224`) e chama rotinas de limpeza (`FUN_100bcfc0`, `FUN_100b8d85`), sugerindo liberação de recursos associados a uma entidade/objeto.

---

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` / `Entity*` | `this` / `entityPtr` | Ponteiro para a estrutura da entidade/objeto (thiscall). |
| `param_2` | `undefined4` | `argFlags` / `context` | Parâmetro passado adiante para `FUN_100bcfc0` e `FUN_100bcf8d` (provavelmente flags de renderização ou contexto de dispositivo). |

---

### 3. Passo a Passo (Análise Lógica)

1.  **Chamada de Limpeza Primária (`FUN_100bcfc0`)**:
    *   Chama `FUN_100bcfc0(entityPtr, argFlags, 0x7FFF, 0xFFFFFFFF)`.
    *   `0x7FFF` (32767) e `0xFFFFFFFF` (-1) sugerem limites máximos ou flags "todos" (ex: todos os estágios de textura, todos os meshes).

2.  **Verificação e Liberação de Recurso Secundário (Offset `+0x220` / `+0x224`)**:
    *   Verifica se `entityPtr->field_220 != 0` (contador ou flag de existência).
    *   Se verdadeiro:
        *   Chama `FUN_100b8d85(entityPtr, entityPtr->field_224)` passando o ponteiro armazenado em `+0x224`.
        *   Zera `entityPtr->field_224` (ponteiro do recurso).
        *   Zera `entityPtr->field_220` (contador/flag).

3.  **Chamada de Limpeza Final / Buffer (`FUN_100bcf8d`)**:
    *   Chama `FUN_100bcf8d(&argFlags, 0x120)`.
    *   Passa o endereço do segundo parâmetro (`param_2`) e tamanho `0x120` (288 bytes). Sugere limpeza de estrutura de estado ou buffer de comandos.

4.  **Retorno**: `void`.

---

### 4. Globais, Estruturas e Offsets (Inferidos do Uso)

#### Estrutura Principal: `Entity` (ou `TEntity` / `BBEntity`) - Base: `param_1`
| Offset | Tipo | Nome Sugerido | Uso Observado |
| :--- | :--- | :--- | :--- |
| `+0x220` | `int` | `resourceRefCount` / `hasSecondaryResource` | Flag/Contador. Se != 0, recurso em `+0x224` é válido. |
| `+0x224` | `void*` / `int` | `pSecondaryResource` / `resourceHandle` | Ponteiro/Handle para recurso liberado via `FUN_100b8d85`. |

#### Parâmetro `param_2` (Stack/Local)
*   Tratado como uma estrutura/buffer de **0x120 bytes (288 bytes)** passado por referência para `FUN_100bcf8d`.
*   Passado por valor para `FUN_100bcfc0`.

---

### 5. Chamadas Importantes (Callees)

| Endereço | Nome Sugerido (Inferência) | Assinatura Estimada | Propósito Provável |
| :--- | :--- | :--- | :--- |
| `FUN_100bcfc0` | `Entity_ReleasePrimaryResources` | `void (Entity*, int, int, int)` | Libera recursos primários (meshes, texturas, vertex buffers) com flags máximas. |
| `FUN_100b8d85` | `Resource_Free` / `Mesh_Destroy` | `void (Entity*, void*)` | Libera recurso específico apontado por `field_224` (ex: mesh customizado, animação, shader). |
| `FUN_100bcf8d` | `RenderState_Reset` / `CommandBuffer_Clear` | `void (void*, int)` | Limpa/zera buffer de comandos ou estado de renderização (288 bytes). |

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Inferência: Assinaturas das funções auxiliares baseadas no uso
typedef struct Entity Entity;

// Libera recursos principais da entidade (meshes, textures, etc.)
void Entity_ReleasePrimaryResources(Entity* entity, int flags, int maxStages, int mask);

// Libera recurso secundário específico (ex: mesh anexado, controller)
void Resource_Free(Entity* entity, void* resourceHandle);

// Limpa buffer de estado/comandos de renderização
void RenderContext_Clear(void* contextBuffer, int sizeBytes);

// ---------------------------------------------------------

void Entity_ReleaseResources(Entity* entity, int renderContextFlags)
{
    // 1. Liberação geral de recursos gráficos primários
    // Flags 0x7FFF / 0xFFFFFFFF indicam "todos os estágios/tudo"
    Entity_ReleasePrimaryResources(entity, renderContextFlags, 0x7FFF, 0xFFFFFFFF);

    // 2. Liberação de recurso secundário opcional (offsets +0x220/+0x224)
    if (entity->resourceRefCount != 0) // Offset +0x220
    {
        // Passa o handle/ponteiro guardado em +0x224
        Resource_Free(entity, entity->pSecondaryResource); // Offset +0x224
        
        // Zera referências para evitar double-free
        entity->pSecondaryResource = NULL;
        entity->resourceRefCount = 0;
    }

    // 3. Limpeza do contexto/buffer de renderização (288 bytes)
    // Passa endereço do parâmetro 'renderContextFlags' (stack frame)
    RenderContext_Clear(&renderContextFlags, 0x120);
}
```

---

### 7. Observações Finais
*   **Convenção de Chamada**: `thiscall` implícito (`param_1` em `ECX` geralmente, mas passado como arg1 no stack/registers x86 cdecl/stdcall misto comum em Blitz3D).
*   **Offsets `+0x220` / `+0x224`**: Provavelmente parte de uma extensão da entidade base (ex: `TAnimEntity`, `TMeshEntity` ou `TBrushEntity` do Blitz3D) para gerenciar um recurso extra não coberto pelo sistema padrão.
*   **`FUN_100bcf8d(&param_2, 0x120)`**: Passar o endereço de um parâmetro da pilha (`&param_2`) sugere que `param_2` é na verdade uma struct grande passada por referência (ou o início de uma área de stack usada como buffer de contexto), e não um simples `int`. O tamanho `0x120` é consistente com estruturas de estado de device D3D7/D3D8 (ex: `D3DDEVICEDESC7` tem ~200+ bytes).