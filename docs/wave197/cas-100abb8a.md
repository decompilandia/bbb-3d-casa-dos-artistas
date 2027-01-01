# Relatório de Análise: `FUN_100abb8a`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100abb8a`
*   **Nome Provável:** `GetEntityFieldPtr_0x13c` ou `GetEntityDataOffset_316` (inferência)
*   **Assinatura:** `int __cdecl FUN_100abb8a(int *entityPtr)`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, argumento na stack/registrador `ECX`/`EAX` dependendo do otimizador, aqui tratado como ponteiro único).

## 2. Parâmetros
| Nome (Decompilado) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` | Ponteiro para uma estrutura de entidade/objeto do motor (inferência: `TEntity *` ou similar do Blitz3D). |

## 3. Variáveis Locais
| Nome (Decompilado) | Tipo | Descrição |
| :--- | :--- | :--- |
| `uVar1` | `uint` | Armazena o retorno de `FUN_100aba3f` (provavelmente um tipo, ID ou flag de validação). |

## 4. Estruturas e Offsets (Globais/Heap)
| Offset | Tamanho | Contexto | Notas |
| :--- | :--- | :--- | :--- |
| `+0x0` | 4 bytes | `*param_1` | Base do objeto (provavelmente vtable ou ponteiro para dados principais). |
| `+0x13c` | 4 bytes | `*param_1 + 0x13c` | **Offset alvo:** Campo acessado se validação passar. Offset decimal **316**. (inferência: campo de dados específico da entidade, ex: `userData`, `scriptObject`, `next`, etc.). |

## 5. Chamadas Importantes
| Endereço | Nome (Decompilado) | Assinatura Estimada | Propósito |
| :--- | :--- | :--- | :--- |
| `0x100aba3f` | `FUN_100aba3f` | `uint __cdecl FUN_100aba3f(int *entity)` | **Validação/Classificação:** Retorna valor comparado com `0x10` (16). Provavelmente obtém o "tipo" da entidade ou um índice de classe. |

## 6. Passo a Passo (Lógica Reversa)
1.  **Verificação de Ponteiro Nulo:** Testa se `param_1` é diferente de `NULL` (`0x0`). Se nulo, salta para retorno `0`.
2.  **Chamada de Validação:** Chama `FUN_100aba3f(param_1)` e armazena resultado em `uVar1`.
3.  **Comparação de Tipo/Flag:** Compara `uVar1` com `0x10` (16 decimal).
    *   **Caminho Verdadeiro (`uVar1 < 16`):** Calcula endereço `*param_1 + 0x13c` e retorna esse valor (ponteiro para campo interno).
    *   **Caminho Falso (`uVar1 >= 16`):** Retorna `0` (falha na validação de tipo).
4.  **Retorno Padrão:** Se `param_1` era nulo ou validação falhou, retorna `0`.

## 7. Pseudocódigo Limpo (C Style)

```c
// Inferência: Estrutura base da entidade (opaco)
typedef struct EntityBase EntityBase;

// Offset 0x13c (316) dentro da estrutura apontada pelo primeiro DWORD da entidade
#define OFFSET_TARGET_FIELD 0x13c

// Limite de tipo válido (exclusivo)
#define MAX_VALID_TYPE_ID 16 

/**
 * @brief Obtém ponteiro para campo específico (offset 0x13c) se entidade for de tipo válido.
 * 
 * @param entityPtr Ponteiro para a estrutura da entidade (TEntity *).
 * @return int* Ponteiro para o campo (void* / int*) ou NULL se inválido.
 * 
 * @note FUN_100aba3f parece retornar um TypeID. Apenas tipos < 16 permitem acesso.
 */
int *GetEntityFieldPtr_0x13c(int *entityPtr)
{
    // 1. Valida ponteiro de entrada
    if (entityPtr == NULL) {
        return NULL;
    }

    // 2. Obtém ID do tipo / classe da entidade (inferência)
    unsigned int typeId = FUN_100aba3f(entityPtr);

    // 3. Verifica se tipo está no range permitido [0, 15]
    if (typeId < MAX_VALID_TYPE_ID) {
        // 4. Retorna endereço do campo alvo: 
        //    Dereferencia o primeiro ponteiro da entidade (*entityPtr) e soma offset 0x13c.
        return (int *)(*entityPtr + OFFSET_TARGET_FIELD);
    }

    // 5. Tipo inválido ou fora do range
    return NULL;
}
```

## 8. Observações Finais
*   A função atua como um **getter seguro** para um campo específico (`+0x13c`) protegido por verificação de tipo (`FUN_100aba3f`).
*   O uso de `*param_1 + 0x13c` sugere que `param_1` aponta para uma estrutura que contém um ponteiro para o bloco de dados principal (ex: `Entity -> DataBlock -> Field`), ou que a vtable/base aponta para o início dos dados da instância.
*   O limite `0x10` (16) sugere um sistema com número fixo de tipos de entidade "básicos" ou "scriptáveis" que possuem esse campo.