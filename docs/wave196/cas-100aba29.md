## Relatório de Análise: `FUN_100aba29`

### 1. Informações Gerais
*   **Endereço:** `0x100aba29`
*   **Convenção de Chamada:** `__cdecl` (padrão Ghidra x86, argumento em `param_1`/stack)
*   **Tipo de Retorno:** `undefined4` (32 bits, provavelmente ponteiro ou handle)

### 2. Nome Provável
*   **`Entity_GetField8`** ou **`GetEntityDataAtOffset8`** (inferência)
*   **Raciocínio:** A função recebe um ponteiro (`param_1`), valida se não é nulo, chama uma função auxiliar (`FUN_100abbd0`) que provavelmente resolve um ponteiro base de estrutura (vtable ou struct de entidade) e retorna o valor no offset `+8` dessa estrutura resolvida.

### 3. Parâmetros
| Nome (Ghidra) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` (ponteiro) | Ponteiro para um objeto/entidade do jogo (provavelmente `BBEntity*` ou similar). |

### 4. Passo a Passo
1.  Inicializa o registrador de retorno (`uVar1`) com `0` (NULL/False).
2.  Verifica se `param_1` é diferente de `0` (ponteiro válido).
3.  Se válido, chama **`FUN_100abbd0(param_1)`**.
    *   Esta função auxiliar provavelmente realiza um *lookup* ou ajuste de ponteiro (ex: segue vtable, pega struct interna, ou valida tipo).
4.  Armazena o resultado de `FUN_100abbd0` em `iVar2` (ponteiro base da estrutura alvo).
5.  Realiza leitura indireta (dereference) no endereço `iVar2 + 0x8` (offset 8 bytes da estrutura base).
6.  Atribui o valor lido (32 bits) a `uVar1`.
7.  Retorna `uVar1`.

### 5. Globais, Estruturas e Offsets
*   **Estrutura Alvo (Resolvida via `FUN_100abbd0`):** Desconhecida (opaca).
*   **Offset Acessado:** `+0x8` (8 bytes do início da estrutura resolvida).
*   **Tamanho do Campo:** 4 bytes (`undefined4` / `int` / `float` / ponteiro).
*   **Globais Acessadas:** Nenhuma diretamente visível (apenas via `FUN_100abbd0`).

### 6. Chamadas Importantes
| Endereço | Nome (Ghidra) | Descrição Provável |
| :--- | :--- | :--- |
| `0x100abbd0` | `FUN_100abbd0` | Função auxiliar de resolução de ponteiro/estrutura. Recebe `param_1`, retorna ponteiro base para acesso a campos. |

### 7. Pseudocódigo Limpo

```c
// Inferência: Retorna o campo no offset +8 da estrutura interna da entidade.
// Inferência: FUN_100abbd0 resolve o ponteiro da entidade para a struct de dados real.
undefined4 Entity_GetField8(int pEntity)
{
    undefined4 result = 0; // Default: NULL / 0

    if (pEntity != 0)
    {
        // Resolve ponteiro base da estrutura de dados (pode seguir vtable ou checar tipo)
        int pStruct = FUN_100abbd0(pEntity);
        
        // Lê o campo no offset 0x8 (8 bytes)
        result = *(undefined4 *)(pStruct + 8);
    }

    return result;
}
```