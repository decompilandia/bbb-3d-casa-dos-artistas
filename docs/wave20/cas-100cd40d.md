# Relatório de Análise de Função Descompilada

### 1. Nome Provável da Função
**`Entity_CreateMeshInstance`** (ou `Entity_UpdateGeometry`).
*Inferência:* Baseado no uso de um buffer de tamanho fixo 0x40 (típico de estruturas de geometria/malha do Blitz3D), ponteiros de funçãoVtbl (virtual method table) e FLAGS de visibilidade (offset 0x3c). O padrão de retornar 0 (falha) ou 1 (sucesso) e setar um código de erro global em caso de falha sugere umarotina de instanciação ou atualização pesada.

### 2. Parâmetros
- `param_1` (int): Ponteiro para a estrutura da Entidade (`Entity`).
  - *Nota:* Todos os acessos são feitos via este ponteiro.

### 3. Passo a Passo da Execução
1.  **Lock de Recursos:** Chama `FUN_100cea24` (provavelmente `LockMutex` ou `EnterCriticalSection`) usando um semáforo global `DAT_1015b1c0`. Isso indica concorrência ou proteção de dados globais.
2.  **Verificação de Validade:** Verifica se a entidade possui um recurso de malha válido no offset `+0xcc`. Se for nulo, pula para o final (falha silenciosa ou estado inválido).
3.  **Preparação do Buffer:** Se válido, limpa 64 bytes (0x40) na stack e define o primeiro campo como `0x40`.
4.  **Chamada Virtual (GetSize?):** Chama o método no offset `+0xc` da VTable do recurso. *Inferência:* Provavelmente preenche o buffer com dados da malha ou retorna dimensões.
5.  **Preparação de Dados (Branch `DAT_1011b9d4`):**
    -   Se `DAT_1011b9d4 == 1`: Copia dados de posição/escala da entidade (offsets `+0x44` a `+0x58`) para variáveis locais.
    -   Se `0`: Verifica uma flag no offset `+0x3c` (bit 4). Se ativa, zera posição X/Y e define Z via função `FUN_100c5b95` (possivelmente `GetTerrainHeight` ou `GetWaterLevel`).
6.  **Chamada Virtual Crítica:** Executa o método no offset `+0x30` da VTable do recurso, passando o buffer e um estado de renderização.
7.  **Tratamento de Falha:**
    -   Se o retorno for 0 (falha), verifica a flag `0x10` novamente. Chama `FUN_100d6c3c` (provavelmente `HideEntity` ou `FreeEntityVisuals`) passando 0.
    -   Define variável global de erro `DAT_101337d8` como `0xE` (Código de erro: "Mesh memory invalid" ou similar).
8.  **Unlock:** Libera o recurso (`FUN_100cea36`).

### 4. Globais e Estruturas (Offsets Inferidos)

**Estrutura `Entity` (param_1):**
-   `+0x3c`: Flags de Estado (byte). `0x10` parece indicar "Auto-ajuste de altura" ou "Projeto ao terreno".
-   `+0x44`: Posição/Vetor X (float).
-   `+0x48`: Posição/Vetor Y (float).
-   `+0x4c`: Posição/Vetor Z (float).
-   `+0x50`: Rotação/Escala A.
-   `+0x54`: Rotação/Escala B.
-   `+0x58`: Rotação/Escala C.
-   `+0xbc`: Parâmetro extra (ex: Cor Alpha ou Textura).
-   `+0xc0`: Parâmetro extra.
-   `+0xcc`: Ponteiro para `Mesh/Visual` resource. Nulo = sem visual.

**Variáveis Globais:**
-   `DAT_1015b1c0`: Handle de Mutex/Semáforo.
-   `DAT_1011b9d4`: Flag global de modo (ex: "Editor Mode" ou "Game Running"). Se 1, usa posição real.
-   `PTR_DAT_1011b8c4`: Ponteiro para dados de configuração (verificado bit 11, relacionado a wireframe ou máscara de renderização).

### 5. Chamadas Importantes
-   `FUN_100cea24`: `LockMutex(DAT_1015b1c0)`.
-   `FUN_100cea36`: `UnlockMutex(DAT_1015b1c0)`.
-   `FUN_100d6c3c`: `Entity_Hide(param_1, 0)` ou `Entity_DisposeVisuals`.
-   `FUN_100c5b95`: `Scene_PickHeight(param_1)` ou similar.
-   `Vtbl(+0xc)`: `Mesh_GetProperties` ou `Mesh_Lock`.
-   `Vtbl(+0x30)`: `Mesh_CreateInstance` ou `Mesh_Render`.

### 6. Pseudocódigo Limpo

```c
bool Entity_CreateMeshInstance(Entity* entity) {
    LockMutex(global_mutex);

    // Verifica se a entidade tem um recurso visual/malha associado
    if (entity->mesh_resource == NULL) {
        UnlockMutex(global_mutex);
        return false; // Ou continua dependendo da lógica
    }

    // Buffer local para troca de dados (ex: matriz de transformação ou geometria)
    MeshDataBuffer data_buffer;
    memset(&data_buffer, 0, sizeof(MeshDataBuffer));
    data_buffer.struct_size = 0x40; // Tamanho fixo da estrutura

    // Preenche buffer via método do recurso (ex: obter bounds)
    entity->mesh_resource->vtable->GetInfo(entity->mesh_resource, &data_buffer);

    bool success = false;

    // Lógica de posicionamento
    if (global_mode_flag == 1) {
        // Copia transformação completa da entidade
        data_buffer.pos_x = entity->pos_x;
        data_buffer.pos_y = entity->pos_y;
        data_buffer.pos_z = entity->pos_z;
        data_buffer.rot_a = entity->rot_a;
        data_buffer.rot_b = entity->rot_b;
        data_buffer.rot_c = entity->rot_c;
    } else {
        // Modo simplificado ou de editor
        if (entity->flags & FLAG_ALIGN_TERRAIN) { // Flag 0x10
            data_buffer.pos_x = 0;
            data_buffer.pos_y = 0;
            data_buffer.pos_z = GetTerrainHeight(entity); // FUN_100c5b95
        }
        
        if (global_mode_flag == 1) { // Verificação redundante no código original
            data_buffer.rot_a = entity->rot_a; //... (copia rotação)
        } else {
            // Zera rotação/escala
            memset(&data_buffer.rot_a, 0, 12);
        }
    }

    // Parâmetrosextras (ex: brush handle)
    data_buffer.param1 = entity->param_bc;
    data_buffer.param2 = entity->param_c0;

    // Chamada crítica: Instanciar ou Desenhar
    // Passa um bit de estado (bit 11 de um ponteiro global)
    uint render_state = (global_config_ptr->flags >> 11) & 1;
    int result = entity->mesh_resource->vtable->CreateInstance(entity->mesh_resource, &data_buffer, render_state);

    if (result == 0) {
        // Falha na criação
        if (entity->flags & FLAG_ALIGN_TERRAIN) {
            HideEntity(entity, 0); // FUN_100d6c3c
        }
        global_error_code = 0xE; // ERR_MESH_CREATION_FAILED
        UnlockMutex(global_mutex);
        return false;
    }

    UnlockMutex(global_mutex);
    return true;
}
```