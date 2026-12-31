# Relatório de função decompilada

## Nome provável
`strstr` — busca a primeira ocorrência de uma substring (`_SubStr`) dentro de uma string (`_Str`).  
*(inferência: comportamento padrão da CRT; o símbolo decompilado é `_strstr`)*

## Assinatura
```c
char *strstr(const char *haystack, const char *needle);
```
- `_Str`: ponteiro para a string onde será feita a busca.
- `_SubStr`: ponteiro para a substring procurada.
- Retorno: ponteiro para a primeira ocorrência de `_SubStr` em `_Str`, ou `NULL` se não encontrada.

## Passo a passo
1. Lê o primeiro caractere de `_SubStr` em `cVar3`.
2. Se `_SubStr` for string vazia (`cVar3 == '\0'`), retorna `_Str`.
3. Se `_SubStr` tiver apenas um caractere (`_SubStr[1] == '\0'`), executa busca otimizada por palavras de 4 bytes:
   - Alinha o ponteiro `_Str` para múltiplo de 4.
   - Compara blocos de 4 bytes procurando o caractere alvo.
   - Verifica também a presença de terminador `'\0'` para evitar leitura além do fim.
   - Retorna o ponteiro para o caractere encontrado ou `NULL`.
4. Caso `_SubStr` tenha dois ou mais caracteres:
   - Avança em `_Str` até encontrar o primeiro caractere igual ao primeiro caractere de `_SubStr`.
   - Se encontrar `'\0'` antes disso, retorna `NULL`.
   - Quando o primeiro caractere coincide, verifica se o segundo caractere também coincide.
   - Se coincidir, compara os caracteres restantes de `_SubStr` com a posição correspondente em `_Str`.
   - Se toda a substring coincidir, retorna o ponteiro para o início da ocorrência.
   - Caso contrário, continua a busca a partir do próximo caractere.

## Globais / estruturas
- Nenhuma variável global ou estrutura nomeada foi identificada no código decompilado.
- A função opera apenas com ponteiros locais (`_Str`, `_SubStr`, `pcVar*`, `puVar9`) e variáveis locais de controle (`cVar3`, `cVar5`, `uVar4`, `uVar6`, `uVar7`).
- Os “offsets” observados são aritmética de ponteiros (`+1`, `+2`, `+3`, `+4`) e acesso a bytes dentro de palavras de 32 bits, não campos de estrutura. *(inferência)*

## Chamadas importantes
- Nenhuma chamada de função externa identificada.
- A implementação é autocontida, usando apenas leitura de memória, comparações e aritmética de ponteiros.

## Pseudocódigo limpo
```c
char *strstr(const char *haystack, const char *needle)
{
    char first = needle[0];

    if (first == '\0')
        return (char *)haystack;

    if (needle[1] == '\0') {
        /* busca otimizada para substring de um caractere */
        while (((uintptr_t)haystack & 3) != 0) {
            if (*haystack == first)
                return (char *)haystack;
            if (*haystack == '\0')
                return NULL;
            haystack++;
        }

        while (1) {
            uint32_t word = *(const uint32_t *)haystack;
            uint32_t cmp = word ^ broadcast(first);
            uint32_t has_zero = word ^ 0xFFFFFFFF ^ (word + 0x7EFEFEFF);

            if (((cmp ^ 0xFFFFFFFF ^ (cmp + 0x7EFEFEFF)) & 0x81010100) != 0)
                break;

            haystack += 4;

            if ((has_zero & 0x81010100) != 0) {
                if ((has_zero & 0x01010100) != 0)
                    return NULL;
                if ((word + 0x7EFEFEFF & 0x80000000) == 0)
                    return NULL;
            }
        }

        word = *(const uint32_t *)haystack;
        if ((char)word == first) return (char *)haystack;
        if ((char)word == '\0') return NULL;

        if ((char)(word >> 8) == first) return (char *)haystack + 1;
        if ((char)(word >> 8) == '\0') return NULL;

        if ((char)(word >> 16) == first) return (char *)haystack + 2;
        if ((char)(word >> 16) == '\0') return NULL;

        if ((char)(word >> 24) == first) return (char *)haystack + 3;

        haystack += 4;
        if ((char)(word >> 24) == '\0')
            return NULL;
    }

    /* busca geral para substring com 2+ caracteres */
    for (;;) {
        char c = *haystack;

        do {
            while (c != first) {
                if (c == '\0')
                    return NULL;
                c = *++haystack;
            }

            c = *haystack;
            const char *p = haystack + 1;
            const char *q = needle;

        } while (c != needle[1]);

        do {
            if (q[2] == '\0')
                return (char *)haystack - 1;

            if (*p != q[2])
                break;

            const char *q2 = q + 3;
            if (*q2 == '\0')
                return (char *)haystack - 1;

            const char *p2 = p + 1;
            q += 2;
            p += 2;
        } while (*q2 == *p2);
    }
}
```