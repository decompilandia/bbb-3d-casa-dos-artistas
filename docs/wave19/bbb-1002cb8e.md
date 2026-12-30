# Relatório de Análise de Função Descompilada (Blitz3D / DirectInput)

## 1. Identificação
*   **Nome Provável:** `CreateKeyboardDevice` (ou `Keyboard_Init`)
*   **Classe/Contexto:** Sistema de Input (DirectInput).
*   **Fonte:** Jogo BBB3D / Casa dos Artistas ( engine Blitz3D ).

## 2. Parâmetros
*   **Entrada (Implícita):** A função utiliza registradores não inicializados (`unaff_EBP`) para acessar argumentos, típico de código otimizado ou prolog cortado.
    *   `unaff_EBP + 8`: Provavelmente um ponteiro duplo (`void**`) ou referência para o objeto Device a ser criado/configurado (Inferência: `LPDIRECTINPUTDEVICE8*`).
*   **Retorno:** `undefined4 *` (ponteiro de 4 bytes).
    *   Retorna um ponteiro para uma estrutura de objeto C++ alocada dinamicamente que gerencia o dispositivo de teclado.
    *   Retorna `NULL` (0) em caso de falha.

## 3. Passo a Passo da Execução
1.  **Inicialização:** Chama `FUN_1007622c`, que configura algum estado global ou log preparatório.
2.  **Criação do Dispositivo:**
    *   Acessa uma tabela de funções virtuais em `offset 0x24`.
    *   Chama o método de criação do dispositivo.
    *   **Verificação:** Se falhar (< 0), exibe erro `"keyboard: CreateDeviceEx failed"` e encerra.
3.  **Configuração de Cooperação:**
    *   Acessa tabela virtual em `offset 0x34`.
    *   Define nível cooperativo (Flags: `0x5` = `DISCL_NONEXCLUSIVE | DISCL_BACKGROUND`一般是 padrão).
    *   **Verificação:** Se falhar, prepara mensagem de erro `"keyboard: SetCooperativeLevel failed..."`
4.  **Formato de Dados:**
    *   Acessa tabela virtual em `offset 0x2c`.
    *   Define o formato de dados (passa estrutura global `DAT_100d36e0`, provavelmente `c_dfDIKeyboard`).
    *   **Verificação:** Se falhar, prepara mensagem de erro `"keyboard: SetDataFormat failed"`.
5.  **Configuração de Buffer (SetProperty):**
    *   Prepara uma estrutura local (`DIPROPDWORD`) via `_memset` e atribuições.
        *   Tamanho do header: `0x14` (20 bytes).
        *   Tamanho do objeto: `0x10`.
        *   Buffer Size: `0x20` (32).
    *   Chama método em `offset 0x18` (SetProperty).
6.  **Instanciação do Objeto:**
    *   Aloca memória para uma estrutura interna (`operator_new(0x618)` = 1560 bytes).
    *   Inicializa membros da estrutura.
    *   Define ponteiros para o dispositivo DirectInput real e para a tabela de funções da classe (`LAB_100d15d4`).
7.  **Limpeza:** Atualiza lista de exceções e retorna o objeto criado.

## 4. Globais e Estruturas (Offsets)
*   **Objeto DirectInput (COM Interface):**
    *   `+0x24`: Método `CreateDevice` (Cria dispositivo físico).
    *   `+0x34`: Método `SetCooperativeLevel`.
    *   `+0x2c`: Método `SetDataFormat`.
    *   `+0x18`: Método `SetProperty` (Configura buffer).
    *   `+0x08`: Método `Release` (chamado no erro).
*   **Estrutura Local do Buffer (DIPROPDWORD - Inferido):**
    *   `EBP - 0x24` (diph.dwSize): `0x14`
    *   `EBP - 0x20` (diph.dwHeaderSize): `0x10`
    *   `EBP - 0x14` (dwData): `0x20` (Tamanho do buffer = 32 eventos).
*   **Estrutura de Retorno (Classe C++ do Jogo):**
    *   Tamanho: `0x618` (1560 bytes).
    *   `+0x00`: Ponteiro para VTable (`LAB_100d15d4`).
    *   `+0x184`: Ponteiro para Contexto/Owner (provavelmente `bbInput`).
    *   `+0x185`: Ponteiro para o dispositivo DirectInput real (`LPDIRECTINPUTDEVICE8`).
    *   `+0x183`: Flag booleana (status ativo? inicializado como 0).

