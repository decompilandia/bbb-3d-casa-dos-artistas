# Relatório de Análise: `FUN_100ab9b5`

## 1. Informações Gerais
*   **Endereço:** `0x100ab9b5`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, parâmetros na pilha, limpeza pelo chamador).
*   **Nome Provável:** `Entity_SetTextureData` ou `Mesh_SetTextureBuffer` (inferência baseada na manipulação de ponteiro de objeto, verificação de tipo `== 8` e preenchimento de buffer de textura).
*   **Retorno:** `void`

## 2. Parâmetros
| Registrador/Pilha | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int *` | `pEntity` / `pObject` | Ponteiro para a estrutura do objeto/entidade (provavelmente um `TEntity` ou `TMesh` Blitz3D). |
| `param_2` | `int` | `pSrcData` | Ponteiro para dados de origem (buffer de textura/pixels). Se `0`, preenche com `0xFF`. |
| `param_3` | `byte` | `dataSize` / `texSize` | Tamanho dos dados a serem copiados/preenchidos (em bytes). |

## 3. Estruturas e Offsets (Inferidos do Uso)
Acesso via `*param_1` (desreferência do ponteiro base do objeto).

| Offset | Tipo | Nome Sugerido | Contexto de Uso |
| :--- | :--- | :--- | :--- |
| `+0x00` | `int *` | `pVTable` / `pTypeInfo` | Usado em `FUN_100aba3f(*param_1)` para obter ID do tipo. |
| `+0x0C` | `int` / `bool` | `flags` / `hasTextureData` | Setado como `1` (true) quando o tipo é válido (8). |
| `+0x10` | `byte` | `textureDataSize` | Armazena `param_3` (tamanho do buffer). |
| `+0x11` | `byte[]` | `textureDataBuffer` | Buffer inline (início em `+0x11`) preenchido com `memset` ou cópia. Tamanho = `param_3`. |

> **Nota:** A estrutura parece ter um cabeçalho de 17 bytes (`0x11`) antes do buffer de dados variável.

## 4. Chamadas Importantes
| Endereço | Nome Original | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100aba3f` | `FUN_100aba3f` | `int GetEntityTypeID(int *pObject)` | Retorna o ID do tipo da entidade (ex: 8 = Mesh/Texture). |
| `0x10099c40` | `FUN_10099c40` | `void CopyTextureData(void *dst, void *src)` | Copia dados de `param_2` para o buffer interno (`*param_1 + 0x11`). |
| `_memset` | `memset` | `void *memset(void *ptr, int value, size_t num)` | Preenche o buffer interno com `0xFF` se `param_2 == 0`. |

## 5. Passo a Passo (Lógica da Função)
1.  **Validação do Ponteiro:** Verifica se `param_1` (ponteiro do objeto) não é nulo. Se nulo, retorna imediatamente.
2.  **Verificação de Tipo:** Chama `FUN_100aba3f(param_1)` para obter o ID do tipo do objeto.
3.  **Branch Tipo Válido (ID == 8):**
    *   Seta flag em `*param_1 + 0x0C` = `1` (indica que dados de textura estão válidos/presentes).
    *   Armazena o tamanho (`param_3`) em `*param_1 + 0x10`.
    *   **Se `param_2 == 0` (Sem dados de origem):**
        *   Preenche o buffer interno (`*param_1 + 0x11`) com `0xFF` (bytes `0xFF`) pelo tamanho `param_3` via `memset`.
    *   **Senão (`param_2 != 0`):**
        *   Chama `FUN_10099c40(*param_1 + 0x11, param_2)` para copiar os dados da origem para o buffer interno.
    *   Retorna.
4.  **Branch Tipo Inválido (ID != 8):**
    *   Zera o campo de tamanho em `*param_1 + 0x10` = `0` (invalida/limpa o buffer de textura).
    *   Retorna.

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Estrutura inferida do objeto (TEntity/TMesh simplificado)
struct Entity {
    void*       pVTable;        // +0x00
    // ... outros campos ...
    int         textureFlags;   // +0x0C  (bool/flags)
    uint8_t     textureSize;    // +0x10  (tamanho do buffer em bytes)
    uint8_t     textureData[1]; // +0x11  (início do buffer flexível, tamanho = textureSize)
};

// 0x100aba3f: Retorna ID do tipo (ex: 8 = Mesh/Texture válida)
extern int GetEntityTypeID(Entity* ent);

// 0x10099c40: Copia dados de textura (src -> dst)
extern void CopyTextureData(void* dst, const void* src);

void Entity_SetTextureData(Entity* pEnt, const void* pSrcData, uint8_t dataSize)
{
    // 1. Valida ponteiro do objeto
    if (pEnt == NULL) {
        return;
    }

    // 2. Verifica se é tipo suportado (ID 8)
    int typeID = GetEntityTypeID(pEnt);
    
    if (typeID == 8) 
    {
        // 3. Marca como válido e armazena tamanho
        pEnt->textureFlags = 1;          // *(int*)(*param_1 + 0xC) = 1
        pEnt->textureSize  = dataSize;   // *(byte*)(*param_1 + 0x10) = param_3

        // 4. Preenche buffer interno
        uint8_t* pDstBuffer = &pEnt->textureData[0]; // *param_1 + 0x11

        if (pSrcData == NULL) 
        {
            // 4a. Inicialização padrão: Preenche com 0xFF (branco/opaco?)
            memset(pDstBuffer, 0xFF, dataSize);
        }
        else 
        {
            // 4b. Cópia de dados externos
            CopyTextureData(pDstBuffer, pSrcData);
        }
    }
    else 
    {
        // 5. Tipo inválido: Invalida buffer de textura
        pEnt->textureSize = 0; // *(byte*)(*param_1 + 0x10) = 0
        // textureFlags não é mexido aqui (mantém estado anterior ou lixo), 
        // mas size=0 impede uso.
    }
}
```