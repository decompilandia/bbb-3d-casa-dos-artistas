## Relatório de Análise: `FUN_1002deb6`

### 1. Nome Provável
**`GetMousePosition`** / **`ReadMouseState`** / **`PollMouseInput`** (inferência)
*Rationale:* A função não recebe parâmetros, aloca duas variáveis locais de 1 byte (`undefined1`) e passa seus endereços para uma sub-rotina (`FUN_1002e2af`). Em engines Blitz3D, coordenadas de mouse (X, Y) ou estados de botão são frequentemente retornados via ponteiros (`ByRef`). O uso de 1 byte por variável sugere coordenadas normalizadas (0-255), flags de botão, ou delta de movimento relativo.

### 2. Parâmetros
**Nenhum** (void).

### 3. Passo a Passo
1.  **Reserva de Pilha:** Aloca 2 bytes na stack para variáveis locais (`local_6`, `local_5`).
2.  **Chamada Interna:** Invoca `FUN_1002e2af` passando o endereço de `local_6` (primeiro argumento) e `local_5` (segundo argumento).
3.  **Descarta Resultados:** Não utiliza os valores escritos em `local_6`/`local_5` após o retorno (não há `return` de valor, nem escrita em global, nem passagem para outra função).
4.  **Retorno:** Encerra a função (`return`).

### 4. Globais / Estruturas (Offsets)
*   **Nenhum acesso direto a globais identificado** neste trecho.
*   **Estrutura de Pilha (Stack Frame):**
    *   `local_6` (Offset `EBP-0x6` ou `ESP+...`): `undefined1` (1 byte) — **Saída 1** (ex: MouseX, ButtonState, DeltaX).
    *   `local_5` (Offset `EBP-0x5`): `undefined1` (1 byte) — **Saída 2** (ex: MouseY, WheelDelta, DeltaY).

### 5. Chamadas Importantes
| Endereço | Função | Convenção Provável | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| `0x1002e2af` | `FUN_1002e2af` | `__cdecl` / `__stdcall` | **`GetMouseInputInternal`** / `PollMouse`. Lê hardware/DirectInput e escreve 2 bytes de resultado nos ponteiros fornecidos. |

### 6. Pseudocódigo Limpo

```c
// Inferência: Função wrapper para ler estado do mouse (posição ou botões)
// mas que descarta o resultado imediatamente. Pode ser código morto,
// stub de debug, ou chamada para forçar atualização de estado interno (side-effect).

void GetMousePosition_DiscardResult(void)
{
    // Variáveis locais para receber saída da rotina interna (ByRef)
    // Tamanho: 1 byte cada (undefined1)
    uint8_t out_Param1; // local_6  (ex: X / Botão Esquerdo / DeltaX)
    uint8_t out_Param2; // local_5  (ex: Y / Botão Direito  / DeltaY)

    // Chama rotina de baixo nível que preenche os ponteiros
    // Assinatura provável: void PollMouse(uint8_t* pOut1, uint8_t* pOut2);
    PollMouseInternal(&out_Param1, &out_Param2);

    // VALORES IGNORADOS AQUI (inferência: side-effect em FUN_1002e2af ou código morto)
    return;
}
```

---

**Observações Finais:**
*   A função aparenta ser **inútil funcionalmente** (lê input e joga fora), a menos que `FUN_1002e2af` possua **side-effects críticos** (ex: atualiza buffer global de input, limpa flags de "clique consumido", sincroniza DirectInput).
*   Verifique `FUN_1002e2af` para confirmar se atualiza globais (ex: `g_MouseState`).
*   O uso de `undefined1` (bytes) em vez de `int` (4 bytes) é atípico para coordenadas de tela absolutas (que costumam ser 16 ou 32 bits), reforçando a hipótese de **estados booleanos (botões)**, **deltas relativos** ou **coordenadas normalizadas (0-255)**.