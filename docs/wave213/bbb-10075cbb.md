# Relatório de Análise: `FUN_10075cbb`

## 1. Informações Gerais
*   **Endereço:** `0x10075CBB`
*   **Convenção de Chamada:** `__cdecl` (padrão x86 32-bit, parâmetros na pilha, retorno em `EAX`)
*   **Nome Provável:** `SetRenderStateBits` / `UpdateRenderFlags` / `ModifyGlobalRenderFlags` (inferência)
*   **Tipo de Retorno:** `uint` (valor resultante das flags após modificação)

## 2. Parâmetros
| Registrador/Pilha | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `[ESP+4]` | `newBits` | `uint` | Máscara de bits com os **novos valores** desejados para as flags alvo. |
| `[ESP+8]` | `mask` | `uint` | Máscara de bits indicando **quais flags** devem ser alteradas (bits em 1 = modificar). |

## 3. Análise Passo a Passo
1.  **Leitura do Estado Atual:** Chama `FUN_10075d06` (provavelmente `GetRenderState` ou `GetGlobalFlags`) para obter o valor atual de 32 bits das flags globais de renderização/estado.
2.  **Cálculo da Máscara Inversa:** Calcula `~param_2` (NOT bit a bit na máscara). Isso isola os bits que **não** devem ser alterados.
3.  **Preservação dos Bits Inalterados:** Aplica `uVar1 & ~mask`. Mantém o estado original de todos os bits fora da máscara.
4.  **Preparação dos Novos Bits:** Calcula `param_1 & mask`. Isola apenas os bits relevantes do parâmetro `newBits` (garante que bits fora da máscara sejam zero).
5.  **Composição do Novo Estado:** Combina os dois resultados via `OR` bit a bit: `(old & ~mask) | (new & mask)`. Resultado: bits da máscara assumem valor de `newBits`; demais bits mantêm valor original.
6.  **Escrita do Novo Estado:** Chama `FUN_10075d98` (provavelmente `SetRenderState` ou `SetGlobalFlags`) passando o valor composto.
7.  **Retorno:** Retorna o novo valor composto em `EAX`.

## 4. Globais, Estruturas e Offsets
*   **Nenhum acesso direto a globais/estruturas identificado no corpo da função.**
*   O estado global é acessado indiretamente via `FUN_10075d06` (leitura) e `FUN_10075d98` (escrita).
*   **Offsets:** Não aplicável (não há desreferenciamento de ponteiros com offset visível).

## 5. Chamadas Importantes (Import Calls / Subrotinas)
| Endereço | Nome Original | Nome Provável / Função | Convenção | Observações |
| :--- | :--- | :--- | :--- | :--- |
| `0x10075D06` | `FUN_10075d06` | `GetGlobalRenderState` / `GetFlags` | `__cdecl` | Retorna `uint` em `EAX`. Sem parâmetros. |
| `0x10075D98` | `FUN_10075d98` | `SetGlobalRenderState` / `SetFlags` | `__cdecl` | Recebe `uint` novo estado na pilha (`[ESP+4]`). Retorno `void` (provavelmente). |

## 6. Pseudocódigo Limpo (C)

```c
/**
 * Modifica seletivamente bits de um estado global de flags (ex: render states).
 * Operação atômica de Read-Modify-Write via funções acessoras.
 *
 * @param newBits Novos valores para os bits alvo (apenas bits onde mask=1 são considerados).
 * @param mask    Máscara definindo quais bits devem ser alterados (1 = alterar, 0 = preservar).
 * @return        O valor resultante do estado global após a modificação.
 */
uint SetRenderStateBits(uint newBits, uint mask)
{
    // 1. Lê o estado global atual (inferência: variável global ou estado do device)
    uint currentState = GetGlobalRenderState(); // FUN_10075d06()

    // 2. Calcula novo estado: preserva bits fora da máscara, aplica newBits dentro da máscara
    //    (~mask) isola bits a preservar; (mask) isola bits a atualizar.
    uint nextState = (currentState & ~mask) | (newBits & mask);

    // 3. Escreve o novo estado global
    SetGlobalRenderState(nextState); // FUN_10075d98(nextState)

    // 4. Retorna o estado resultante
    return nextState;
}
```

## 7. Observações Finais
*   **Padrão Clássico:** Implementação padrão de "Bitwise Read-Modify-Write" para flags de configuração/renderização.
*   **Thread Safety:** Não há indicação de locks/atomicidade na função; assume-se contexto single-threaded ou gerenciamento externo (típico de engines Blitz3D single-threaded).
*   **Uso Típico (inferência):**
    *   Habilitar flag: `SetRenderStateBits(FLAG_ZBUFFER, FLAG_ZBUFFER);`
    *   Desabilitar flag: `SetRenderStateBits(0, FLAG_ZBUFFER);`
    *   Toggle: `SetRenderStateBits(~GetGlobalRenderState() & FLAG_WIREFRAME, FLAG_WIREFRAME);`