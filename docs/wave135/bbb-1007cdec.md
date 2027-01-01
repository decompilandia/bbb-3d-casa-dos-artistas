# Relatório de Análise: `FUN_1007cdec`

## 1. Nome Provável
**`ProcessarTokenString_EscaparDelimitador`** (inferência)  
*Alternativas:* `SubstituirPrimeiroDelimitadorPorTerminador`, `ParseStringAteDelimitadorValido`

## 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (EAX/Stack) | `char *` | `str_buffer` | Ponteiro para buffer de string mutável (modificado *in-place*). |

## 3. Passo a Passo (Análise Lógica)

1.  **Verificação Inicial do Caractere Atual**:
    *   Chama `FUN_10077f25` passando o primeiro caractere da string (`*param_1`).
    *   Se o retorno for **`0x65` (101 decimal / 'e')**, pula todo o loop de busca e vai direto para a etapa de substituição/deslocamento (Linha ~18).
    *   *Inferência:* `0x65` parece ser um código de "caractere especial/terminador já processado" ou estado de "fim de token".

2.  **Loop de Busca do Próximo Delimitador Válido** (`do-while` linhas 7-15):
    *   Incrementa `param_1` (avança para o próximo caractere).
    *   **Branching baseado em `DAT_100e5490` (Modo de Parsing/Versão):**
        *   **Caso `< 2` (Modo Tabela Estática):** Consulta `PTR_DAT_100e549c` (Tabela de Flags de Caracteres). Índice: `char_atual * 2`. Verifica se o bit `0x4` (flag 4) está setado.
        *   **Caso `>= 2` (Modo Função Dinâmica):** Chama `FUN_1007af3a(char_atual, 4)`.
    *   Continua loop enquanto `uVar4 != 0` (enquanto a flag "é delimitador/separador" for verdadeira).
    *   *Resultado:* `param_1` aponta para o **primeiro caractere que NÃO é delimitador** (ou `\0` se a string acabar).

3.  **Troca e Deslocamento (Shift Left)** (Linhas 17-24):
    *   Salva o caractere "não delimitador" encontrado em `cVar2`.
    *   Escreve `DAT_100e5494` (Caractere de Substituição/Terminador) na posição do delimitador original (`*param_1 = DAT_100e5494`).
    *   **Loop de Deslocamento (`do-while` linhas 20-24):**
        *   Avança `param_1`.
        *   Salva próximo char em `cVar1`.
        *   Sobrescreve posição atual com `cVar2` (char anterior).
        *   Atualiza `cVar2 = cVar1`.
        *   Repete até encontrar `\0`.
    *   *Efeito:* Remove o delimitador encontrado, insere o terminador customizado no lugar, e "empurra" o resto da string para a esquerda (encurtando a string em 1 byte).

## 4. Globais e Estruturas (Offsets)

