# Relatório de Análise: `FUN_100b5a3d`

## 1. Informações Gerais
*   **Endereço:** `0x100b5a3d`
*   **Nome Provável:** `ByteSwap32_Conditional` / `EndianSwap32_IfEnabled` (inferência)
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), recebe argumento em registrador/pilha, retorna em `EAX`.
*   **Tipo de Retorno:** `uint` (32 bits sem sinal)

## 2. Parâmetros
| Nome (Decompilado) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `uint` | Valor inteiro de 32 bits a ser potencialmente convertido (byte-swapped). |

## 3. Globais e Estruturas (Offsets)
| Endereço | Nome (Decompilado) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100f68a8` | `DAT_100f68a8` | `int` / `bool` | **Flag global de controle de Endianness.** Se diferente de zero, ativa a troca de bytes (big-endian <-> little-endian). Provavelmente definido na inicialização do motor ou carregamento de arquivo (inferência). |

## 4. Chamadas Importantes
*   **Nenhuma.** A função é puramente aritmética/lógica (bitwise), sem chamadas externas (`CALL`).

## 5. Passo a Passo (Análise Lógica)

1.  **Verificação da Flag Global:**
    *   Lê o valor em `DAT_100f68a8`.
    *   Se **zero (false)**: Pula para o final e retorna `param_1` inalterado (caminho *fast-path* nativo little-endian).

2.  **Execução do Byte Swap (Big-Endian <-> Little-Endian):**
    *   Se a flag for **não-zero (true)**: Executa uma sequência de máscaras e shifts para inverter a ordem dos 4 bytes de `param_1`.
    *   **Decomposição da expressão de retorno:**
        *   `param_1 & 0xff00` → Isola o **Byte 1** (bits 8-15).
        *   `param_1 << 0x10` → Move **Byte 0** (bits 0-7) para posição do **Byte 3** (bits 24-31) e **Byte 1** para **Byte 2** (bits 16-23) — *parcial*.
        *   `( ... ) << 8` → Shift final de 8 bits à esquerda no resultado intermediário superior.
        *   `param_1 & 0xff0000` → Isola o **Byte 2** (bits 16-23).
        *   `param_1 >> 0x10` → Move **Byte 3** para **Byte 0** e **Byte 2** para **Byte 1** — *parcial*.
        *   `( ... ) >> 8` → Shift final de 8 bits à direita no resultado intermediário inferior.
        *   `OR` final → Combina as duas metades trocadas.
    *   **Resultado Efetivo:** `0xAABBCCDD` torna-se `0xDDCCBBAA`.

3.  **Retorno:** Valor processado (trocado ou original) em `EAX`.

## 6. Pseudocódigo Limpo

```c
// Flag global indicando se a troca de endianness está ativa (ex: leitura de arquivo Big-Endian em máquina Little-Endian)
// Endereço: 0x100F68A8
extern int g_bEnableByteSwap; 

uint32_t ByteSwap32_Conditional(uint32_t value)
{
    // Se a flag estiver desligada, retorna o valor nativo (Little-Endian padrão x86)
    if (g_bEnableByteSwap == 0) {
        return value;
    }

    // Realiza Byte Swap completo (BSWAP) manual via máscaras e shifts
    // Mapeamento de bytes: [B3 B2 B1 B0] -> [B0 B1 B2 B3]
    uint32_t high_part  = ( (value & 0x0000FF00) | (value << 16) ) << 8;  // B0->B3, B1->B2
    uint32_t low_part   = ( (value & 0x00FF0000) | (value >> 16) ) >> 8;  // B3->B0, B2->B1
    
    return high_part | low_part;
    
    // Equivalente otimizado (instrução única x86):
    // return _byteswap_ulong(value); // ou __builtin_bswap32(value)
}
```

## 7. Observações Finais
*   **Otimização:** Compiladores modernos (MSVC, GCC, Clang) otimizam esse padrão exato para a instrução `BSWAP EAX` (ou `MOV` + `BSWAP` + `MOV`). A presença do código expandido sugere compilação com otimização desligada (`/Od` / `-O0`) ou versão antiga do compilador Blitz3D (BlitzBasic/Blitz3D usava compilador próprio ou VC6 antigo).
*   **Contexto de Jogo (BBB3D/Casa dos Artistas):** Provavelmente usado na serialização de arquivos de save, assets customizados (modelos `.b3d`, texturas, chunks de nível) ou protocolo de rede onde a endianness fixa (Big-Endian "Network Byte Order") é necessária, controlada pela flag global `DAT_100f68a8`.