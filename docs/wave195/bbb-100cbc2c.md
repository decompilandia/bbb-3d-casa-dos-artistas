# Relatório de Análise: `FUN_100cbc2c`

## 1. Informações Gerais
*   **Endereço:** `0x100CBC2C`
*   **Convenção de Chamada:** `__cdecl` (inferência padrão x86)
*   **Nome Provável:** `ProcessNextValidEntity` / `FindNextValidItem` / `SkipInvalidEntries` (inferência)
*   **Retorno:** `undefined4` (provavelmente ponteiro `void*` ou handle `int` para a entidade/objeto válido encontrado)

## 2. Assinatura e Parâmetros
```c
undefined4 FUN_100cbc2c(int *param_1, undefined4 param_2);
```

| Parâmetro | Tipo | Nome Sugerido | Descrição (Inferência) |
| :--- | :--- | :--- | :--- |
| `param_1` | `int *` | `pIndex` / `pCounter` | Ponteiro para um contador/índice (provavelmente índice de array, slot de entidade ou ID de pool) que é **incrementado a cada iteração**. |
| `param_2` | `undefined4` | `context` / `listPtr` / `manager` | Contexto passado para as funções internas (provavelmente ponteiro para lista global, gerenciador de entidades ou estado do jogo). |

## 3. Análise Passo a Passo
A função implementa um **loop de busca linear** que itera sobre uma sequência (array, lista ligada ou pool) até encontrar um item "válido".

1.  **Incremento do Índice:** O valor apontado por `param_1` é incrementado (`*param_1 = *param_1 + 1`). Isso sugere que o chamador inicializa o índice *antes* da primeira chamada (ex: `-1` para começar no `0`, ou `0` para começar no `1`).
2.  **Recuperação do Item:** Chama `FUN_100cbbfb(param_2)` passando o contexto.
    *   *Hipótese:* Esta função usa o índice global/atual (modificado no passo 1 ou estado interno) para retornar um handle/ponteiro para o item candidato (`uVar1`).
3.  **Validação:** Chama `FUN_10076743(uVar1)` com o item candidato.
    *   Retorna `int` (`iVar2`).
    *   Se `iVar2 != 0` (Verdadeiro/Sucesso): O item é considerado **válido**. O loop termina.
    *   Se `iVar2 == 0` (Falso/Falha): O item é **inválido** (nulo, morto, inativo, tipo errado). O loop repete (incrementa índice novamente).
4.  **Retorno:** Retorna o handle/ponteiro do primeiro item válido encontrado (`uVar1`).

## 4. Globais, Estruturas e Offsets
*Nenhum acesso direto a globais ou offsets de estrutura identificado no corpo desta função.* O estado é mantido via parâmetros (`param_1` para índice, `param_2` para contexto).

## 5. Chamadas Importantes (Callees)

| Endereço | Nome (Ghidra) | Assinatura Inferida | Papel no Fluxo |
| :--- | :--- | :--- | :--- |
| `0x100CBBFB` | `FUN_100cbbfb` | `undefined4 GetEntityByIndex(undefined4 context)` | **Getter:** Recupera a entidade/item correspondente ao índice atual (implícito ou via `context`). |
| `0x10076743` | `FUN_10076743` | `int IsEntityValid(undefined4 entityHandle)` | **Predicado/Validador:** Verifica se a entidade existe, está ativa, viva, ou passa num filtro específico. Retorna `!= 0` se válido. |

## 6. Pseudocódigo Limpo (Reconstruído)

```c
/**
 * Itera sobre uma coleção (via índice externo) até encontrar uma entidade válida.
 * 
 * @param pIndex       Ponteiro para o índice atual (será incrementado).
 * @param pContext     Contexto da lista/gerenciador (passado para getter/validator).
 * @return             Handle/ponteiro da primeira entidade válida encontrada.
 */
void* FindNextValidEntity(int* pIndex, void* pContext)
{
    void* pCandidate = NULL;
    int   isValid    = 0;

    // Loop do-while: garante pelo menos uma iteração (avança para o próximo slot)
    do
    {
        // 1. Avança para o próximo índice/candidato
        (*pIndex)++;

        // 2. Tenta obter a entidade no índice atual (inferência: FUN_100cbbfb usa índice global ou *pIndex)
        pCandidate = GetEntityByIndex(pContext); // FUN_100cbbfb

        // 3. Verifica validade (vivo, ativo, tipo correto, etc.)
        isValid = IsEntityValid(pCandidate);     // FUN_10076743

    } while (isValid == 0); // Repete enquanto inválido (0)

    return pCandidate;
}
```

## 7. Observações e Inferências Adicionais
*   **Padrão de Iteração Externa:** O controle do índice (`param_1`) é externo. Isso permite que o chamador pause a iteração, salve o estado (`*pIndex`) e retome depois, ou itere sobre múltiplas listas simultaneamente.
*   **Risco de Loop Infinito:** Se `FUN_100cbbfb` retornar inválido indefinidamente (fim da lista não checado ou lista vazia), a função travará. Provavelmente `FUN_100cbbfb` retorna `NULL`/sentinela no fim da lista e `FUN_10076743` trata `NULL` como inválido (0), mas não há checagem de fim de lista explícita aqui.
*   **Contexto `param_2`:** Como não é modificado, é apenas lido pelas funções chamadas. Provavelmente aponta para a `EntityList` global ou struct `GameState`.
*   **Nomes das Funções Internas (Inferência):**
    *   `FUN_100cbbfb` -> `GetEntityAtIndex` / `FetchNextEntity`
    *   `FUN_10076743` -> `Entity_IsValid` / `Entity_Exists` / `FilterCallback`