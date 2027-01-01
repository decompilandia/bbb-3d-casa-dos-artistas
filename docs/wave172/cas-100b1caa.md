# Relatório de Análise: `FUN_100b1caa`

## 1. Nome Provável
`GetEntityRenderFlags` ou `GetMeshRenderData` (inferência)
*Baseado na verificação de flags de renderização (bit 3 / `0x8`) e retorno de ponteiro de dados (`param_2 + 0x10`) e um valor `ushort` (`param_2 + 0x14`).*

---

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` | `context` / `unused` | Verificado se não nulo, mas não utilizado no corpo da função (inferência: contexto de dispositivo/engine). |
| `param_2` | `int` | `pEntity` / `pMesh` | Ponteiro para estrutura de entidade/malha. Acessado nos offsets `+8`, `+0x10`, `+0x14`. |
| `param_3` | `undefined4 *` | `out_pData` | **Saída**: Recebe o valor de `*(pEntity + 0x10)` (provavelmente ponteiro para vertex buffer, material ou submesh). |
| `param_4` | `uint *` | `out_flags` / `out_count` | **Saída**: Recebe o valor de `*(ushort *)(pEntity + 0x14)` estendido para 32 bits (provavelmente contagem de índices, flags de submesh ou ID de material). |

---

## 3. Passo a Passo
1.  **Validação de Ponteiros**: Verifica se `param_1`, `param_2` e `param_3` são diferentes de `NULL`.
2.  **Verificação de Flag de Renderização**: Testa se o bit `0x8` (bit 3) está ativo em `*(byte *)(param_2 + 8)`.
    *   *Significado provável*: Entidade visível, renderizável, ou possui geometria válida para submissão (inferência).
3.  **Extração de Dados (Sucesso)**:
    *   Escreve `*(undefined4 *)(param_2 + 0x10)` em `*param_3`.
    *   Escreve `(uint)*(ushort *)(param_2 + 0x14)` em `*param_4`.
    *   Retorna `8` (provavelmente tamanho da estrutura preenchida, código de sucesso específico, ou contagem de elementos escritos).
4.  **Falha**: Retorna `0` se qualquer validação falhar.

---

## 4. Globais / Estruturas (Offsets)
**Estrutura Inferida: `Entity` / `Mesh` / `Renderable` (base `param_2`)**

| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x08` | `byte` | **Flags de Status/Render**. Bit `0x8` (3) verificado. |
| `+0x10` | `void *` / `uint32` | **Ponteiro de Dados Primários** (ex: Vertex Buffer, Material, SubMesh Head). Copiado para `param_3`. |
| `+0x14` | `ushort` | **Dado Secundário** (ex: Index Count, SubMesh ID, Material ID, Flag bits). Copiado para `param_4` (zero-extended). |

*Nenhuma variável global acessada diretamente.*

---

## 5. Chamadas Importantes
*Nenhuma chamada de função externa (`CALL`) identificada no corpo da função.*  
Acesso direto à memória (loads/stores) apenas.

---

## 6. Pseudocódigo Limpo

```c
// Retorna 8 se bem-sucedido, 0 caso contrário (inferência: tamanho da struct de saída ou código de erro)
int GetEntityRenderData(int context, Entity *pEntity, void **out_pData, uint32_t *out_u16Value)
{
    // Validação básica de ponteiros
    if (context == 0 || pEntity == 0 || out_pData == 0) {
        return 0;
    }

    // Verifica flag de renderização no byte de flags (offset 0x8)
    // Bit 0x8 (3): "Renderable" / "Visible" / "HasGeometry" (inferência)
    if ((pEntity->flags_0x8 & 0x8) == 0) {
        return 0;
    }

    // Sucesso: Preenche saídas
    *out_pData      = pEntity->pPrimaryData_0x10; // Offset 0x10: Ponteiro (VertexBuffer, Material, etc)
    *out_u16Value   = (uint32_t)pEntity->u16Secondary_0x14; // Offset 0x14: ushort (Count, ID, Flags)

    return 8; // Código de sucesso / Tamanho escrito (inferência)
}

// Definição da estrutura inferida (inferência)
struct Entity {
    // ... campos 0x0 a 0x7 ...
    uint8_t  flags_0x8;       // Offset 0x8
    // ... padding 0x9 a 0xF ...
    void    *pPrimaryData_0x10; // Offset 0x10
    uint16_t u16Secondary_0x14; // Offset 0x14
    // ...
};
```