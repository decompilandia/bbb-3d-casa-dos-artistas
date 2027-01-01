## Relatório de Análise: `FUN_100ac90d`

### 1. Informações Gerais
*   **Endereço:** `0x100ac90d`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), recebe 1 argumento na stack/registrador.
*   **Tipo de Retorno:** `int` (endereço de memória/ponteiro).

### 2. Nome Provável
*   `GetObjectDataPtr` (inferência)
*   `GetEntityUserData` (inferência)
*   `CalculateStructOffset` (inferência)
*   *Raciocínio:* A função pega o primeiro DWORD do objeto passado (`*param_1`), passa para uma função auxiliar (`FUN_100ac9a6`) que parece preencher uma estrutura local (`local_14`), e retorna o primeiro campo dessa estrutura somado a `0x10`. Isso sugere navegação em uma estrutura de dados (entidade, nó, malha) para obter o ponteiro para um bloco de dados específico (ex: user data, vertex buffer, collision data).

### 3. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `undefined4 *` (provavelmente `int *` ou `Entity *`) | Ponteiro para uma estrutura de objeto/entidade. O código acessa `*param_1` (primeiro DWORD). |

### 4. Variáveis Locais e Estruturas (Offsets)
| Nome (Original) | Tipo/Tamanho | Offset Relativo (EBP) | Descrição |
| :--- | :--- | :--- | :--- |
| `local_14` | `int [2]` (8 bytes) | `-0x14` | Buffer de saída da função `FUN_100ac9a6`. `local_14[0]` usado no retorno. |
| `local_c` | `undefined4` (4 bytes) | `-0xC` | Armazena `*param_1` (valor do primeiro campo do objeto de entrada). |
| `local_8` | `undefined4` (4 bytes) | `-0x8` | Inicializado com `0`. Passado como segundo argumento para `FUN_100ac9a6` (provavelmente índice, flag ou ponteiro de saída secundário). |

### 5. Chamadas Importantes
| Endereço | Função | Argumentos | Convenção | Retorno | Descrição |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0x100ac9a6` | `FUN_100ac9a6` | `1. &local_14` (out), `2. &local_c` (in) | Provavelmente `__cdecl` | `void` (presumido) | Função auxiliar que processa o valor em `local_c` (derivado do objeto) e preenche `local_14`. Parece uma lookup ou cálculo de offset interno. |

### 6. Passo a Passo (Análise Lógica)
1.  **Carrega Ponteiro Base:** Lê o primeiro DWORD (offset `0x0`) do objeto passado em `param_1` e armazena em `local_c`.
2.  **Inicializa Flag/Índice:** Zera `local_8` (offset `-0x8`).
3.  **Chamada Auxiliar:** Chama `FUN_100ac9a6` passando o endereço de `local_14` (para receber resultado) e o endereço de `local_c` (valor de entrada). `local_8` não é passado explicitamente nos argumentos visíveis, mas está adjacente na stack; porém, a assinatura da chamada mostra apenas 2 argumentos (`local_14`, `&local_c`).
4.  **Calcula Retorno:** Pega o primeiro inteiro resultante em `local_14[0]` e soma `0x10` (16 bytes).
5.  **Retorna:** Devolve o endereço calculado.

### 7. Pseudocódigo Limpo

```c
// Inferência: Retorna ponteiro para sub-estrutura (ex: UserData, MeshData, CollisionData) 
// a partir do handle/ponteiro base da entidade.
int __cdecl GetSubStructurePointer(int *pEntity)
{
    int   resultBuffer[2]; // local_14
    DWORD dwBaseValue;     // local_c
    DWORD dwZeroFlag;      // local_8 (inferência: não usado diretamente na call visível)

    // 1. Pega o valor do primeiro campo da entidade (geralmente ponteiro para vtable ou struct interna)
    dwBaseValue = *pEntity; 
    dwZeroFlag = 0;

    // 2. Resolve o ponteiro base para um endereço intermediário (local_14[0])
    // FUN_100ac9a6 parece fazer: local_14[0] = LookupInternal(dwBaseValue);
    ResolveInternalPointer(&resultBuffer, &dwBaseValue); // FUN_100ac9a6

    // 3. Retorna offset 0x10 a partir do endereço resolvido
    // Típico de: pInternalStruct->pUserData (se pUserData está em +0x10)
    return resultBuffer[0] + 0x10; 
}
```

### 8. Observações Finais
*   A função `FUN_100ac9a6` é crítica para entender a lógica completa; sem ela, não se sabe se `local_14[0]` é um ponteiro absoluto, um handle ou um offset relativo.
*   O offset `+0x10` no retorno é forte indicativo de acesso a um membro específico de uma estrutura C++ (ex: `Entity->pMesh` ou `Node->pUserData`).
*   `local_8` é inicializado mas não passado explicitamente na chamada `FUN_100ac9a6(local_14, &local_c)` segundo a descompilação; pode ser lixo de stack ou usado internamente pela função chamada via registrador/global (inferência).