# Relatório de Análise de Função Descompilada

## 1. Identificação
- **Nome Provável**: `GameEntity_Reset` ou `Actor_InitializeState`
- **Motivo**: A função limpa estruturas, zera contadores, reseta estados e reinicializa listas de forma massiva. É um procedimento típico de "reset" de entidade em motores de jogos (como Blitz3D).
- **Callbacks**: A presença de uma chamada de função em `[entity + 0x608]` sugere fortemente que `param_1` é uma estrutura de classe/objeto (entidade do jogo).

## 2. Parâmetros
- **`param_1` (int)**: Ponteiro para a estrutura da Entidade/Objeto do jogo.
  - Inferido como ponteiro devido aos múltiplos acessos de offsets (`+ 0xb44`, `+ 0x5f4`, etc.).

## 3. Passo a Passo da Execução
1.  **Verificações de Integridade**:
    - Verifica condições globais (handle de janela e event loop).
    - Define códigos de erro global (`DAT_101337d8`) como `0` (erro), `2` (não inicializado) ou `14` (parâmetro inválido/flag nula).
2.  **Processamento de Eventos Pendentes**:
    - Se o sistema estiver em certo estado, esvazia uma fila de eventos (loop `while` chamando `FUN_100d6c26`).
3.  **Reset de Flags Básicas**:
    - Zera diversos campos da entidade (offsets `0x5f4`, `0x5f0`, etc.).
    - Copia valores de configuração padrão de offsets menores para offsets de estado.
4.  **Reset de Sub-entidades Aninhadas**:
    - Verifica ponteiros para sub-estruturas (ex: física, renderização) em offsets `0x618`, `0x61c`, `0x614` e zera campos nelas (`+ 0x50c`, `+ 0x510`).
5.  **Limpeza de Array Alocado**:
    - Existe um array de ponteiros em `param_1 + 0x620` com 256 elementos (`0x100`).
    - Itera sobre todos eles zerando os mesmos campos (`0x50c`, `0x510`).
    - Inferência: Limpeza de uma lista de "filhos" ou "componentes" anexados à entidade.
6.  **Loop de Inicialização Secundário**:
    - Executa um loop complexo entre os offsets `0x10c` e `0x50c` nas sub-entidades.
    - Inicializa campos com um valor global (`_DAT_101004d0`) e zera bytes sequenciais.
7.  **Callback de Inicialização Customizada**:
    - Verifica se existe uma função de callback em `entity + 0x608`.
    - Se existir, executa. Se falhar, pula para o retorno.
8.  **Inicialização de Pool de Memória**:
    - Usa `_memset` para limpar um buffer de tamanho equivalente a `count * 0x7c`.
    - Preenche uma lista encadeada ou pool de objetos (`param_1 + 0x140`) inicializando ponteiros internos (`next`, `prev`?).
9.  **Finalização**:
    - Define uma flag final como `1` (sucesso/ativo).
    - Armazena um parâmetro externo e retorna.

## 4. Globais e Estruturas (Offsets)

### Globais Inferidas
- **`PTR_DAT_1011b8c4`**: Ponteiro para a estrutura global do motor (`Global_Engine_State`).
  - `+0x30`: Contexto atual? (ex: `iVar3`).
  - `+0x48`: Handle da janela ou estado do dispositivo? Se 0, jogo não iniciado.
  - `+0x1c`: Verificação de estado/thread.
- **`DAT_101337d8`**: Variável global de **Código deErro** (`Last_Error_Code`).
- **`_DAT_101004d0`**: Dado global estático, possivelmente ponteiro nulo ou valor padrão.

### Estrutura `Entity` (param_1)
- `+0xb44`: Flag de status (char). Se nulo, entidade inválida.
- `+0x140`: Ponteiro para Array/Lista de Sub-objetos.
- `+0x160`: Contador de elementos do array.
- `+0x168`: Parâmetro de inicialização (passthrough).
- `+0x1ec`: Fonte de valor inicial.
- `+0x618`, `+0x61c`, `+0x614`: Ponteiros para Sub-sistemas anexados (ex: Collider, Mesh).
- `+0x620`: Array de 256 ponteiros para outros objetos (ex: Slots de inventário ou lista de hits).
- `+0x608`: **Ponteiro de Função (VTable ou Callback)**. Executado durante o init.
- `+0x50c`, `+0x510`: Campos comuns em sub-estruturas (zerados).
- `+0x5cc` a `+0x5f4`: Campos de estado variados.

