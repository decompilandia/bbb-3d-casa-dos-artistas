## Relatório de Análise: `FUN_1000afe3`

### 1. Informações Gerais
*   **Endereço:** `0x1000AFE3`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), argumentos via pilha/registros (`param_1` em `ECX`/`pilha`, `param_2` em `EDX`/`pilha`).
*   **Tipo de Retorno:** `float10` (valor de ponto flutuante estendido de 80 bits / `long double` no x87 FPU), carregado via `FLD` de um `float` (32 bits) na memória.

### 2. Nome Provável (Inferência)
*   **`GetEntityFloatProperty`** ou **`GetMeshVertexData`** ou **`GetSurfaceProperty`**
*   *Raciocínio:* A função recebe um índice (`param_2`), acessa uma lista global indexada (`iVar1 + 4`), recupera um ponteiro para uma estrutura (`-4 + index * 4`), e lê um `float` no offset `+8` dessa estrutura. O call inicial `FUN_1000af7c` sugere validação ou preparação de contexto.

### 3. Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` (provavelmente `int` ou `Entity*`) | `entityHandle` / `context` | Handle da entidade, mesh, ou contexto de renderização. Passado para a função de validação. |
| `param_2` | `int` | `index` / `elementIndex` | Índice baseado em 0 usado para indexar um array de ponteiros global. |

### 4. Análise Passo a Passo
1.  **Validação/Setup (`FUN_1000af7c(param_1, param_2)`):**
    *   Chama função auxiliar com os mesmos argumentos.
    *   *Hipótese:* Verifica se `param_1` é válido, se `param_2` está dentro dos limites, ou inicializa estado necessário para o acesso seguro ao array global.
2.  **Obtenção da Raiz Global (`FUN_10047600()`):**
    *   Chama função sem argumentos que retorna um ponteiro base (`iVar1`).
    *   *Padrão Blitz3D:* Geralmente retorna o ponteiro para a estrutura global do "Mundo" (`World`), "RenderContext" ou gerenciador de recursos.
3.  **Acesso ao Array de Ponteiros (`*(int *)(iVar1 + 4)`):**
    *   Lê um ponteiro para um array (ou lista ligada tratada como array) localizado no **offset `+4`** da estrutura global retornada no passo 2.
4.  **Indexação (`-4 + param_2 * 4`):**
    *   Calcula o endereço do elemento `param_2` dentro do array.
    *   **Observação Crítica:** O uso de `-4` sugere que o array é **baseado em 1** (o índice 1 aponta para o início do buffer) ou que o ponteiro base aponta para *após* o header do array. Em C padrão (base 0), seria `param_2 * 4`. Aqui, índice `0` acessa `base - 4`.
5.  **Desreferenciação do Elemento (`*(int *)(...)`):**
    *   O array armazena **ponteiros** (32 bits) para estruturas de dados (entidades, vértices, superfícies, etc.).
6.  **Leitura do Float (`*(float *)(... + 8)`):**
    *   Acessa o **offset `+8`** da estrutura apontada pelo elemento do array.
    *   Lê um `float` (32 bits) desse local.
7.  **Retorno (`return (float10)...`):**
    *   Converte o `float` (32 bits) para `float10` (80 bits / `long double`) para retornar no registrador `ST(0)` da FPU.

### 5. Globais e Estruturas (Offsets Conhecidos)

#### Global: `g_pGlobalContext` (Retorno de `FUN_10047600`)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x0` | `unknown` | Campo desconhecido (provavelmente vtable ou flags). |
| `+0x4` | `void**` | **`ppElementArray`** - Ponteiro para array de ponteiros para elementos (entidades/superfícies/vértices). |

#### Estrutura: `Element` (Item do Array `ppElementArray[index]`)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x0` | `unknown` | Campos desconhecidos (0, 4). |
| `+0x8` | `float` | **`targetFloatValue`** - Valor de ponto flutuante lido (ex: coordenada X/Y/Z, U/V, peso, raio, tempo). |

### 6. Chamadas Importantes
| Endereço | Nome Original | Nome Sugerido (Inferência) | Propósito |
| :--- | :--- | :--- | :--- |
| `0x1000AF7C` | `FUN_1000af7c` | `ValidateEntityIndex` / `PrepareAccess` | Valida `param_1` e `param_2`; possivelmente lança erro ou clampa índice se inválido. |
| `0x10047600` | `FUN_10047600` | `GetGlobalContext` / `GetWorldPtr` | Retorna singleton global (World/Context) contendo listas mestras. |

### 7. Pseudocódigo Limpo (C Style)

```c
// Tipos inferidos para clareza
typedef struct GlobalContext GlobalContext;
typedef struct Element Element;

// Estrutura global (parcial)
struct GlobalContext {
    char _pad_0[4];           // +0x0
    Element** ppElementArray; // +0x4  Array de ponteiros para Element
    // ...
};

// Estrutura do elemento indexado (parcial)
struct Element {
    char _pad_0[8];   // +0x0 .. +0x7
    float valueAt8;   // +0x8  Valor alvo (float)
    // ...
};

// Protótipos das chamadas externas
void ValidateEntityIndex(void* entityHandle, int index); // FUN_1000af7c
GlobalContext* GetGlobalContext(void);                   // FUN_10047600

/**
 * Recupera um valor float específico (offset +8) de um elemento indexado
 * dentro da lista mestra do contexto global.
 *
 * @param entityHandle Handle de contexto/entidade (usado apenas para validação).
 * @param index        Índice do elemento (aparentemente base 1 devido ao -4 no offset).
 * @return             Valor float promovido para long double (float10).
 */
long double GetElementFloatValue(void* entityHandle, int index)
{
    // 1. Validação de segurança/limites (pode crashear ou logar erro se inválido)
    ValidateEntityIndex(entityHandle, index);

    // 2. Obtém contexto global (World/RenderContext)
    GlobalContext* pGlobal = GetGlobalContext();

    // 3. Acessa o array de ponteiros para elementos (offset +4)
    //    NOTA: A aritmética '-4 + index * 4' implica índice base 1.
    //    Se index == 1 -> acessa pGlobal->ppElementArray[0]
    //    Se index == 0 -> acessa memória antes do array (perigoso se não validado).
    Element* pTargetElement = pGlobal->ppElementArray[index - 1]; 

    // 4. Lê o float no offset +8 da estrutura do elemento
    float rawValue = pTargetElement->valueAt8;

    // 5. Retorna promovido para float10 (long double) conforme ABI x87
    return (long double)rawValue;
}
```

---

### Observações Finais
*   **Indexação Base 1 (Inferência Forte):** A expressão `*(int *)(*(int *)(iVar1 + 4) + -4 + param_2 * 4)` é o forte indicador de que `param_2` espera valores começando em **1** (estilo Lua/BlitzBasic arrays ou contagem humana), não 0. A validação em `FUN_1000af7c` *deve* garantir `param_2 >= 1`.
*   **Tipo de Retorno:** O uso de `float10` (80 bits) é padrão do compilador Blitz3D (BBB3D) para funções que retornam `Float` na linguagem BlitzBasic, mapeado para `long double` no C/x87.
*   **`param_1` não usado no cálculo final:** O handle `param_1` é passado apenas para `ValidateEntityIndex`. Isso sugere que a função é um método de instância (`Entity.GetFloatProperty(index)`) onde a validação checa se o índice pertence àquela entidade, mas o dado real vem de um pool global.