# Relatório de Análise de Função Descompilada

## Identificação
*   **Nome Provável:** `LoadMeshFromStream` (Carregar Malha a partir do Fluxo)
*   **Contexto:** Motor Blitz3D (BBB3D), responsável por analisar (*parse*) arquivos `.b3d` ou recursos XML similares.

## Parâmetros
1.  `param_1` (int): Handle do arquivo ou fluxo de dados.
2.  `param_2` (char*): Buffer de texto (provavelmente o nome do recurso/arquivo sendo carregado).
3.  `param_3` (int): Nível de profundidade/hierarquia do nó atual (usado em recursão).
4.  `param_4` (int*): Ponteiro para a estrutura do objeto pai (nó filho anterior).

## Passo a Passo
1.  **Verificação de Inserção em Nó Existente**: Se `param_4` (pai) não é nulo, a função chama a si mesma recursivamente para adicionar um filho (`param_4[0xa6]`) e incrementa a profundidade.
2.  **Criação de Novo Objeto**: Se `param_4` é nulo (raiz), inicia-se a leitura do fluxo.
3.  **Leitura de Metadados**: Utiliza ponteiros de função (tabela de métodos do sistema de arquivos) para obter a classe (`clsid`) e descrição do objeto.
4.  **Alocação de Memória**: Alociona 668 bytes (`0x29c`) para a estrutura do objeto/malha.
5.  **Leitura de Dados do Arquivo**:
    *   Lê um bloco de dados binários para um buffer temporário.
    *   Processa os dados (provavelmente metadados do arquivo).
    *   Copia 16 bytes (`0x10`) para o offset `0x04` da nova estrutura (possivelmente matrix de transformação ou cabeçalho).
6.  **Atribuição de Nome**: Copia o nome do recurso (obtido via parâmetro ou lido do arquivo) para o offset `0x314` (`_Dst + 0x85`) da estrutura.
7.  **Finalização**: Fecha o handle do fluxo e retorna o ponteiro do objeto criado.

## Globais e Estruturas
*   **Offsets da Estrutura Alocada (Tamanho 0x29c / 668 bytes):**
    *   `[0x00]`: **Profundidade** (`param_3`).
    *   `[0x04]`: **Dados de Cabeçalho** (16 bytes, possivelmente matriz local).
    *   `[0x314]` (`+0x85*4`): **Nome do Objeto** (string).
    *   `[0x298]` (`+0xa6*4`): **Ponteiro para Filho** (Lista encadeada ou árvore).
*   **Constantes:**
    *   `0x20019`: Flag de leitura de arquivo/atributo.
    *   `0x29c`: Tamanho da estrutura de entidade/malha.

## Chamadas Importantes
*   `operator_new`: Alocação dinâmica.
*   `FUN_100e8670`: Provavelmente `ReadStreamBytes` (Leitura bruta).
*   `FUN_10099c40`: Provavelmente `CopyMemory` ou `InitTransform`.
*   `FUN_100a41f0`: Provavelmente `SetObjectName` ou `StringCopy`.

## Pseudocódigo Limpo

```c
typedef struct Entity {
    int depth;              // Offset 0x00
    char header_data[16];   // Offset 0x04
    // ... outros campos ...
    char* name;             // Offset 0x314 (apontando para dados)
    struct Entity* child;  // Offset 0x298
} Entity;

Entity* LoadMeshFromStream(int stream_handle, char* name, int depth, Entity* parent) {
    Entity* new_entity = NULL;
    
    // Caso recursivo: Adiciona filho ao nó existente
    if (parent != NULL) {
        Entity* child = LoadMeshFromStream(stream_handle, name, depth + 1, parent->child);
        parent->child = child;
        return child; // Inferência: Retorna o novo filho (embora o código original retorne new_entity)
    }

    // Caso base: Leitura do fluxo
    int file_context = OpenStreamContext(stream_handle, name, 0, 0x20019);
    
    if (file_context != 0) {
        // Leitura de propriedades básicas
        if (GetStreamProperty(file_context, "clsid", ...)) {
            // Erro ou validação
        } else {
            void* buffer_data[512]; // Buffer stack
            ReadFromStream(file_context, buffer_data, 0x200);
            
            new_entity = (Entity*)malloc(0x29c);
            if (new_entity) {
                memset(new_entity, 0, 0x29c);
                new_entity->depth = depth;
                
                // Processamento de metadados (offsets e tamanhos inferidos)
                char meta_buffer[200];
                // Leitura de propriedades específicas
                ReadProperty(file_context, meta_buffer, 100);
                
                // Extração e cópia de dados binários (Matrizes/Geo?)
                char bin_data[16];
                if (ProcessBinaryData(meta_buffer, bin_data) == 0) {
                    memcpy(new_entity->header_data, bin_data, 16);
                }
                
                // Atribuição do nome
                if (GetStreamProperty(file_context, "description", ...)) {
                     // Tratamento de erro ou nome padrão
                }
                SetEntityName(new_entity, name); // Usando param_2 ou valor lido
                
                return new_entity;
            }
        }
        CloseStreamContext(file_context);
    }
    
    return NULL;
}
```