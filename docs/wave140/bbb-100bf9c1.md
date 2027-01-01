# Relatório de Análise: `FUN_100bf9c1`

## 1. Informações Gerais
*   **Endereço:** `0x100BF9C1`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__thiscall` (recebe `this` em `param_1`).
*   **Retorno:** `bool` (0 = Falso, 1 = Verdadeiro).
*   **Nome Provável:** `Entity_CheckProximityOrStateChange` (inferência) / `VerificaCondicaoEntidade` (inferência).
    *   *Razão:* Verifica flags de estado/colisão (`0x11C`, `0x6D`, `0x6C`), chama uma função de atualização/limpeza (`FUN_100bd3de`) e depois uma função de teste/consulta (`FUN_100bf8db`) comparando o resultado com um ponteiro armazenado em `0x110`.

---

## 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pEntity` / `this` | `int` (ptr) | Ponteiro para a estrutura da entidade/objeto do jogo. |

---

## 3. Estruturas e Offsets Identificados (Entity Struct)
*Baseado em `param_1` (ponteiro base da entidade).*

| Offset | Tipo | Tamanho | Uso no Código | Significado Provável |
| :--- | :--- | :--- | :--- | :--- |
| `+0x6C` | `uint32_t` | 4 bytes | `& 0x300` (bits 8 e 9) | **Flags de Estado/Colisão Principais** (ex: no chão, colidindo parede, etc.). |
| `+0x6D` | `uint8_t` | 1 byte | `& 8` (bit 3) | **Flags Secundárias / Tipo / Categoria** (ex: é jogador, é inimigo, flag de trigger). |
| `+0x110` | `int*` (ptr) | 4 bytes | Comparação `==` | **Ponteiro para Entidade Alvo / Última Colisão / Target Atual**. |
| `+0x11C` | `uint8_t` | 1 byte | `& 0x20` (bit 5) | **Flags de Comportamento / IA / Modo** (ex: modo perseguição, modo patrulha, flag de "verificar alvo"). |

---

## 4. Chamadas Importantes (Callees)

| Endereço | Nome Atual | Nome Provável (inferência) | Argumentos | Retorno | Descrição |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0x100BD3DE` | `FUN_100bd3de` | `Entity_UpdateLinks` / `List_RemoveAdd` | `(pEntity, &pEntity, 4)` | `void` | Manipulação de lista encadeada / grid espacial / atualização de ponteiros `next/prev`. O 3º arg `4` sugere tamanho de ponteiro. |
| `0x100BF8DB` | `FUN_100bf8db` | `Entity_FindTarget` / `Physics_Raycast` / `Query_Nearest` | `(&pEntity)` | `int` (ptr) | Realiza uma busca/consulta (provavelmente espacial) retornando um ponteiro para outra entidade (ou 0/NULL). |

---

## 5. Lógica Passo a Passo

1.  **Salva Contexto:** Copia `param_1` para `iVar1` (preserva ponteiro original da entidade).
2.  **Inicialização:** Define `bVar3` (resultado final) como `TRUE` (1) por padrão.
3.  **Verificação de Flags Complexa (Bloco `if/else if`):**
    *   **Caminho A (Flag `0x11C` bit 5 **DESLIGADO**):**
        *   Verifica se flag `0x6D` bit 3 (**0x08**) está **DESLIGADO**.
        *   Se **DESLIGADO** -> Pula para `LAB_100bf9ed` (mantém `bVar3 = TRUE`).
        *   Se **LIGADO** -> Cai para fora do `if`, `bVar3` vira `FALSE`.
    *   **Caminho B (Flag `0x11C` bit 5 **LIGADO**):**
        *   Verifica se flags `0x6C` bits 8 e 9 (**0x300**) estão **AMBOS LIGADOS** (`== 0x300`).
        *   Se **NÃO** forem ambos 1 -> Pula para `LAB_100bf9ed` (mantém `bVar3 = TRUE`).
        *   Se **SIM** -> Cai para fora do `if`, `bVar3` vira `FALSE`.
    *   *Resumo Lógico:* `bVar3` se torna `FALSE` se: (ModoEspecial ATIVO E FlagsColisão Completas) OU (ModoEspecial INATIVO E FlagSecundária Ativa). Caso contrário, permanece `TRUE`.
4.  **Chamada de Atualização (`FUN_100bd3de`):**
    *   Executa `FUN_100bd3de(pEntity, &pEntity, 4)` independentemente do resultado das flags. Provavelmente atualiza a posição da entidade numa grade/quadtree ou lista de setores.
5.  **Lógica de Retorno (Dependente de `bVar3`):**
    *   **Se `bVar3 == TRUE`:**
        *   Chama `FUN_100bf8db(&pEntity)` -> Retorna ponteiro `iVar2` (entidade encontrada/alvo).
        *   Compara `iVar2` com `pEntity->field_0x110` (Target Atual).
        *   Retorna `TRUE` se **diferentes** (alvo mudou / novo alvo encontrado), `FALSE` se iguais.
    *   **Se `bVar3 == FALSE`:**
        *   Retorna `FALSE` diretamente (sem chamar a busca).

---

## 6. Pseudocódigo Limpo (C Style)

```c
// Inferência: Nomes de structs e campos baseados em offsets e uso típico de engine Blitz3D/BBB3D
typedef struct Entity {
    // ... outros campos ...
    uint32_t flags_main;        // +0x6C
    uint8_t  flags_secondary;   // +0x6D
    // ... gap ...
    Entity*  pCurrentTarget;    // +0x110
    uint8_t  flags_behavior;    // +0x11C
    // ...
} Entity;

