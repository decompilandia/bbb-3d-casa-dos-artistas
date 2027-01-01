# Relatório de Análise: `FUN_1002dfab`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x1002dfab`
*   **Nome Provável:** `CheckEntityTypeOrFlag` (inferência) / `IsValidEntityType`
*   **Assinatura:** `bool __cdecl FUN_1002dfab(int entityPtr)`
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB3D x86)

## 2. Parâmetros
| Nome (inferência) | Tipo | Descrição |
| :--- | :--- | :--- |
| `entityPtr` | `int` (ponteiro) | Ponteiro para a estrutura de uma entidade/objeto do jogo (provavelmente `TEntity` ou similar). |

## 3. Globais e Estruturas (Offsets)

| Endereço / Offset | Tipo | Nome Provável / Descrição | Uso na Função |
| :--- | :--- | :--- | :--- |
| `param_1 + 0x4` | `undefined1 *` (ponteiro) | **`entity->typePtr`** ou **`entity->classInfo`** | Offset 4 da estrutura da entidade. Aponta para dados de tipo/classe. |
| `DAT_100d1424` | `undefined1 *` | **`g_defaultTypePtr`** ou **`g_globalTypeInfo`** | Fallback global usado se o ponteiro no offset 4 for nulo. |
| `DAT_100d1108` | `int (*)(undefined1 *)` (function pointer) | **`g_typeCheckCallback`** / `bbEntityType` (inferência) | Ponteiro para função de verificação de tipo (provavelmente importada do runtime Blitz3D). |

**Estrutura Inferida da Entidade (Parcial):**
```c
struct TEntity { // (inferência)
    // +0x0: vtable / flags / next pointer
    void* typePtr;        // +0x4: Ponteiro para info de tipo/classe (pode ser NULL)
    // ...
};
```

## 4. Chamadas Importantes
1.  **`(*DAT_100d1108)(puVar1)`** (Endereço `0x100d1108`)
    *   Função de callback/runtime do Blitz3D.
    *   Recebe o ponteiro de tipo (`puVar1`).
    *   Retorna `int` (booleano: 0 = falso, !=0 = verdadeiro).
    *   Provavelmente verifica se o tipo corresponde a um critério específico (ex: "é um jogador?", "é colidível?", "é do tipo X?").

## 5. Passo a Passo (Lógica da Função)

1.  **Carrega Ponteiro de Tipo:** Lê o ponteiro no offset `+0x4` da estrutura da entidade passada em `param_1`.
2.  **Verifica Nulo (Fallback):** Se o ponteiro lido for `NULL` (0x0), substitui pelo endereço global `DAT_100d1424` (tipo padrão/global).
3.  **Executa Verificação:** Chama a função apontada por `DAT_100d1108` passando o ponteiro de tipo resolvido (seja o da entidade, seja o global).
4.  **Retorna Resultado:** Converte o retorno `int` da callback para `bool` (verdadeiro se != 0).

## 6. Pseudocódigo Limpo

```c
// Globals (Endereços originais mantidos)
extern void* g_defaultTypePtr;       // DAT_100d1424
extern int (*g_typeCheckFunc)(void*); // DAT_100d1108

// Estrutura parcial da entidade (inferência)
struct Entity {
    char _pad[4];
    void* typeInfo; // Offset +0x4
};

bool CheckEntityType(Entity* entity)
{
    // 1. Obtém ponteiro de tipo da entidade (offset +4)
    void* typePtr = entity->typeInfo;

    // 2. Fallback para tipo global se nulo
    if (typePtr == NULL) {
        typePtr = g_defaultTypePtr;
    }

    // 3. Chama callback de verificação de tipo do runtime Blitz3D
    int result = g_typeCheckFunc(typePtr);

    // 4. Retorna true se resultado não-zero
    return result != 0;
}
```

## 7. Observações Finais
*   A função atua como um *wrapper* seguro para uma verificação de tipo do engine Blitz3D.
*   O uso de `DAT_100d1108` (ponteiro de função em dado global) é característico de como o BBB3D/Blitz3D lida com chamadas de runtime exportadas da DLL principal (`bb3d.dll` ou similar) para o executável do jogo.
*   O fallback `DAT_100d1424` sugere que entidades podem não ter tipo explícito definido (ex: entidades "raw" ou raiz de hierarquia), recorrendo a um tipo base global.