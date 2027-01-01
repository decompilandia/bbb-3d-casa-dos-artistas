# Relatório de Análise: `FUN_1006c9bd`

## 1. Informações Gerais
*   **Endereço:** `0x1006C9BD`
*   **Nome Provável:** `GetEntityField_Byte` ou `ReadEntityProperty_U16` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB3D)
*   **Tipo de Retorno:** `uint` (32 bits), efetivamente retorna `uint16` ou `0xFFFFFFFF` (-1) em erro.

## 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (Stack `[esp+4]`) | `fieldIndex` / `propertyId` | `int` (tratado como `byte`) | Índice do campo/propriedade a ser lido (0-255). Valor `-1` indica erro imediato. |

## 3. Variáveis Locais & Stack Frame
| Offset (EBP/ESP) | Nome (Ghidra) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `local_c` (`[ebp-0xC]`) | `outPtr` / `context` | `undefined4` (ponteiro) | Inicializado com `0`. Passado por referência para `FUN_1006c847`. Provavelmente ponteiro para estrutura de entidade ou buffer de saída (inferência). |
| `uStack_8` (`[ebp-0x8]`) | `resultBuffer` | `undefined4` (32 bits) | Buffer de 4 bytes onde `FUN_1006c847` escreve o resultado. O valor de retorno é extraído dos **bits 16-31** (`>> 0x10`). |
| `param_1` (modificado) | `byteParam` | `byte` (em stack) | O parâmetro original truncado para 1 byte (`CONCAT13` + offset `+3` aponta para o byte menos significativo no stack little-endian). |

## 4. Análise Passo a Passo
1.  **Validação Inicial:** Verifica se `param_1 == -1` (0xFFFFFFFF). Se verdadeiro, retorna `0xFFFFFFFF` imediatamente (código de erro/sentinela).
2.  **Truncamento de Parâmetro:** Converte `param_1` (int 32 bits) para um único **byte** (provavelmente o índice do campo na entidade). O código `CONCAT13((char)param_1, ...)` e o uso de `(int)&param_1 + 3` confirmam que apenas o byte menos significativo (LSB) é passado adiante (inferência: arquitetura Little Endian).
3.  **Preparação da Chamada:**
    *   `local_c` (arg4) = `0` (NULL/Contexto inicial).
    *   `&uStack_8 + 2` (arg1) = Ponteiro para a **metade superior** (2 bytes superiores) do buffer local `uStack_8` (offset +2 bytes).
    *   `&param_1 + 3` (arg2) = Ponteiro para o **byte único** do índice (offset +3 bytes do slot do parâmetro na stack).
    *   `1` (arg3) = Tamanho/Contagem (provavelmente "ler 1 campo" ou "tamanho 1 byte").
4.  **Chamada Interna:** Chama `FUN_1006c847(arg1, arg2, 1, &local_c, 0)`.
    *   Esta função parece ser um "GetProperty" genérico de baixo nível (inferência).
5.  **Verificação de Sucesso:** Se o retorno (`iVar1`) for `>= 0` (sucesso):
    *   Extrai `uStack_8 >> 16` (os 2 bytes superiores do buffer de 4 bytes).
    *   Retorna esse valor como `uint` (0 a 65535).
6.  **Falha:** Se `iVar1 < 0`, retorna `0xFFFF` (65535 / -1 truncado para 16 bits) como valor de erro padrão.

## 5. Globais, Estruturas e Offsets
*   **Nenhum global acessado diretamente** nesta função.
*   **Estrutura Inferida (Buffer `uStack_8`):**
    *   Offset `+0x00` (Low Word): Não utilizado no retorno (possivelmente flags, tipo, ou parte baixa de um valor 32 bits ignorada).
    *   Offset `+0x02` (High Word): **Valor de retorno (uint16)**. Escrito por `FUN_1006c847` no endereço `&uStack_8 + 2`.
*   **Estrutura Inferida (Parâmetro `local_c`):** Ponteiro passado por referência (`&local_c`), inicializado em 0. `FUN_1006c847` provavelmente o preenche com um ponteiro para a entidade/objeto interno (inferência).

## 6. Chamadas Importantes
| Endereço | Função | Propósito Provável |
| :--- | :--- | :--- |
| `0x1006C847` | `FUN_1006c847` | **Core Property Getter**. Lê propriedade bruta da entidade/objeto. Recebe buffer de saída (parcial), índice (byte), contagem, contexto (in/out), flags. |

## 7. Pseudocódigo Limpo (C Anotado)

```c
// Tipos inferidos para clareza
typedef unsigned int uint;
typedef unsigned short uint16;
typedef signed int int32;

// Protótipo da função interna (inferência)
/*
 * dstHighWord: Ponteiro para onde escrever o HIGH WORD (bytes 2-3) do resultado.
 * srcByteIndex: Ponteiro para byte único contendo o índice do campo (0-255).
 * count: Número de campos a ler (aqui sempre 1).
 * ppContext: Ponteiro para ponteiro de contexto/entidade (IN/OUT). Iniciado como NULL.
 * flags: Flags de operação (aqui 0).
 * Retorno: >=0 Sucesso, <0 Erro/Código de erro.
 */
int32 __cdecl Internal_GetProperty(void* dstHighWord, const void* srcByteIndex, int count, void** ppContext, int flags);

/**
 * Lê um campo de 16 bits (WORD) de uma entidade/objeto pelo índice (byte).
 *
 * @param fieldIndex Índice do campo (0-255). -1 retorna erro imediato.
 * @return Valor do campo (0 a 65535) ou 0xFFFFFFFF (-1) se índice inválido,
 *         ou 0xFFFF (65535) se falha na leitura interna.
 */
uint __cdecl GetEntityField_U16(int fieldIndex)
{
    // 1. Validação de sentinela
    if (fieldIndex == -1) {
        return 0xFFFFFFFF;
    }

    // 2. Preparação: Apenas o byte menos significativo (LSB) do índice é relevante.
    //    Em x86 Little Endian, &fieldIndex + 3 aponta para o byte mais alto do int na stack,
    //    mas como fieldIndex foi truncado para char (byte) via CONCAT13,
    //    o byte válido está no endereço base + 3 (dependendo de alinhamento da stack).
    //    Simplificando: passa o byte 'fieldIndex & 0xFF'.
    uint8_t byteIndex = (uint8_t)fieldIndex;

    // Buffer temporário de 4 bytes (apenas High Word será usado)
    uint32_t resultBuffer = 0; 
    void* pContext = NULL; // local_c inicia em 0

    // 3. Chamada ao getter interno de baixo nível
    //    Escreve o resultado em &resultBuffer + 2 (High Word)
    //    Lê o índice de &byteIndex (equivalente a &param_1 + 3)
    int32_t status = Internal_GetProperty(
        (uint16_t*)&resultBuffer + 1, // &uStack_8 + 2 (High Word)
        &byteIndex,                   // &param_1 + 3 (Byte index)
        1,                            // Count
        &pContext,                    // &local_c (Context OUT)
        0                             // Flags
    );

    // 4. Tratamento do resultado
    if (status >= 0) {
        // Sucesso: Retorna o High Word (16 bits) preenchido pela função interna
        return (uint)(resultBuffer >> 16); 
    }

    // Falha interna: Retorna 0xFFFF (valor sentinela de 16 bits estendido para 32)
    return 0xFFFF;
}
```