## 5. Chamadas Importantes
- **`FUN_100ce919()`**: `System_GetTicks()` ou `GetSystemState()`. Checada frequentemente.
- **`FUN_100d6c26(1)`**: `System_ProcessEvents()` ou `PollInput()`. Loop de limpeza.
- **`FUN_100cb181` / `FUN_100cb295`**: Funções de preparação/reset específicas da entidade.
- **`_memset`**: Limpeza padrão de buffers.
- Callback em `+0x608`: Função de script ou método virtual `OnReset()`.

## 6. Pseudocódigo Limpo

```c
// Tipos Inferidos
typedef void (*EntityCallback)(void* entity);
typedef struct Entity {
    // ... padding ...
    byte is_active;               // +0xb44
    // ...
    void** objects_list_ptr;      // +0x140
    int   objects_count;          // +0x160
    void* init_data;              // +0x168
    // ...
    void* subsystem_a;            // +0x614
    void* subsystem_b;            // +0x618
    void* subsystem_c;            // +0x61c
    void* attached_entities[256]; // +0x620
    EntityCallback custom_init;    // +0x608
    // ...
} Entity;

// Variáveis Globais
extern int* DAT_101337d8; // Erro Global
extern EngineState* PTR_DAT_1011b8c4;

int Entity_Reset(Entity* entity) {
    int success = 0; // Presumido retorno de erro
    
    // 1. Verificações de Sistema
    if (*PTR_DAT_1011b8c4[0x1c] == GetSystemState()) {
        DAT_101337d8 = ERR_OK; // 0
    }
    
    if (PTR_DAT_1011b8c4->window_handle == 0) {
        DAT_101337d8 = ERR_NOT_READY; // 2
    }
    else if (entity == NULL || entity->is_active == 0) {
        DAT_101337d8 = ERR_INVALID_ENTITY; // 14
    }
    else {
        // 2. Processa eventos pendentes se necessário
        if (*PTR_DAT_1011b8c4[0x1c] == GetSystemState()) {
            while (PTR_DAT_1011b8c4->event_flag != 0) {
                ProcessEvent(1);
            }
        }
        
        // 3. Reseta Entidade
        Entity_PreReset(entity);
        Entity_ResetBase(entity, 0);
        entity->field_5f4 = 0;
        entity->field_4c0 = entity->source_byte_1ec;
        // ... (zera outros campos)
        
        // 4. Limpa Sub-sistemas e Arrays Anexados
        // Zera campos em subs A, B, C e Array
        for (int i = 0; i < 256; i++) {
            if (entity->attached_entities[i]) {
                entity->attached_entities[i]->field_50c = 0;
                entity->attached_entities[i]->field_510 = 0;
            }
        }
        
        // Loop de inicialização de memória secundário (inicializa campos em bloco)
        unsigned int base_offset = 0x10c;
        for (int i = 0; i < 256; i++) { // Loop totalé 0x100 iterações reais no asm
             // Lógica de preenchimento detalhada no asm
        }
        
        // 5. Executa Callback Customizado
        if (entity->custom_init != NULL) {
            success = entity->custom_init(entity);
            if (success) {
                // Falha no callback retorna
                return success;
            }
        }
        
        // 6. Inicialização de Pool de Objetos
        if (entity->objects_count > 0) {
            _memset(entity->objects_list_ptr, 0, entity->objects_count * 0x7c);
            
            // Inicializa lista encadeada ou pool
            byte* current_ptr = entity->some_byte_array;
            for (int i = 0; i < entity->objects_count; i++) {
                ObjectItem* item = entity->objects_list_ptr + i;
                item->next = item + 0x10; // Pointer arithmetic
                item->prev = 0;
                item->flag = *current_ptr;
                current_ptr++;
            }
        }
        
        // 7. Finalização
        entity->is_active_flag = 1;
        return 1; // Sucesso
    }
    
    return 0; // Falha
}
```