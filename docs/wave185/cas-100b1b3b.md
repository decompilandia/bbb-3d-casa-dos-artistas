# Relatório de Análise: `FUN_100b1b3b`

## 1. Informações Gerais
*   **Endereço:** `0x100b1b3b`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BB3D)
*   **Retorno:** `unsigned int` (`undefined4`) — Código de status/flag (0 = falha, 0x20 = sucesso com flag específica).
*   **Nome Provável:** `GetEntityExtraDataPtr` / `GetEntityUserDataOffset` (inferência) — Função que valida uma entidade e retorna o ponteiro para uma área de dados extras/usuário (offset `0x5A`) se a entidade possuir a flag `0x20` no byte de flags (offset `0x8`).

## 2. Parâmetros
| Reg/Stack | Nome (Decompilado) | Tipo | Significado (Inferido) |
| :--- | :--- | :--- | :--- |
| `param_1` | `entityHandle` / `arg1` | `int` | Handle/ID da entidade (provavelmente não usado diretamente na lógica, apenas validado como non-zero). |
| `param_2` | `entityPtr` | `int` (ptr) | Ponteiro para a estrutura da entidade (`TEntity` ou similar). |
| `param_3` | `outOffsetPtr` | `int *` | Ponteiro de saída (`out parameter`) para receber o endereço calculado (`entityPtr + 0x5A`). |

## 3. Estruturas e Offsets (Inferidos da Lógica)
| Offset | Tamanho | Descrição |
| :--- | :--- | :--- |
| `+0x08` | `BYTE` | **Flags da Entidade**. Bit `0x20` (bit 5) verificado: indica que a entidade possui dados extras/usuário válidos ou está em estado específico. |
| `+0x5A` | `?` (provavelmente `int` ou `void*`) | **Início da Área de Dados Extras / User Data**. O endereço `entityPtr + 0x5A` é escrito no `out` parameter. |

> **Nota:** O tamanho da estrutura base da entidade é de pelo menos `0x5A` (90) bytes antes da área de dados extras.

## 4. Passo a Passo (Lógica Interna)
1.  **Validação de Entrada:** Verifica se `param_1` (handle), `param_2` (ponteiro entidade) e `param_3` (ponteiro saída) são **não nulos**.
2.  **Verificação de Flag:** Lê o byte em `param_2 + 0x8` (Flags). Verifica se o bit `0x20` (32 decimal) está setado (`AND 0x20 != 0`).
3.  **Sucesso:** Se todas condições verdadeiras:
    *   Calcula `targetAddr = param_2 + 0x5A`.
    *   Escreve `targetAddr` no local apontado por `param_3` (`*param_3 = targetAddr`).
    *   Retorna `0x20` (valor da flag verificada, indicando sucesso e tipo de dado).
4.  **Falha:** Se qualquer validação falhar, retorna `0`.

## 5. Chamadas Importantes / Dependências
*   **Nenhuma chamada externa (`CALL`)** identificada no corpo da função. É uma função *leaf* (folha) de acesso a memória/validação.

## 6. Pseudocódigo Limpo (C Style)

```c
// Flags conhecidas (inferência baseada no bit testado)
#define ENTITY_FLAG_HAS_EXTRA_DATA  0x20  // Bit 5 em offset +0x8

// Offset da área de dados extras relativa à base da entidade (inferência)
#define OFFSET_ENTITY_EXTRA_DATA    0x5A

/**
 * Tenta obter o ponteiro para a área de dados extras de uma entidade.
 *
 * @param entityHandle   Handle da entidade (validado apenas como non-zero).
 * @param entityPtr      Ponteiro para a estrutura da entidade (TEntity*).
 * @param outExtraDataPtr Ponteiro de saída para receber o endereço (entityPtr + 0x5A).
 *
 * @return 0x20 se sucesso (flag presente e ponteiros válidos), 0 caso contrário.
 */
unsigned int GetEntityExtraDataPtr(int entityHandle, void* entityPtr, void** outExtraDataPtr)
{
    // 1. Validação básica de ponteiros nulos
    if (entityHandle == 0 || entityPtr == NULL || outExtraDataPtr == NULL) {
        return 0;
    }

    // 2. Acesso ao byte de flags (Offset +0x8)
    //    *(byte*)(entityPtr + 8)
    unsigned char flags = *(unsigned char*)((char*)entityPtr + 0x8);

    // 3. Verifica se a flag 0x20 está ativa
    if ((flags & ENTITY_FLAG_HAS_EXTRA_DATA) == 0) {
        return 0;
    }

    // 4. Sucesso: Calcula endereço da área extra (Base + 0x5A)
    *outExtraDataPtr = (void*)((char*)entityPtr + OFFSET_ENTITY_EXTRA_DATA);

    // 5. Retorna a flag/máscara de sucesso (0x20)
    return ENTITY_FLAG_HAS_EXTRA_DATA;
}
```