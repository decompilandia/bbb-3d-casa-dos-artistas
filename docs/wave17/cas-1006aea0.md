# Relatório de Análise de Função Descompilada

## 1. Identificação
*   **Nome Provável:** `Entity_UpdateTransform` ou `Object_ComputeMatrix`
*   **Motivo:** A função lida com cálculos de matrizes (loops de 9 iterações indicando cópia de matriz 3x3), aplicação de escala, e manipulação de flags de estado comuns em motores 3D para "sujar" (dirty flag) ou atualizar a transformação mundial de uma entidade.

## 2. Parâmetros
*   **`param_1` (int):** Ponteiro para a estrutura do Objeto/Entidade (`this`).
    *   *Nota:* A função retorna `param_1 + 0xD4`, o que sugere que ela pode ser usada para retornar um ponteiro para um sub-objeto ou simplesmente retorna o ponteiro "next/child" contido na estrutura.

## 3. Passo a Passo da Execução
1.  **Verificação de Estado:** Lê a flag de estado no offset `0x2C`. Se o bit 1 (`0x02`, flag de "Transformação Suja") não estiver ativado, a função retorna imediatamente.
2.  **Cálculo Condicional:**
    *   Verifica a existência de um "Pai" no offset `0x0C`.
    *   Se não houver pai (Objeto Raiz): Verifica a flag `0x01`. Se ativa, copia a matriz base do offset `0x30` para `0x58`, aplica escala (`0x4C`, `0x50`, `0x54`) nos eixos da matriz e copia a posição (`0x40` para `0x7C`). Limpa a flag `0x01`.
    *   Se houver pai: Realiza os mesmos cálculos locais e então empilha a matriz resultante em uma pilha global/matriz temporária (usando `DAT_1012b64c` como índice), provavelmente multiplicando pela matriz do pai ou salvando o estado para renderização.
3.  **Finalização:**
    *   Copia a matriz resultante (12 valores / Matriz 4x3) do cálculo anterior para o offset final `0xB0`.
    *   Limpa a flag "Transformação Suja" (bit 1) no offset `0x2C`.
4.  **Retorno:** Retorna o ponteiro `param_1 + 0xD4`.

## 4. Estruturas e Globais (Offsets Inferidos)
Os offsets sugerem uma estrutura de objeto 3D típica do Blitz3D:

### Estrutura do Objeto (`param_1`)
| Offset | Tipo | Nome Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `0x0C` | int* | `pParent` | Ponteiro para o objeto pai. |
| `0x2C` | uint | `StateFlags` | Flags de estado. Bit 1 = Matriz suja, Bit 0 = Atualização pendente. |
| `0x30` | float[9] | `mat_local_base` | Matriz de rotação base ou local (cópia bruta). |
| `0x40` | float[3] | `v_position` | Posição local (x, y, z). |
| `0x4C` | float | `scale_x` | Escala no eixo X. |
| `0x50` | float | `scale_y` | Escala no eixo Y. |
| `0x54` | float | `scale_z` | Escala no eixo Z. |
| `0x58` | float[12] | `mat_world_temp` | Matriz calculada temporária (4x3). |
| `0x7C` | float[3] | `v_world_pos` | Posição mundial calculada. |
| `0xB0` | float[12] | `mat_render` | Matriz final para renderização. |
| `0xD4` | void* | `pNext` | Ponteiro para o próximo objeto (retornado pela função). |

### Globais
*   **`DAT_1012b64c`**: Índice global da pilha de matrizes (Matrix Stack Index).
*   **`DAT_10130168`**: Base da pilha de matrizes global (Global Matrix Stack).
*   **`FUN_100689b0`**: Função de acesso à matriz (provavelmente `GetMatrixPtr`).
*   **`FUN_10069780`** / **`FUN_10010960`**: Funções de manipulação de pilha ou limite de renderização (ex: `Matrix_Push`, `GetFrustumPlane`).

## 5. Chamadas Importantes
*   `FUN_100689b0(param_1 + 0x30)`: Obtém um ponteiro para a matriz de origem.
*   `DAT_1012b64c & 0x3f`: Limita a pilha a 64 entradas (típico de motores gráficos antigos).
*   `FUN_1000d150`: Provavelmente valida ou ajusta o ponteiro da matriz.

## 6. Pseudocódigo Limpo

```c
typedef struct {
    // ... padding 0x0C ...
    Entity* parent;              // 0x0C
    // ... padding ...
    uint32_t flags;              // 0x2C
    Matrix3x3 local_matrix;      // 0x30
    Vector3 position;            // 0x40
    float scale_x;               // 0x4C
    float scale_y;               // 0x50
    float scale_z;               // 0x54
    Matrix4x3 work_matrix;       // 0x58
    // ... padding ...
    Vector3 world_position;      // 0x7C
    // ... padding ...
    Matrix4x3 world_matrix;      // 0xB0
} Entity;

// Globais
int g_matrix_stack_index;
Matrix4x3 g_matrix_stack[64];

Entity* Entity_UpdateTransform(Entity* entity) {
    uint32_t flags = entity->flags;
    
    // Verifica flag "Matriz Suja" (Bit 1)
    if ((flags & 2) == 0) {
        return entity->pNext; // Retorna proximo objeto (offset 0xD4)
    }

    float* matrix_src;
    
    // Se o objeto nao tem pai
    if (entity->parent == NULL) {
        
        // Se flag de atualizacao basica ativa (Bit 0)
        if ((flags & 1) != 0) {
            ApplyScaleAndPosition(entity); // Função auxiliar lógica abaixo
            entity->flags &= ~1; // Limpa Bit 0
        }
        matrix_src = (float*)&entity->work_matrix;
        
    } else {
        // Se tem pai, precisa calcular hierarquia
        
        if ((flags & 1) != 0) {
            ApplyScaleAndPosition(entity);
            entity->flags &= ~1;
        }
        
        // Logica de Pilha Global (Empilhando matriz para o filho?)
        int stack_idx = g_matrix_stack_index & 0x3F;
        g_matrix_stack_index++;
        
        // Copia matriz calculada para a pilha global
        memcpy(&g_matrix_stack[stack_idx], &entity->work_matrix, sizeof(Matrix4x3));
        
        // Preenche dados adicionais (inferencia: planos de corte ou bounds)
        // ... (codigo otimizado de preenchimento de structs auxiliares) ...
    }

    // Commit Final: Copia matriz de trabalho para a matriz de renderizacao
    memcpy(&entity->world_matrix, matrix_src, sizeof(Matrix4x3));
    
    // Limpa flag "Matriz Suja"
    entity->flags &= ~2;
    
    return entity->pNext;
}

// Lógica auxiliar inferida para escala e posição
void ApplyScaleAndPosition(Entity* e) {
    // Copia matriz local para work_matrix
    float* src = (float*)FUN_100689b0(&e->local_matrix); 
    float* dest = (float*)&e->work_matrix;
    
    // Copia rotação 3x3
    for(int i=0; i<9; i++) dest[i] = src[i];
    
    // Aplica Escala na diagonal da matriz (elementos 0, 4, 8)
    dest[0] *= e->scale_x;
    dest[4] *= e->scale_y; // Offset correction applied in original: 0x60, 0x68 etc.
    dest[8] *= e->scale_z; // Simplificado para legibilidade
    
    // Copia Posição
    e->world_position = e->position;
}
```