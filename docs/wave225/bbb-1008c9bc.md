## Relatório de Análise: `FUN_1008c9bc`

### 1. Nome Provável
**`EntitySetPosition`** ou **`PositionEntity`** (inferência)
*   **Justificativa:** Função *wrapper* que chama a implementação principal (`FUN_1008c9d0`) forçando os dois últimos parâmetros (geralmente modo de coordenadas: local/global, ou flags de física/colisão) para zero. Comum em APIs Blitz3D para definir posição absoluta (global) por padrão.

---

### 2. Parâmetros
| Ordem | Tipo (Original) | Nome Sugerido | Significado (Inferência) |
| :--- | :--- | :--- | :--- |
| 1 | `undefined4` (ptr/handle) | `entity` | Handle/ponteiro para a entidade (TEntity, TPivot, TMesh, etc.). |
| 2 | `undefined4` (ptr/struct) | `vec` | Ponteiro para vetor 3D (float x, y, z) com a nova posição. |

> **Nota:** `undefined4` em Ghidra (32-bit) geralmente indica ponteiro (`void*`) ou handle inteiro. Blitz3D usa handles inteiros para objetos, mas passa vetores por ponteiro (`float*`).

---

### 3. Passo a Passo
1.  Recebe handle da entidade e ponteiro para vetor de posição.
2.  Chama a função interna `FUN_1008c9d0` passando:
    *   `entity` (param_1)
    *   `vec` (param_2)
    *   `0` (terceiro parâmetro: **modo global** ou *flag* desligada)
    *   `0` (quarto parâmetro: **flag extra** desligada / recursividade desligada)
3.  Retorna (void).

---

### 4. Globais / Estruturas (Offsets)
*Nenhum acesso direto a globais ou offsets de estrutura identificado nesta função.*  
A lógica de acesso à estrutura da entidade (ex: `entity + 0x10` para matriz, `entity + 0x28` para posição) ocorre dentro de `FUN_1008c9d0`.

---

### 5. Chamadas Importantes
| Endereço | Nome (Ghidra) | Descrição (Inferência) |
| :--- | :--- | :--- |
| `0x1008c9d0` | `FUN_1008c9d0` | **Implementação central** de `PositionEntity`. Recebe flags de modo (local/global) e recursão. |

---

### 6. Pseudocódigo Limpo (C)

```c
// Wrapper padrão para posicionar entidade no espaço global (world space)
// sem propagar para filhos (recursive = false).
void EntitySetPosition(EntityHandle entity, const Vec3* position)
{
    // Chama implementação completa forçando:
    // mode = 0 (GLOBAL / ABSOLUTO)
    // recursive = 0 (FALSE)
    EntitySetPositionEx(entity, position, COORD_GLOBAL, FALSE);
}

// Assinatura inferida da função chamada (FUN_1008c9d0)
void EntitySetPositionEx(EntityHandle entity, const Vec3* position, int coordMode, bool recursive);
```

---

### 7. Observações Finais
*   **Padrão Blitz3D:** Funções `PositionEntity`, `RotateEntity`, `ScaleEntity` costumam ter um wrapper de 2 parâmetros (entidade, vetor) que chama a versão de 4 parâmetros (adicionando `global` e `recursive`).
*   **Valores `0, 0`:** Em Blitz3D, `PositionEntity(entity, x, y, z, global)` default é `global = True` (1). Se `FUN_1008c9d0` espera `mode` onde `0 = Global`, a inferência está correta. Se `0 = Local`, esta função forçaria *local space* (menos provável para API padrão).
*   **Análise Requerida:** Verificar `FUN_1008c9d0` para confirmar semântica do 3º parâmetro (`mode`: 0=Global vs 0=Local) e 4º (`recursive`).