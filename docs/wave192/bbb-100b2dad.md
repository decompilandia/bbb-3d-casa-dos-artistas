## Relatório de Análise: `FUN_100b2dad`

### 1. Nome Provável
*   **`GetEntityFieldPtr`** ou **`CalculateEntityFieldOffset`** (inferência)
*   **Contexto:** Acesso a campo específico dentro de uma estrutura de entidade/objeto Blitz3D, utilizando um índice armazenado no offset `0x20` para calcular o endereço final em uma tabela de ponteiros/descritores iniciada no offset `0x28`.

### 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (EAX/ECX/Stack) | `entity_ptr` | `int` (ponteiro) | Ponteiro para a estrutura base da entidade/objeto. Se `NULL` (0), retorna 0. |

### 3. Passo a Passo (Análise Lógica)
1.  **Verificação de Nulo:** Verifica se `param_1` (ponteiro da entidade) é diferente de zero.
2.  **Obtenção da Estrutura Base (Chamada 1):** Chama `FUN_100b2ecc(param_1)`. O retorno (`iVar1`) parece ser o ponteiro para a estrutura de dados principal da entidade (ex: `TEntity` ou similar).
3.  **Leitura do Índice/Contador:** Lê um `int` (32 bits) no offset **`0x20`** da estrutura retornada pela chamada anterior. Armazena em `iVar1`. Este valor funciona como um índice ou contador (inferência).
4.  **Obtenção da Estrutura Base (Chamada 2):** Chama `FUN_100b2ecc(param_1)` **novamente** (redundante, provavelmente otimização de compilador ou efeito colateral de descompilação). Retorno em `iVar2`.
5.  **Cálculo do Endereço Final:** Calcula `iVar2 + 0x28 + (iVar1 * 4)`.
    *   `iVar2`: Base da estrutura.
    *   `+ 0x28`: Offset base de uma tabela/array de ponteiros (inferência: `fields` ou `data`).
    *   `+ iVar1 * 4`: Indexação em array de 32 bits (ponteiros ou inteiros).
6.  **Retorno:** Retorna o endereço calculado (ponteiro para o campo específico).
7.  **Caminho Nulo:** Se `param_1 == 0`, retorna `0`.

### 4. Globais, Estruturas e Offsets Identificados
| Offset | Tamanho | Uso Contexto | Descrição Inferida |
| :--- | :--- | :--- | :--- |
| **`0x20`** | `int` (4 bytes) | `*(int *)(base + 0x20)` | **Índice/Seletor de Campo** (`field_index` ou `current_field`). Usado para selecionar qual entrada da tabela acessar. |
| **`0x28`** | `void*` / `int` [Array] | `base + 0x28 + index * 4` | **Base da Tabela de Campos/Dados** (`fields_table` ou `data_array`). Array de ponteiros ou inteiros de 32 bits. |
| **`FUN_100b2ecc`** | `int (int)` | Chamada 2x | Função auxiliar que resolve o ponteiro da estrutura interna a partir do handle/ponteiro público `param_1`. Possivelmente `GetEntityStruct` ou validação de handle. |

**Estrutura Inferida (Parcial):**
```c
struct EntityInternal { // Retorno de FUN_100b2ecc
    // ... 0x20 bytes anteriores ...
    int field_index;        // Offset 0x20
    void* fields_table[];   // Offset 0x28 (Flexible array member ou ponteiro para array)
    // ...
};
```

### 5. Chamadas Importantes
| Endereço | Nome Atual | Convenção | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_100b2ecc` | `ResolveEntityStruct` (inferência) | `int __cdecl(int entity_ptr)` | Resolve/Valida o ponteiro da entidade para a estrutura interna. Chamada duas vezes desnecessariamente. |

### 6. Pseudocódigo Limpo (C)

```c
// Retorna ponteiro para um campo específico da entidade baseado no índice armazenado em 0x20
// param_1: Ponteiro/Handle da entidade (ex: TEntity*)
// Retorno: Endereço do campo (void*) ou 0 se param_1 for nulo
void* GetEntityFieldPtr(int entity_ptr)
{
    // Estrutura interna resolvida via helper
    EntityInternal* internal_struct;

    if (entity_ptr == 0) {
        return NULL;
    }

    // (inferência) FUN_100b2ecc resolve/valida o handle para a struct real
    internal_struct = (EntityInternal*)FUN_100b2ecc(entity_ptr);
    
    // Índice do campo desejado armazenado no offset 0x20
    int field_index = internal_struct->field_index; // *(int*)((int)internal_struct + 0x20)

    // A tabela de campos começa no offset 0x28. Cada entrada tem 4 bytes (ponteiro/int).
    // Nota: O código original chama FUN_100b2ecc novamente para obter a base (iVar2),
    // mas logicamente é a mesma 'internal_struct'.
    void** fields_table = (void**)((char*)internal_struct + 0x28);

    return fields_table[field_index];
    // Equivalente ao assembly: return (int)internal_struct + 0x28 + field_index * 4;
}
```

---
**Observações Finais:**
*   A chamada duplicada a `FUN_100b2ecc` no assembly original (`iVar1` e `iVar2`) é semanticamente idêntica; o pseudocódigo otimiza para uma única chamada.
*   O cálculo `base + 0x28 + index * 4` é o padrão clássico de acesso a `array[index]` em structs C onde o array segue a struct ou é um ponteiro fixo no offset `0x28`.
*   O campo no offset `0x20` atua como um "cursor" ou "estado" indicando qual slot da tabela está ativo/requerido.