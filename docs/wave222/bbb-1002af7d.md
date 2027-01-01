## Relatório de Análise: `FUN_1002af7d`

### 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1002AF7D` |
| **Convenção de Chamada** | `cdecl` (padrão Blitz3D/Windows x86) |
| **Retorno** | `void` |
| **Parâmetros** | Nenhum |
| **Nome Provável** | `GetMouseDelta` / `ReadMouseMovement` / `UpdateMouseInputState` **(inferência)** |
| **Categoria** | Input / Sistema de Mouse |

---

### 2. Passo a Passo (Análise Lógica)

1.  **Reserva de Stack**: Aloca 2 bytes na pilha (`local_6`, `local_5`), provavelmente para armazenar valores de 8 bits (signed/unsigned char) ou booleanos.
2.  **Chamada Interna**: Invoca `FUN_1002b8c0` passando os endereços das duas variáveis locais por referência (`&local_6`, `&local_5`).
3.  **Descarta Resultados**: A função **não utiliza** os valores escritos em `local_6` e `local_5` após a chamada; não há cópia para registradores de retorno (`EAX`), globais ou parâmetros de saída.
4.  **Retorno**: Encerra a execução (`return`).

> **Observação Crítica**: Como os resultados da chamada interna são ignorados, esta função atua como um *wrapper* que força a execução de um side-effect (efeito colateral) dentro de `FUN_1002b8c0` — tipicamente **limpar buffer de movimento do mouse**, **resetar estado de clique** ou **processar mensagens de input pendentes** **(inferência)**.

---

### 3. Globais, Estruturas e Offsets
*Nenhum acesso a variáveis globais ou estruturas complexas identificado neste trecho.*  
Apenas variáveis locais de pilha (`undefined1` / `byte`) são manipuladas.

| Variável Local | Offset (EBP) | Tamanho | Tipo Provável | Uso |
| :--- | :--- | :--- | :--- | :--- |
| `local_6` | `-0x6` / `-0x2` | 1 byte | `char` / `bool` / `int8_t` | Parâmetro de saída (ignorado) |
| `local_5` | `-0x5` / `-0x1` | 1 byte | `char` / `bool` / `int8_t` | Parâmetro de saída (ignorado) |

---

### 4. Chamadas Importantes (Call Graph)

| Endereço | Nome Atual | Função Provável | Direção | Observação |
| :--- | :--- | :--- | :--- | :--- |
| `0x1002B8C0` | `FUN_1002b8c0` | `GetRawMouseDelta` / `PollMouseHardware` / `DirectInput_GetDeviceState` **(inferência)** | **Callee** | Recebe dois ponteiros para `byte`. Provavelmente preenche: **Delta X** e **Delta Y** (movimento relativo) ou **Estado Botão Esquerdo/Direito**. |

---

### 5. Pseudocódigo Limpo (C Anotado)

```c
// Endereço: 0x1002AF7D
// Provável: Processa/Reseta estado interno do mouse (side-effect only)
void ProcessMouseInput(void)
{
    // Variáveis temporárias para receber dados da camada baixa (DirectInput/Win32)
    // Inferência: int8_t ou char (valores -128..127 ou 0..255)
    int8_t out_delta_x; // local_6
    int8_t out_delta_y; // local_5

    // Chama rotina de baixo nível que lê hardware / buffer de input
    // Os valores retornados SÃO DESCARTADOS intencionalmente.
    // Objetivo provável: Consumir eventos pendentes para não acumular drift/lag.
    ReadMouseLowLevel(&out_delta_x, &out_delta_y); // FUN_1002b8c0

    // Nenhum processamento adicional, nenhum retorno.
    return;
}

// Assinatura inferida da função chamada (0x1002B8C0):
// void ReadMouseLowLevel(int8_t* out_x, int8_t* out_y);
```

---

### 6. Hipóteses de Contexto (Blitz3D / BBB3D)

*   **Blitz3D** abstrai input via comandos `MouseX()`, `MouseY()`, `MouseDown()`, `MouseHit()`.
*   `FUN_1002af7d` pode ser o **stub interno** chamado a cada frame pelo loop principal do motor (`RunGameLoop` ou similar) para **sincronizar o estado do mouse** com o sistema operacional/DirectInput.
*   O descarte dos valores sugere que `FUN_1002b8c0` **acumula deltas internamente** (em variáveis globais/estáticas não visíveis aqui) e esta chamada serve apenas para **zerar o acumulador do frame anterior** ou **processar a fila de mensagens `WM_MOUSEMOVE`**.
*   Alternativamente, `local_6`/`local_5` podem ser flags de *botão pressionado/soltado* que `FUN_1002b8c0` reseta ao ler.