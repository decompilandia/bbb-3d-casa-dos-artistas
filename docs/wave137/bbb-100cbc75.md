# Relatório de Análise: `FUN_100cbc75`

## 1. Informações Gerais
*   **Endereço:** `0x100cbc75`
*   **Convenção de Chamada:** `cdecl` (padrão Blitz3D/BBB3D)
*   **Retorno:** `int` (Código de status: `0` Sucesso, `-1` Falha)
*   **Nome Provável:** `ProcessStringList` / `IterateAndProcessStrings` (inferência)
*   **Parâmetros:** Nenhum (void). Opera sobre estado global.

---

## 2. Globais e Estruturas (Offsets)

| Endereço | Símbolo Ghidra | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100d10f4` | `DAT_100d10f4` | `int (__cdecl *)(int, int, int, int, void *, int)` | **Callback de String** (inferência: `bbStringLength` ou similar). Ponteiro para função que calcula tamanho ou copia string. |
| `0x100fe828` | `DAT_100fe828` | `int *` | **Lista de Handles/Strings** (inferência: Array/Linked List de `BBString*` ou handles inteiros). O primeiro elemento (`*ptr`) é o item atual; `ptr[1]` é o próximo. |

**Estrutura da Lista (inferência):**
```c
struct StringListNode {
    int current_handle;  // Offset 0
    int next_node_ptr;   // Offset 4 (ponteiro para próximo nó ou handle do próximo)
};
```
*Nota: O código acessa `piVar4[1]` como próximo `iVar2`, sugerindo que `piVar4` aponta para uma estrutura onde o primeiro `int` é o handle/dado e o segundo é o ponteiro/índice do próximo.*

---

## 3. Chamadas Importantes

1.  **`(*pcVar1)(1, 0, handle, -1, 0, 0)`** -> **Query Size**
    *   Chama o callback global (`DAT_100d10f4`) com buffer `NULL` (`0`) e tamanho `0`.
    *   Provavelmente retorna o **tamanho em caracteres (TCHARs)** necessário para a string `handle`.
    *   Argumentos: `(op=1, flags=0, handle, max_len=-1, buf=NULL, buf_size=0)`.

2.  **`_malloc(size * 2)`** -> **Alocação Buffer**
    *   Aloca `size * 2` bytes.
    *   Confirma strings **UTF-16 / Wide (2 bytes por char)** (inferência).

3.  **`(*pcVar1)(1, 0, handle, -1, buffer, size)`** -> **Copy String**
    *   Chama o mesmo callback para copiar o conteúdo da string para o buffer alocado.
    *   Argumentos: `(op=1, flags=0, handle, max_len=-1, buf=buffer, buf_size=size)`.

4.  **`FUN_100cae2d(buffer, 0)`** -> **Processamento/Consumo**
    *   Função local que recebe o buffer da string wide pronta.
    *   Segundo argumento `0` pode ser flag de "não liberar" ou índice (inferência).
    *   **Responsabilidade de liberar (`free`) o buffer é ambígua:** Se `FUN_100cae2d` não libera, há *memory leak* neste loop.

---

## 4. Passo a Passo (Lógica do Algoritmo)

1.  **Inicialização:** Carrega ponteiro da função de string (`pcVar1`) e ponteiro para o início da lista (`piVar4 = DAT_100fe828`). Pega o primeiro handle (`iVar2 = *piVar4`).
2.  **Loop Principal:** Enquanto `iVar2 != 0` (handle válido / fim da lista):
    1.  **Query Tamanho:** Chama callback para obter comprimento da string (`iVar2` = tamanho em chars).
    2.  **Validação Tamanho:** Se tamanho `== 0`, **falha** (retorna `-1`).
    3.  **Aloca Buffer:** `malloc(tamanho * 2)` para wide chars.
    4.  **Valida Alocação:** Se `malloc` falha (`NULL`), **falha** (retorna `-1`).
    5.  **Copia String:** Chama callback novamente com buffer alocado para preenchê-lo.
    6.  **Valida Cópia:** Se callback retorna `0` (falha), **falha** (retorna `-1`).
    7.  **Processa:** Chama `FUN_100cae2d(buffer, 0)` para usar a string.
    8.  **Avança Iterador:** Atualiza `iVar2 = piVar4[1]` (próximo handle/ponteiro) e `piVar4 = piVar4 + 1` (avança struct/array).
3.  **Término Normal:** Se `iVar2` se torna `0` (fim da lista), retorna `0` (Sucesso).
4.  **Tratamento de Erro:** Qualquer falha no meio do loop quebra (`break`) e retorna `0xffffffff` (-1). **Não há `free` explícito do buffer em caso de erro na cópia ou processamento** (possível leak).

---

## 5. Pseudocódigo Limpo (C Anotado)

```c
// Globals (inferidos)
typedef int (__cdecl *StringCallback_t)(int op, int flags, int handle, int max_len, void *buffer, int buf_size);
StringCallback_t g_pStringCallback = (StringCallback_t)0x100d10f4; // DAT_100d10f4
int *g_pStringListHead = (int *)0x100fe828;                       // DAT_100fe828

