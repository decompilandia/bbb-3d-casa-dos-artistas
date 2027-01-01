# Relatório de Análise: `FUN_100a95ba`

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100a95ba` |
| **Nome Provável** | `ProcessarEventoTecladoEspecial` / `HandleSpecialKeyEvent` (inferência) |
| **Convenção de Chamada** | `__cdecl` (padrão Blitz3D/BBB) |
| **Retorno** | `int` (retorna `param_2` inalterado) |

## 2. Parâmetros
| Ordem | Tipo | Nome (inferência) | Descrição |
| :--- | :--- | :--- | :--- |
| 1 | `int` | `keyCode` / `scanCode` | Código da tecla/scancode. Valor negativo indica tecla especial ou estado estendido (inferência). |
| 2 | `undefined4` | `wParam` / `msgParam` | Parâmetro genérico da mensagem Windows (ex: `wParam` de `WM_KEYDOWN`). Repassado inalterado. |
| 3 | `int` | `msgType` / `eventType` | Tipo de mensagem/evento. Valor `10` parece ser um tipo específico de evento de tecla (inferência). |

## 3. Análise Passo a Passo
1.  **Verificação de Condição Específica**: Testa se `param_3` (tipo de evento) é igual a **10** **E** se `param_1` (código da tecla) é **negativo** (`< 0`).
2.  **Definição de Flag (`uVar1`)**:
    *   Se a condição for verdadeira: `uVar1` recebe **1** (true/flag ativa) e `param_3` é forçado para **10** (redundante, mas garante o valor).
    *   Caso contrário: `uVar1` recebe **0** (false/flag inativa).
3.  **Dispatch/Encaminhamento**: Chama `FUN_100a95e7` passando os 3 parâmetros originais (com `param_3` possivelmente reafirmado como 10) mais a flag `uVar1` calculada.
4.  **Retorno**: Retorna `param_2` (o segundo parâmetro original) inalterado.

## 4. Globais, Estruturas e Offsets
*Nenhum acesso a variáveis globais ou estruturas de memória (offsets) identificado neste trecho.* A função opera apenas com registradores/pilha (parâmetros locais).

## 5. Chamadas Importantes
| Endereço | Nome (Atual) | Nome Provável (inferência) | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100a95e7` | `FUN_100a95e7` | `ProcessarEntradaTecladoCore` / `DispatchKeyEvent` | Função principal de tratamento de input de teclado. Recebe a flag extra indicando "tecla especial/estendida com evento tipo 10". |

## 6. Pseudocódigo Limpo (C)

```c
// Processa pré-condição para evento de tecla especial (tipo 10 + scancode negativo)
// Retorna o wParam original (param_2) para cadeia de mensagens Windows.
int ProcessarEventoTecladoEspecial(int keyCode, int wParam, int eventType)
{
    int specialFlag = 0; // Flag para FUN_100a95e7

    // (inferência) Evento tipo 10 = WM_KEYDOWN/WM_SYSKEYDOWN ou similar específico do engine
    // (inferência) keyCode < 0 = Tecla estendida (ex: Setas, Ctrl Dir, Alt Gr) ou flag de scancode estendido
    if (eventType == 10 && keyCode < 0)
    {
        specialFlag = 1;
        eventType = 10; // Garantia redundante do tipo
    }

    // Encaminha para o handler principal com a flag de tecla especial
    ProcessarEntradaTecladoCore(keyCode, wParam, eventType, specialFlag);

    return wParam; // Passa adiante para DefWindowProc ou loop de mensagens
}
```