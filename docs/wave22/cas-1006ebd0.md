# Relatório de Análise de Função Descompilada

### 1. Nome Provável da Função
**`UpdateEntityKeyframeInterpolation`** (Atualiza Interpolação de Keyframes de Entidade)
*Inferência:* Baseado no loop que percorre uma lista de objetos, na estrutura de dados com offsets de posição/rotação consistentes com modelos 3D e no uso de um valor escalar (`param_1 + 0x44`) que parece ser um fator de tempo ou progresso (`anim_time`).

### 2. Parâmetros
*   **`param_1` (int):** Ponteiro para a estrutura principal da entidade/objeto do jogo (`Entity` ou `Object3D`).
    *   *Inferência:* Contém informações de animação, malha e estado.

### 3. Passo a Passo da Execução
1.  **Inicialização:** Define um offset local (`local_9c`) como zero.
2.  **Loop Principal:** Itera através de uma lista de sub-objetos ou quadros (frames).
    *   **Critério de Parada:** Verifica se uma lista interna é válida e se o contador `uVar3` é menor que o tamanho da lista (diferença entre ponteiros em `+0x28` e `+0x24`).
3.  **Processamento de Posição (Tração):**
    *   Verifica uma flag de estado em `+0x10`. Se ativa:
    *   Realiza interpolação linear vetorial entre duas posições (implícitas nos offsets).
    *   Calcula a posição atual baseada no tempo/progresso.
    *   Chama `FUN_10069f40` (provável `SetPosition`).
4.  **Processamento de Escala:**
    *   Verifica uma flag em `+0x11`. Se ativa:
    *   Interpola valores de escala ou rotação menor.
    *   Chama `FUN_10069f90` (provável `SetScale` ou `SetRotationAux`).
5.  **Processamento de Rotação:**
    *   Verifica uma flag em `+0x12`. Se ativa:
    *   Realiza cálculos trigonométricos complexos (seno/cosseno).
    *   Encontra ângulos provavelmente através de interpolação esférica (SLERP) ou aritmética de quaterniões adaptada para ângulos de Euler.
    *   Trata inversão de ângulos (espelhamento) se o valor calculado for negativo.
    *   Normaliza os ângulos e chama `FUN_10069fe0` (provável `SetRotation`).
6.  **Incremento:** Avança o offset local em 100 bytes (`local_9c += 100`), sugerindo o tamanho da estrutura do sub-objeto.

### 4. Globais e Estruturas (Offsets)

#### Estrutura: `Entity` (param_1)
| Offset | Tipo | Descrição Provável |
| :--- | :--- | :--- |
| `+0x14` | Ptr/Int | Ponteiro para o array de sub-objetos/ossos. |
| `+0x24` | Ptr | Ponteiro para o início da lista de animação/malha. |
| `+0x28` | Ptr | Ponteiro para o fim da lista de animação/malha. |
| `+0x44` | Float | Fator de interpolação global (0.0 a 1.0) ou tempo da animação. |

#### Estrutura: `SubObject` (iVar4, tamanho ~100 bytes)
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x10` | Char/Bool | Flag: Atualizar Posição? |
| `+0x11` | Char/Bool | Flag: Atualizar Escala? |
| `+0x12` | Char/Bool | Flag: Atualizar Rotação? |
| `+0x14` a `+0x28` | Floats | Dados de Posição (Origem X,Y,Z e Destino?). |
| `+0x2c` a `+0x40` | Floats | Dados de Escala/Dimensão. |
| `+0x44` a `+0x60` | Floats | Dados de Rotação (Componentes de matriz ou Quaternião). |

#### Globais Identificadas
*   `_DAT_101004b8`: Parece ser o valor **180.0** ou **PI** ( usado para normalização de ângulos).
*   `_DAT_10100498`: Parece ser **-180.0** ou limite inferior de ângulo.
*   `_DAT_10100790`: Constante de ajuste de arco (prov. **180.0** ou similar).

#### Chamadas Importantes
*   `FUN_10069f40(ptr_floats)`: **`SetPosition`**. Define posição 3D.
*   `FUN_10069f90(ptr_floats)`: **`SetScale`**. Define escala 3D.
*   `FUN_10069fe0(ptr_rot)`: **`SetRotation`**. Define rotação.
*   `FUN_10068930`: `ConvertAngle` ou matemática de ângulo.
*   `fsin`: Função trigonométrica seno.

### 5. Pseudocódigo Limpo

```c
void UpdateEntityKeyframeInterpolation(Entity* entity) {
    float interp_factor;
    float temp_pos[3], temp_scale[3], temp_rot[3];
    int sub_obj_offset = 0;
    
    // Verifica se a lista de objetos é válida e itera
    if (entity->pListStart == 0) return;
    
    uint list_size = (entity->pListEnd - entity->pListStart) / 4;
    
    for (uint i = 0; i < list_size; i++) {
        SubObject* sub_obj = (SubObject*)((int)entity->pObjectArray + sub_obj_offset);
        
        // 1. Interpolação de Posição
        if (sub_obj->flag_update_position) {
            interp_factor = entity->anim_time;
            // Interpolação linear: Current = Start + (End - Start) * factor
            temp_pos[0] = (sub_obj->pos_end_x - sub_obj->pos_start_x) * interp_factor + sub_obj->pos_start_x;
            temp_pos[1] = (sub_obj->pos_end_y - sub_obj->pos_start_y) * interp_factor + sub_obj->pos_start_y;
            temp_pos[2] = (sub_obj->pos_end_z - sub_obj->pos_start_z) * interp_factor + sub_obj->pos_start_z;
            
            SetPosition(sub_obj, temp_pos);
        }
        
        // 2. Interpolação de Escala
        if (sub_obj->flag_update_scale) {
            interp_factor = entity->anim_time;
            temp_scale[0] = (sub_obj->scale_end_x - sub_obj->scale_start_x) * interp_factor + sub_obj->scale_start_x;
            temp_scale[1] = (sub_obj->scale_end_y - sub_obj->scale_start_y) * interp_factor + sub_obj->scale_start_y;
            temp_scale[2] = (sub_obj->scale_end_z - sub_obj->scale_start_z) * interp_factor + sub_obj->scale_start_z;
            
            SetScale(sub_obj, temp_scale);
        }
        
        // 3. Interpolação de Rotação (Lógica complexa)
        if (sub_obj->flag_update_rotation) {
            interp_factor = entity->anim_time;
            float dot_product = sub_obj->rot_w * sub_obj->rot_w_component 
                              + sub_obj->rot_x * sub_obj->rot_x_component 
                              + sub_obj->rot_y * sub_obj->rot_y_component 
                              + sub_obj->rot_z * sub_obj->rot_z_component; // Produto escalar aproximado
            
            float angle_deg = 180.0 - dot_product; // Inferência baseada em offsets
            
            // Lógica de inversão/espelhamento
            if (dot_product < -180.0) {
                InvertAngleLogic();
                dot_product = -dot_product;
            }
            
            // Interpolação esférica/Trigonométrica (SLERP Simplificado)
            if (dot_product < 360.0) { // Threshold arbitrário _DAT_101004b8 - _DAT_10100790
                float sin_val = fsin(interp_factor);
                float omega = CalculateOmega(dot_product);
                
                // Cálculos complexos de razão senoidal
                float val1 = NormalizeAngle(sin_val / omega);
                float val2 = NormalizeAngle(sin_val * interp_factor / omega);
                
                SetRotationEuler(val1, val2);
            }
        }
        
        sub_obj_offset += 100; // Tamanho da estrutura do sub-objeto
    }
}
```