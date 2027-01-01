# Relatório de Análise: `FUN_100b2cb2`

## 1. Informações Gerais
*   **Endereço:** `0x100b2cb2`
*   **Convenção de Chamada:** `__cdecl` (padrão x86 32-bit)
*   **Nome Provável:** `Entity_InitVertexColors` ou `Mesh_SetVertexColorBuffer` (inferência)
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Registro/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pEntity` / `pMesh` | `int *` | Ponteiro para estrutura de objeto/entidade (provavelmente `BBEntity` ou `TMesh`). |
| `param_2` | `colorSource` / `pColorData` | `int` | Ponteiro para dados de cor (ARGB) ou `0` para inicialização padrão. |
| `param_3` | `vertexCount` / `colorCount` | `byte` | Número de vértices/cores a serem processados. |

## 3. Estruturas e Offsets (Inferidos do Uso)
Acesso via `*param_1` (desreferência do ponteiro base), sugerindo que `param_1` é um ponteiro para um ponteiro (handle) ou que o primeiro campo da estrutura é um ponteiro para dados internos (`pInternalData`).

| Offset (Hex) | Offset (Dec) | Tipo | Nome Provável | Uso Observado |
| :--- | :--- | :--- | :--- | :--- |
| `+0x00` | 0 | `int *` | `pInternalData` / `vtable` | Base para todos os acessos (`*param_1 + offset`). |
| `+0x0c` | 12 | `int` / `bool` | `vertexColorsAllocated` / `hasVertexColors` | Setado como `1` (true) na inicialização. |
| `+0x10` | 16 | `byte` | `vertexColorCount` / `numVertexColors` | Armazena `param_3` (contagem). |
| `+0x11` | 17 | `byte[]` / `DWORD[]` | `vertexColorBuffer` / `pVertexColors` | Buffer de dados de cor (tamanho = `param_3` * 4 bytes assumido, mas `memset` usa `param_3` bytes). **Nota:** `memset` escreve `param_3` bytes a partir daqui. |

> **Observação Crítica (Inferência):** O uso de `memset` com tamanho `param_3` (byte) no offset `0x11` sugere que o buffer pode ser um array de `BYTE` (ex: índices de paleta) ou que `param_3` representa tamanho em bytes, não contagem de vértices. No entanto, o armazenamento em `+0x10` como `byte` sugere contagem. Se forem cores ARGB (4 bytes), o `memset` estaria subescrevendo apenas o primeiro byte de cada cor. Assumo que `param_3` é contagem de vértices e o buffer é `DWORD*` (inferência), mas o `memset` trata como bytes.

## 4. Chamadas Importantes
| Endereço | Nome Provável | Descrição |
| :--- | :--- | :--- |
| `FUN_100b2d3c` | `Entity_GetType` / `Mesh_GetType` | Verifica tipo do objeto. Retorna `8` para tipo válido (provavelmente `MESH` ou `VERTEX_BUFFER`). |
| `_memset` | `memset` | CRT: Preenche buffer com `0xFF` (branco/opaco ou valor sentinela -1). |
| `FUN_10076400` | `Mem_Copy` / `Buffer_CopyColors` | Copia dados de cor de `param_2` para o buffer interno (`+0x11`). |

## 5. Lógica Passo a Passo
1.  **Validação de Ponteiro:** Verifica se `param_1` não é nulo.
2.  **Verificação de Tipo:** Chama `FUN_100b2d3c(param_1)` para obter o tipo da entidade.
3.  **Branch Tipo Válido (Tipo == 8):**
    *   Seta flag `+0x0c` = 1 (indica que buffer de cores de vértice está ativo/alocado).
    *   Armazena contagem `param_3` em `+0x10`.
    *   **Se `param_2 == 0` (Inicialização Padrão):**
        *   Preenche buffer de cores (`+0x11`) com `0xFF` (tamanho `param_3` bytes).
    *   **Senão (Cópia de Dados Externos):**
        *   Chama `FUN_10076400(dest=+0x11, src=param_2)` para copiar dados de cor.
4.  **Branch Tipo Inválido / Nulo:**
    *   Zera a contagem de cores `+0x10` = 0 (desativa cores de vértice).
5.  Retorno.

## 6. Pseudocódigo Limpo (C Style)

```c
// Inferência: Estrutura interna apontada pelo primeiro DWORD da entidade
typedef struct InternalMeshData_t {
    // ... campos 0x00 a 0x0b ...
    int     vertexColorsEnabled;    // Offset 0x0C
    uint8_t vertexColorCount;       // Offset 0x10
    uint8_t vertexColorData[];      // Offset 0x11 (Flexible array / Buffer dinâmico)
} InternalMeshData;

typedef struct Entity_t {
    InternalMeshData* pInternal;    // Offset 0x00
    // ...
} Entity;

// Tipos de Entidade (Inferência)
#define ENTITY_TYPE_MESH 8

// Protótipos das chamadas externas
int  Entity_GetType(Entity* ent);           // FUN_100b2d3c
void Buffer_CopyColors(void* dst, void* src); // FUN_10076400

void Entity_InitVertexColors(Entity* pEnt, uint32_t* pColorArray, uint8_t vertexCount)
{
    // 1. Validação básica
    if (pEnt == NULL) return;

    InternalMeshData* pData = pEnt->pInternal;
    if (pData == NULL) return; // Segurança extra (inferência)

    // 2. Verifica se é um Mesh (Tipo 8)
    if (Entity_GetType(pEnt) == ENTITY_TYPE_MESH)
    {
        // 3. Ativa flag de cores de vértice
        pData->vertexColorsEnabled = 1;
        
        // 4. Define contagem
        pData->vertexColorCount = vertexCount;

        // 5. Inicializa ou Copia Buffer
        if (pColorArray == 0)
        {
            // Inicialização padrão: Preenche com 0xFF (Branco Opaco / -1 signed)
            // NOTA: Tamanho 'vertexCount' bytes. Se forem cores ARGB (4 bytes), 
            // isso inicializa apenas o canal Alpha/Blue do primeiro vértice. 
            // Assumindo buffer de bytes (paleta) ou vertexCount = tamanho em bytes.
            memset(pData->vertexColorData, 0xFF, vertexCount);
        }
        else
        {
            // Copia array de cores fornecido (ex: ARGB DWORDs)
            // FUN_10076400 provavelmente faz memcpy(pData->vertexColorData, pColorArray, vertexCount * 4)
            Buffer_CopyColors(pData->vertexColorData, pColorArray);
        }
    }
    else
    {
        // 6. Tipo inválido: Desativa cores de vértice
        pData->vertexColorCount = 0;
    }
}
```