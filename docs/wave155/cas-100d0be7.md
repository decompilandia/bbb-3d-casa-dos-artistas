# Relatório de Análise: `FUN_100d0be7` (Blitz3D - BBB3D/Casa dos Artistas)

## 1. Nome Provável
**`CleanupEntityList`** ou **`ReleaseActiveEntities`** (inferência)
*   A função itera sobre um array global, verifica se o slot está ocupado (ponteiro não nulo), chama uma função de liberação/descarte para esse objeto e zera o slot.

## 2. Parâmetros
**Nenhum** (`void`).
*   A função opera exclusivamente sobre estado global.

## 3. Análise Passo a Passo

1.  **Obtenção do Limite/Contagem**: Chama a função apontada por `DAT_1010039c` (provavelmente `GetEntityCount` ou `GetMaxEntities`) para obter o número total de iterações (`iVar2`).
2.  **Verificação Inicial**: Se a contagem retornada for `<= 0`, a função retorna imediatamente sem fazer nada.
3.  **Inicialização do Iterador**:
    *   `iVar3` (índice do loop) = 0.
    *   `piVar4` (ponteiro para o slot atual) = `&DAT_10138bf0` (início do array global de entidades/objetos).
4.  **Loop Principal** (`do-while`):
    *   **Checa Slot**: Verifica se `*piVar4 != 0` (slot ocupado).
    *   **Libera Recurso**: Se ocupado, chama a função apontada por `DAT_101003a0` (provavelmente `FreeEntity` ou `DeleteObject`) passando o ponteiro do objeto (`*piVar4`).
    *   **Limpa Slot**: Zera a entrada no array (`*piVar4 = 0`).
    *   **Incremento**: Avança o índice (`iVar3++`) e o ponteiro do array (`piVar4 += 0x4D`).
    *   **Atualização de Limite**: Chama `DAT_1010039c` *novamente* a cada iteração para reavaliar `iVar2` (contagem dinâmica).
    *   **Condição de Saída**: Continua enquanto `iVar3 < iVar2`.

## 4. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo Inferido | Descrição | Observações |
| :--- | :--- | :--- | :--- |
| **`DAT_1010039c`** | `int (*)(void)` | **Function Pointer: `GetEntityCount` / `GetMaxEntities`** | Chamada no início e a cada iteração. Retorna `int` (contagem atual). |
| **`DAT_101003a0`** | `void (*)(int)` | **Function Pointer: `FreeEntity` / `ReleaseObject`** | Recebe o ponteiro do objeto (`int`/`void*`) para liberação. |
| **`DAT_10138bf0`** | `int[0x4D][]` ou `EntitySlot[]` | **Array Global: `g_EntityTable` / `g_ObjectSlots`** | Base do array de ponteiros para entidades. |
| **`0x4D` (77 decimal)** | `size_t` | **Stride / Tamanho do Slot** | O ponteiro `piVar4` avança `0x4D` *inteiros* (4 bytes) = **308 bytes por slot**. Sugere uma struct grande (`Entity` ou `TEntity` do Blitz3D) armazenada inline ou um slot com metadados extensos. (inferência) |

### Estrutura do Slot (Inferência baseada no Stride 0x4D)
```c
// Tamanho total: 0x4D * 4 = 308 bytes
struct EntitySlot { // (inferência)
    void* pObject;        // Offset 0x00 (o que é verificado e passado para FreeEntity)
    // ... 76 ints adicionais (304 bytes) ...
    // Provavelmente contém: matriz de transformação, bounding box, flags, ponteiros para mesh/texture, lista de filhos, etc.
};
```

## 5. Chamadas Importantes (Function Pointers)

1.  **`DAT_1010039c()`** -> `GetCount()`
    *   **Convenção**: `cdecl` (limpeza do stack pelo caller, padrão Blitz3D/x86).
    *   **Retorno**: `int` (número de slots válidos/ativos no frame atual).
    *   **Efeito Colateral**: Pode alterar estado interno (contagem dinâmica).

