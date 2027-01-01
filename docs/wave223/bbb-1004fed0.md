# Relatório de Análise: `FUN_1004fed0`

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1004FED0` |
| **Convenção** | `__fastcall` (parâmetro `param_1` em `ECX`) |
| **Retorno** | `float10` (valor de ponto flutuante de 80 bits no topo da pilha FPU / `ST(0)`) |
| **Nome Sugerido** | `Entity_GetFloatProperty_0x278` (inferência) |
| **Parâmetro** | `int entity_ptr` (ponteiro para estrutura de entidade/objeto) |

---

## 2. Passo a Passo
1.  **Chama `FUN_1004fdf0`**: Executa uma rotina auxiliar (possivelmente atualização de estado, validação ou lazy initialization) sem passar argumentos explícitos além do contexto de registradores/flags.
2.  **Acessa Offset `0x278`**: Lê um valor `float` (32 bits) localizado no offset `0x278` da estrutura apontada por `param_1`.
3.  **Converte e Retorna**: Estende o `float` de 32 bits para `float10` (80 bits, precisão estendida x87) e deixa o resultado no registrador `ST(0)` da FPU para o chamador.

---

## 3. Globais, Estruturas e Offsets
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x278` | `float` | Campo de dado flutuante na estrutura da entidade. Propósito exato desconhecido (ex: escala, tempo, parâmetro de física, alpha, etc.). |

> **Nota:** O offset `0x278` (632 decimal) sugere uma estrutura de entidade grande, típica de engines Blitz3D que agregam malha, física, scripts e estado de jogo em um único bloco.

---

## 4. Chamadas Importantes
| Endereço | Nome | Observação |
| :--- | :--- | :--- |
| `0x1004FDF0` | `FUN_1004fdf0` | Rotina chamada no prólogo. Não recebe parâmetros visíveis na assinatura `__fastcall` (pode usar globais ou registradores preservados). Efeito colateral desconhecido. |

---

## 5. Pseudocódigo Limpo

```c
// Inferência: Retorna propriedade float da entidade no offset 0x278 após processamento prévio.
long double __fastcall Entity_GetFloatProperty_0x278(Entity* entity)
{
    // Chama rotina de manutenção/atualização (inferência: pode validar ponteiro ou atualizar cache)
    FUN_1004fdf0(); 

    // Lê float (32 bits) do offset 0x278 e promove para long double (80 bits x87) no retorno
    return (long double)entity->field_278; 
}
```

---

## 6. Observações Finais
*   A função é um **getter** trivial com um *side-effect* prévio (`FUN_1004fdf0`).
*   O uso de `float10` (`long double` no x87) é padrão do compilador Blitz3D (BBB3D) para retorno de `float` em registradores FPU.
*   **Risco:** Se `FUN_1004fdf0` modificar o estado da entidade ou depender de estado global, a ordem de chamada importa.