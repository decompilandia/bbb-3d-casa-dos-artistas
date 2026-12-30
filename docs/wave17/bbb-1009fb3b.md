# Relatório de Análise de Função Descompilada

### 1. Nome Provável da Função
**`CreateSoundBufferObject`** (Criar Objeto de Buffer de Som)
*Inferência:* Baseado no contexto do loop de preenchimento de tabela (típico de geração de ondas sonoras como seno/cosseno), nas chamadas de alocação de memória e na string de depuração referenciada (`...fsound_dsp...`).

### 2. Parâmetros
*   `param_1`: **Handle/Identificador do Buffer** (Provavelmente um ID numérico ou ponteiro de interface).
*   `param_2`: **Tamanho do Buffer** ou **Taxa de Amostragem** (Nota: É usado como shift left `<< 2`, indicando tamanho em bytes de um array).
*   `param_3`: **Ponteiro para Callback de Áudio** (Endereço passado para a função de assinatura de sinal).
*   `param_4`: **Modo de Execução** ou **Tipo de Filtro** (Controla o fluxo lógico ao final da função).
*   `param_5`: **Prioridade** (Passado para a função de inicialização DSP quando não é nulo).

### 3. Passo a Passo da Execução
1.  **Inicialização**: Declaração de variáveis locais.
2.  **Constantes**: Carrega valores constantes (provavelmente $\pi$ ou fatores de escala) das variáveis globais `_DAT_100d3890/4`.
3.  **Validação**: Verifica se `param_4` é válido (maior que -1).
4.  **Alocação**: Chama `FUN_10091c33` para alocar uma estrutura de dados grande (veja offsets abaixo). Se falhar, retorna nulo.
5.  **Geração de Tabela de Ondas (Loop)**:
    *   Itera 1024 vezes (`0x400`).
    *   Calcula valores de **Cosseno** e **Seno** para intervalos de ângulos.
    *   **Inferência Crítica**: O código popula duas tabelas globais distintas:
        *   `(&DAT_1010c6b4)[i]` recebe uma função trigonométrica (provavelmente **Cosseno**).
        *   `(&DAT_1010b6b4)[i]` recebe outra função (provavelmente **Seno**).
    *   Isso sugere a inicialização de uma **Lookup Table (LUT)** para síntese de áudio, permitindo cálculos rápidos de formas de onda.
6.  **Configuração da Estrutura**: Preenche os campos da estrutura alocada com os parâmetros da função.
7.  **Registro do Callback**:
    *   Se `param_5` for 0: Registra o callback padrão (`FUN_1009f89c`) diretamente.
    *   Se `param_5` não for 0: Registra o callback passando por uma função intermediária (`FUN_1008cd60`), possivelmente aplicando uma prioridade ou filtro.
8.  **Ativação**: Ativa o objeto DSP (`FUN_1009202a`) e retorna o ponteiro da estrutura.

### 4. Globais e Estruturas (Offsets)
A estrutura principal alocada (`puVar6`) parece ter o seguinte layout inferido:
*   **Offset 0x00**: Ponteiro para o Handle/Interface criado.
*   **Offset 0x1201**: Ponteiro para Buffer de Dados Auxiliar (alocado dinamicamente baseado em `param_2`).
*   **Offset 0x1203**: Armazena `param_2` (Tamanho/Taxa).
*   **Offset 0x1204**: Armazena `param_1` (ID do Buffer).
*   **Offset 0x1205**: Armazena `param_4` (Modo/Flags).

**Tabelas Globais Estáticas:**
*   `DAT_1010c6b4`: Início da tabela de Cosseno (tamanho 1024 floats).
*   `DAT_1010b6b4`: Início da tabela de Seno (tamanho 1024 floats).

### 5. Chamadas Importantes
*   `FUN_10091c33`: **malloc/calloc** (Alocador de memória).
*   `FUN_10077374`: **cos()** (Função trigonométrica Cosseno).
*   `FUN_100772c4`: **sin()** (Função trigonométrica Seno).
*   `FUN_10091e40`: **FSOUND_DSP_Create** (Cria unidade de processamento digital de sinal).
*   `FUN_1009202a`: **FSOUND_DSP_SetActive** (Ativa o processador DSP).

### 6. Pseudocódigo Limpo

```c
typedef struct {
    void* dsp_handle;
    // ... padding ...
    float* aux_buffer;    // Offset 0x1201
    int    size;          // Offset 0x1203
    int    id;            // Offset 0x1204
    int    mode;          // Offset 0x1205
} SoundDSPObject;

// Ponteiros globais para tabelas de onda pré-calculadas
float* g_SinTable = (float*)0x1010b6b4;
float* g_CosTable = (float*)0x1010c6b4;

SoundDSPObject* CreateSoundBufferObject(int id, int size, void* callback, int mode, int priority) {
    // Constantes de escala
    float scale_factor1 = *(float*)0x100d3894;
    float scale_factor2 = *(float*)0x100d3890; // Provavelmente PI ou fração dele
    
    if (mode < 0) return NULL;

    // Aloca estrutura principal (tamanho 0x4818 bytes)
    SoundDSPObject* obj = (SoundDSPObject*)MemAlloc(0, 0x4818, "...debug_str...", 400);
    
    if (obj) {
        // 1. Gera as Lookup Tables de Seno e Cosseno
        for (int i = 0; i < 1024; i++) {
            float angle = (float)i * (1.0 * scale_factor1 * scale_factor2);
            
            // Popula tabelas globais para uso futuro pelo motor de áudio
            g_CosTable[i] = cos(angle); 
            g_SinTable[i] = sin(angle); 
        }

        // 2. Configura a estrutura
        obj->id = id;
        obj->size = size;
        obj->mode = mode;

        // Aloca buffer de dados interno
        void* data_buffer = MemAlloc(0, size << 2, "...debug_str...", 0x1a1);
        obj->aux_buffer = data_buffer;

        // 3. Registra o callback DSP
        void* dsp_handle;
        if (priority == 0) {
            dsp_handle = DSP_Create(callback, param_3, obj);
        } else {
            dsp_handle = DSP_Create_WithPriority(priority, callback, param_3, obj);
        }
        
        obj->dsp_handle = dsp_handle;

        // 4. Ativa o DSP
        DSP_SetActive(dsp_handle, true);
        
        return obj;
    }
    
    return NULL;
}
```