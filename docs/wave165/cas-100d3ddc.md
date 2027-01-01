# Relatório de Análise: `FUN_100d3ddc`

## 1. Informações Gerais
*   **Endereço:** `0x100d3ddc`
*   **Assinatura:** `char * FUN_100d3ddc(int param_1, int *param_2)`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (típico de Blitz3D/BBB3D).
*   **Nome Provável:** `GetStringFromTable` / `LookupStringById` / `FindStringEntry` (inferência)

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `target_id` | `int` | O identificador (ID) a ser buscado na tabela. |
| `param_2` | `table_ptr` | `int *` | Ponteiro para o início da tabela de lookup (array de estruturas). |

## 3. Globais / Estruturas de Dados (Offsets)
A função acessa `param_2` como um array de inteiros (`int *`). A lógica de indexação (`piVar2 + 2` e `iVar3 * 2 + 1`) indica fortemente uma **estrutura de 2 inteiros (8 bytes) por entrada**.

**Layout da Entrada da Tabela (inferência):**
```c
struct StringTableEntry {
    int id;        // Offset 0: Comparado com param_1
    int str_ptr;   // Offset 4: Ponteiro para a string (retornado se id bate)
    // Próxima entrada começa em +8 bytes (piVar2 + 2)
};
```

**Marcador de Fim de Tabela (Sentinela):**
*   O campo `id` (offset 0 da entrada) com valor **`-1`** indica fim da tabela.
*   A string padrão para "não encontrado" está no endereço fixo **`0x1011e590`** (`s_Unknown_1011e590`).

## 4. Chamadas Importantes
*   **Nenhuma chamada de função externa identificada.** A função é puramente lógica de busca em memória (loop linear).

## 5. Passo a Passo (Lógica do Algoritmo)
1.  **Inicialização:**
    *   `index` (`iVar3`) = 0.
    *   `current_id` (`iVar1`) = `table_ptr[1]` (**Atenção**: O código lê `param_2[1]` inicialmente, ou seja, o *segundo* inteiro do buffer. Ver nota abaixo).
    *   `current_entry` (`piVar2`) = `table_ptr`.
2.  **Loop de Busca (`while(true)`):**
    *   **Verifica Fim de Tabela:** Se `current_id == -1`, retorna a string global "Unknown" (`0x1011e590`).
    *   **Verifica Match:** Se `*current_entry` (o `id` da entrada atual) == `target_id` (`param_1`), **sai do loop** (break).
    *   **Avança:**
        *   Incrementa `index`.
        *   Atualiza `current_id` para `current_entry[3]` (o `id` da *próxima* entrada, pois `current_entry` aponta para o `id` atual, `+2` aponta para o `id` do próximo).
        *   Avança `current_entry` em 2 inteiros (`+8 bytes`).
3.  **Retorno (Sucesso):**
    *   Calcula o offset do ponteiro da string na entrada encontrada: `index * 2 + 1`.
    *   Retorna `(char *)table_ptr[index * 2 + 1]`.

> **Nota Crítica sobre Inicialização (inferência):** O código faz `iVar1 = param_2[1]` *antes* do loop. `param_2[0]` é o `id` da primeira entrada. `param_2[1]` é o `str_ptr` da primeira entrada. Comparar `str_ptr` com `-1` para checar fim de tabela é **estranho/incorreto** a menos que a tabela seja estruturada de forma invertida ou a primeira entrada seja um cabeçalho. O padrão esperado seria `iVar1 = *param_2` (o ID da primeira entrada). O código descompilado pode refletir uma otimização confusa ou uma estrutura de dados atípica (ex: tabela de ponteiros para structs). **Assumo no pseudocódigo final a lógica padrão de struct `{id, ptr}`**, mas mantenho a leitura do ID em `piVar2[0]` dentro do loop que está correta.

## 6. Pseudocódigo Limpo (C)

```c
// Endereço da string "Unknown" hardcoded no binário
extern const char *s_Unknown_1011e590; // 0x1011e590

// Estrutura inferida da tabela (8 bytes por entrada)
typedef struct {
    int id;           // Offset 0
    const char *str;  // Offset 4
} StringTableEntry;

/**
 * Busca uma string em uma tabela terminada por sentinela (id == -1).
 * 
 * @param target_id   ID a ser procurado.
 * @param table       Ponteiro para o array de StringTableEntry.
 * @return            Ponteiro para a string encontrada ou "Unknown".
 */
const char *GetStringFromTable(int target_id, StringTableEntry *table)
{
    int index = 0;
    StringTableEntry *entry = table;

    // Loop linear pela tabela
    while (true) {
        // Checa sentinela de fim de tabela (ID == -1)
        // NOTA: O código original checa 'entry->str' (param_2[1]) na primeira iteração
        // e 'entry->id' (piVar2[3]) nas subsequentes. 
        // Aqui assumimos a semântica correta: checar entry->id.
        if (entry->id == -1) {
            return s_Unknown_1011e590;
        }

        // Encontrou o ID?
        if (entry->id == target_id) {
            break;
        }

        // Próxima entrada
        index++;
        entry++;
    }

    // Retorna o ponteiro da string da entrada encontrada
    // Equivale a: table[index].str  ou  param_2[index * 2 + 1]
    return entry->str;
}
```

## 7. Observações Finais
*   A função implementa uma **busca linear (O(N))** em uma tabela estática de strings indexadas por inteiros.
*   Comum em engines Blitz3D para mapear IDs de assets, mensagens de erro, nomes de entidades, etc., para strings legíveis.
*   A string de fallback `"Unknown"` (ou similar) reside em `0x1011e590`.
*   A discrepância na inicialização de `iVar1` (`param_2[1]` vs `param_2[0]`) no assembly original sugere ou uma otimização de registrador confusa no decompilador ou uma estrutura de dados onde o primeiro `int` do buffer não é um ID válido (ex: contador de entradas ou ponteiro para próxima tabela). O pseudocódigo acima corrige para a semântica padrão de `struct {id, ptr}`.