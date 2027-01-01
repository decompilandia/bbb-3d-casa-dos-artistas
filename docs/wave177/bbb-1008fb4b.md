# Relatório de Análise: `FUN_1008fb4b`

## 1. Informações Gerais
*   **Endereço:** `0x1008FB4B`
*   **Nome Provável:** `Entity_InitVTable_CustomType` (inferência) / `SetupEntityCallbacks`
*   **Convenção de Chamada:** `__cdecl` / `__stdcall` (típico Blitz3D: `this` em `param_1`)
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` / `Entity*` | Ponteiro para a estrutura da entidade/objeto (`this`). Offset base da instância. |

## 3. Análise Passo a Passo
A função popula uma **tabela de funções virtuais (vtable)** ou array de callbacks interna à estrutura da entidade, começando no offset `0x169`. Cada escrita atribui o endereço de uma rotina específica (handler) a um slot da tabela.

1.  **Offset `0x169`**: Recebe endereço de `LAB_1008FC38` (Handler 0).
2.  **Offset `0x16D`**: Recebe endereço de `LAB_1008FCCC` (Handler 1).
3.  **Offset `0x171`**: Recebe endereço de `FUN_1008FD25` (Handler 2).
4.  **Offset `0x175`**: Recebe endereço de `FUN_1008FEA9` (Handler 3).
5.  **Offset `0x179`**: Recebe endereço de `LAB_1008FFFB` (Handler 4).
6.  **Retorno**: `void`.

## 4. Estrutura da Entidade (Offsets Mapeados)
> **Nota:** A estrutura base (`Entity`) do Blitz3D costuma ter tamanho ~0x160-0x180 bytes antes de dados customizados. Estes offsets sugerem uma **vtable estendida** ou array de callbacks específico deste tipo de entidade (inferência).

| Offset (Hex) | Offset (Dec) | Tipo | Nome Sugerido (inferência) | Função Atribuída |
| :--- | :--- | :--- | :--- | :--- |
| `+0x169` | +361 | `void*` / `code*` | `callback_0` / `vfunc_0` | `LAB_1008FC38` |
| `+0x16D` | +365 | `void*` / `code*` | `callback_1` / `vfunc_1` | `LAB_1008FCCC` |
| `+0x171` | +369 | `code*` | `callback_2` / `vfunc_2` | `FUN_1008FD25` |
| `+0x175` | +373 | `code*` | `callback_3` / `vfunc_3` | `FUN_1008FEA9` |
| `+0x179` | +377 | `void*` / `code*` | `callback_4` / `vfunc_4` | `LAB_1008FFFB` |

*Espaçamento entre slots: 4 bytes (ponteiros 32-bit).*

## 5. Chamadas Importantes / Funções Referenciadas
Estas são as rotinas instaladas como callbacks. **Não são chamadas aqui**, apenas referenciadas (ponteiros copiados).

| Endereço | Nome Atual | Provável Papel (inferência baseada em padrões Blitz3D) |
| :--- | :--- | :--- |
| `0x1008FC38` | `LAB_1008FC38` | **Update/Think** ou **Render** (Loop principal). |
| `0x1008FCCC` | `LAB_1008FCCC` | **Collision Response** ou **Message Handler**. |
| `0x1008FD25` | `FUN_1008FD25` | **Destructor / Free / Cleanup** (Nome `FUN_` sugere lógica complexa). |
| `0x1008FEA9` | `FUN_1008FEA9` | **Init / Spawn / Reset** (Nome `FUN_` sugere lógica complexa). |
| `0x1008FFFB` | `LAB_1008FFFB` | **Anim/Frame Update** ou **Save/Serialize**. |

## 6. Pseudocódigo Limpo (Reconstruído)

```c
// Definição da estrutura parcial da Entidade (inferência)
typedef struct Entity {
    // ... campos base do Blitz3D (0x0 - 0x168) ...
    
    // Tabela de Callbacks / VTable Estendida (início em 0x169)
    void*   callback_0; // 0x169
    void*   callback_1; // 0x16D
    void (*callback_2)(struct Entity*); // 0x171
    void (*callback_3)(struct Entity*); // 0x175
    void*   callback_4; // 0x179
    // ...
} Entity;

// Protótipos dos Handlers (assinaturas inferidas)
void Handler_1008FC38(Entity* self);      // LAB_1008FC38
void Handler_1008FCCC(Entity* self);      // LAB_1008FCCC
void Handler_1008FD25(Entity* self);      // FUN_1008FD25
void Handler_1008FEA9(Entity* self);      // FUN_1008FEA9
void Handler_1008FFFB(Entity* self);      // LAB_1008FFFB

// Função Analisada
void Entity_InitVTable_CustomType(Entity* entity) // FUN_1008FB4B
{
    // Instala ponteiros para os handlers específicos deste tipo de entidade
    entity->callback_0 = &Handler_1008FC38;
    entity->callback_1 = &Handler_1008FCCC;
    entity->callback_2 = &Handler_1008FD25;
    entity->callback_3 = &Handler_1008FEA9;
    entity->callback_4 = &Handler_1008FFFB;
    
    return;
}
```

## 7. Observações Finais
*   Esta é uma **função de inicialização de tipo (Type Initializer)**. Ela é chamada uma vez por instância (provavelmente dentro do construtor/`CreateEntity` customizado) para vincular o comportamento polimórfico.
*   O uso de `LAB_` vs `FUN_` no Ghidra sugere que `LAB_` são blocos básicos simples (provavelmente `jmp` direto ou `ret`) e `FUN_` são sub-rotinas com prólogo/epílogo completo.
*   A ausência de escrita no offset `0x168` (ponteiro vtable principal do Blitz3D) indica que esta tabela é **suplementar** ou específica de um sistema customizado (ex: sistema de IA, script, ou física proprietário do mod "Casa dos Artistas").