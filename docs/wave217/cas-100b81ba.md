## Relatório de Análise: `FUN_100b81ba`

### 1. Nome Provável
`EntitySetAlpha` ou `SetEntityAlpha` (inferência)
*Razão: A função atua como *wrapper* para `FUN_100b80d0` passando a constante `0xF` (15 decimal). No motor Blitz3D, o comando `EntityAlpha` corresponde internamente ao comando de entidade `15` (CMD_ENTITY_ALPHA).*

---

### 2. Parâmetros
| Ordem | Nome Original | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| 1 | `param_1` | `Entity*` / `int` | Ponteiro ou handle da entidade alvo. |
| 2 | `param_2` | `float` / `int` | Valor alpha (geralmente 0.0 a 1.0 ou 0 a 255). |
| 3 | `param_3` | `int` / `bool` | Flag adicional (geralmente *recursive* / *global* para hierarquia). |

> **Nota:** A convenção de chamada Blitz3D (BBB3D) costuma passar `float` em registradores de ponto flutuante ou pilha como `undefined4` (32 bits raw).

---

### 3. Passo a Passo
1.  Recebe os 3 parâmetros de entrada (`entity`, `alpha`, `flag`).
2.  Chama a função interna de dispatch de comandos de entidade `FUN_100b80d0` passando:
    *   `param_1` (Entidade)
    *   `0xF` (Constante `15` = Comando `EntityAlpha`)
    *   `param_2` (Valor Alpha)
    *   `param_3` (Flag recursiva/global)
3.  Retorna ao chamador (sem valor de retorno).

---

### 4. Globais / Estruturas (Offsets)
*Nenhum acesso direto a globais ou estruturas identificado neste trecho. A lógica de acesso à estrutura da entidade (`TEntity`, `TMesh`, etc.) ocorre dentro de `FUN_100b80d0`.*

---

### 5. Chamadas Importantes
| Endereço | Nome / Assinatura | Descrição |
| :--- | :--- | :--- |
| `0x100b80d0` | `FUN_100b80d0(entity, cmd_id, arg1, arg2)` | Dispatcher central de comandos de entidade (provavelmente `bbEntityCommand` ou similar). Processa o comando `15` (Alpha). |

---

### 6. Pseudocódigo Limpo

```c
// Wrapper para o comando EntityAlpha (CmdID = 15)
// Define a transparência de uma entidade.
void EntitySetAlpha(Entity* entity, float alpha, int recursiveFlag)
{
    // Chama o dispatcher interno de comandos de entidade
    // CMD_ENTITY_ALPHA = 0xF (15)
    EntityCommandDispatch(entity, 15, alpha, recursiveFlag);
    
    return;
}
```

---

### 7. Observações Finais
*   Esta função é um *thin wrapper* (camada fina) típica da API Blitz3D para expor comandos específicos (`EntityAlpha`) via uma tabela de dispatch genérica (`FUN_100b80d0`).
*   A validação de ponteiro nulo, clamping do alpha (0.0-1.0) e aplicação efetiva no material/mesh ocorrem em `FUN_100b80d0` ou funções por ele chamadas. (inferência)