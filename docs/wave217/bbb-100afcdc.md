## Relatório de Análise: `FUN_100afcdc`

### 1. Informações Gerais
*   **Endereço:** `0x100afcdc`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/x86)
*   **Tipo de Retorno:** `void`

### 2. Nome Provável (Inferência)
*   `ProcessNodeRecursive` / `TraverseListSkipHead` / `HandleArrayElement`
*   **Justificativa:** A função verifica se `param_1 != 1` e, caso verdadeiro, chama outra função (`FUN_100afcfb`) passando um offset calculado (`param_2 + param_1 * 4`). Isso sugere travessia de estrutura de dados (lista encadeada, árvore ou array de ponteiros) pulando o primeiro elemento (índice 0 ou 1) ou processando nós filhos.

### 3. Parâmetros
| Registro/Stack | Nome (Decompilado) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `index` / `nodeId` / `count` | `int` | Índice ou identificador do elemento/nó atual. Se for `1`, a execução para (condição de parada ou cabeça da lista). |
| `param_2` | `baseAddr` / `listHead` / `arrayBase` | `int` (ponteiro) | Endereço base da estrutura de dados (array, lista ou objeto). |
| `param_3` | `userData` / `context` / `flags` | `undefined4` (genérico) | Contexto adicional passado para a função recursiva/filha (`FUN_100afcfb`). |

### 4. Passo a Passo (Lógica de Alto Nível)
1.  **Verificação de Guarda (Guard Clause):** Compara `param_1` com `1`.
2.  **Condição de Parada:** Se `param_1 == 1`, a função retorna imediatamente sem fazer nada (protege o nó cabeça/índice 1 ou condição de base da recursão).
3.  **Cálculo de Offset:** Se `param_1 != 1`, calcula `novo_endereco = param_2 + (param_1 * 4)`.
    *   *Nota:* Multiplicação por 4 (`* 4`) indica indexação em array de **ponteiros de 32 bits** (ou `int`/`float`).
4.  **Chamada Recursiva/Encadeada:** Chama `FUN_100afcfb` passando:
    *   `param_1` (o índice/ID original).
    *   `novo_endereco` (ponteiro para o elemento específico calculado).
    *   `param_3` (contexto original).
5.  **Retorno:** Fim da função.

### 5. Globais, Estruturas e Offsets
*   **Nenhuma global acessada diretamente** no corpo desta função.
*   **Estrutura Inferida (Array de Ponteiros):**
    *   Base: `param_2`
    *   Tamanho do Elemento: **4 bytes** (offset `param_1 * 4`).
    *   Acesso: `Element = *(void**)(param_2 + param_1 * 4)` (inferência de como `FUN_100afcfb` provavelmente usa o segundo argumento).
*   **Constante Mágica:** `1` (valor de `param_1` que impede a execução).

### 6. Chamadas Importantes
| Endereço | Nome (Decompilado) | Relação | Observações |
| :--- | :--- | :--- | :--- |
| `0x100afcfb` | `FUN_100afcfb` | **Callee** (Chamada) | Função worker/processadora do elemento específico. Recebe o ponteiro calculado para o item `param_1`. Provavelmente a continuação da lógica (processamento real do nó). |

### 7. Pseudocódigo Limpo (Reconstruído)

```c
// Inferência: Assinatura baseada no uso de param_2 + index*4 (array de ponteiros 32-bit)
void ProcessArrayElement_RecursiveStep(int index, void* arrayBase, void* userContext)
{
    // Condição de parada: Índice 1 é especial (cabeça da lista? sentinela? elemento ignorado?)
    if (index == 1) 
    {
        return; 
    }

    // Calcula endereço do slot do array para este índice
    // arrayBase + (index * sizeof(void*))  ->  sizeof(void*) == 4 em x86
    void** targetSlot = (void**)((char*)arrayBase + index * 4);

    // Delega processamento para a função principal do elemento
    // Passa o índice original, o ponteiro PARA o slot (ou o valor DO slot, inferência)
    // A assinatura de FUN_100afcfb recebe (int, void*, void*), sugerindo que passa o endereço do slot.
    ProcessElementWorker(index, targetSlot, userContext);
}

/* 
 * Notas da Inferência:
 * 1. O nome 'ProcessArrayElement_RecursiveStep' assume que esta função é chamada em loop/recursão 
 *    para índices decrescentes ou crescentes até atingir 1.
 * 2. 'targetSlot' é do tipo void** porque param_2 é base do array e o offset aponta para uma entrada 
 *    de 4 bytes (ponteiro). FUN_100afcfb provavelmente faz: void* obj = *targetSlot; 
 * 3. A verificação 'index != 1' (em vez de 0) sugere arrays 1-based (comum em Blitz3D/Types) 
 *    onde o índice 0 é nulo/inválido e 1 é a cabeça/raiz que não deve ser processada aqui.
 */
```