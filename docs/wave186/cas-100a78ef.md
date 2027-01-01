# Relatório de Análise: `FUN_100a78ef`

## 1. Informações Gerais
*   **Endereço:** `0x100a78ef`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (padrão x86 32-bit), recebe 1 inteiro na stack/registrador.
*   **Tipo de Retorno:** `unsigned int` / `int` (`undefined4` no Ghidra).
*   **Nome Provável:** `GetKeyScanCode` / `MapVirtualKeyToScanCode` / `TranslateKeyCode` (inferência).
*   **Contexto:** Jogo Blitz3D (BBB3D/Casa dos Artistas). Função de mapeamento de códigos de tecla virtuais (Virtual Key Codes - VK) para Scan Codes (códigos de hardware/baixo nível) ou flags de estado específicas do engine.

## 2. Parâmetros
| Nome (inferência) | Tipo | Descrição |
| :--- | :--- | :--- |
| `vk_code` | `int` | Código de tecla virtual (ex: `VK_F1`, `VK_LEFT`, etc.) a ser traduzido. |

## 3. Análise Passo a Passo
1.  **Entrada:** Recebe `param_1` (código da tecla virtual).
2.  **Verificação `0x3A4` (932 decimal):** Se correspondente, retorna `0x411` (1041 decimal).
3.  **Verificação `0x3A8` (936 decimal):** Se correspondente, retorna `0x804` (2052 decimal). *Nota: `0x800` costuma ser flag de "Extended Key" (tecla estendida).*
4.  **Verificação `0x3B5` (949 decimal):** Se correspondente, retorna `0x412` (1042 decimal).
5.  **Verificação `0x3B6` (950 decimal):** Se correspondente, retorna `0x404` (1028 decimal).
6.  **Padrão (Default):** Se nenhum dos acima, retorna `0` (falha/tecla não mapeada/não tratada).

## 4. Mapeamento de Constantes (Valores Hexadecimais)

| Constante Entrada (`param_1`) | Decimal | Constante Saída (`return`) | Decimal | Possível Significado (Inferência baseada em VK Codes padrão) |
| :--- | :--- | :--- | :--- | :--- |
| `0x3A4` | 932 | `0x411` | 1041 | Tecla específica do jogo/engine (não é VK padrão). |
| `0x3A8` | 936 | `0x804` | 2052 | Tecla com flag **Extended (0x800)** + Scan Code `0x04` (geralmente tecla 'A' ou similar em layout custom). |
| `0x3B5` | 949 | `0x412` | 1042 | Tecla específica do jogo/engine. |
| `0x3B6` | 950 | `0x404` | 1028 | Tecla específica do jogo/engine. |

*Observação:* Os valores de entrada (`0x3A4` a `0x3B6`) **não correspondem** aos Virtual Key Codes padrão do Windows (ex: `VK_F1`=0x70, `VK_LEFT`=0x25). Sugere que o engine usa uma tabela de índices interna ou códigos de tecla brutos do DirectInput/DirectX (DIK) modificados, ou offsets de uma enumeração interna do Blitz3D.

## 5. Globais / Estruturas / Offsets
*   **Nenhum acesso a variáveis globais ou estruturas detectado.** Função puramente computacional (tabela de salto/condicional).

## 6. Chamadas Importantes (Calls)
*   **Nenhuma chamada a funções externas ou internas detectada.** Lógica *inline*.

## 7. Pseudocódigo Limpo (C)

```c
/**
 * Traduz um código de tecla interno do engine para um Scan Code / Flag interno.
 * 
 * @param vk_code Código de tecla virtual/índice interno (ex: 0x3A4, 0x3A8...).
 * @return Scan code mapeado ou flags (ex: 0x804 indica tecla estendida), 0 se não mapeado.
 */
unsigned int GetInternalScanCode(int vk_code)
{
    // Tabela de mapeamento hardcoded (switch/if-else chain)
    switch (vk_code)
    {
        case 0x3A4: // Índice interno 932
            return 0x411; // Scan code / Flag resultado 1041
        
        case 0x3A8: // Índice interno 936
            // 0x800 geralmente = KEY_EXTENDED (tecla do teclado numérico/direcionais direitos)
            // 0x004 = Scan code base (ex: tecla 'A' no layout US = 0x1E, mas 0x04 é '3' ou 'D' dependendo do padrão)
            return 0x804; // 2052 (Extended | 0x04)
        
        case 0x3B5: // Índice interno 949
            return 0x412; // Scan code / Flag resultado 1042
        
        case 0x3B6: // Índice interno 950
            return 0x404; // Scan code / Flag resultado 1028
        
        default:
            return 0; // Tecla não reconhecida / Não tratada
    }
}
```

## 8. Observações Finais
*   A função implementa uma **tabela de dispersão (lookup table) esparsa** para 4 códigos específicos.
*   O uso de `0x804` no caso `0x3A8` sugere fortemente a composição de **flags de estado da tecla** (bit `0x800` = *Extended Key*) combinado com o **scan code base** (`0x004`).
*   Como os códigos de entrada não batem com `VK_*` padrão do Windows, esta função provavelmente faz a ponte entre o **sistema de input do Blitz3D** (que pode usar índices sequenciais ou códigos DirectInput `DIK_*`) e a **lógica interna do jogo** (que espera scan codes específicos ou flags de controle).
*   Recomenda-se buscar referências a esta função (`Xrefs to`) para ver quais teclas (ações de jogo: pular, atirar, menu) acionam esses códigos `0x3A4`~`0x3B6`.