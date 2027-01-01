# Relatório de Análise: `FUN_1007aab7`

## 1. Nome Provável
**`EntitySetVisible`** ou **`ShowEntity`** (inferência)
*   **Justificativa:** A função atua como *wrapper* que força o quarto parâmetro (geralmente uma flag de estado/visibilidade em engines Blitz3D) para `1` (verdadeiro/ligado) antes de chamar a implementação principal (`FUN_1007a8b2`).

---

## 2. Parâmetros
| Ordem | Nome Original | Tipo Estimado | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `param_1` | `Entity*` / `int` | `entity` | Handle/ponteiro da entidade alvo. |
| 2 | `param_2` | `float` / `int` | `arg2` | Parâmetro genérico (possivelmente tempo, modo ou flag extra). |
| 3 | `param_3` | `float` / `int` | `arg3` | Parâmetro genérico. |
| *Retorno* | - | `void` | - | Nenhum. |

> **Nota:** Tipos `undefined4` indicam registradores/stack slots de 32 bits. Em Blitz3D, *handles* de entidade e *floats* (passados como bits brutos) cabem em 32 bits.

---

## 3. Passo a Passo (Lógica Interna)
1.  **Entrada:** Recebe 3 argumentos (`entity`, `arg2`, `arg3`).
2.  **Preparação:** Empilha/prepara os 3 argumentos recebidos **mais** uma constante inteira `1`.
3.  **Chamada:** Invoca `FUN_1007a8b2(entity, arg2, arg3, 1)`.
4.  **Retorno:** Retorna ao chamador imediatamente após a chamada (sem processar retorno de `FUN_1007a8b2`, que também é `void`).

---

## 4. Globais / Estruturas (Offsets)
*   **Nenhum acesso direto a globais ou estruturas identificado** no corpo desta função.
*   A lógica de acesso a campos da entidade (ex: `entity->visible`, `entity->flags`) deve residir dentro de `FUN_1007a8b2`.

---

## 5. Chamadas Importantes
| Endereço | Nome / Assinatura | Papel |
| :--- | :--- | :--- |
| `0x1007a8b2` | `FUN_1007a8b2(entity, arg2, arg3, flag)` | **Implementação central** (provavelmente `EntityVisible` ou `SetEntityState`). Recebe a flag hardcoded `1` para ativar/ligar. |

---

## 6. Pseudocódigo Limpo (C-style)

```c
// Wrapper para ativar estado/visibilidade de entidade (flag = 1)
void EntitySetVisible(Entity* entity, int arg2, int arg3)
{
    // Chama a rotina principal forçando o estado 'ligado' (1)
    EntitySetStateInternal(entity, arg2, arg3, TRUE); // 0x1007a8b2
}
```

> **Legenda:**  
> - `EntitySetStateInternal` é nome inferido para `FUN_1007a8b2`.  
> - `TRUE` representa a constante `1` passada como 4º argumento.  
> - Tipos `int` para `arg2`/`arg3` são placeholders; podem ser `float` dependendo da convenção de chamada Blitz3D (registradores FPU vs Stack).