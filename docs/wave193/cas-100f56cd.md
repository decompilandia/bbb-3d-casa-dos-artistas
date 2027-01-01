# Relatório de Análise: `FUN_100f56cd`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100F56CD`
*   **Nome Provável:** `GetEntityChildIndex` ou `GetChildHandleByIndex` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB3D)
*   **Retorno:** `int` (Identificador/Handle da entidade filha ou índice bruto, `-1` se falha/índice inválido)

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Ponteiro para a estrutura da entidade pai (`TEntity*` ou `BBEntity*`) (inferência). |
| `param_2` | `undefined4` (`int`) | Índice da filha a ser recuperada (base 0) (inferência). |

## 3. Análise Passo a Passo
1.  **Chamada Interna:** Chama `FUN_100f56eb` passando `param_1` (entidade pai) e `param_2` (índice desejado).
    *   *Hipótese:* `FUN_100f56eb` valida o índice contra a contagem de filhos e retorna o índice validado (ou offset interno), ou `-1` se fora dos limites.
2.  **Verificação de Sucesso:** Testa se o retorno (`iVar1`) é maior ou igual a 0 (`-1 < iVar1`).
3.  **Acesso à Memória (Sucesso):**
    *   Lê o ponteiro para a **tabela de filhos** em `param_1 + 0x14` (Offset `0x14`).
    *   Calcula o endereço do elemento: `TabelaFilhos + iVar1 * 2` (tamanho do elemento = 2 bytes = `short`/`uint16_t`).
    *   Lê o valor `short` (16 bits) nesse endereço e estende para `int` (32 bits) com sinal.
4.  **Retorno:** Retorna o valor lido (handle/ID da filha) ou o código de erro `-1` (propagado da validação).

## 4. Globais, Estruturas e Offsets
### Estrutura da Entidade Pai (Offset base: `param_1`)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x14` | `short*` / `uint16_t*` | **Ponteiro para array de handles/índices das filhas** (Child List Array). Cada entrada ocupa 2 bytes. |

*Nota: O uso de `short` (16 bits) para handles de entidade é característico do motor Blitz3D (limite de 65535 entidades simultâneas).*

## 5. Chamadas Importantes
| Endereço | Nome Original | Nome Provável | Propósito |
| :--- | :--- | :--- | :--- |
| `0x100F56EB` | `FUN_100f56eb` | `ValidateChildIndex` / `GetChildInternalIndex` | Valida `param_2` contra a contagem de filhos da entidade `param_1`. Retorna índice interno válido ou `-1`. |

## 6. Pseudocódigo Limpo (C)

```c
// Retorna o handle (short) da filha no índice 'index', ou -1 se inválido.
int GetEntityChildHandle(int entityPtr, int index)
{
    // 1. Valida índice e obtém índice interno na tabela (pode reordenar/filtrar slots vazios)
    int validatedIndex = ValidateChildIndex(entityPtr, index); // FUN_100f56eb
    
    if (validatedIndex >= 0)
    {
        // 2. Acessa a tabela de filhos (array de shorts/uint16_t) no offset 0x14
        short* childTable = *(short**)(entityPtr + 0x14);
        
        // 3. Retorna o handle da filha (sign-extended para int)
        return (int)childTable[validatedIndex];
    }
    
    // 4. Índice inválido (fora dos limites ou sem filhos)
    return -1;
}
```