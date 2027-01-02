## Relatório de Análise: `FUN_1002bbd0`

### 1. Nome Provável
`Vector_RemoveAt` ou `List_RemoveAtIndex` (inferência)  
*Função genérica de container que remove um elemento em um índice específico, deslocando os subsequentes para preencher a lacuna e decrementando a contagem.*

---

### 2. Parâmetros (`__thiscall`)
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`param_1`) | `Container*` | `this` | Ponteiro para a estrutura do container (vetor/lista dinâmica). |
| `Stack[+4]` (`param_2`) | `Element*` | `pTargetElement` | Ponteiro **direto para o elemento a ser removido** (não o índice, mas o endereço de memória do slot). |

---

### 3. Estruturas e Offsets (Inferidos do Uso)
**Estrutura: `Container` (Tamanho mínimo: 0xC bytes)**
| Offset | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x0` | `void**` | `ppData` | (Não acessado diretamente, mas implícito) Ponteiro para o buffer de dados. |
| `+0x4` | `int` | `capacity` / `allocatedSize` | (Não modificado) Capacidade alocada. |
| `+0x8` | `Element*` | `pEnd` | **Ponteiro para o fim lógico dos dados** (após o último elemento válido). **Modificado: `-= 4`**. |

**Elemento:** Tamanho fixo de **4 bytes** (`sizeof(Element) == 4`, inferido pelo incremento `puVar2 + 1` e decremento final de 4).

---

### 4. Passo a Passo (Lógica do Algoritmo)
1.  **Carrega limites:** Obtém `pEnd` (fim atual do vetor) em `puVar1` a partir de `this + 0x8`.
2.  **Calcula ponteiro próximo:** Define `puVar2 = pTargetElement + 1` (aponta para o elemento **logo após** o alvo a ser removido).
3.  **Verifica se há elementos para mover:** Se `puVar2 == puVar1`, o alvo é o último elemento; pula para o passo 6.
4.  **Calcula delta de deslocamento:** `param_2 = pTargetElement - puVar2` (resultado: `-4`, distância fixa de um slot para trás).
5.  **Loop de deslocamento (Shift Left):**
    *   Copia `*puVar2` (elemento atual) para `puVar2 + param_2` (slot anterior, onde estava o alvo).
    *   Avança `puVar2` para o próximo elemento (`puVar2++`).
    *   Repete até `puVar2 == pEnd` (todos elementos posteriores movidos uma posição para esquerda).
6.  **Atualiza tamanho:** Decrementa `pEnd` em 4 bytes (`this + 0x8 -= 4`), efetivamente removendo o último slot (agora duplicado/lixo).
7.  **Retorno.**

---

### 5. Chamadas Importantes / Dependências
*   **Nenhuma chamada de função externa (`CALL`)** detectada no corpo.
*   Operação puramente de manipulação de memória (`MOV`, aritmética de ponteiros).
*   **Assunção Crítica:** Não há chamada de destrutor (`dtor`) para o elemento removido nem para os elementos movidos (bitwise copy / `memmove` semântica). Típico para tipos POD (inteiros, floats, ponteiros, handles Blitz3D).

---

### 6. Pseudocódigo Limpo (C Anotado)

```c
// Definição inferida da estrutura do container
typedef struct Container {
    void*       ppData;      // +0x0 (inferido, não usado aqui)
    int         capacity;    // +0x4 (inferido, não modificado)
    Element*    pEnd;        // +0x8 Ponteiro para o fim lógico (exclusivo)
} Container;

// Elemento genérico de 4 bytes (inferência)
typedef uint32_t Element; // ou void*, float, int, handle Blitz3D

// __thiscall: this em ECX, pTargetElement na stack
void __thiscall Vector_RemoveAt(Container* this, Element* pTargetElement)
{
    Element* pEnd = this->pEnd;           // puVar1 = *(this + 8)
    Element* pNext = pTargetElement + 1;  // puVar2 = param_2 + 4 (aritmética de ponteiro: +1 elemento = +4 bytes)

    // Se o elemento alvo NÃO é o último, precisa deslocar os seguintes
    if (pNext != pEnd)
    {
        // Loop equivalente a memmove(pTargetElement, pNext, (pEnd - pNext) * sizeof(Element));
        // Ghidra otimizou o offset constante (-4) para uma subtração prévia no registrador base (param_2).
        do {
            *pTargetElement = *pNext;     // *(param_2 + puVar2) = *puVar2
            pTargetElement++;
            pNext++;
        } while (pNext != pEnd);
    }

    // Decrementa o contador/tamanho lógico (move pEnd para trás um slot de 4 bytes)
    this->pEnd = (Element*)((char*)this->pEnd - 4); // *(this + 8) += -4
}
```

---

### 7. Observações Finais
*   **Segurança:** A função **não valida** se `pTargetElement` está dentro dos limites `[ppData, pEnd)`. Passar ponteiro inválido corrompe memória.
*   **Desempenho:** Implementação manual de `memmove` otimizada para tamanho fixo de 4 bytes. Compilador não usou `memmove`/`memcpy` intrínseco, provavelmente por otimização de tamanho ou alinhamento conhecido.
*   **Convenção Blitz3D:** Containers de handles/entidades (TList, TMap internos) usam exatamente este padrão de array contíguo de 4 bytes com ponteiro de fim em `+0x8`.