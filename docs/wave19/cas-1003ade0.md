# Relatório de Análise de Função Descompilada

## 1. Nome Provável da Função
**`FlipGraphics`** (vbFlip) ou **`RenderFrame`**

**Justificativa:** A função lida com troca de buffers (`Flip`), tratamento de erros de retorno de código (`Flip Failed - Return code`) e tem comportamento condicional baseado no estado do motor gráfico (Strech/Blt). A string de erro explícita confirma a natureza gráfica.

## 2. Parâmetros
*   `int param_1`: **Contexto do Motor** (provavelmente `BBStr` ou um ponteiro para objeto de contexto Blitz3D).
*   `char param_2`: **Flag de Sincronização/VSync**.
    *   `0`: Operação assíncrona ou padrão.
    *   `!= 0`: Operação síncrona (tentativa de drenar eventos ou forçar sincronia).

## 3. Passo a Passo da Execução
1.  **Inicialização**: Configura tratamento de exceções SEH (Windows).
2.  **Verificação de Estado**: Obtém o estado atual do motor (variável global `DAT_1012ba1c`).
3.  **Case 0 (Inválido)**: Se `status < 1`, ignora.
4.  **Case 1-2 (Configuração/Janela)**: Se `status` é 1 ou 2.
    *   Chama funções para atualizar contexto (`FUN_100476b0`).
    *   Atualiza o dispositivo gráfico (`DAT_1012ba18`) se mudou, chamando `CreateBackBuffer` (`FUN_1003acf0`).
5.  **Case 3 (Renderização Ativa)**: Se `status` é 3 (Motor rodando).
    *   Se `param_2` é 0: Faz um flip simples/verificação.
    *   Se `param_2` não é 0:
        *   Entra em um loop para processar eventos pendentes (Input/Mensagem do Windows) até que a fila esteja vazia (chamadas recursivas via vtable offset `0x44`).
        *   Executa o Flip final.
    *   **Tratamento de Erro**: Se o Flip falhar (retorno negativo), constrói uma mensagem de erro "Flip Failed - Return code..." e lança uma exceção/exibe erro via `FUN_1000310e`. Limpa strings e encerra.

## 4. Globais e Estruturas (Offsets)

### Variáveis Globais (Inferidas)
*   `DAT_1012ba1c`: **`g_DeviceStatus`**. Estado atual do dispositivo (0=Inativo, 1/2=Inicializando, 3=Ativo).
*   `DAT_1012ba18`: **`g_CurrentRenderer`**. Ponteiro ou handle para o renderizador atual.
*   `DAT_1012ba08`: **`g_ErrorHandler`**. Ponteiro para objeto de tratamento de runtime/erros.

### Estruturas
*   **Objeto de Contexto (param_1)**:
    *   Offset `+0x10`: Ponteiro para classe interna de gerenciamento gráfico.
*   **Classe Gráfica Interna**:
    *   Offset `+0x44`: Ponteiro de função para **`ProcessEvents`** ou **`PeekMessage`**.
*   **Objeto Retornado por `FUN_10052110`**:
    *   Offset `+0x2c`: Ponteiro de função para **`Flip`** ou **`Blt`**.
*   **Objeto de Erro (Runtime)**:
    *   Offset `+0x14`: Ponteiro de função para **`RaiseError`**.

## 5. Chamadas Importantes
*   `FUN_10047690` / `FUN_10047680`: Lock/Unlock de contexto gráfico (Crítico).
*   `FUN_1003acf0`: **`CreateBackBuffer`**. Recria a superfície de renderização.
*   `FUN_10052110`: **`GetGraphicsDriver`**. Obtém o driver ativo.
*   `FUN_1003310e`: **`ThrowRuntimeError`**. Lança erro formatado.
*   `FUN_1008cc5c`: **`FreeBBString`**. Liberação de string da memória.
*   `ptr->offset 0x44`: **`UpdateInput`** / Poll Events.
*   `ptr->offset 0x2c`: **`Present`** / Flip Buffer.

## 6. Pseudocódigo Limpo

```c
// Inferência: Função de Flip de Tela com tratamento de VSync option
void Graphics_Flip(Context* ctx, bool sync_mode) {
    int driver_status = g_DeviceStatus;
    
    // Início区委 (SEH setup omitido para clareza)
    LockGraphicsContext();

    if (driver_status > 0) {
        if (driver_status < 3) {
            // Modo Janela ou Inicialização
            if (sync_mode) {
                UpdateWindowState(); // FUN_100476b0
            }
            
            void* current_drv = GetRendererObject();
            // Se o driver mudou, recria o back buffer
            if (current_drv != g_CurrentRenderer) {
                g_CurrentRenderer = current_drv;
                CreateBackBuffer(); // FUN_1003acf0
            }
        } 
        else if (driver_status == 3) {
            // Modo Renderização Ativa
            Driver* drv = GetGraphicsDriver(); // FUN_10052110
            
            int result_code;
            
            if (!sync_mode) {
                // Flip simples sem drenar eventos
                result_code = drv->vtable->Flip(drv, 0, 9); 
            } 
            else {
                // Processa todos os eventos pendentes antes do flip
                // Inferência: Loop de Input poll
                int event_status = ctx->graphics_obj->vtable->PollEvents(ctx->graphics_obj, &sync_mode);
                while (event_status != -1 && event_status != 0) {
                    event_status = ctx->graphics_obj->vtable->PollEvents(ctx->graphics_obj, 0);
                }
                result_code = drv->vtable->Flip(drv, 0, 1);
            }

            // Tratamento de Erro Crítico
            if (result_code < 0) {
                string errMsg = FormatString("Flip Failed - Return code ", result_code);
                
                // Lança exceção no runtime Blitz
                Runtime_Error(errMsg); 
                
                // Limpeza de memória e disparo de exceção
                FreeString(errMsg);
                if (g_ErrorHandler) {
                    g_ErrorHandler->vtable->Throw();
                }
            }
        }
    }
    
    UnlockGraphicsContext();
}
```