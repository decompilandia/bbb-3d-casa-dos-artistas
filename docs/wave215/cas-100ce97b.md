## Relatório de Análise: `FUN_100ce97b`

### 1. Nome Provável
`EntitySetPosition` ou `PositionEntity` (inferência)  
*Wrapper que posiciona uma entidade no mundo forçando o parâmetro "global/local" (4º argumento) como `FALSE` (espaço local/pai).*

---

### 2. Parâmetros
| Ordem | Tipo (inferido) | Nome Sugerido | Descrição |
|-------|-----------------|---------------|-----------|
| 1     | `Entity*` / `int` | `entity`      | Handle/ponteiro da entidade a ser movida. |
| 2     | `float`           | `x`           | Coordenada X. |
| 3     | `float`           | `y`           | Coordenada Y. |
| 4     | `float`           | `z`           | Coordenada Z. |

*Convenção de chamada: `__cdecl` (padrão Blitz3D), argumentos empilhados da direita para a esquerda.*

---

### 3. Passo a Passo
1. Recebe 4 argumentos (`entity`, `x`, `y`, `z`).
2. Chama `FUN_100ce91f` passando os 4 argumentos recebidos **mais** um 5º argumento fixo `0`.
3. Retorna ao chamador (sem valor de retorno).

---

### 4. Globais / Estruturas (Offsets)
*Nenhum acesso direto a globais ou estruturas identificado neste stub.*  
A lógica de acesso à estrutura da entidade (`TEntity`, offset `0x0` = vtable, `0x4` = flags, `0x8` = posição local, etc.) ocorre dentro de `FUN_100ce91f`.

---

### 5. Chamadas Importantes
| Endereço | Função | Papel |
|----------|--------|-------|
| `0x100ce91f` | `FUN_100ce91f` | Implementação real de `PositionEntity(entity, x, y, z, global_flag)`. Recebe `global_flag = 0` → **espaço local**. |

---

### 6. Pseudocódigo Limpo
```c
// Wrapper: PositionEntityLocal / EntitySetPositionLocal
void EntitySetPositionLocal(Entity* entity, float x, float y, float z)
{
    // Chama a rotina central forçando 'global' = FALSE (0)
    PositionEntityInternal(entity, x, y, z, FALSE);
    return;
}
```

> **Nota:** `FUN_100ce91f` é a rotina interna que, dependendo do 5º parâmetro, atualiza a matriz local (`entity + 0x8`) ou a matriz global (`entity + 0x2C` aprox.). Este wrapper fixa o modo **local**.