# Relatório de Análise de Função Descompilada

## 1. Identificação
*   **Nome Provável da Função:** `GlobalResource_TransferRequest` (ou similar, ex: `RequestAssetLoad`).
*   **Motivo:** A função decide entre carregar um recurso do zero (`CreateLoad`) ou transferir dados compartilhados (`CopyFrom`), atualizando flags de status e ponteiros de saída.

## 2. Assinatura e Parâmetros
A função utiliza `unaff_EBP` (Base Pointer) indicando uma convenção de chamada onde os argumentos são lidos via stack offset.

*   **Parâmetro 1 (`unaff_EBP + 0x1c`):** Ponteiro para uma estrutura de contexto/recurso (`SourceResource*`).
*   **Parâmetro 2 (`unaff_EBP + 0x20`):** Ponteiro para um inteiro de flags de status (`StatusFlags*`).
*   **Parâmetro 3 (`unaff_EBP + 0x24`):** Ponteiro para um booleano de resultado (`SuccessBool*`).
*   **Parâmetro 4 (`unaff_EBP + 0x08`):** Ponteiro para estrutura de saída (`OutputResult*`).

## 3. Análise Passo a Passo

1.  **Inicialização:** Executa uma rotina genérica de entrada (`FUN_1007622c`).
2.  **Verificação de Flag:**
    *   Lê o offset `+0xC` da estrutura passada no Parâmetro 1.
    *   Testa o bit `0x4000`.
    *   *Desvio Condicional:*
        *   **Se o bit NÃO está definido (Caminho A):** Executa uma rotina de criação/carregamento novo.
        *   **Se o bit ESTÁ definido (Caminho B):** Executa uma rotina de transferência/cópia/tratamento de erro.

3.  **Caminho A (Bit 0x4000 = 0): Processo de Carga**
    *   Aloca/Obtém um objeto temporário.
    *   Chama `FUN_1006eb7f` (Inferência: `CreateLoadTask` ou `InitLoadParams`).
    *   Chama `FUN_1007aab7` (Retorna um código de status/contagem em `uVar8`).
    *   Verifica se houve sucesso. Se falhou (`uVar8 < 2`), armazena o código de erro no resultado.

4.  **Caminho B (Bit 0x4000 = 1): Processo de Transferência/Alternativo**
    *   Executa uma sequência de funções que sugerem manipulação de estados gráficos ou de buffer:
        *   `FUN_1007149a`: Reset/Setup inicial.
        *   `FUN_10070eea(0)` / `(1)`: Liga/Desliga estados.
        *   `FUN_10071029`: Transferência de dados (possivelmente referenciando `DAT_100d2148`).
        *   `FUN_10071cdc`: Executa a transferência principal.
    *   Atualiza o resultado final com o retorno da transferência.

5.  **Finalização e Limpeza:**
    *   Verifica um terceiro parâmetro (`unaff_EBP + 0x14`) via `FUN_10071fb3`.
    *   **Flag de Sucesso:** Se `FUN_10071fb3` retornar verdadeiro, ativa o bit 1 (`flags |= 1`) no Parâmetro 2.
    *   **Flag de Erro:** Se o resultado for negativo (`< 0`), ativa o bit 2 (`flags |= 2`).
    *   Caso contrário, escreve `true/false` no ponteiro do Parâmetro 3.
    *   **Retorno:** Copia dados auxiliares (`unaff_EBP + 0xC` e `+0x10`) para a estrutura de saída (`Parâmetro 4`).

## 4. Estruturas de Dados (Offsets Inferidos)

### Estrutura: `SourceResource` (Offset `+0x1c`)
*   `+0x00`: (Desconhecido)
*   `+0x0C`: `DWORD Flags` (Contém bit de controle `0x4000`).

### Estrutura: `OutputResult` (Offset `+0x08`)
*   `+0x00`: `DWORD DataPtr` (ou Handle)
*   `+0x04`: `DWORD DataSize` (ou Handle Aux)

## 5. Chamadas Importantes
*   `FUN_1007622c`: **Runtime_InitFrame** (Entrada padrão de função).
*   `BIT 0x4000`: **IS_SHARED_RESOURCE** ou **IS_VIRTUAL**. Controla se copia dados existentes ou cria novos.
*   `FUN_10071cdc`: **Resource_ExecuteTransfer**. Processa os dados no caminho alternativo.
*   `FUN_1006eb7f`: **Resource_CreateNew**. Inicializa o recurso no caminho padrão.

## 6. Pseudocódigo Limpo

```c
void Resource_TransferRequest(void* param1, int* status_flags, bool* success_ptr, OutputResult* out_result) {
    int result_code;
    SourceResource* src = (SourceResource*)param1;

    Runtime_InitFrame(); // FUN_1007622c
    
    // Verifica flag de recurso compartilhado/virtual
    if ((src->flags & 0x4000) == 0) {
        // Caminho: Criação Normal
        void* temp_obj = Runtime_GetObject(); // FUN_1007ab41
        *temp_obj = 0;
        
        // Prepara e executa carga
        void* load_params = PrepareLoadParams(); // Inferência interna
        result_code = Resource_InitNew(load_params); // FUN_1006eb7f
        
        // Verifica resultados
        uint status = Resource_ProcessRequest(result_code);
        if (status < 2) {
            result_code = status; // Armazena código de erro?
        }
    } 
    else {
        // Caminho: Transferência/Cópia
        PrepareTransfer(src);
        State_Set(0); // FUN_10070eea
        
        // Executa cópia de dados (provavelmente gráficos)
        result_code = Resource_ExecuteTransfer(transfer_data);
        
        State_Set(1);
        // Restaura estados...
    }

    // Atualização de Status
    if (CheckCondition(param_extra)) { // FUN_10071fb3
        *status_flags |= 1; // Flag de Condição OK
    }

    if (result_code < 0) {
        *status_flags |= 2; // Flag de Erro
    } else {
        *success_ptr = (result_code != 0);
    }

    // Preenche estrutura de saída
    out_result->ptr = temp_data_ptr;
    out_result->size = temp_data_size;
    
    return;
}
```