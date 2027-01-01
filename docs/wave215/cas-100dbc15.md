## Relatório de Análise: `FUN_100dbc15`

### 1. Informações Gerais
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100dbc15` |
| **Nome Provável** | `Entity_ResetPhysicsState` / `Entity_InitPhysicsDefaults` (inferência) |
| **Convenção de Chamada** | `__cdecl` / `__stdcall` (comum em Blitz3D BBB) |
| **Tipo de Retorno** | `void` |

---

### 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `entity_ptr` | `Entity*` (inferência) | Ponteiro para a estrutura da entidade/objeto do jogo. |

---

### 3. Análise Passo a Passo
1.  **Chamada `FUN_100f0901(entity_ptr + 0x1d8)`**
    *   Acessa o offset `0x1D8` da estrutura da entidade.
    *   Provavelmente reinicializa ou zera um componente de **física/colisão** (ex: `CollisionMesh`, `PhysicsBody` ou vetores de velocidade/força) (inferência).
2.  **Chamada `FUN_100f08ad(entity_ptr + 0x248)`**
    *   Acessa o offset `0x248` da estrutura da entidade.
    *   Provavelmente reinicializa um segundo componente relacionado a **movimento/IA/estado** (ex: `MoveController`, `Pathfinder` ou `AnimationController`) (inferência).
3.  **Escrita Direta `*(entity_ptr + 0x58) = 2`**
    *   Define o valor **2** no offset `0x58`.
    *   Indica mudança de **estado da entidade** (State Machine) para um estado específico (ex: `STATE_IDLE`, `STATE_READY`, `PHYSICS_ACTIVE`) (inferência).

---

### 4. Globais, Estruturas e Offsets Identificados
> **Nota:** Offsets relativos à base da estrutura da entidade (`param_1`).

| Offset | Tamanho | Uso no Código | Hipótese de Campo (inferência) |
| :--- | :--- | :--- | :--- |
| `+0x58` | 4 bytes (DWORD) | Escrita direta (`= 2`) | `entity->state` ou `entity->physics_mode` |
| `+0x1D8` | Desconhecido (Struct) | Passado para `FUN_100f0901` | `entity->physics_body` / `entity->collision_data` |
| `+0x248` | Desconhecido (Struct) | Passado para `FUN_100f08ad` | `entity->move_controller` / `entity->ai_context` |

---

### 5. Chamadas Importantes (Callees)
| Endereço | Nome Provisório | Argumento | Hipótese de Função (inferência) |
| :--- | :--- | :--- | :--- |
| `0x100F0901` | `Physics_Reset` / `Vec3_Zero` | `entity + 0x1D8` | Reseta estrutura de física/vetores no offset 0x1D8. |
| `0x100F08AD` | `Controller_Reset` / `AI_Clear` | `entity + 0x248` | Reseta estrutura de controle/movimento no offset 0x248. |

---

### 6. Pseudocódigo Limpo (Reconstruído)

```c
// Provavelmente chamado ao spawnar, resetar ou mudar estado da entidade para "ativo/parado"
void Entity_ResetPhysicsState(Entity* entity)
{
    // 1. Reseta dados de física/colisão (offset 0x1D8)
    Physics_Reset(&entity->physics_data);       // FUN_100f0901

    // 2. Reseta controlador de movimento/IA (offset 0x248)
    MoveController_Reset(&entity->move_ctrl);   // FUN_100f08ad

    // 3. Define estado inicial da máquina de estados (offset 0x58)
    // Valor 2 geralmente = IDLE, READY ou PHYSICS_ENABLED
    entity->state = ENTITY_STATE_READY;         // *(entity + 0x58) = 2
}
```

---

### 7. Observações Finais
*   A função **não possui lógica condicional**; é uma sequência linear de inicialização/reset.
*   O valor **`2`** no offset `0x58` é uma "Magic Number". Em engines Blitz3D, estados comuns são: `0=None/Inactive`, `1=Init/Spawning`, `2=Idle/Active`, `3=Moving`, `4=Attacking`, `5=Dead` (inferência baseada em padrões da engine).
*   Os offsets `0x1D8` e `0x248` sugerem uma estrutura de entidade grande (> 584 bytes), típica de entidades complexas (NPCs, Player, Veículos) em *Casa dos Artistas*.