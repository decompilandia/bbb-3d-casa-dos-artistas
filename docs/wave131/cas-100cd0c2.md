# Relatório de Análise: `FUN_100cd0c2`

## 1. Informações Gerais
*   **Endereço:** `0x100cd0c2`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), recebe dois inteiros em registradores/pilha.
*   **Nome Provável:** `Entity_ExecuteMethod` ou `Object_CallMethodWithFlags` (inferência)
*   **Retorno:** `uint` (Booleano estendido: `0` para falha/erro, `1` para sucesso, ou código de erro no byte baixo).

---

## 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `pEntity` / `this` | `int *` / `struct Entity *` | Ponteiro para a estrutura do objeto/entidade chamadora. |
| `param_2` | `methodIndex` / `arg` | `int` | Índice do método a ser chamado ou argumento base, modificado por flags. |

---

## 3. Globais e Estruturas (Offsets)

### Global
*   **`DAT_101337d8`** (Offset `0x101337d8`): Variável global de erro/estado (`g_LastError` ou `g_EngineState`). Definida como `0xE` (14 decimal) em caso de falha na validação.

### Estrutura Principal (`param_1` / `pEntity`) — Tamanho mínimo: `0xC8` bytes
| Offset | Tipo | Nome Sugerido | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x10` | `uint` / `Handle` | `m_TypeHandle` / `m_ClassID` | Passado para `FUN_100c5798` para resolver descritor de tipo/classe. |
| `+0xC4` | `int **` / `VTable *` | `m_pVTable` / `m_MethodTable` | Ponteiro para tabela de funções virtuais (VTABLE). Usado para chamada indireta no offset `0x34`. |

### Estrutura Resolvida (`uVar2` / `pTypeInfo`) — Retorno de `FUN_100c5798`
| Offset | Tipo | Nome Sugerido | Uso no Código |
| :--- | :--- | :--- | :--- |
| `+0x124` | `uint` | `m_Flags` / `m_Properties` | Bitmask verificado para flags `0x10` e `0x40`. |

---

## 4. Chamadas Importantes
1.  **`FUN_100c5798(uint handle)`** → `pTypeInfo`
    *   Resolve um handle/tipo (offset `+0x10` da entidade) para um ponteiro de estrutura de metadados (TypeInfo/ClassDesc).
    *   Retorna `0` se inválido.
2.  **Chamada Virtual: `(**(code **)(*piVar1 + 0x34))(piVar1, param_2_modified)`**
    *   Chama a função no offset **`0x34`** da VTABLE apontada por `pEntity + 0xC4`.
    *   Convenção: `thiscall` (passa `piVar1` como `this`/`ECX`).
    *   Argumento: `param_2` potencialmente deslocado (multiplicado por 4 se ambas flags ativas).

---

## 5. Passo a Passo (Lógica)

1.  **Resolução de Tipo:** Obtém `pTypeInfo` chamando `FUN_100c5798` com o handle armazenado em `pEntity + 0x10`.
2.  **Validação Inicial:** Se `pTypeInfo` for nulo **OU** `pEntity + 0xC4` (VTABLE) for nulo → **Falha**.
    *   Define erro global `DAT_101337d8 = 0xE`.
    *   Retorna `0` (baixo byte zero, alto bytes lixo da variável `uVar2`).
3.  **Processamento de Flags (Modificação do Argumento):**
    *   Verifica flag `0x10` em `pTypeInfo + 0x124`. Se ativa: `param_2 = param_2 << 1` (multiplica por 2).
    *   Verifica flag `0x40` em `pTypeInfo + 0x124`. Se ativa: `param_2 = param_2 << 1` (multiplica por 2 novamente).
    *   *Resultado:* `param_2` pode ser `x1`, `x2` ou `x4` original.
4.  **Dispatch Virtual:** Chama o método virtual no offset `0x34` da VTABLE da entidade (`pEntity + 0xC4`), passando o `param_2` modificado.
5.  **Normalização do Retorno:**
    *   Se chamada virtual retorna `0` (sucesso/falso?): Retorna `1` (True).
    *   Se chamada virtual retorna não-zero: Retorna `0` (False).
    *   *Nota:* Lógica `'\x01' - (iVar3 != 0)` inverte o resultado booleano da chamada virtual.

---

## 6. Pseudocódigo Limpo (C Style)

```c
// Definições de estrutura (inferência baseada em offsets)
struct TypeInfo {
    // ... outros campos ...
    uint32_t m_Flags;        // Offset 0x124
};

struct Entity {
    // ... outros campos ...
    uint32_t m_TypeHandle;   // Offset 0x10
    // ... padding ...
    void**   m_pVTable;      // Offset 0xC4 (Ponteiro para VTABLE)
};

// Global
extern int g_LastError;      // DAT_101337d8

// Protótipos externos
TypeInfo* ResolveTypeInfo(uint32_t handle); // FUN_100c5798

// Offset 0x34 na VTABLE: typedef int (*MethodFunc)(void* thisPtr, int arg);

bool Entity_ExecuteMethod(Entity* pEntity, int methodArg)
{
    // 1. Resolve informações de tipo/classe
    TypeInfo* pTypeInfo = ResolveTypeInfo(pEntity->m_TypeHandle);
    
    // 2. Validação de ponteiros essenciais
    if (pTypeInfo == NULL || pEntity->m_pVTable == NULL) {
        g_LastError = 0xE; // Código de erro 14: "Invalid Entity State/Type"
        return false;
    }

    // 3. Ajusta argumento baseado em flags de tipo (inferência: flags de escala/índice)
    // Flag 0x10: Dobra o argumento
    if (pTypeInfo->m_Flags & 0x10) {
        methodArg <<= 1; 
    }
    // Flag 0x40: Dobra novamente (x4 total se ambas)
    if (pTypeInfo->m_Flags & 0x40) {
        methodArg <<= 1; 
    }

    // 4. Chamada Virtual: VTABLE[0x34 / 4] == VTABLE[13]
    // Assume convenção thiscall: (this, arg)
    int (*pMethod)(void*, int) = (int(*)(void*, int))pEntity->m_pVTable[13]; // 0x34 / 4 = 13
    int result = pMethod(pEntity->m_pVTable, methodArg); // piVar1 é o ponteiro da VTABLE (geralmente == this em C++ simples, mas aqui piVar1 = *(int**)(pEntity+0xC4))

    // 5. Inverte resultado booleano: Sucesso (0) -> True (1), Falha (!=0) -> False (0)
    return (result == 0);
}
```

---

## 7. Observações Finais
*   **Lógica de Retorno Invertida:** A função retorna `true` (1) se o método virtual retornar `0`. Isso sugere que o método virtual segue convenção de "retorna 0 em sucesso" (estilo `HRESULT` ou `errno`), e esta wrapper normaliza para booleano C padrão.
*   **`piVar1` vs `pEntity`:** O código passa `piVar1` (o ponteiro da VTABLE lido em `+0xC4`) como `this` para a chamada virtual, não `param_1` (o ponteiro da entidade base). Isso implica que a VTABLE *é* o objeto de contexto para esse método específico, ou que `+0xC4` aponta para um sub-objeto/componente.
*   **Flags `0x10` e `0x40`:** Comportamento aditivo (shifts sucessivos). Podem indicar níveis de indirecionamento (ex: array de arrays, ponteiro para ponteiro) ou multiplicadores de índice para diferentes tipos de dispatch.