// Forward declaration
void ProcessStringBuffer(wchar_t *buffer, int flags); // FUN_100cae2d

int ProcessStringList(void)
{
    StringCallback_t cb = g_pStringCallback;
    int *pListNode = g_pStringListHead;
    int currentHandle = *pListNode; // Primeiro handle

    while (currentHandle != 0)
    {
        // 1. Obter tamanho necessário (em WCHARs)
        // Args: op=1, flags=0, handle, max_len=-1, buf=NULL, buf_size=0
        int charCount = cb(1, 0, currentHandle, -1, NULL, 0);
        
        if (charCount == 0)
            return -1; // Erro: string vazia ou handle inválido

        // 2. Alocar buffer WideChar (UTF-16) -> tamanho * 2 bytes
        wchar_t *pBuffer = (wchar_t *)malloc(charCount * sizeof(wchar_t));
        if (pBuffer == NULL)
            return -1; // Erro: fora de memória

        // 3. Copiar string para buffer
        // Args: op=1, flags=0, handle, max_len=-1, buf=pBuffer, buf_size=charCount
        int copyResult = cb(1, 0, currentHandle, -1, pBuffer, charCount);
        
        if (copyResult == 0)
        {
            // FALHA NA CÓPIA: Buffer vazado (inferência: leak)
            return -1; 
        }

        // 4. Processar string (ex: parse, log, execução de comando)
        ProcessStringBuffer(pBuffer, 0);
        
        // NOTA: Não há free(pBuffer) aqui. 
        // Assumimos que ProcessStringBuffer consome/libera OU vazamento intencional (pool).

        // 5. Avançar para próximo item da lista
        // Estrutura assumida: [Handle, NextPtr/Handle]
        currentHandle = pListNode[1]; 
        pListNode = pListNode + 1; // Avança sizeof(int)*2 bytes (próximo nó/par)
    }

    return 0; // Sucesso: lista processada completamente
}
```

---

## 6. Observações Finais & Riscos (Inferências)

*   **Memory Leak Crítico:** Se `FUN_100cae2d` não der `free` no buffer, **todo loop aloca memória que nunca é liberada**. Em jogo rodando frames, isso estoura a RAM rapidamente.
*   **Estrutura da Lista:** O incremento `piVar4 = piVar4 + 1` (pointer arithmetic em `int*`) sugere um array de `struct { int handle; int next; }` ou lista onde o "próximo" é o segundo `int` da struct atual. Não é uma linked list padrão `node->next`.
*   **Callback Unificado:** A mesma função (`DAT_100d10f4`) serve para *query size* (buf=NULL) e *copy* (buf=valid). Comum em APIs estilo `GetWindowTextLength` / `GetWindowText` ou `bbString` internos do Blitz3D.
*   **Encoding:** Multiplicação por 2 no `malloc` confirma **Wide Chars (UTF-16)**.