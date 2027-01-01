## Relatório de Análise: `FUN_100cafc0`

### 1. Nome Provável
`FindTokenIndexInList` / `LocalizarIndiceTokenNaLista` (inferência)

### 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` (provavelmente `int` ou ponteiro) | `searchContext` / `parserState` | Contexto de busca/parser passado para a função de comparação. |
| `param_2` | `int` | `tokenTypeIndex` / `offsetIndex` | Índice usado para acessar um `short` específico dentro da estrutura do token (offset `param_2 * 2`). |

**Convenção de Chamada:** `__cdecl` (padrão x86, parâmetros na stack, retorno em `EAX`).

### 3. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo Inferido | Descrição |
| :--- | :--- | :--- |
| `DAT_100fe830` | `int *` (ponteiro para array de ponteiros) | **Head da Lista Global** (`g_tokenListHead`). Aponta para o início de um array de ponteiros para estruturas de token/nó. |
| `*DAT_100fe830` (Offset `+0x0` do item) | `int` (ponteiro) | **Ponteiro para Dados do Token** (`pTokenData`). O primeiro campo de cada item da lista aponta para a estrutura de dados real do token. |
| `piVar3[1]` (Offset `+0x4` do item da lista) | `int` (ponteiro) | **Próximo Item da Lista** (`pNext`). A lista é um array contíguo de estruturas de 8 bytes (2 ponteiros). |
| `*piVar3 + param_2 * 2` (Offset variável) | `short` | **Campo de Tipo/ID do Token** (`tokenType` ou `tokenId`). Acesso via índice `param_2`. |
| `FUN_100cbd06` | `int (undefined4, int, int)` | **Função de Comparação/Validação** (`CompareToken` ou `ValidateToken`). Retorna 0 se "match" ou condição específica atendida. |

**Estrutura do Item da Lista (Inferência - 8 bytes):**
```c
struct ListItem {
    void* pTokenData;  // +0x0
    struct ListItem* pNext; // +0x4 (ou índice para próximo no array)
};
```
*Nota: O código trata `piVar3` como um array de `int` (4 bytes), incrementando de 1 em 1 (`piVar3 + 1`), mas acessa `*piVar3` (dados) e `piVar3[1]` (próximo). Isso sugere que cada "slot" da lista tem 2 `ints` (8 bytes). O cálculo do índice final `>> 2` (divisão por 4) confirma que o retorno é o índice em "ints" (ou "slots" de 8 bytes se considerarmos pares).*

### 4. Chamadas Importantes
*   **`FUN_100cbd06(param_1, currentTokenData, param_2)`**: Função de callback/validação. Recebe o contexto, o ponteiro para dados do token atual (`iVar2`) e o índice de tipo. Retorna `int` (0 = sucesso/condição atendida, não-zero = falha/continuar).

### 5. Passo a Passo (Lógica do Algoritmo)
1.  **Inicialização**: Carrega o ponteiro para o cabeça da lista global (`DAT_100fe830`) em `piVar3`. Carrega o primeiro item da lista (`*DAT_100fe830`) em `iVar2`.
2.  **Loop Principal** (`while(true)`):
    *   **Verificação de Fim de Lista**: Se `iVar2 == 0` (ponteiro nulo), a lista acabou.
        *   Calcula quantos itens foram percorridos: `(piVar3 - g_listHead) / 4`.
        *   Retorna o **negativo** dessa contagem (código de erro "não encontrado").
    *   **Chamada de Validação**: Chama `FUN_100cbd06(param_1, iVar2, param_2)`.
    *   **Verificação de Match Complexo**: Se o retorno for **0** (sucesso/igual):
        *   Acessa o `short` no offset `param_2 * 2` dentro dos dados do token (`*(short *)(*piVar3 + param_2 * 2)`).
        *   Verifica se esse `short` é **`0x3D` (ASCII '=')** OU **`0x00` (Nulo/Terminador)**.
        *   Se verdadeiro: **Match encontrado**. Sai do loop (`break`).
    *   **Avançar Iterador**: Se não matchou ou validação falhou:
        *   Carrega o próximo item: `iVar2 = piVar3[1]`.
        *   Incrementa o ponteiro do array: `piVar3 = piVar3 + 1`.
3.  **Retorno de Sucesso**: Calcula o índice do item encontrado: `(piVar3 - g_listHead) / 4`. Retorna índice **positivo** (base 0).

### 6. Pseudocódigo Limpo

