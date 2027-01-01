# Relatório de Análise: `FUN_10099fab`

## 1. Informações Gerais
*   **Endereço:** `0x10099FAB`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BB3D), recebe 1 argumento inteiro.
*   **Tipo de Retorno:** `uint` (32 bits sem sinal), embora o valor efetivo seja mascarado para 16 bits (`0x107`).

## 2. Nome Provável
*   **`GetEntityFlags`** ou **`GetObjectFlags`** (inferência)
*   **Racional:** A função acessa uma tabela global indexada por `param_1` (provavelmente um handle/ID de entidade) e retorna flags específicas (`0x107`). O desvio para `FUN_1009e11a` sugere uma verificação de versão ou modo de jogo (single vs multiplayer, debug vs release).

## 3. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `entityHandle` / `index` | `int` | Índice ou handle da entidade/objeto a ser consultado. |

## 4. Globais e Estruturas (Offsets)

| Endereço / Símbolo | Tipo | Descrição |
| :--- | :--- | :--- |
| `DAT_10114660` | `int` / `uint` | **Variável de controle de modo/versão.** Se valor > 1, usa caminho alternativo (função `FUN_1009e11a`). |
| `PTR_DAT_1011466c` | `ushort *` | **Ponteiro para tabela de flags (Array de `ushort`).** Cada entrada tem 2 bytes. Acesso: `base + index * 2`. |
| `0x107` | `const ushort` | **Máscara de bits de interesse.** Binário: `1 0000 0111` (Bits 0, 1, 2 e 8). |

## 5. Chamadas Importantes
*   **`FUN_1009e11a(int param_1, 0x107)`**: Chamada quando `DAT_10114660 > 1`. Provavelmente uma implementação mais complexa ou segura para obter as mesmas flags (ex: verificação de bounds, acesso a estrutura dinâmica, ou lógica de rede).

## 6. Passo a Passo (Lógica)

1.  **Verificação de Modo Global:** Lê `DAT_10114660`.
2.  **Ramificação (Modo Avançado?):** Se `DAT_10114660 > 1`:
    *   Delega processamento para `FUN_1009e11a(param_1, 0x107)`.
    *   Retorna o resultado da chamada.
3.  **Ramificação Padrão (Fast Path):**
    *   Calcula offset na tabela de flags: `PTR_DAT_1011466c + (param_1 * 2)`.
    *   Lê `ushort` (16 bits) desse endereço.
    *   Aplica máscara bitwise `AND` com `0x107` (mantém apenas bits 0, 1, 2, 8).
    *   Retorna resultado estendido para 32 bits (`uint`).

## 7. Pseudocódigo Limpo

```c
// Máscara de flags relevantes: Bit 0, 1, 2, 8 (0x107 = 263 decimal)
#define RELEVANT_FLAGS_MASK 0x107

// Globals (Endereços originais mantidos para referência)
extern int g_gameModeOrVersion;          // DAT_10114660
extern unsigned short *g_entityFlagsTable; // PTR_DAT_1011466c

// Forward declaration da função complexa
unsigned int FUN_1009e11a(int entityHandle, unsigned int mask);

unsigned int GetEntityFlags(int entityHandle)
{
    // Verifica se está em modo que requer lógica alternativa (inferência: multiplayer, editor, ou versão específica)
    if (g_gameModeOrVersion > 1)
    {
        // Delega para rotina completa com a mesma máscara
        return FUN_1009e11a(entityHandle, RELEVANT_FLAGS_MASK);
    }

    // Fast Path: Acesso direto à tabela estática de flags (array de ushort)
    // Cada entrada ocupa 2 bytes (sizeof(ushort))
    unsigned short rawFlags = g_entityFlagsTable[entityHandle];
    
    // Retorna apenas os bits de interesse (0, 1, 2, 8)
    return (unsigned int)(rawFlags & RELEVANT_FLAGS_MASK);
}
```

## 8. Observações e Inferências
*   **(inferência)** `DAT_10114660` atua como um seletor de "engine path". Valores 0 ou 1 = caminho rápido (array estático). Valores >= 2 = caminho lento (função auxiliar).
*   **(inferência)** A máscara `0x107` isola flags específicas: `0x001` (Bit 0), `0x002` (Bit 1), `0x004` (Bit 2), `0x100` (Bit 8). Comum para flags de estado básico (ex: Ativo, Visível, Colidível, Tipo Específico).
*   **(inferência)** `param_1` é usado diretamente como índice de array sem verificação de limites no *fast path*, assumindo que o chamador garante validade ou que a tabela é grande o suficiente.
*   **(inferência)** `FUN_1009e11a` provavelmente realiza verificação de limites, acesso a estrutura `Entity` completa, ou sincronização de rede antes de aplicar a máscara.