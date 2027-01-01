# Relatório de Análise: `FUN_100a12db`

## 1. Identificação e Assinatura
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100a12db` |
| **Nome Provável** | `ProcessarTokenString_EscaparDelimitador` (inferência) |
| **Convenção de Chamada** | `__cdecl` (padrão Blitz3D/BBB) |
| **Retorno** | `void` (modifica buffer *in-place*) |
| **Parâmetros** | `char *buffer` (ponteiro para string terminada em null) |

---

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `char *` | Ponteiro para o buffer de caracteres a ser processado. A função modifica o conteúdo diretamente. |

---

## 3. Globais e Estruturas Acessadas (Offsets)
| Endereço | Símbolo Ghidra | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x10114660` | `DAT_10114660` | `int` / `byte` | **Nível de versão / Modo de parsing**. Se `< 2`, usa tabela estática; senão, chama função dinâmica. |
| `0x1011466c` | `PTR_DAT_1011466c` | `byte *` (tabela 256\*2?) | **Tabela de flags de caractere (Legacy)**. Indexada por `[char * 2]`. Bit `0x4` indica "continua token" (ex: alfanumérico/_). |
| `0x10114664` | `DAT_10114664` | `char` | **Caractere de substituição / Delimitador alvo**. Valor escrito no início do token encontrado (ex: espaço `' '`, null `'\0'`, ou aspas). |

---

## 4. Chamadas Importantes
| Endereço | Função | Propósito |
| :--- | :--- | :--- |
| `0x1009b7a5` | `FUN_1009b7a5(int char_code)` | **Classificador de caractere inicial**. Retorna `0x65` ('e'?) para um tipo especial que pula o loop de busca (inferência: talvez "string literal" ou "identificador especial"). |
| `0x1009e11a` | `FUN_1009e11a(int char_code, int flag_mask)` | **Verificador de flags dinâmico (v2+)**. Substitui a tabela estática em versões novas. Máscara `4` = "faz parte de identificador/token". |

---

## 5. Passo a Passo (Lógica Reconstruída)

1.  **Classificação Inicial**:
    *   Lê o primeiro caractere (`*param_1`).
    *   Chama `FUN_1009b7a5` para obter seu tipo/classe.
    *   **Se o retorno for `0x65` (101 decimal)**: Pula **todo o loop de busca** e vai direto para a etapa de substituição/deslocamento (linha 22). (inferência: `0x65` marca um token que *já* está delimitado ou não precisa de varredura, como uma string entre aspas).

2.  **Loop de Busca do Fim do Token (Skip Token Body)**:
    *   Incrementa `param_1` (avança para o próximo char).
    *   **Verifica Flag "Continua Token" (Bit 0x4)**:
        *   **Modo Legacy (`DAT_10114660 < 2`)**: Consulta `PTR_DAT_1011466c[*param_1 * 2] & 4`.
        *   **Modo Moderno (`>= 2`)**: Chama `FUN_1009e11a((int)*param_1, 4)`.
    *   Repete enquanto a flag estiver setada (caractere faz parte do token: letras, dígitos, `_`, etc.).

3.  **Substituição do Delimitador Inicial**:
    *   Ao sair do loop, `param_1` aponta para o **primeiro caractere *fora* do token** (delimitador: espaço, operador, null, etc).
    *   Salva esse delimitador em `cVar2`.
    *   **Escreve `DAT_10114664` (char de substituição) na posição inicial do token** (`*param_1_inicial = DAT_10114664`). Isso "apaga" ou "marca" o token original.

4.  **Deslocamento para Esquerda (Shift Left / Remove Token)**:
    *   Entra em loop `do-while` copiando `cVar2` (o delimitador salvo) para a posição atual e avançando.
    *   Efeito: **Remove o token da string**, fechando a lacuna. O delimitador final "pula" para a posição inicial.
    *   Continua até copiar o terminador null (`\0`).

---

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Globals (inferidos)
extern char g_ParseMode;            // 0x10114660: 0=Legacy, 1=Legacy, 2+=Modern
extern unsigned char *g_CharFlags;  // 0x1011466c: Tabela [256][2] de flags (Legacy)
extern char g_ReplacementChar;      // 0x10114664: Char escrito no lugar do token (ex: ' ')

// Protótipos auxiliares
int  ClassificarCharInicial(int c);           // 0x1009b7a5
bool VerificarFlagDinamica(int c, int mask);  // 0x1009e11a

void ProcessarTokenString_EscaparDelimitador(char *buffer)
{
    char *ptr = buffer;
    char delimitador_final;
    unsigned int flag_continua;

    // 1. Checa tipo do primeiro caractere
    // 0x65 (101) = Tipo Especial (ex: String Literal "..." ?) -> Pula varredura
    if (ClassificarCharInicial((unsigned char)*ptr) != 0x65) 
    {
        // 2. Avança ptr até achar fim do token (whitespace, operador, \0)
        do 
        {
            ptr++;

            // Verifica flag 0x4 ("IsIdentifierPart" / "Continua Token")
            if (g_ParseMode < 2) 
            {
                // Legacy: Tabela estática [char * 2]
                flag_continua = g_CharFlags[(unsigned char)*ptr * 2] & 0x4;
            }
            else 
            {
                // Moderno: Função dinâmica
                flag_continua = VerificarFlagDinamica((unsigned char)*ptr, 4);
            }

        } while (flag_continua != 0);
    }

    // 3. 'ptr' agora aponta para o delimitador final (ou \0)
    delimitador_final = *ptr;

    // 4. Substitui INÍCIO do token (buffer[0]) pelo char de substituição global
    *buffer = g_ReplacementChar;

    // 5. Desloca o resto da string para a esquerda, "engolindo" o token
    // Copia delimitador_final -> pos 0, char pos 1 -> pos 1, ... até \0
    do 
    {
        ptr++;
        char temp = *ptr;
        *ptr = delimitador_final;
        delimitador_final = temp;
    } while (*ptr != '\0');
}
```

---

## 7. Observações e Inferências Finais
*   **Propósito Geral**: Função de **pré-processamento léxico** (Lexer Pre-pass). Ela isola o primeiro token da linha/buffer, substitui seu início por um marcador (`g_ReplacementChar`) e compacta a string removendo o corpo do token, deixando o delimitador final na posição inicial. Isso sugere uma estratégia de *parsing destrutivo* ou *single-pass* onde o buffer é consumido token a token.
*   **`0x65` (inferência)**: Valor retornado por `ClassificarCharInicial` para aspas duplas (`"`) ou simples (`'`). Se for string literal, o token *inclui* os delimitadores, então não se varre por alfanuméricos; salta-se direto para o fechamento (tratado em outro local) ou assume-se que o primeiro char *é* o token todo.
*   **Bit `0x4` (inferência)**: Máscara padrão para "Caractere válido em Identificador" (Letras, Números, Underscore). Tabela `g_CharFlags` indexada por `char * 2` sugere estrutura `{ flags_byte1, flags_byte2 }` por caractere.
*   **`g_ReplacementChar` (inferência)**: Provavelmente `' '` (espaço) para manter offsets de coluna, ou `'\0'` se a string for re-tokenizada do início. Dado o shift posterior, espaço é mais provável para preservar comprimento.