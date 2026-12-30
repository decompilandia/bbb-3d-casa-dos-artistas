# Relatório de Análise de Função Descompilada

## Informações Gerais
- **Nome Provável**: `CreateSoundObject` ou `LoadAudioSample`
- **Endereço**: `0x100d5aa1`
- **Tipo**: Função de carregamento/inicialização de recursos de áudio (FMOD).
- **Retorno**: `int` (booleano: 1 sucesso, 0 falha) via registrador EAX.

## Parâmetros
1. `param_1` (int): Ponteiro para uma estrutura de objeto principal (provavelmente uma entidade `TEntity` ou `TSound`). Inferido pelo acesso em offset `0x2ec`.
2. `param_2` (undefined4*): Ponteiro para uma estrutura de configuração/cabeçalho. Usado para modificar flags (offset +3).
3. `param_3` (int): Tamanho ou parâmetro de dados.
4. `param_4` (int): Tamanho do buffer ou dados.
5. `param_5` (int*): Ponteiro de saída para retornar o objeto criado.

## Variáveis Locais
- `local_804` (1024 bytes): Buffer de dados (provavelmente caminho de arquivo estendido ou dados auxiliares).
- `local_404` (1024 bytes): Buffer de string (provavelmente caminho do arquivo de áudio).

## Passo a Passo da Execução
1.  **Inicialização**: Zera o ponteiro de saída (`*param_5 = 0`).
2.  **Extração de Caminho**: Chama `FUN_100eebff` para processar `param_3` e preencher os buffers `local_404` (caminho) e `local_804`. Se falhar, define erro global `0xE` e retorna.
3.  **Configuração de Flags**: Seta o bit `0x80` no byte offset +3 de `param_2`. Se `param_1` não for nulo, copia `param_2` para `param_1 + 0x2ec`.
    - *Inferência*: `param_1 + 0x2ec` parece ser um campo de estado interno.
4.  **Inicialização do Sistema**: Verifica se o sistema de áudio está pronto (`FUN_100eea45` e `FUN_100eed7f`). Se não, define erro global `3` e falha.
5.  **Alocação de Estrutura**: Aloca memória para a estrutura principal do som (`piVar2`) com tamanho `0x50` (80 bytes).
    - *Inferência*: A string de erro aponta para "src_fsound", confirmando que é uma estrutura de som (ex: `FSound`).
6.  **Preenchimento da Estrutura**:
    - `piVar2[0xd]` (offset `0x34`) = 1 (Flag de ativo/criado).
    - `piVar2[7]` (offset `0x1c`) = Ponteiro para dados.
    - `piVar2[8]` (offset `0x20`) = Tamanho dos dados.
    - Se `param_1` existe, associa `piVar2` a `param_1 + 0x2ac`.
7.  **Carregamento de Strings**: Chama `FUN_100d5a64` para processar strings nos buffers, armazenando ponteiros em `piVar2[0x12]` (offset `0x48`) e `piVar2[0x13]` (offset `0x4c`).
8.  **Criação do Som FMOD**:
    - Solicita um handle/sample index `iVar4` via `FUN_100eea8b(0)`.
    - Configura caminhos usando globais `DAT_1013aa40` e `DAT_1013aa44`.
    - Chama `FUN_100eeab5` para criar o som de fato.
    - Se criação falhar, tenta fallback `FUN_100eee1f`.
    - Define `piVar2[0]` (offset `0x00`) como o ponteiro/handle do som FMOD.
9.  **Finalização**: Retorna sucesso (1) e o objeto em `param_5`.

## Globais e Estruturas Identificadas

### Globais
- **`DAT_101337d8`** (Offset `0x101337d8`): Variável global de código de erro (Error Code).
    - Valores: `0xE` (Path error), `3` (System not init), `0xC` (Memory alloc error).
- **`DAT_1013aa40`** e **`DAT_1013aa44`**: Variáveis de configuração de caminho ou handle de sistema de áudio.

