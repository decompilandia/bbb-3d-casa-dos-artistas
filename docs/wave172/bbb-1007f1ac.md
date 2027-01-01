# Relatório de Análise: `FUN_1007f1ac`

## 1. Informações Gerais
*   **Endereço:** `0x1007F1AC`
*   **Nome Provável:** `GetObjectByID` / `FindObjectInRegistry` / `LookupEntityByHandle` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB3D)
*   **Tipo de Retorno:** `void *` (ponteiro genérico/estrutura de objeto)

## 2. Parâmetros
| Nome (inferência) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Identificador único (Handle/ID) do objeto a ser buscado. |

## 3. Globais e Estruturas de Dados (Offsets)

| Endereço | Símbolo Ghidra | Descrição Inferida | Detalhes |
| :--- | :--- | :--- | :--- |
| `0x100E5990` | `DAT_100e5990` | **Array de IDs/Handles** | Início da tabela de pesquisa. Contém inteiros (`int`) representando os IDs dos objetos registrados. |
| `0x100E5994` | `PTR_DAT_100e5994` | **Array de Ponteiros para Objetos** | Ponteiros (`void *`) para as estruturas dos objetos correspondentes. |
| `0x100E5A68` | (Limite do Loop) | **Fim da Tabela** | Endereço final do array de IDs. Define o tamanho máximo da tabela. |

**Estrutura da Tabela (inferência):**
A tabela parece ser um **array de estruturas paralelas (Structure of Arrays)** ou um array de structs `{ int id; void *ptr; }` com tamanho de 8 bytes por entrada (2 * 4 bytes).
*   Tamanho Total da Tabela: `0x100E5A68 - 0x100E5990 = 0xD8` bytes (216 bytes).
*   Capacidade Máxima: `216 / 8 = 27` entradas.

## 4. Passo a Passo (Lógica da Função)

1.  **Inicialização:**
    *   `iVar2` (índice/contador) = 0.
    *   `piVar1` (ponteiro para ID atual) = `0x100E5990` (início do array de IDs).
2.  **Loop de Busca Linear:**
    *   **Condição de continuação:** `piVar1 < 0x100E5A68` (enquanto não atingir o fim da tabela).
    *   **Comparação:** Verifica se `*piVar1` (ID na tabela) == `param_1` (ID buscado).
    *   **Sucesso:** Se igual, calcula o ponteiro do objeto correspondente: `(&PTR_DAT_100e5994)[iVar2 * 2]` (acessa o array de ponteiros no mesmo índice) e retorna.
    *   **Incremento:** Avança `piVar1` em 2 `ints` (8 bytes / próxima entrada) e incrementa `iVar2`.
3.  **Falha:** Se o loop termina sem encontrar, retorna `NULL` (`0x0`).

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa identificada.** Função puramente de acesso a memória/array.

## 6. Pseudocódigo Limpo

```c
// Tabela global de objetos registrados (inferência: capacidade para 27 entradas)
extern int g_RegisteredObjectIDs[27];       // 0x100E5990
extern void* g_RegisteredObjectPointers[27]; // 0x100E5994

/**
 * Busca um objeto registrado pelo seu Handle/ID.
 * 
 * @param objectHandle ID único do objeto (handle Blitz3D).
 * @return Ponteiro para a estrutura do objeto ou NULL se não encontrado.
 */
void* FindObjectByHandle(int objectHandle)
{
    // Itera sobre a tabela fixa (0x100E5990 a 0x100E5A68)
    for (int i = 0; i < 27; i++) // 27 entradas inferidas pelo tamanho da região
    {
        if (g_RegisteredObjectIDs[i] == objectHandle)
        {
            // Retorna o ponteiro correspondente no array paralelo
            return g_RegisteredObjectPointers[i];
        }
    }
    
    // Não encontrado
    return NULL;
}
```

## 7. Observações Finais
*   A função implementa uma **busca linear (O(N))** em uma tabela de tamanho fixo e pequeno (27 slots).
*   O acesso `iVar2 * 2` no array de ponteiros (`PTR_DAT_100e5994`) confirma que ambos os arrays (`DAT_100e5990` e `PTR_DAT_100e5994`) são indexados da mesma forma (um `int` por entrada no primeiro, um `ptr` por entrada no segundo), mas o Ghidra representa o array de ponteiros como `undefined *[]` onde o stride é 4 bytes, exigindo o índice `* 2` se `piVar1` avança em `int` (4 bytes) e o array de ponteiros é tratado como `undefined` (1 byte) ou similar. No pseudocódigo limpo, isso se traduz em indexação direta `[i]`.
*   Típico de gerenciamento de entidades Blitz3D onde handles inteiros mapeiam para ponteiros de `TObject`/`TEntity` internos.