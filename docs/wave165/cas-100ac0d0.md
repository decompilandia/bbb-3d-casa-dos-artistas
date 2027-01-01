# Relatório de Análise: `FUN_100ac0d0`

## 1. Identificação
- **Endereço:** `0x100ac0d0`
- **Nome Provável:** `strcasecmp_custom` / `strcmpi_custom` (inferência)
- **Convenção de Chamada:** `cdecl` (inferência, padrão x86 32-bit)
- **Tipo de Retorno:** `int` (resultado da comparação: <0, 0, >0)

## 2. Parâmetros
| Registro/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `str1` | `char *` | Ponteiro para a primeira string (C-style, terminada em null). |
| `param_2` | `str2` | `char *` | Ponteiro para a segunda string (C-style, terminada em null). |

## 3. Globais, Estruturas e Offsets
*Nenhum global ou estrutura acessado diretamente nesta função.*  
A função depende exclusivamente da função importada `FUN_1009b7a5`.

## 4. Chamadas Importantes
| Endereço | Nome Original | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x1009b7a5` | `FUN_1009b7a5` | `toupper_custom` / `CharUpper` (inferência) | Recebe um `int` (caractere) e retorna `int` (caractere maiúsculo). Provavelmente implementa `toupper` do CRT ou wrapper Blitz3D para normalização de case. |

## 5. Passo a Passo (Lógica do Algoritmo)
1.  **Loop Principal:** Entra em um loop `do-while` que itera sobre ambas as strings simultaneamente.
2.  **Leitura e Avanço `str1`:** Lê o byte atual de `param_1` (`cVar1`), incrementa o ponteiro `param_1`.
3.  **Normalização `str1`:** Chama `FUN_1009b7a5((int)cVar1)` para converter o caractere para maiúsculo (inferência). Armazena resultado em `iVar2`.
4.  **Leitura e Avanço `str2`:** Lê o byte atual de `param_2` (`cVar1`), incrementa o ponteiro `param_2`.
5.  **Normalização `str2`:** Chama `FUN_1009b7a5((int)cVar1)` para converter o caractere para maiúsculo (inferência). Armazena resultado em `iVar3`.
6.  **Verificação de Término (str1):** Se `iVar2 == 0` (caractere nulo '\0' encontrado em `str1`), **sai do loop** imediatamente.
7.  **Verificação de Diferença:** Se `iVar2 != iVar3` (caracteres normalizados diferem), **sai do loop** (condição `while` falha).
8.  **Retorno:** Retorna a diferença aritmética `iVar2 - iVar3`.
    -   Se strings iguais (case-insensitive): retorna `0`.
    -   Se `str1 < str2` (lexicograficamente, ignorando case): retorna negativo.
    -   Se `str1 > str2`: retorna positivo.

## 6. Pseudocódigo Limpo (C)

```c
/**
 * Compara duas strings ignorando maiúsculas/minúsculas (case-insensitive).
 * Implementação customizada similar a _stricmp / strcasecmp.
 * 
 * @param str1 Primeira string (null-terminated).
 * @param str2 Segunda string (null-terminated).
 * @return int Diferença lexicográfica (0 se iguais, <0 se str1<str2, >0 se str1>str2).
 */
int strcasecmp_custom(const char *str1, const char *str2)
{
    int char1_upper;
    int char2_upper;

    // Itera até encontrar diferença ou fim de str1
    do {
        // Carrega char de str1, avança ponteiro, converte para upper
        char1_upper = FUN_1009b7a5((unsigned char)*str1);
        str1++;

        // Carrega char de str2, avança ponteiro, converte para upper
        char2_upper = FUN_1009b7a5((unsigned char)*str2);
        str2++;

        // Se chegou ao fim de str1 (null terminator), para o loop.
        // Nota: Se str2 terminar antes, char2_upper será 0, 
        // a comparação (char1_upper == char2_upper) falhará no while se str1 não for 0,
        // ou sairá pelo break se str1 for 0.
    } while (char1_upper != 0 && char1_upper == char2_upper);

    // Retorna diferença dos valores normalizados
    return char1_upper - char2_upper;
}
```

## 7. Observações e Inferências
- **Comportamento `strcasecmp`:** A função replica exatamente a semântica padrão de `strcasecmp`/`_stricmp`: comparação lexicográfica *case-insensitive* baseada no valor numérico dos caracteres convertidos para maiúsculo.
- **Dependência de `FUN_1009b7a5`:** A correção depende totalmente desta função implementar `toupper` corretamente para o *locale* / *codepage* do jogo (provavelmente ANSI/Windows-1252).
- **Tratamento de `NULL`:** Não há verificação de ponteiros nulos nas entradas; passa-se `NULL` causará *Access Violation* (comportamento padrão C).
- **Cast `unsigned char`:** Adicionado no pseudocódigo `(unsigned char)*str` para evitar *sign extension* incorreto ao passar `char` signed para `FUN_1009b7a5(int)`, prática padrão em `toupper`/`tolower` do CRT.