```c
// Definições de Tipo (Inferência)
typedef struct TokenData TokenData; // Estrutura opaca, contém 'short typeFields[]' no offset param_2*2
typedef struct ListNode {
    TokenData* pData;      // Offset 0x0
    struct ListNode* pNext; // Offset 0x4 (ou próximo slot no array global)
} ListNode;

// Global
ListNode* g_tokenListHead = (ListNode*)DAT_100fe830;

// Assinatura da Função de Comparação Externa
// Retorna 0 se 'match' preliminar, !=0 caso contrário
extern int CompareToken(void* context, TokenData* token, int typeIndex);

/**
 * Busca um token na lista global que satisfaça a comparação customizada
 * E possua um tipo específico (0x3D '=' ou 0x00) no índice 'typeIndex'.
 *
 * @param context Contexto passado para CompareToken.
 * @param typeIndex Índice do array de 'short' dentro de TokenData a ser verificado (offset = typeIndex * 2).
 * @return Índice baseado em 0 do item na lista se encontrado; caso contrário, -(número de itens verificados).
 */
int FindTokenIndexInList(void* context, int typeIndex)
{
    ListNode* currentNode = g_tokenListHead;
    TokenData* currentTokenData = currentNode->pData; // *DAT_100fe830

    while (true) {
        // 1. Fim da lista (ponteiro de dados nulo)
        if (currentTokenData == NULL) {
            // Calcula índice atual (distância em ints / 4 bytes)
            // Como cada nó tem 2 ints (8 bytes), o índice do slot é (offset_bytes / 4)
            int checkedCount = (int)((char*)currentNode - (char*)g_tokenListHead) >> 2;
            return -checkedCount; // Não encontrado: retorna negativo
        }

        // 2. Validação customizada (ex: comparação de string, hash, etc.)
        int cmpResult = CompareToken(context, currentTokenData, typeIndex);

        // 3. Verificação de Tipo Específico (Short no offset typeIndex*2)
        // Acessa: currentNode->pData + typeIndex * 2
        short tokenType = *(short*)((char*)currentNode->pData + typeIndex * 2);

        // Condição de Sucesso: CompareToken retornou 0 E (tipo é '=' (0x3D) OU 0x00)
        if (cmpResult == 0 && (tokenType == 0x3D || tokenType == 0x00)) {
            break; // Encontrado
        }

        // 4. Próximo item
        // A lista é um array contíguo de ListNode (8 bytes cada).
        // piVar3[1] acessa o segundo int do slot atual, que é o pNext (ou pData do próximo?).
        // O código faz: iVar2 = piVar3[1]; piVar3 = piVar3 + 1;
        // Isso implica que piVar3 aponta para o início do slot (pData).
        // piVar3[1] é o pNext. piVar3+1 aponta para o pData do próximo slot.
        currentTokenData = currentNode->pNext; // piVar3[1]
        currentNode = (ListNode*)((int*)currentNode + 1); // piVar3 + 1 (avança 4 bytes? Inconsistência de tamanho)
        
        // CORREÇÃO BASEADA NO ASM: 
        // piVar3 é int*. piVar3+1 avança 4 bytes.
        // *piVar3 = pData. piVar3[1] = pNext.
        // Logo, cada slot tem 8 bytes (2 ints).
        // O retorno final faz (ptr_diff >> 2). Se cada slot é 8 bytes, o índice retornado é "slot_index * 2".
        // Assumindo que o retorno esperado é o índice do slot (base 0), a aritmética de ponteiro em C 
        // deveria ser feita sobre struct ListNode* (avanço 8 bytes) e divisão por sizeof(ListNode).
        // Mas o ASM faz aritmética em int* (4 bytes) e divide por 4 (>>2).
        // Portanto, o índice retornado = slot_index * 2.
    }

    // Sucesso: retorna índice (em unidades de 4 bytes / int)
    int foundIndex = (int)((char*)currentNode - (char*)g_tokenListHead) >> 2;
    return foundIndex; // Encontrado: retorna positivo (índice * 2 inferido)
}
```

### 7. Observações Finais
*   **Semântica do Retorno**: A função usa **sinal** para indicar status: **Positivo** = Índice encontrado (em unidades de `int`, ou seja, `slot_index * 2`); **Negativo** = Não encontrado (valor absoluto = itens verificados).
*   **Inconsistência de Tamanho do Nó**: O assembly incrementa `piVar3` (tipo `int*`) em 1 (`piVar3 + 1`), avançando 4 bytes. Porém, lê `piVar3[0]` (pData) e `piVar3[1]` (pNext). Isso implica que a estrutura do array tem **8 bytes por entrada** (2 `ints`). O cálculo do índice final `(ptr_diff >> 2)` divide a diferença de bytes por 4. **Resultado**: O índice retornado é o dobro do índice lógico do array (0, 2, 4, 6...). O pseudocódigo acima reflete o comportamento exato do assembly (retorno em "unidades de int").
*   **Magic Numbers**: `0x3D` (`=`) e `0x00` sugerem parsing de script/linguagem (atribuição ou fim de statement).