// Flags conhecidas (inferência)
#define FLAG_BEHAVIOR_CHECK_TARGET   0x20 // +0x11C bit 5
#define FLAG_SECONDARY_SPECIAL       0x08 // +0x6D bit 3
#define FLAG_MAIN_CONDITION_MASK     0x300 // +0x6C bits 8,9

bool Entity_CheckTargetChange(Entity* pEnt)
{
    bool bResult = true;
    Entity* pOriginalEnt = pEnt;

    // 1. Avaliação de Condições de Entrada (Guarda)
    // Se NÃO está em "Modo Verificar Alvo" (0x11C & 0x20 == 0)
    if ((pEnt->flags_behavior & FLAG_BEHAVIOR_CHECK_TARGET) == 0) {
        // Se NÃO tem flag secundária especial (0x6D & 0x08 == 0) -> Permanece TRUE (bResult=1)
        // Se TEM flag secundária especial -> bResult = FALSE
        if ((pEnt->flags_secondary & FLAG_SECONDARY_SPECIAL) != 0) {
            bResult = false;
        }
    }
    // Se ESTÁ em "Modo Verificar Alvo" (0x11C & 0x20 != 0)
    else {
        // Se flags principais NÃO satisfazem máscara completa (0x300) -> Permanece TRUE
        // Se flags principais SÃO exatamente 0x300 -> bResult = FALSE
        if ((pEnt->flags_main & FLAG_MAIN_CONDITION_MASK) == FLAG_MAIN_CONDITION_MASK) {
            bResult = false;
        }
    }

    // 2. Atualização Estrutural Obrigatória (Spatial Partition / Linked List)
    // Atualiza posição da entidade na estrutura de dados global (grid/setor/lista)
    // Arg3=4 sugere tamanho de ponteiro (next/prev)
    Entity_UpdateSpatialLink(pEnt, &pEnt, sizeof(Entity*));

    // 3. Lógica de Decisão Final
    if (bResult) {
        // Realiza busca/raycast/query para encontrar alvo potencial
        Entity* pFoundTarget = Entity_FindTargetOrQuery(&pEnt);
        
        // Retorna TRUE se o alvo encontrado FOR DIFERENTE do alvo atual (0x110)
        // Indica: "Houve mudança de alvo / Novo alvo detectado"
        return (pFoundTarget != pOriginalEnt->pCurrentTarget);
    }
    else {
        // Condição de guarda falhou: Não verifica, retorna "Sem mudança / Falha"
        return false;
    }
}
```

---

## 7. Observações Finais (Inferências)

1.  **Dupla Personalidade da Função:** A função parece servir a dois propósitos baseados no bit `0x20` em `+0x11C`:
    *   **Modo Normal (Bit 0):** Verifica se uma flag secundária (`0x6D & 8`) *impede* a verificação de alvo.
    *   **Modo Especial (Bit 1):** Verifica se condições físicas/estado (`0x6C & 0x300`) *permitem* a verificação de alvo (inverte a lógica: precisa ter as flags para *bloquear* a busca).
2.  **Side Effect:** `FUN_100bd3de` é chamada **sempre**, sugerindo que esta função é chamada a cada frame/tick para manter a entidade registrada corretamente no sistema de broad-phase (quadtree/grid).
3.  **Semântica do Retorno:** Retornar `true` quando `pFoundTarget != pCurrentTarget` sugere que o chamador usa isso para disparar lógica de "Novo Alvo Adquirido" ou "Alvo Perdido".
4.  **`FUN_100bf8db`:** Recebe `&param_1` (ponteiro para o ponteiro da entidade). Em Blitz3D/BBB, isso é padrão para funções que podem **substituir a entidade atual** (ex: `GetNearestEntity` que retorna a entidade encontrada e atualiza o argumento para apontar para ela) ou para passar a entidade "self" para uma rotina de colisão/raycast que ignora o self.