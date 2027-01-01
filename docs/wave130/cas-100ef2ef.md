# Relatório de Análise: `FUN_100ef2ef`

## 1. Nome Provável
`GetEntityTransform` ou `GetEntityPositionRotation` (inferência)
*   **Justificativa:** A função verifica flags de estado e copia 4 vetores/valores (offsets `0x18`, `0x1C`, `0x20`, `0x24`) para ponteiros de saída. Em engines 3D (Blitz3D), isso tipicamente corresponde a Posição (X, Y, Z) e Rotação/Scale ou uma matriz 4x4 parcial. A chamada para `FUN_100cea24` com um ponteiro em `param_1 + 0x38` sugere atualização/validação de uma matriz de transformação ou cache antes da leitura.

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `byte *` | `pEntity` | Ponteiro para estrutura de entidade/objeto (provavelmente `TEntity` ou similar). |
| `param_2` | `undefined4 *` | `pOutX` / `pOutVec1` | Ponteiro de saída para o 1º componente (offset `0x18`). |
| `param_3` | `undefined4 *` | `pOutY` / `pOutVec2` | Ponteiro de saída para o 2º componente (offset `0x1C`). |
| `param_4` | `undefined4 *` | `pOutZ` / `pOutVec3` | Ponteiro de saída para o 3º componente (offset `0x20`). |
| `param_5` | `undefined4 *` | `pOutW` / `pOutVec4` | Ponteiro de saída para o 4º componente (offset `0x24`). |
| `EAX` (implícito) | `uint` | `in_EAX` | Valor de entrada em EAX (usado apenas no caminho de falha para preservar bits altos). |

## 3. Passo a Passo
1.  **Verificação de Flags (Offset `0x0`):** Testa `(*pEntity & 5) == 0`.
    *   Bit 0 (`0x1`) e Bit 2 (`0x4`) devem estar **desligados**.
    *   Se **verdadeiro** (flags limpas): Prossegue para leitura.
    *   Se **falso** (flags setadas): Pula para retorno de erro/falha.
2.  **Atualização/Validação (Caminho Sucesso):** Chama `FUN_100cea24(*(undefined4 *)(pEntity + 0x38))`.
    *   Passa o ponteiro armazenado no offset `0x38` da entidade (provavelmente ponteiro para matriz de transformação, nó de cena ou cache).
3.  **Cópia dos Dados:** Copia 4 `undefined4` (32-bit cada) consecutivos da entidade para os ponteiros de saída:
    *   `*pOut1 = pEntity[0x18]`
    *   `*pOut2 = pEntity[0x1C]`
    *   `*pOut3 = pEntity[0x20]`
    *   `*pOut4 = pEntity[0x24]`
4.  **Retorno Sucesso:** Retorna `1` (baixo) combinado com os 24 bits altos do valor original de `EAX` (`CONCAT31((EAX >> 8), 1)`). Em C padrão, equivale a retornar `1` (sucesso booleano), mas preserva lixo de registrador nos bits altos (comum em decompilação otimizada).
5.  **Retorno Falha:** Retorna `in_EAX & 0xFFFFFF00` (baixo byte zerado, bits altos preservados). Equivale a retornar `0` (falha booleana) com lixo nos bits altos.

## 4. Globais / Estruturas (Offsets)
Estrutura inferida para `param_1` (`Entity`):

| Offset | Tamanho | Tipo | Descrição (Inferência) |
| :--- | :--- | :--- | :--- |
| `0x00` | 1 byte | `byte` | **Flags de Estado**. Bits relevantes: `0x1` e `0x4`. Se algum estiver setado, leitura bloqueada. |
| `0x18` | 4 bytes | `float`/`int` | **Componente 1** (ex: Pos X, Mat[0][0], Rot X). |
| `0x1C` | 4 bytes | `float`/`int` | **Componente 2** (ex: Pos Y, Mat[1][1], Rot Y). |
| `0x20` | 4 bytes | `float`/`int` | **Componente 3** (ex: Pos Z, Mat[2][2], Rot Z). |
| `0x24` | 4 bytes | `float`/`int` | **Componente 4** (ex: Scale W, Mat[3][3], Angle W). |
| `0x38` | 4 bytes | `void*` | **Ponteiro Interno** (ex: `TMatrix*`, `TNode*`, `BBTransform*`). Passado para `FUN_100cea24`. |

## 5. Chamadas Importantes
*   **`FUN_100cea24(void *ptr)`**: Chamada no início do caminho de sucesso.
    *   **Hipótese:** `UpdateTransformCache`, `ValidateMatrix`, `SyncEntityNode` ou `RecalculateTransform`.
    *   Garante que os dados em `0x18..0x24` estão atualizados antes da leitura.

## 6. Pseudocódigo Limpo

```c
// Tipos assumidos para clareza (inferência)
typedef struct Entity Entity;

// Retorna 1 (sucesso) ou 0 (falha) no byte baixo. Bits altos indefinidos/preservados.
bool GetEntityTransform(Entity* pEntity, float* pOut0, float* pOut1, float* pOut2, float* pOut3)
{
    // Verifica flags de bloqueio/invalidez nos bits 0 e 2 (máscara 0x5)
    if ((pEntity->flags & 0x5) == 0)
    {
        // Atualiza/Valida cache de transformação interno (offset 0x38)
        UpdateTransformCache(pEntity->pTransformData); // FUN_100cea24

        // Copia 4 componentes consecutivos (offsets 0x18, 0x1C, 0x20, 0x24)
        *pOut0 = pEntity->component[0]; // Offset 0x18
        *pOut1 = pEntity->component[1]; // Offset 0x1C
        *pOut2 = pEntity->component[2]; // Offset 0x20
        *pOut3 = pEntity->component[3]; // Offset 0x24

        return true;  // Retorna 1 (AL=1)
    }
    else
    {
        // Entidade em estado inválido (ex: marcada para deleção, invisível, transformação suja não resolvida)
        return false; // Retorna 0 (AL=0)
    }
}

// Definição de estrutura aproximada baseada nos offsets (inferência)
struct Entity {
    byte   flags;           // 0x00
    byte   pad_01[0x17];    // 0x01 - 0x17
    float  component[4];    // 0x18 - 0x27 (x, y, z, w / m11, m22, m33, m44)
    void*  pTransformData;  // 0x38
    // ...
};
```