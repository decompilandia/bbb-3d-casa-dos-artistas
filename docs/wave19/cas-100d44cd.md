# Relatório de Análise de Função Descompilada

## 1. Nome Provável da Função
**`GameSession_RequestPlayMove`** (ou `Entity_Interact`)
*Inferência:* A função lida com conexões, estados de sucesso/erro (códigos 1 e 4), e manipulação de estruturas de dados que lembram navegação ou execução de nós em uma máquina de estados (típico de motores BB3D/Blitz). O tratamento de erro e retentativa sugere uma ação de jogo crítica.

## 2. Parâmetros
- **`param_1` (int):** Ponteiro para a **Estrutura do Objeto de Jogo/Conexão**.
  - `+0x01`: Estado atual (`byte`).
  - `+0x02, +0x08, +0x09`: Parâmetros de busca/identificação.
  - `+0x30`: Estado anterior ou ID de comando (comparado com `0x12`).
  - `+0x10`: Ponteiro de dados buffer.
- **`param_2` (char):** **Flag de Retentativa (Recursion Flag)**.
  - Impede loops infinitos ao chamar a função recursivamente após falha.

## 3. Passo a Passo da Execução
1.  **Inicialização:** Zera variável local de controle (`local_8`).
2.  **Busca de Referência:** Chama `FUN_100d4670` para obter um índice/ponteiro (`iVar1`) baseado nos parâmetros do objeto.
3.  **Verificação de Existência:** Se `iVar1` for nulo (objeto não encontrado), define o estado do objeto (`param_1 + 1`) como **4 (Falha/Abortado)** e retorna.
4.  **Verificação de Conexão Pré-existente:** Se o objeto em `param_1 + 0x30` já tiver o valor `0x12` (Conectado/Pronto?), atualiza estado para **1 (Sucesso)**, copia dados e retorna.
5.  **Setup de Conexão (Caminho Principal):**
    - Calcula offset da estrutura global `DAT_1013aa34` usando o índice `iVar1`.
    - Verifica se o objeto já tem um handle qualificado (offset `+0x14`). Se não, chama `FUN_100d4182` para creat/qualify.
    - Prepara um **buffer de requisição** (`local_58` etc.)via `_memset` e preenchimento de campos:
        - Define opcode `0x2C` (Provável "Play" ou "Start").
        - Copia flags, ponteiros de buffer e tamanhos do objeto atual para o pacote.
6.  **Envio de Comando:** Chama uma função de dispatch (`DAT_10100094` - possivelmente `send`) com o buffer preparado.
7.  **Tratamento de Retorno:**
    - Copia dados de resposta para `param_1 + 0x40`.
    - **Se Sucesso:** Define estado **1**. Se houver dadosExtras (`local_56`), mantém estado **4** (processando).
    - **Se Falha:** Define estado **4**. Verifica códigos de erro via `DAT_10100188` (provável `WSAGetLastError` ou `GetLastError`).
        - Se o erro for recuperável ex: `0x79`/`0x45D`), destrói o handle antigo (`DAT_101000e8`), atualiza a tabela global e **chama a si mesmo recursivamente** com `param_2 = 1`.
8.  **Retorno:** Retorna o valor do estado atual (`param_1 + 1`).

## 4. Globais e Estruturas (Offsets)
- **Estrutura `param_1` (Objeto Atual):**
  - `+0x01`: Estado (1 = OK, 4 = Erro/Pendente).
  - `+0x30`: Estado da conexão/Comando anterior.
  - `+0x10`: Ponteiro para buffer de dados.
- **Estrutura Global `DAT_1013aa34` (Buffer/Tabela de Entidades):**
  - Tamanho da entrada: `0x3C` (60 bytes).
  - `+0x00`: Dados principais.
  - `+0x14`: Handle/Socket qualificado (verifica `-1` para nulo).
- **Estrutura da Requisição (Stack `local_58`):**
  - Tamanho total `0x50` (80 bytes).
  - Iniciada com código `0x2C` (Provável Command ID).

## 5. Chamadas Importantes
- **`FUN_100d4670`:** `GetEntityIndex` (Busca índice na tabela global).
- **`FUN_100d4182`:** `CreateOrQualifyHandle` (Obtém handle válido para comunicação).
- **`_memset`:** Limpeza de buffer padrão C.
- **`DAT_10100094`:** `SendPacket` (Envia dados pelo handle).
- **`DAT_101000e8`:** `CloseHandle` (Fecha conexão antiga em caso de falha).
- **`DAT_10100188`:** `GetErrorCode` (Obtém código de erro do sistema).

## 6. Pseudocódigo Limpo
```c
enum GameState {
    STATE_PROCESSING_ERROR = 1, // InFERÊNCIA: código 1 parece ser sucesso ou estado intermediário válido
    STATE_FAILED_PENDING   = 4  // Inferência: código 4 parece ser falha ou processando erro
};

uint GerenciarMovimento(Entity* obj, bool isRetry) {
    // 1. Buscar entidade alvo
    int index = GetEntityIndex(obj->paramA, obj->paramB, obj->paramC);
    
    if (index == 0) {
        obj->state = STATE_FAILED_PENDING;
        return STATE_FAILED_PENDING;
    }

    // 2. Verificar se já conectado/pronto
    if (obj->connectionState == 0x12) { 
        obj->state = STATE_PROCESSING_ERROR;
        CopyMemory(obj->buffer, globalTable[index] + offset, 0x24);
        return STATE_PROCESSING_ERROR;
    }

    // 3. Preparar Estrutura Global
    int entryOffset = index * 0x3C;
    if (globalTable[entryOffset + 0x14] == -1) {
        globalTable[entryOffset + 0x14] = CreateHandle(globalTable[entryOffset + 0x0C]);
    }

    // 4. Montar Pacote de Requisição
    RequestPacket req;
    memset(&req, 0, sizeof(req));
    req.opcode = 0x2C;
    req.flags = (obj->statusFlags & 8) ? 1 : (~(obj->statusFlags) >> 3) & 2;
    
    // Preencher dados do objeto no pacote
    req.dataPtr = obj->dataPtr;
    req.bufferSize = obj->bufferSize;
    // ... cópia de outros campos ...

    // 5. Enviar
    int result = SendPacket(globalTable[entryOffset + 0x14], &req, sizeof(req));

    // 6. Processar Resposta
    CopyDataToObj(obj->responseBuffer, ...);

    if (result == 0) { // Falha no envio
        obj->state = STATE_FAILED_PENDING;
        obj->lastError = STATE_FAILED_PENDING;
        
        int errorCode = GetLastError();
        if (errorCode != ERROR_WOULD_BLOCK && errorCode != ERROR_ALREADY_EXISTS) {
            if (!isRetry && (errorCode == TIMEOUT || errorCode == NETWORK_ERROR)) {
                CloseHandle(globalTable[entryOffset + 0x14]);
                ResetEntityState(globalTable, index);
                // Retentativa única
                return GerenciarMovimento(obj, true); 
            }
        }
    } else {
        obj->state = STATE_PROCESSING_ERROR;
        if (obj->hasExtraData) { // Inferido de local_56
            obj->state = STATE_FAILED_PENDING;
        }
    }

    return obj->state;
}
```