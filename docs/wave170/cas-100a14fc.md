# Relatório de Análise: `FUN_100a14fc`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100a14fc`
*   **Nome Sugerido:** `ProcessarTokenNumerico` / `ParseNumberToken` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BB)
*   **Retorno:** `int` (retorna `param_2` inalterado, sugerindo coordenada X ou índice de buffer)

```c
int FUN_100a14fc(undefined8 *param_1, int param_2, int param_3);
```

## 2. Parâmetros
| Reg/Stack | Nome (Decompilado) | Tipo | Significado Provável |
| :--- | :--- | :--- | :--- |
| `param_1` | `param_1` | `undefined8 *` | Ponteiro para **Token Atual** ou Estado do Lexer/Parser (estrutura de 8 bytes, possivelmente `Type` + `Value` ou `NextPtr`). |
| `param_2` | `param_2` | `int` | Coordenada **X** (coluna) ou posição horizontal atual no buffer de texto/console. |
| `param_3` | `param_3` | `int` | Coordenada **Y** (linha) ou posição vertical atual no buffer de texto/console. |

## 3. Variáveis Locais (Stack Frame)
| Offset (EBP) | Nome (Decompilado) | Tamanho | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `-0x2c` | `local_2c` | 24 bytes | `char[24]` / `struct TokenBuffer` | Buffer temporário para armazenar representação string do token ou dados auxiliares do parser. |
| `-0x14` | `local_14` | 4 bytes | `int` | **Tipo do Token** (ex: `0x2d` = '-', número, identificador, EOF). Saída de `FUN_100a4b4c`. |
| `-0x10` | `local_10` | 4 bytes | `int` | **Valor Numérico** do token ou posição/offset lido. Saída de `FUN_100a4b4c`. |

## 4. Análise Passo a Passo

1.  **Leitura do Token Atual (`FUN_100a4b4c`)**
    *   Chama `FUN_100a4b4c(*param_1, &local_14, local_2c)`.
    *   Dereferencia `param_1` (ponteiro para ponteiro/estrutura de estado).
    *   Preenche `local_14` (Tipo) e `local_10` (Valor) e usa `local_2c` como buffer de trabalho.
    *   *Inferência:* Esta é a função "GetNextToken" ou "PeekToken" do motor de script/console.

2.  **Verificação de Sinal Negativo / Ajuste de Posição (`FUN_100a4c5e`)**
    *   Calcula: `(uint)(local_14 == 0x2d) + param_2`.
    *   `0x2d` é o caractere ASCII **'-' (hífen/menos)**.
    *   Se o token lido for `'-'`, adiciona `1` a `param_2` (X), senão adiciona `0`.
    *   Passa `local_10 + param_3` (Valor do token + Y) como segundo argumento.
    *   Chama `FUN_100a4c5e(ajuste_x, ajuste_y, &local_14)`.
    *   *Inferência:* `FUN_100a4c5e` parece ser uma rotina de **renderização/posicionamento de cursor** ou **validação de bounds** que atualiza o tipo do token em `local_14` (passado por referência).

3.  **Processamento Final do Token (`FUN_100a1551`)**
    *   Chama `FUN_100a1551(param_2, param_3, &local_14, 0)`.
    *   Passa coordenadas originais (`param_2`, `param_3`), o tipo de token potencialmente modificado (`&local_14`) e flag `0`.
    *   *Inferência:* Rotina principal de **tratamento semântico** (ex: converter string para float/int, empilhar valor na VM, tratar operador unário).

4.  **Retorno**
    *   Retorna `param_2` (coordenada X original). Sugere uso em loop de parsing onde X não avança automaticamente aqui (ou é gerenciado externamente).

## 5. Globais, Estruturas e Offsets Relevantes
*   **Estrutura Apontada por `param_1` (Estado do Lexer):**
    *   Offset `0x0`: Ponteiro/Dado consumido por `FUN_100a4b4c` (provavelmente `char *input_ptr` ou `Token *current`).
    *   Tamanho total desconhecido, mas acesso via `*param_1` (8 bytes lidos como `undefined8`).
*   **Constantes Mágicas:**
    *   `0x2d` (45 decimal): Caractere **'-'** (Operador de subtração ou sinal negativo).

## 6. Chamadas Importantes (Callees)

| Endereço | Nome Sugerido (Inferência) | Propósito Provável |
| :--- | :--- | :--- |
| `FUN_100a4b4c` | `Lexer_GetToken` / `ScanToken` | Lê próximo token da stream `*param_1`. Retorna Tipo em `&local_14`, Valor em `&local_10`. |
| `FUN_100a4c5e` | `Cursor_Move` / `Render_CheckBounds` | Ajusta posição (X, Y) baseado no token (sinal '-'). Atualiza `local_14` (side-effect). |
| `FUN_100a1551` | `Parser_HandleFactor` / `Eval_UnaryOp` | Processa o token (número ou operador unário '-') no contexto da expressão. |

## 7. Pseudocódigo Limpo (Reconstruído)

```c
// Inferência: Processa um fator numérico (possivelmente com sinal unário '-') 
// no parser de expressões do console/script.
// Retorna a coluna X original (para continuidade do parsing).
int ProcessarFatorNumerico(LexerState *lexer, int cursorX, int cursorY)
{
    // Estrutura local para retorno do scanner
    TokenInfo token;        // { int tipo; int valor; } -> mapeia para local_14, local_10
    char    buffer[24];     // Buffer temporário do scanner -> local_2c

    // 1. Obtém token atual (número, '-', identificador, etc.)
    // lexer->current_ptr é passado implicitamente via *lexer (undefined8)
    Lexer_GetToken(*lexer, &token.tipo, &token.valor, buffer);

    // 2. Tratamento especial para operador unário '-' (0x2D)
    // Se for '-', avança cursorX em 1 coluna para consumir o sinal.
    int novoX = cursorX + (token.tipo == TOKEN_MINUS); // 0x2D
    int novoY = cursorY + token.valor;                 // Valor do token (se número) ou 0

    // Atualiza posição de render/cursor e possivelmente consome o token '-' 
    // (side-effect em &token.tipo indica mudança de estado, ex: vira TOKEN_NUMBER_NEGATIVE)
    Render_AjustarCursorOuValidar(novoX, novoY, &token.tipo);

    // 3. Processa o token final (número positivo, número negativo, ou erro)
    // Flag 0 = contexto padrão (não array, não function call, etc.)
    Parser_ProcessarToken(cursorX, cursorY, &token.tipo, 0);

    // Retorna X original (o parser externo gerencia avanço real baseado no token consumido)
    return cursorX;
}

// Definições de tipos inferidas
typedef struct {
    int tipo;   // 0x2D = '-', TK_NUMBER, TK_EOF, etc.
    int valor;  // Valor inteiro do número lido ou offset
} TokenInfo;

// Constantes inferidas
#define TOKEN_MINUS 0x2D
```