| Endereço | Símbolo Ghidra | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x100e5490` | `DAT_100e5490` | `int` / `char` | **Seletor de Modo de Parsing**. `< 2` usa tabela estática; `>= 2` usa função dinâmica. (inferência) |
| `0x100e5494` | `DAT_100e5494` | `char` | **Caractere de Substituição/Terminador**. Escrito no lugar do delimitador removido. Ex: `\0`, `|`, `,`, etc. (inferência) |
| `0x100e549c` | `PTR_DAT_100e549c` | `ushort *` / `byte *` | **Ponteiro para Tabela de Propriedades de Caracteres (256 entradas * 2 bytes)**. Indexada por `[char * 2]`. Bit `0x4` indica "É Delimitador/Separador". (inferência) |

## 5. Chamadas Importantes

| Endereço | Nome Ghidra | Assinatura Inferida | Propósito |
| :--- | :--- | :--- | :--- |
| `0x10077f25` | `FUN_10077f25` | `int ClassificarCharInicial(int char)` | Classifica o primeiro caractere. Retorna `0x65` para caso especial (ex: string vazia, aspas, EOF). |
| `0x1007af3a` | `FUN_1007af3a` | `uint VerificarFlagCharDinamico(int char, int flag_mask)` | Verifica flags de caractere no modo dinâmico (`DAT_100e5490 >= 2`). Máscara `4` = "É Delimitador". |

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Globals (Inferidos)
extern char g_ParseMode;          // 0x100e5490
extern char g_ReplacementChar;    // 0x100e5494
extern unsigned short *g_CharPropTable; // 0x100e549c (Tabela [256] de flags)

// Flags da Tabela / Função Dinâmica
#define CHAR_FLAG_DELIMITER 0x04  // Bit 2: É separador/delimitador

// Forward Declarations
int ClassificarCharInicial(int c);           // 0x10077f25
unsigned int VerificarFlagCharDinamico(int c, int mask); // 0x1007af3a

/**
 * Processa um buffer de string in-place:
 * 1. Pula delimitadores iniciais (se não for caso especial 0x65).
 * 2. Substitui o primeiro delimitador encontrado pelo g_ReplacementChar.
 * 3. Desloca o restante da string para a esquerda (remove 1 char).
 *
 * @param str_buffer Buffer mutável (null-terminated).
 */
void ProcessarTokenString_EscaparDelimitador(char *str_buffer)
{
    char char_atual;
    char char_proximo;
    int classificacao_inicial;
    unsigned int eh_delimitador;

    // 1. Verifica estado inicial do primeiro caractere
    classificacao_inicial = ClassificarCharInicial((int)*str_buffer);
    
    // Se NÃO for caso especial (0x65), busca o próximo não-delimitador
    if (classificacao_inicial != 0x65) 
    {
        do 
        {
            str_buffer++; // Avança para próximo char
            
            // 2. Verifica se char atual é delimitador (Modo Híbrido)
            if (g_ParseMode < 2) 
            {
                // Modo Tabela Estática: Indexa [char * 2] e testa bit 0x4
                eh_delimitador = (unsigned int)(g_CharPropTable[(unsigned char)*str_buffer * 2] & CHAR_FLAG_DELIMITER);
            }
            else 
            {
                // Modo Dinâmico: Delega para função externa
                eh_delimitador = VerificarFlagCharDinamico((int)*str_buffer, CHAR_FLAG_DELIMITER);
            }
            
        } while (eh_delimitador != 0); // Loop enquanto FOR delimitador
    }

    // 3. Troca e Deslocamento (Shift Left)
    // char_atual agora é o primeiro NÃO-delimitador (ou \0)
    char_proximo = *str_buffer;        // Salva o char "válido" encontrado
    *str_buffer = g_ReplacementChar;   // Substitui delimitador anterior pelo terminador customizado

    // Desloca o resto da string para cobrir o char "válido" que foi "consumido"/movido
    do 
    {
        str_buffer++;
        char_atual = *str_buffer;      // Próximo char da string original
        *str_buffer = char_proximo;    // Sobrescreve com char anterior
        char_proximo = char_atual;     // Atualiza buffer de troca
    } while (*str_buffer != '\0');     // Até copiar o terminador nulo original

    return;
}
```

---

### Observações Finais (Inferências)
1.  **Comportamento de "Shift Left"**: A função **remove um caractere** da string (o primeiro não-delimitador após uma sequência de delimitadores) e insere `g_ReplacementChar` no lugar do último delimitador. Isso sugere tokenização destrutiva (ex: `strtok` customizado).
2.  **Caso Especial `0x65`**: Se o primeiro char retorna `0x65` em `ClassificarCharInicial`, a busca de delimitadores é pulada. A substituição ocorre imediatamente no primeiro caractere. Pode indicar "Token vazio" ou "String já terminada".
3.  **Tabela `g_CharPropTable`**: Estrutura `ushort[256]` (ou `byte[512]`). O acesso `* 2` alinha com `ushort`. Flags conhecidas: Bit 2 (`0x4`) = Delimitador.
4.  **Modo Híbrido (`g_ParseMode`)**: Sugere suporte a diferentes formatos de arquivo/versões do motor (Blitz3D BBB vs Casa dos Artistas).