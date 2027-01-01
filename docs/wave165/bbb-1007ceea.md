# Relatório de Análise: `FUN_1007ceea`

## 1. Informações Gerais
*   **Endereço:** `0x1007CEEA`
*   **Convenção de Chamada:** `__cdecl` (inferência, padrão x86)
*   **Nome Provável:** `ProcessarStringNumerica` / `ParseAndFormatNumber` (inferência baseada no fluxo: extrai componentes de string, ajusta índice e chama rotina de formatação)
*   **Tipo de Retorno:** `int` (retorna `param_2` modificado/processado)

## 2. Assinatura da Função
```c
int FUN_1007ceea(undefined8 *param_1, int param_2, int param_3, undefined4 param_4);
```

### Parâmetros
| Reg/Stack | Nome | Tipo | Descrição Provável |
| :--- | :--- | :--- | :--- |
| `param_1` | `srcStrPtr` | `undefined8 *` | Ponteiro para estrutura de string de origem (provavelmente `BBString *` ou similar, 8 bytes). |
| `param_2` | `startIndex` | `int` | Índice inicial / posição de leitura na string. |
| `param_3` | `lengthOrCount` | `int` | Comprimento do segmento ou contagem de caracteres a processar. |
| `param_4` | `formatFlags` | `undefined4` | Flags de formatação / opções passadas para a rotina final (`FUN_1007cf4b`). |

## 3. Variáveis Locais (Stack Frame)
| Offset (EBP) | Nome | Tamanho | Tipo | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `-0x2C` | `local_2c` | 24 bytes | `undefined1 [24]` | Buffer temporário (provavelmente estrutura de string destino/temporária `BBString` ou `char[24]`). |
| `-0x14` | `local_14` | 16 bytes | `int [4]` | Array de inteiros usado para passar estado/resultados entre chamadas (ex: tipo de token, sinal, valor parseado). |

## 4. Análise Passo a Passo

1.  **Extração de Componentes da String (`FUN_1008061c`)**
    *   Chama `FUN_1008061c(*param_1, local_14, local_2c)`.
    *   Passa o objeto string desreferenciado (`*param_1`), o array de estado `local_14` e o buffer `local_2c`.
    *   **Objetivo Provável:** Tokenizar ou inspecionar o início da string para identificar sinal (negativo/positivo), tipo numérico ou separadores. `local_14[0]` parece guardar o primeiro caractere/token significativo (ex: `0x2d` == `'-'`).

2.  **Cálculo do Novo Índice / Ajuste de Posição**
    *   Expressão: `(uint)(0 < param_3) + param_2 + (uint)(local_14[0] == 0x2d)`
    *   Lógica:
        *   `param_2`: Índice base.
        *   `+ (uint)(0 < param_3)`: Adiciona 1 se `param_3` (comprimento/contagem) for positivo (inferência: ajuste para índice base 1 ou pulo de cabeçalho).
        *   `+ (uint)(local_14[0] == 0x2d)`: Adiciona 1 se o primeiro caractere detectado for `'-'` (sinal de menos). Pula o sinal para processar dígitos.
    *   Chama `FUN_1008072e(novo_indice, param_3 + 1, local_14)`.
    *   **Objetivo Provável:** Validar/normalizar o índice de leitura dentro da string (bounds checking) ou avançar cursor de parsing. `param_3 + 1` sugere inclusão do terminador nulo ou caractere extra.

3.  **Formatação / Conversão Final (`FUN_1007cf4b`)**
    *   Chama `FUN_1007cf4b(param_2, param_3, param_4, local_14, 0)`.
    *   Passa o índice original (`param_2`), comprimento original (`param_3`), flags (`param_4`), o array de estado preenchido (`local_14`) e um `0` (provavelmente flag de "não alocar" ou "modo padrão").
    *   **Objetivo Provável:** Realizar a conversão efetiva (string para int/float) ou formatação de saída baseada no estado parseado.

4.  **Retorno**
    *   Retorna `param_2` (o índice original ou processado).

## 5. Globais, Estruturas e Offsets Relevantes
*   **Estrutura String (inferência `BBString` / `TString`):**
    *   `param_1` é ponteiro (8 bytes). `*param_1` passado para `FUN_1008061c`.
    *   Offset `0x0`: Provavelmente ponteiro para dados `char *` ou comprimento.
    *   Tamanho buffer local `local_2c` = 24 bytes (0x18). Compatível com estrutura de string pequena (SSO - Small String Optimization) ou cabeçalho de string Blitz3D (RefCount + Len + Buf[16]).
*   **Array de Estado `local_14` (`int[4]`):**
    *   `local_14[0]`: Caractere inicial / Token tipo (comparado com `0x2d` `'-'`).
    *   `local_14[1..3]`: Provavelmente valor parseado, comprimento real, flags de erro, etc. (inferência).

## 6. Chamadas Importantes (Callees)

| Endereço | Nome / Assinatura | Função Provável |
| :--- | :--- | :--- |
| `0x1008061C` | `FUN_1008061c(undefined8, int *, undefined1 *)` | **ScanStringStart / TokenizeStart**: Inspeciona string origem, preenche estado e buffer temp. |
| `0x1008072E` | `FUN_1008072e(uint, int, int *)` | **ValidateIndex / AdvanceCursor**: Ajusta/valida índice de parsing com base no sinal e comprimento. |
| `0x1007CF4B` | `FUN_1007cf4b(int, int, undefined4, int *, int)` | **ConvertNumber / FormatOutput**: Executa conversão final (StrToInt/Float) ou formatação. |

## 7. Pseudocódigo Limpo (Reconstruído)

```c
// Inferência: Processa substring numérica (lidando com sinal) e delega conversão.
// Retorna índice inicial (param_2) para encadeamento ou verificação.
int ProcessarStringNumerica(BBString *srcStr, int startIndex, int length, int formatFlags)
{
    // Estrutura temporária para parsing (24 bytes - SSO ou Header)
    char tempStringBuf[24]; 
    // Array de estado: [0]=FirstChar, [1..3]=Valores/Flags internos
    int parseState[4] = {0}; 

    // 1. Escaneia início da string: detecta sinal, tipo, preenche buffer temp e estado
    ScanStringStart(*srcStr, parseState, tempStringBuf);

    // 2. Calcula índice efetivo pulando sinal '-' se presente
    // (0 < length) vira 1 (true) se length > 0, ajustando base de índice (inferência)
    // (parseState[0] == '-') vira 1 se for sinal negativo
    int effectiveIndex = startIndex + (length > 0) + (parseState[0] == '-');

    // 3. Valida/Avança cursor de parsing (length + 1 para incluir terminador ou próximo)
    ValidateParseIndex(effectiveIndex, length + 1, parseState);

    // 4. Executa conversão/formatação final usando estado coletado
    // Último arg '0' = flag modo padrão/sem alocação (inferência)
    ConvertNumberCore(startIndex, length, formatFlags, parseState, 0);

    // Retorna índice original (comum em parsers para reportar posição inicial)
    return startIndex;
}
```

## 8. Observações Finais
*   A função atua como **orquestradora de parsing numérico**: isola lógica de detecção de sinal (`-`), ajuste de índices e delega a conversão pesada.
*   O uso de `local_14` (array `int[4]`) como estrutura de passagem de estado "by reference" entre as 3 chamadas internas é padrão do compilador Blitz3D (BBB) para evitar structs formais na stack.
*   `FUN_1007cf4b` (endereço anterior) é quase certamente a rotina core `StrToInt` / `StrToFloat` / `Val`.