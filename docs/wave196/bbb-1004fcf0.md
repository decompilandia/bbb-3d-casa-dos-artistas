## Relatório de Análise: `FUN_1004fcf0` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Nome Provável
**`Entity_SetTargetPositionAndResetFlag`** (inferência)  
*Alternativas:* `SetTargetCoords`, `InitMoveTarget`, `Entity_UpdateDestination`

> **Razão:** A função armazena dois valores (provavelmente coordenadas X/Z ou X/Y) em offsets próximos (`0x270`, `0x274`) e zera um flag de estado em `0x34c`. Padrão comum em entidades de jogos para definir um alvo de movimento/navegação e resetar um estado de "chegou" ou "processando".

---

### 2. Assinatura e Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (this) | `Entity*` / `void*` | `pEntity` | Ponteiro para a instância da entidade (thiscall). |
| `param_2` | `float` / `int` | `targetX` | Valor alvo 1 (provavelmente coordenada X ou World X). |
| `param_3` | `float` / `int` | `targetZ` | Valor alvo 2 (provavelmente coordenada Z ou World Y/Z). |

> **Convenção:** `__thiscall` (MSVC) → `this` em `ECX`, argumentos na pilha (direita para esquerda).  
> **Tipos:** `undefined4` = 4 bytes (float ou int32). Dado o contexto de jogo 3D, **float** é mais provável para coordenadas.

---

### 3. Passo a Passo (Análise Instrução a Instrução)

| Endereço (Relativo) | Instrução / Operação | Efeito |
| :--- | :--- | :--- |
| `+0x00` | `MOV [ECX + 0x270], param_2` | Armazena o 1º argumento no offset `0x270` da entidade. |
| `+0x04` | `MOV [ECX + 0x274], param_3` | Armazena o 2º argumento no offset `0x274` da entidade. |
| `+0x08` | `MOV BYTE PTR [ECX + 0x34C], 0` | Zera um byte (flag booleano) no offset `0x34C`. |
| `+0x0F` | `RETN` | Retorna ao chamador. |

---

### 4. Globais, Estruturas e Offsets (Mapeamento de Memória)

> **Base:** `pEntity` (ponteiro `this` em `ECX`).  
> **Tamanho mínimo estimado da struct:** `0x34D+` bytes.

| Offset | Tamanho | Tipo Provável | Nome Sugerido | Comentário |
| :--- | :--- | :--- | :--- | :--- |
| **`0x270`** | 4 bytes | `float` / `int` | `m_fTargetX` / `m_vTarget.x` | Coordenada alvo primária (X ou Horizontal). |
| **`0x274`** | 4 bytes | `float` / `int` | `m_fTargetZ` / `m_vTarget.y` | Coordenada alvo secundária (Z ou Vertical/Profundidade). |
| **`0x34C`** | 1 byte | `bool` / `uint8_t` | `m_bTargetReached` / `m_bIsProcessing` / `m_bPathValid` | Flag de estado resetada ao definir novo alvo. |

> **Nota:** Offsets `0x270` e `0x274` são contíguos (4 bytes cada), sugerindo um `Vector2` ou dois floats consecutivos. Offset `0x34C` está distante (`+0xDC`), indicando área distinta de flags/estado da entidade.

---

### 5. Chamadas Importantes (Call Graph)
**Nenhuma chamada externa (`CALL`) identificada no corpo da função.**  
Função *leaf* (folha) — apenas escrita de memória.

*Possíveis chamadores (contexto de uso):*
- Sistema de IA / Navegação (`Entity_FindPath`, `NPC_SetDestination`).
- Interação do jogador (`OnClickMove`, `Input_HandleMovement`).
- Scripts de missão/cutscene (`Script_Command_MoveTo`).

---

### 6. Pseudocódigo Limpo (C++ Style)

```cpp
// Inferência: Entidade base do jogo (Blitz3D/BBB3D)
struct Entity {
    // ... outros membros ...
    // Offset 0x270
    float m_fTargetX;        // Alvo X (World Space)
    float m_fTargetZ;        // Alvo Z (World Space)
    // ... gap 0xDC bytes ...
    // Offset 0x34C
    bool  m_bTargetFlag;     // Flag genérica (ex: "chegou ao alvo", "caminho calculado")
    // ...
};

// Endereço original: 0x1004FCF0
// Convenção: __thiscall (this em ECX)
void __thiscall Entity_SetTargetPosition(Entity* this, float targetX, float targetZ)
{
    // Define coordenadas de destino (provavelmente para pathfinding ou movimento direto)
    this->m_fTargetX = targetX;  // [ECX + 0x270]
    this->m_fTargetZ = targetZ;  // [ECX + 0x274]

    // Reseta flag de estado associada ao alvo anterior
    // Ex: "já chegou?", "caminho válido?", "processando movimento?"
    this->m_bTargetFlag = false; // [ECX + 0x34C] = 0
}
```

---

### 7. Observações Finais & Hipóteses (Inferências)

1.  **Coordenadas 2D/3D Plano XZ:** Blitz3D usa sistema canhoto (X direita, Y cima, Z frente). Movimento de NPCs/veículos costuma ignorar Y (altura), usando apenas X/Z. Daí dois floats.
2.  **Flag `0x34C`:** Zerar ao *definir* novo alvo sugere que a flag indica **conclusão** (`bReachedTarget = true` quando chega) ou **prontidão** (`bPathReady = true` após pathfind). Ao setar novo destino, invalida-se o estado anterior.
3.  **Ausência de Y:** Se a entidade voa ou tem altura variável, espera-se uma 3ª coordenada (`0x278`). Não aparece aqui → movimento no chão (navmesh/waypoints 2D).
4.  **Alinhamento:** `0x270` alinhado a 16 bytes (0x10) → otimização para SSE/Vetores (comum em engines Blitz3D compilados com otimização).
5.  **Nome da Função no Mapa de Símbolos (se houver):** Provavelmente `Entity::SetTarget(float, float)` ou `TEntity::SetDestination(float, float)`.

--- 

*Fim do relatório.*