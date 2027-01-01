## Relatório de Análise: `FUN_1003dba0`

### 1. Nome Provável
**`Entity_CheckCollisionFlag`** ou **`Entity_TestCollisionMask`** (inferência)
*Verifica se uma entidade possui uma flag de colisão específica baseada em uma configuração global.*

---

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`param_1`) | `int` / `Entity*` | `this` | Ponteiro para a estrutura da entidade (objeto do jogo). |
| `param_2` | `undefined4 *` / `int *` | `pResult` | Ponteiro para saída: recebe `1` (true) se a flag estiver setada, `0` (false) caso contrário. |

*Convenção de chamada: `__thiscall` (típico de C++/Blitz3D compilado).*

---

### 3. Globais e Estruturas (Offsets)

| Endereço / Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_1012ba84` | `int` (global) | `g_CollisionMode` / `g_ActiveCollisionLayer` | **Variável Global.** Define o "modo" ou "camada" de colisão ativa. Valores observados: `0x10`, `0x18`, `0x20`. (inferência) |
| `param_1 + 0x68` | `int *` / `EntityData*` | `pEntityData` | Offset `0x68` na estrutura da entidade aponta para uma sub-estrutura de dados de física/colisão. |
| `*(pEntityData) + 0x98` | `uint` | `collisionFlags` / `collisionMask` | Offset `0x98` na sub-estrutura. Armazena um **bitmask** de flags de colisão ativas para a entidade. |

**Mapeamento de Bitmasks (inferência baseada nos valores hexadecimais):**
| Valor Global (`g_CollisionMode`) | Bitmask Aplicado (`uVar1`) | Bit Position | Significado Provável |
| :--- | :--- | :--- | :--- |
| `0x10` (16) | `0x400` (1024) | Bit 10 | Camada/Flag de colisão "Player" ou "Solido Principal" |
| `0x18` (24) | `0x200` (512) | Bit 9 | Camada/Flag de colisão "Inimigo" ou "Trigger" |
| `0x20` (32) | `0x100` (256) | Bit 8 | Camada/Flag de colisão "Projétil" ou "Ambiente" |

*Nota: Se `g_CollisionMode` não for nenhum dos 3 valores acima, `uVar1` permanece `0`, resultando em `false` (0).*

---

### 4. Passo a Passo (Lógica da Função)

1.  **Inicialização:** Define `uVar1 = 0` (máscara padrão nula).
2.  **Seleção de Máscara (Switch/If-Else):**
    *   Lê a global `DAT_1012ba84` (`g_CollisionMode`).
    *   Se `== 0x10`: Seta `uVar1 = 0x400` (Bit 10).
    *   Senão se `== 0x18`: Seta `uVar1 = 0x200` (Bit 9).
    *   Senão se `== 0x20`: Seta `uVar1 = 0x100` (Bit 8).
    *   *Qualquer outro valor mantém `uVar1 = 0`.*
3.  **Acesso à Estrutura da Entidade:**
    *   Lê o ponteiro em `this + 0x68` (`pEntityData`).
    *   Desreferencia esse ponteiro (`**`) e acessa o offset `+ 0x98` para obter o `collisionMask` da entidade.
4.  **Teste de Bit (Bitwise AND):**
    *   Verifica: `(entity_collisionMask & uVar1) != 0`.
5.  **Resultado:**
    *   Se **verdadeiro**: Escreve `1` em `*param_2` e retorna.
    *   Se **falso**: Escreve `0` em `*param_2` e retorna.

---

### 5. Chamadas Importantes
*Nenhuma chamada de função externa (`CALL`) identificada no corpo desta função. É uma rotina puramente lógica de verificação de bits e acesso a memória.*

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Definições de estrutura inferidas para clareza
struct EntityPhysicsData {
    // ... outros campos ...
    uint32_t collisionFlags; // Offset 0x98
    // ...
};

struct Entity {
    // ... outros campos ...
    EntityPhysicsData* pPhysicsData; // Offset 0x68
    // ...
};

// Variável Global
extern int32_t g_CollisionMode; // Endereço: 0x1012BA84 (DAT_1012ba84)

void __thiscall Entity_CheckCollisionFlag(Entity* this, int32_t* pResult)
{
    uint32_t testMask = 0;

    // 1. Determina qual bit testar baseado no modo global
    switch (g_CollisionMode)
    {
        case 0x10: testMask = 0x400; break; // Bit 10
        case 0x18: testMask = 0x200; break; // Bit 9
        case 0x20: testMask = 0x100; break; // Bit 8
        default:   testMask = 0;     break; // Modo inválido/desativado
    }

    // 2. Ponteiro para dados de física/colisão (Offset 0x68)
    EntityPhysicsData* physData = this->pPhysicsData;
    
    // Segurança: Ghidra não mostra check de NULL, mas acesso é direto
    // 3. Lê flags da entidade (Offset 0x98 na sub-estrutura)
    uint32_t entityFlags = physData->collisionFlags;

    // 4. Testa a flag
    if ((entityFlags & testMask) != 0)
    {
        *pResult = 1; // True: Entidade possui a flag de colisão solicitada
    }
    else
    {
        *pResult = 0; // False: Flag não setada ou modo inválido
    }
}
```