### Estrutura do Objeto de Som (`piVar2`)
*Tamanho: 0x50 bytes (80 bytes)*
| Offset | Array Index | Tipo | Uso provável |
|--------|-------------|------|--------------|
| `0x00` | `[0]` | Ponteiro/Handle | Handle do som FMOD ou ponteiro de dados decodificados. |
| `0x1c` | `[7]` | Ponteiro | Ponteiro para buffer de dados raw. |
| `0x20` | `[8]` | Inteiro | Tamanho do buffer de dados. |
| `0x34` | `[0xd]` | Inteiro | Flag de estado (1 = Criado/Válido). |
| `0x48` | `[0x12]` | Ponteiro | Ponteiro para String (Nome/Caminho processado 1). |
| `0x4c` | `[0x13]` | Ponteiro | Ponteiro para String (Nome/Caminho processado 2). |

### Estrutura do Objeto Pai (`param_1`)
| Offset | Uso provável |
|--------|---------------|
| `+0x2ac` | Ponteiro para o objeto de Som (`piVar2`). |
| `+0x2ec` | Ponteiro/Flags de configuração do recurso. |

## Chamadas Importantes
- **`FUN_100eebff`**: Extrai caminho/nome de arquivo (Possivelmente `GetFilePathFromBank`).
- **`FUN_100d25e1`**: Alocação de memória bruta (` Call to malloc/malloc_wrapper`).
- **`FUN_100d5a64`**: Duplicação ou criação de string dinâmica.
- **`FUN_100eeab5`**: Criação do sample de áudio FMOD (`FSOUND_Sample_Load`).
- **`FUN_100d5c2d`**: Liberação de recursos/Destrutor (`DeleteSound`).

## Pseudocódigo Limpo

```c
int CreateSoundObject(int parent_obj, void* config, int param_size, int data_size, int** out_sound_obj) {
    char path_buffer[1024];
    char aux_buffer[1024];
    int* sound_struct;
    int fmod_handle;
    int sound_data_ptr;
    
    *out_sound_obj = 0;
    
    // 1. Extrair caminho do recurso
    if (!ExtractPath(param_size, path_buffer, 1023, &param_size, aux_buffer, 1023)) {
        LastError = 0xE; // Erro de caminho
        return 0;
    }
    
    // 2. Configurar objeto pai
    *(config + 3) |= 0x80; // Marca flag de "Recurso Carregado"
    if (parent_obj) {
        *(parent_obj + 0x2EC) = config; // Linka configuração
    }
    
    // 3. Verificar sistema de áudio
    if (!AudioSystem_Check1() || !AudioSystem_Check2()) {
        LastError = 3; // Sistema não inicializado
        return 0;
    }
    
    // 4. Alocar estrutura interna do som
    sound_struct = AllocMemory(0, 0x50, "src_fsound...", 0);
    if (!sound_struct) {
        LastError = 0xC; // Erro de memória
        return 0;
    }
    
    // 5. Preencher estrutura
    sound_struct[0xD] = 1; // Ativo
    sound_struct[7] = AllocMemory(0, data_size, ...); // Buffer de dados
    sound_struct[8] = data_size; // Tamanho
    
    // Linka ao pai
    if (parent_obj) {
        *(parent_obj + 0x2AC) = sound_struct;
    }
    
    // Processa strings (nomes)
    sound_struct[0x12] = CreateStringDuplicate(path_buffer);
    sound_struct[0x13] = CreateStringDuplicate(aux_buffer);
    
    // 6. Carregar no FMOD
    fmod_handle = FMOD_AllocSampleIndex(0);
    if (fmod_handle >= 0) {
        // Configura paths globais
        ApplyAudioConfig(Global_AudioPath1, Global_AudioPath2);
        
        // Tentativa principal de carga
        if (FMOD_LoadSample(fmod_handle, path_buffer, param_size) == 0) {
             // Tentativa alternativa (Streaming?)
             sound_struct[0] = FMOD_CreateStream(fmod_handle);
             
             if (sound_struct[0]) {
                 *out_sound_obj = sound_struct;
                 return 1; // Sucesso
             }
        }
        
        // Falha na carga
        FMOD_ReleaseSample(fmod_handle);
        FreeSoundObject(sound_struct);
        return 0;
    }
    
    // Falha genérica
    LastError = 0xC;
    FreeSoundObject(sound_struct);
    return 0;
}
```