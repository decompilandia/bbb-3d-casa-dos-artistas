# Relatório de Análise: `FUN_100bf8fe`

## 1. Informações Gerais
*   **Endereço:** `0x100BF8FE`
*   **Convenção de Chamada:** `fastcall` (inferência baseada no uso de `EAX` e `param_1` como registradores de entrada).
*   **Nome Provável:** `CombineBytesToInt` / `PackTwoBytes` / `ReadWordLittleEndian` (inferência).
*   **Retorno:** `int` (32 bits).

## 2. Parâmetros
| Registrador/Stack | Tipo | Nome (Decompilado) | Descrição |
| :--- | :--- | :--- | :--- |
| `EAX` | `undefined4` (provavelmente `byte*` ou `int`) | `in_EAX` | Ponteiro ou valor contendo o **byte de ordem superior** (high byte) no word superior (bits 16-23). (inferência) |
| `ECX` / Stack | `byte *` | `param_1` | Ponteiro para buffer de **2 bytes** contendo o byte baixo (offset 0) e o byte médio (offset 1). |

## 3. Análise Passo a Passo
1.  **Extração Byte Alto (High Byte):** Pega o byte apontado por `param_1` (`*param_1`) e o estende para 16 bits (`ushort`).
2.  **Construção Word Superior:** Combina o word superior de `in_EAX` (bits 16-31, deslocado 16 bits para direita) com o byte extraído no passo 1, formando um valor de 32 bits onde o byte alto original está nos bits 8-15.
3.  **Extração Bytes Baixos (Low/Mid Bytes):** Pega `param_1[0]` (byte baixo) e `param_1[1]` (byte médio) e os combina em um valor de 32 bits (`CONCAT22`), colocando `param_1[1]` nos bits 8-15 e `param_1[0]` nos bits 0-7.
4.  **Multiplicação (Shift Left 8):** Multiplica o resultado do passo 2 por `0x100` (256), deslocando-o 8 bits para a esquerda. Isso move o byte de `in_EAX` para os bits 16-23 e o byte `param_1[0]` para bits 8-15.
5.  **Soma Final (OR Lógico):** Soma o resultado deslocado (passo 4) com o valor do passo 3.
    *   *Resultado Final:* Um inteiro de 32 bits composto por: `[Byte3: in_EAX_HI] [Byte2: param_1[0]] [Byte1: param_1[1]] [Byte0: param_1[0]]`.
    *   *Correção Lógica:* A soma sobrepõe `param_1[0]`. A lógica efetiva constrói: `((in_EAX >> 16) & 0xFF) << 16 | (param_1[0] << 8) | param_1[1]`. O byte `param_1[0]` aparece duas vezes na soma bruta, mas a multiplicação alinha o nibble superior de `in_EAX` corretamente. **Na prática, a função lê 3 bytes (1 de EAX + 2 de param_1) e forma um inteiro de 24 bits estendido para 32 bits.** (inferência).

## 4. Globais, Estruturas e Offsets
*   **Nenhum global acessado diretamente.**
*   **Estrutura de Entrada (`param_1`):**
    *   Offset `+0`: `byte` (Byte Baixo / Menos Significativo do word baixo).
    *   Offset `+1`: `byte` (Byte Médio / Mais Significativo do word baixo).
*   **Entrada `in_EAX`:**
    *   Bits 16-23: Byte de ordem superior (High Byte) do resultado final.

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa (`CALL`).** Função puramente aritmética/lógica (leaf function).

## 6. Pseudocódigo Limpo

```c
// Inferência: Função empacota 3 bytes dispersos em um int de 24 bits (Little Endian)
// EAX (bits 16-23) -> Byte 2 (High)
// param_1[0]       -> Byte 1 (Mid)
// param_1[1]       -> Byte 0 (Low)
int __fastcall CombineThreeBytes(int highByteSource, const unsigned char* lowBytes)
{
    // Isola o byte alto de EAX (bits 16-23) e move para posição final (bits 16-23)
    unsigned int high_part = (highByteSource >> 16) & 0xFF; 
    
    // Lê os dois bytes do buffer (Little Endian: [0]=Low, [1]=Mid)
    unsigned int low_word = lowBytes[0] | (lowBytes[1] << 8);

    // Combina: High << 16 | Mid << 8 | Low
    // A multiplicação original por 0x100 no high_part alinha corretamente.
    return (high_part << 16) | low_word;
    
    // Equivalente à lógica original ofuscada:
    // return ( ((highByteSource & 0xFFFF0000) >> 16) | lowBytes[0] ) * 0x100 
    //      + ( (lowBytes[1] << 8) | lowBytes[0] );
}
```