# Relatório de Análise: `FUN_100ca5b2`

## 1. Informações Gerais
*   **Endereço:** `0x100ca5b2`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, parâmetros na pilha, `eax`/`edx`/`ecx` voláteis)
*   **Nome Provável:** `Entity_SetHealth` ou `Entity_ApplyHealthValue` (inferência baseada na lógica de clamp e escrita em offset de entidade)
*   **Retorno:** `void`

## 2. Parâmetros
| Registrador/Pilha | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `[esp+4]` | `int` | `entityPtr` | Ponteiro para a estrutura da entidade/objeto (this). |
| `[esp+8]` | `int` | `healthValue` | Valor inteiro bruto de vida/saúde a ser definido. |

## 3. Globais e Estruturas (Offsets)

### Globais (Endereços Absolutos)
| Endereço | Símbolo Ghidra | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x101035a8` | `_DAT_101035a8` | `float` | **Multiplicador de conversão de vida** (ex: pontos por unidade de vida). |
| `0x101035a4` | `_DAT_101035a4` | `float` | **Limite máximo de vida** (threshold) em ponto flutuante. |

### Offsets da Estrutura da Entidade (`param_1` / `entityPtr`)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x148` | `int` (32-bit) | **Vida Atual Calculada** (armazenada como inteiro após conversão `__ftol`). |
| `+0x4b8` | `float` | **Modificador/Multiplicador de Vida da Entidade** (ex: nível, vitalidade, escala). |
| `+0x5d8` | `int` | **Valor Bruto de Vida Armazenado** (o `healthValue` clampado). |

## 4. Chamadas Importantes
*   `__ftol` (Intrínseco CRT): Converte `float` (ST(0)) para `long` (inteiro assinado 32-bit) com truncamento (arredondamento para zero). Usado para converter o resultado do cálculo de vida flutuante para inteiro antes de salvar em `+0x148`.

## 5. Passo a Passo (Lógica da Função)
1.  **Validação/Clamp Mínimo:** Verifica se `healthValue` (param_2) é menor que 1. Se verdade, força `healthValue = 1`.
2.  **Armazenamento Bruto:** Salva o `healthValue` validado no offset `+0x5d8` da entidade.
3.  **Cálculo da Vida Efetiva (Float):**
    *   Converte `healthValue` para `float`.
    *   Multiplica pelo global `_DAT_101035a8` (fator global).
    *   Multiplica pelo modificador da entidade em `+0x4b8` (fator individual).
    *   Resultado em `ST(0)`: `vidaEfetivaFloat = healthValue * globalFactor * entityFactor`.
4.  **Verificação de Teto (Cap):** Compara `vidaEfetivaFloat` com o global `_DAT_101035a4` (limite máximo absoluto).
5.  **Aplicação do Teto (Condicional):**
    *   **Se** `vidaEfetivaFloat >= limiteMaximo`:
        *   Chama `__ftol()` para converter `vidaEfetivaFloat` para inteiro.
        *   Salva o resultado inteiro no offset `+0x148` (Vida Atual).
    *   **Senão:** Não atualiza `+0x148` (mantém valor anterior ou lixo/zero inicial) — *Comportamento suspeito, ver notas*.
6.  **Retorno.**

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Globals (inferidos)
float g_fHealthGlobalMultiplier = 0.0f;  // _DAT_101035a8
float g_fHealthAbsoluteCap      = 0.0f;  // _DAT_101035a4

// Entity Structure Offsets (inferidos)
#define OFF_ENTITY_CURRENT_HEALTH_INT   0x148 // int
#define OFF_ENTITY_HEALTH_MODIFIER      0x4B8 // float
#define OFF_ENTITY_RAW_HEALTH_STORED    0x5D8 // int

void Entity_SetHealth(int entityPtr, int healthValue)
{
    // 1. Clamp mínimo para 1
    if (healthValue < 1)
    {
        healthValue = 1;
    }

    // 2. Persiste o valor bruto validado
    *(int*)(entityPtr + OFF_ENTITY_RAW_HEALTH_STORED) = healthValue;

    // 3. Calcula vida efetiva em ponto flutuante
    //    vidaFloat = healthValue * GlobalMultiplier * EntityModifier
    float healthFloat = (float)healthValue * g_fHealthGlobalMultiplier * 
                        *(float*)(entityPtr + OFF_ENTITY_HEALTH_MODIFIER);

    // 4. Verifica se excede o teto absoluto global
    if (g_fHealthAbsoluteCap <= healthFloat)
    {
        // 5. Converte para inteiro (truncamento) e atualiza vida atual
        //    __ftol() arredonda para zero (ex: 99.9 -> 99)
        int finalHealth = (int)healthFloat; // __ftol()
        *(int*)(entityPtr + OFF_ENTITY_CURRENT_HEALTH_INT) = finalHealth;
    }
    // ELSE: Não atualiza OFF_ENTITY_CURRENT_HEALTH_INT (comportamento original preservado)
}
```

## 7. Observações e Inferências Críticas
*   **(Inferência) Lógica de "Else" Ausente:** A função **só atualiza a vida atual (`+0x148`) se o valor calculado for MAIOR ou IGUAL ao teto global (`_DAT_101035a4`)**. Se o valor calculado for *menor* que o teto, a vida atual não é modificada. Isso sugere que:
    1.  A função pode ser chamada apenas para *aumentar* vida (level up, power up) onde o teto é o novo máximo.
    2.  Ou `_DAT_101035a4` age como um "gatilho" de atualização, não um teto tradicional (ex: "se vida calculada atingiu o máximo permitido, trave no máximo").
    3.  Ou há bug/otimização do compilador (código morto no `else` removido).
*   **(Inferência) Tipos:** `_DAT_101035a8` e `_DAT_101035a4` são tratados como `float` (acesso via `fld`/`fmul`/`fcomp` implícito na comparação `fVar1 * ...`).
*   **(Inferência) `__ftol`:** Indica compilação MSVC antiga (Visual C++ 6.0 / .NET 2003) onde conversão float->int não era inlineada via `cvttss2si` (SSE2) ou `fistp` direto otimizado.