2.  **`DAT_101003a0(int pEntity)`** -> `FreeEntity(pEntity)`
    *   **Convenção**: `cdecl`.
    *   **Argumento**: Ponteiro para a instância da entidade (valor lido em `*piVar4`).
    *   **Responsabilidade**: Desalocar memória, liberar recursos gráficos (VBs, Textures), remover de cenas/físicas.

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Globals (Resolved Addresses)
typedef int (*GetCountFunc_t)(void);
typedef void (*FreeEntityFunc_t)(void* pEntity);

GetCountFunc_t    g_pfnGetEntityCount   = (GetCountFunc_t)   0x1010039c; // DAT_1010039c
FreeEntityFunc_t  g_pfnFreeEntity       = (FreeEntityFunc_t) 0x101003a0; // DAT_101003a0

// Array de slots de entidade (Base: 0x10138bf0)
// Stride = 0x4D ints = 308 bytes
#define ENTITY_SLOT_STRIDE 0x4D 
void** g_ppEntitySlots = (void**)0x10138bf0; // DAT_10138bf0 (tratado como array de ponteiros para o objeto)

void CleanupEntityList(void)
{
    int currentCount;
    int index = 0;
    void** ppCurrentSlot = g_ppEntitySlots;

    // 1. Obtem contagem inicial
    currentCount = g_pfnGetEntityCount();
    
    // 2. Loop enquanto houver slots para processar
    // Nota: A contagem é reavaliada a CADA iteração (currentCount = g_pfnGetEntityCount() no final do loop)
    while (index < currentCount) 
    {
        // 3. Verifica se o slot contém uma entidade válida
        if (*ppCurrentSlot != NULL)
        {
            // 4. Libera a entidade (Chama Blitz3D FreeEntity interno)
            g_pfnFreeEntity(*ppCurrentSlot);
            
            // 5. Zera o slot para evitar double-free ou dangling pointers
            *ppCurrentSlot = NULL;
        }

        // 6. Avança para o próximo slot
        index++;
        // Aritmética de ponteiro: ppCurrentSlot += ENTITY_SLOT_STRIDE (em unidades de int/4bytes)
        // Como ppCurrentSlot é void**, o incremento é em sizeof(void*) normalmente.
        // O código original faz: piVar4 = piVar4 + 0x4D (onde piVar4 é int*).
        // Como g_ppEntitySlots é void**, fazemos cast para byte* para aritmética correta:
        ppCurrentSlot = (void**)((char*)ppCurrentSlot + (ENTITY_SLOT_STRIDE * sizeof(int)));

        // 7. Reavalia limite (Contagem dinâmica - entidades podem ser adicionadas/removidas durante FreeEntity)
        currentCount = g_pfnGetEntityCount();
    }
}
```

---

### Observações Finais (Inferências)
1.  **Contagem Dinâmica**: A re-leitura de `currentCount` dentro do loop (`(*pcVar1)()`) é um padrão defensivo. Se `FreeEntity` remover a entidade de uma lista ligada global que `GetEntityCount` percorre, a contagem diminui. Se `FreeEntity` disparar callbacks que criam novas entidades, a contagem aumenta. O loop processa até o "final" atual da lista a cada passo.
2.  **Stride `0x4D`**: O valor `77` inteiros (308 bytes) é muito específico do layout de `TEntity` do Blitz3D (provavelmente inclui matriz 4x4 (64 bytes), vetores, flags, ponteiros para mesh, shader, lista de filhos/irmãos, dados de física, etc.).
3.  **Zerar Slot (`*piVar4 = 0`)**: Essencial para evitar que o coletor de lixo ou o renderizador tentem acessar ponteiros inválidos no frame seguinte, já que a memória do objeto foi devolvida ao allocator pelo `FreeEntity`.
4.  **Contexto "Casa dos Artistas"**: Provavelmente chamado na transição de fases (`ChangeLevel`), ao sair do jogo (`EndGame`) ou ao resetar a cena (`ResetScene`).