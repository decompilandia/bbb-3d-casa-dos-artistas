# Relatório de Análise: `FUN_100bd38d`

## 1. Informações Gerais
*   **Endereço:** `0x100bd38d`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D).
*   **Retorno:** `undefined1` (byte/char) — valor encontrado ou `0` (falha/não encontrado).
*   **Nome Provável:** `FindEntityPropertyByte` / `GetObjectFieldByte` / `LookupKeyInArray` (inferência).
*   **Propósito Geral:** Busca linear reversa por uma chave de 4 bytes em um array de estruturas de 5 bytes (chave + valor byte) associado a um objeto/entidade (`param_1`), retornando o byte de valor correspondente.

---

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pObject` / `this` | `int` (ponteiro) | Ponteiro para a estrutura do objeto/entidade que contém o array de propriedades. |
| `param_2` | `pKey` | `void *` | Ponteiro para buffer de 4 bytes contendo a chave de busca (ex: hash, FourCC, ID). |

---

## 3. Estruturas e Offsets (Inferidos do Código)
> **Nota:** Nomes de estruturas e campos são **inferências** baseadas no padrão de acesso.

### `ObjectStruct` (Base: `param_1`)
| Offset | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x220` | `int` | `propertyCount` / `numEntries` | Número de entradas no array de propriedades. |
| `+0x224` | `int` / `PropertyEntry *` | `pPropertyArrayBase` | Ponteiro para o **início** (base) do array de entradas. |

### `PropertyEntry` (Tamanho: **5 bytes**) — *Packed/Unaligned*
| Offset Relativo | Tipo | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `char[4]` / `uint32_t` | `key` / `id` / `hash` | Chave de comparação (4 bytes). |
| `+0x4` | `unsigned char` / `byte` | `value` / `data` | Valor de retorno (1 byte). |

> **Layout de Memória do Array:** O código calcula o endereço do **último elemento** (`_Buf2 = base + count * 5 - 5`) e itera **decrementando** 5 bytes por iteração. Isso confirma array contíguo, ordem reversa (topo da pilha ou último adicionado primeiro).

---

## 4. Chamadas Importantes
| Endereço / Função | Tipo | Descrição |
| :--- | :--- | :--- |
| `_memcmp` | CRT / Import | Compara 4 bytes da chave (`param_2`) com a chave do entry atual (`_Buf2`). Retorna `0` se iguais. |

---

## 5. Passo a Passo (Lógica do Algoritmo)
1.  **Validação Inicial:** Verifica se `param_1` (objeto) **OU** `param_2` (chave) não são nulos. Se ambos forem nulos, retorna `0` imediatamente.
    *   *Observação:* A condição `((param_1 != 0) || (param_2 != 0))` permite prosseguir se **apenas um** for válido, mas o acesso a `param_1 + 0x220` logo em seguida exige `param_1` válido na prática.
2.  **Leitura de Metadados:** Lê `count = *(int*)(param_1 + 0x220)` (quantidade de entries) e `base = *(int*)(param_1 + 0x224)` (ponteiro base do array).
3.  **Verificação de Vazio:** Se `count <= 0`, retorna `0`.
4.  **Inicialização do Cursor:** Calcula ponteiro para o **último entry**: `cursor = base + (count * 5) - 5`.
5.  **Loop Reverso (`count` vezes):**
    a. Chama `_memcmp(param_2, cursor, 4)` comparando a chave buscada com a chave do entry atual.
    b. Se `_memcmp == 0` (match): Retorna `*(unsigned char*)(cursor + 4)` (o byte de valor).
    c. Caso contrário: Decrementa `cursor` em 5 bytes (tamanho do entry) e decrementa contador.
6.  **Fim do Loop:** Se nenhum match encontrado, retorna `0`.

---

## 6. Pseudocódigo Limpo (C-style)

```c
// Definições de estrutura (inferência)
typedef struct _PropertyEntry {
    uint32_t key;      // Offset 0x0 - 4 bytes
    uint8_t  value;    // Offset 0x4 - 1 byte
    // Tamanho total: 5 bytes (packed)
} PropertyEntry;

typedef struct _GameObject {
    // ... outros campos ...
    int32_t       propertyCount;   // Offset 0x220
    PropertyEntry *pPropertyArray; // Offset 0x224 (aponta para o INÍCIO do array)
    // ...
} GameObject;

// Assinatura original: undefined1 FUN_100bd38d(int param_1, void *param_2)
uint8_t FindPropertyValueByte(GameObject *pObj, const uint32_t *pSearchKey)
{
    // 1. Validação básica (curto-circuito se ambos nulos, mas pObj é dereferenciado abaixo)
    if (pObj == NULL || pSearchKey == NULL) 
        return 0;

    int32_t count = pObj->propertyCount;
    if (count <= 0)
        return 0;

    PropertyEntry *pBase = pObj->pPropertyArray;
    if (pBase == NULL) // Segurança extra (inferência)
        return 0;

    // 2. Aponta para o ÚLTIMO elemento (array é iterado de trás para frente)
    // Endereço = Base + (count * sizeof(Entry)) - sizeof(Entry)
    PropertyEntry *pCurrent = (PropertyEntry *)((uint8_t *)pBase + (count * 5) - 5);

    // 3. Loop de busca linear reversa
    for (int i = count; i > 0; i--, pCurrent = (PropertyEntry *)((uint8_t *)pCurrent - 5))
    {
        // Compara os 4 bytes da chave (offset 0 da struct)
        if (memcmp(pSearchKey, &pCurrent->key, 4) == 0)
        {
            // Match encontrado: retorna o byte no offset +4
            return pCurrent->value;
        }
    }

    // 4. Não encontrado
    return 0;
}
```

---

## 7. Observações Finais
*   **Alinhamento:** A estrutura `PropertyEntry` tem 5 bytes. O código usa aritmética de ponteiro `char*` (byte a byte) para navegar, evitando problemas de alinhamento de `struct` do compilador.
*   **Ordem de Busca:** Busca do **final para o início** (LIFO - Last In, First Out). Sugere que propriedades adicionadas por último têm prioridade (override) ou que é uma pilha de escopos.
*   **Chave de 4 bytes:** Compatível com *FourCC* (ex: `'POS '`, `'HP  '`), hashes truncados ou IDs de string internos do motor Blitz3D.
*   **Retorno `undefined1`:** Indica um flag, tipo enum, ID de textura, ou valor booleano armazenado em byte.