## Relatório de Análise: `FUN_10020fed`

### 1. Nome Provável
`GetInputState` ou `CheckControlFlag` (inferência)  
*Função que verifica o estado de um botão/controle específico (mapeado via `DAT_100faddc`) em um dispositivo de entrada (teclado, mouse ou joystick) e retorna um booleano.*

---

### 2. Assinatura e Parâmetros
```cpp
void __thiscall FUN_10020fed(void* this, uint32_t* pOutResult);
```

| Parâmetro | Tipo | Convenção | Descrição |
| :--- | :--- | :--- | :--- |
| `this` | `void*` | ECX | Ponteiro para o objeto gerenciador de entrada (Input Manager / Device). |
| `pOutResult` | `uint32_t*` | Stack (1º arg) | Ponteiro de saída onde será escrito `1` (true/pressionado) ou `0` (false/solto). |

---

### 3. Globais e Estruturas Acessadas

| Símbolo / Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `DAT_100faddc` | `uint32_t` (global) | **ID do controle/botão atual** a ser verificado. Valores observados: `0x10`, `0x18`, `0x20`. (inferência: mapeamento de ações do jogo para índices de hardware). |
| `this + 0x68` | `void**` | Ponteiro para a **estrutura do dispositivo de entrada** (provavelmente `IDirectInputDevice8*` ou wrapper Blitz3D). |
| `Device + 0x98` | `uint32_t` | **Buffer de estado bruto** do dispositivo (bitmask de botões/teclas pressionadas). |

**Estrutura Inferida (Dispositivo de Entrada):**
```c
struct InputDevice { // Tamanho mínimo 0x9C
    // ... outros membros ...
    uint32_t buttonStateBitmask; // Offset 0x98
};
```

**Estrutura Inferida (Gerenciador - `this`):**
```c
struct InputManager {
    // ... outros membros ...
    InputDevice* pDevice; // Offset 0x68
};
```

---

### 4. Passo a Passo (Lógica)

1.  **Inicialização**: Define `uVar1` (máscara de bit) como `0`.
2.  **Mapeamento de Controle (`DAT_100faddc`)**:
    *   Se `0x10` → Máscara = `0x400` (Bit 10).
    *   Se `0x18` → Máscara = `0x200` (Bit 9).
    *   Se `0x20` → Máscara = `0x100` (Bit 8).
    *   *Caso contrário*: Máscara permanece `0` (resultado será sempre falso).
3.  **Acesso ao Dispositivo**: Lê `this + 0x68` para obter o ponteiro do dispositivo (`pDevice`).
4.  **Leitura de Estado**: Acessa `pDevice + 0x98` para ler o bitmask atual dos botões (`currentState`).
5.  **Teste de Bit**: Realiza `AND` bit a bit: `currentState & uVar1`.
6.  **Escrita do Resultado**: Escreve `1` em `*pOutResult` se o resultado do `AND` for não-zero; caso contrário, escreve `0`.

---

### 5. Chamadas Importantes
*Nenhuma chamada de função externa (`CALL`) identificada no corpo da função. Acesso direto à memória (globals/offsets).*

---

### 6. Pseudocódigo Limpo

```c
// Globals
extern uint32_t g_CurrentControlID; // DAT_100faddc

void __thiscall InputManager_CheckControl(InputManager* this, uint32_t* pOutResult)
{
    uint32_t bitMask = 0;

    // Mapeia ID do controle (global) para bit específico no buffer do dispositivo
    switch (g_CurrentControlID)
    {
        case 0x10: bitMask = 0x400; break; // Bit 10 (inferência: ex: "Pular", "Ação 1")
        case 0x18: bitMask = 0x200; break; // Bit 9  (inferência: ex: "Agachar", "Ação 2")
        case 0x20: bitMask = 0x100; break; // Bit 8  (inferência: ex: "Atirar", "Ação 3")
        default:   bitMask = 0;     break; // Desconhecido -> Sempre falso
    }

    // Ponteiro para o dispositivo (DirectInput Device / Blitz3D Device) em this+0x68
    InputDevice* pDevice = *(InputDevice**)( (uintptr_t)this + 0x68 );
    
    // Verifica se o dispositivo é válido (segurança implícita no original, mas bom explicitar)
    if (pDevice == NULL) {
        *pOutResult = 0;
        return;
    }

    // Lê estado bruto dos botões em device+0x98
    uint32_t currentButtons = *(uint32_t*)( (uintptr_t)pDevice + 0x98 );

    // Testa o bit correspondente e normaliza para 0 ou 1
    *pOutResult = ( (currentButtons & bitMask) != 0 ) ? 1 : 0;
}
```

---

### 7. Observações Finais
*   **Dependência de Global**: A função depende criticamente de `DAT_100faddc` ser definido *antes* da chamada. Isso sugere um padrão de "Configurar ID do controle -> Chamar GetState".
*   **Hardcoded Mapping**: O mapeamento `ID -> BitMask` é fixo no código (`0x10->10`, `0x18->9`, `0x20->8`). Não há tabela de configuração dinâmica visível aqui.
*   **Blitz3D Context**: Em Blitz3D, `0x98` (152 bytes) é um offset comum para o array de estado de botões em objetos `TJoystick` ou `TMouse`/`TKeyboard` wrappers de DirectInput 8. O offset `0x68` no manager aponta para o objeto dispositivo ativo.