## 5. Chamadas Importantes
*   `FUN_1007622c`: Provavelmente `bbRuntime.Log` ou check de estado global.
*   `operator_new(0x618)`: Criação do objeto handler do teclado.
*   `FUN_1002d8ea`: **(Inferência Crítica)** Provavelmente o construtor da classe C++ ou inicialização de membros internos antes da vtable ser definida. Como o código seta a vtable manualmente depois (`*puVar4 = &LAB...`), esta função pode limpar a memória ou configurar defaults.
*   `FUN_1001feb9`: Função de exibição de erro fatal (`RuntimeError` ou similar).

## 6. Pseudocódigo Limpo (Reconstruído)

```cpp
// Tipo inferido para a estrutura do Teclado
class bbKeyboardDevice {
public:
    // VTable em +0
    void* context;       // +0x184 (Inferido: ponteiro para objeto pai/manager)
    LPVOID didevice;     // +0x185 (Ponteiro COM IDirectInputDevice8)
    bool active;         // +0x183 (Flag)
    // ... resto do tamanho 0x618 ...
};

// Protótipo da função^
bbKeyboardDevice* CreateKeyboardDevice(IDirectInput8* diContext) {
    // 1. Setup inicial
    RuntimeLog();

    // 2. Criar Dispositivo
    // Ponteiros extraídos de 'unaff_EBP+8' inferidos como parâmetros
    IDirectInputDevice8* pDevice;
    HRESULT hr = diContext->CreateDevice(GUID_SysKeyboard, &pDevice, NULL);
    
    if (FAILED(hr)) {
        RuntimeError("keyboard: CreateDeviceEx failed");
        return nullptr;
    }

    // 3. Nível Cooperativo
    // Flag 5 = NONEXCLUSIVE | BACKGROUND
    hr = pDevice->SetCooperativeLevel(hwndMain, 5);
    if (FAILED(hr)) {
        RuntimeError("keyboard: SetCooperativeLevel failed...");
        goto cleanup;
    }

    // 4. Formato de Dados
    // DAT_100d36e0 inferido como c_dfDIKeyboard
    hr = pDevice->SetDataFormat(&c_dfDIKeyboard);
    if (FAILED(hr)) {
        RuntimeError("keyboard: SetDataFormat failed");
        goto cleanup;
    }

    // 5. Configurar Buffer (Propriedade)
    DIPROPDWORD dipdw;
    memset(&dipdw, 0, sizeof(dipdw));
    dipdw.diph.dwSize = sizeof(DIPROPDWORD); // 0x14
    dipdw.diph.dwHeaderSize = sizeof(DIPROPHEADER); // 0x10
    dipdw.diph.dwObj = 0;
    dipdw.diph.dwHow = DIPH_DEVICE;
    dipdw.dwData = 32; // Buffer size 0x20

    // Offset 0x18 corresponde a SetProperty na vtable padrão DirectInput
    hr = pDevice->SetProperty(DIPROP_BUFFERSIZE, &dipdw.diph);
    
    if (FAILED(hr)) {
        RuntimeError("keyboard: SetProperty failed");
        goto cleanup;
    }

    // 6. Criar Objeto wrapper do jogo
    bbKeyboardDevice* kbObj = (bbKeyboardDevice*)operator_new(0x618);
    
    if (kbObj) {
        // Função de inicialização auxiliar
        FUN_1002d8ea(); 
        
        kbObj->active = false; // +0x183 = 0
        kbObj->context = context_ptr; 
        kbObj->didevice = pDevice;
        kbObj->vtable = &VTable_Keyboard; // LAB_100d15d4
        return kbObj;
    }

cleanup:
    pDevice->Release();
    return nullptr;
}
```

---
**Legenda de Inferências:**
*   *Os offsets da VTable (0x24, 0x34, etc.) correspondem exatamente à ordem da interface `IDirectInputDevice8` do DirectX, o que confirma a natureza do código.*
*   *O tamanho da alocação (0x618) sugere uma estrutura de gerenciamento de estado complexa, armazenando histórico de teclas ou estados de jogo.*
*   *A variável `unaff_EBP` é claramente o registrador de frame base (EBP) que o Ghidra não conseguiu rastrear estaticamente.*