## Relatório de Análise: `FUN_100fa37a`

### 1. Nome Provável
`Entity_CallMethodIfValid` ou `Safe_CallEntityFunction` (inferência)

### 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Identificador/handle da entidade (provavelmente `TEntity*` ou índice). Valor `-1` indica nulo/inválido. |
| `param_2` | `undefined4` | Argumento genérico passado para a função alvo (pode ser `float`, `int`, ponteiro ou `TEntity*`). |

### 3. Passo a Passo
1.  **Verificação de Validade**: Testa se `param_1` é diferente de `-1` (sentinela de entidade nula/inválida comum no Blitz3D).
2.  **Chamada Condicional**: Se válido, encaminha `param_1` e `param_2` para `FUN_1009b225`.
3.  **Retorno**: Retorna `void` (nenhum valor de retorno observado).

### 4. Globais / Estruturas (Offsets)
*Nenhum acesso a variáveis globais ou desreferenciação de estrutura (offsets) identificado diretamente nesta função.* A lógica de acesso a campos da entidade provavelmente ocorre dentro de `FUN_1009b225`.

### 5. Chamadas Importantes
| Endereço | Nome Original | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x1009b225` | `FUN_1009b225` | `Entity_ExecuteMethod` / `Entity_Update` | Função principal que processa a entidade. Recebe o handle e o argumento extra. |

### 6. Pseudocódigo Limpo

```c
// Wrapper de segurança para chamar método em entidade
void Entity_CallMethodIfValid(int entityHandle, void* arg)
{
    // -1 costuma ser o valor de "null entity" no runtime Blitz3D (inferência)
    if (entityHandle != -1) 
    {
        Entity_ExecuteMethod(entityHandle, arg);
    }
}
```

---

**Observações:**
*   A convenção de chamada `__cdecl` (padrão Ghidra x86) é assumida.
*   `undefined4` sugere um argumento de 32 bits (ponteiro, int ou float) passado via pilha/registrador.
*   `FUN_1009b225` é o worker real; esta função atua apenas como *guard clause*.