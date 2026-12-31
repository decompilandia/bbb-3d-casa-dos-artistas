# Relatório de Função Decompilada

## Nome provável
`strcmp` (comparação de strings C padrão) — biblioteca MSVC 1998. (inferência: nome do símbolo `_strcmp` presente no decompilado)

## Assinatura
```c
int __cdecl strcmp(const char *_Str1, const char *_Str2);
```

## Parâmetros
| Parâmetro | Tipo | Descrição |
|-----------|------|-----------|
| `_Str1` | `char *` | Primeira string (null-terminated) |
| `_Str2` | `char *` | Segunda string (null-terminated) |

## Retorno
`int` — negativo se `_Str1 < _Str2`, `0` se iguais, positivo se `_Str1 > _Str2` (comparação lexicográfica por byte não assinado).

## Passo a passo
1. Verifica se `_Str1` está alinhado em fronteira de 4 bytes (`(uint)_Str1 & 3`).
2. Se não alinhado, compara byte a byte até atingir alinhamento:
   - Se o ponteiro for ímpar (`& 1`), compara 1 byte e avança ambos os ponteiros.
   - Se restar desalinhamento de 2 bytes (`& 2`), compara 2 bytes de uma vez.
3. Loop principal: lê 4 bytes de `_Str1` de uma vez (`*(uint*)_Str1`) e compara com os 4 bytes correspondentes de `_Str2`:
   - Compara byte 0; se diferente, sai.
   - Se byte 0 for `'\0'`, retorna 0 (strings iguais até o terminador).
   - Compara byte 1; se diferente, sai.
   - Se byte 1 for `'\0'`, retorna 0.
   - Compara byte 2; se diferente, sai.
   - Se byte 2 for `'\0'`, retorna 0.
   - Compara byte 3; se diferente, sai.
   - Se byte 3 for `'\0'`, retorna 0.
   - Avança ambos os ponteiros em 4 bytes e repete.
4. Ao encontrar diferença, calcula sinal: `(bVar5 ? -2 : 0) + 1` → retorna `-1` ou `+1` conforme qual byte é menor.

## Globais / Estruturas
Nenhuma global ou estrutura específica do jogo. Função de biblioteca padrão, sem acesso a estado global. (inferência: confirmado pela ausência de referências a símbolos globais no decompilado)

## Chamadas importantes
Nenhuma chamada externa — função *leaf* (não chama outras funções). Apenas operações de memória e aritmética de ponteiros.

## Observações de contexto (Blitz3D / BBB3D)
Função de biblioteca MSVC 1998 usada pelo runtime do jogo para comparação de strings (ex.: nomes de comandos Blitz3D, chaves de dicionário, nomes de arquivos). A otimização de alinhamento é típica do CRT da época. (inferência)

## Pseudocódigo limpo
```c
int strcmp(const char *s1, const char *s2)
{
    /* Alinhamento de s1 em fronteira de 4 bytes */
    if ((uintptr_t)s1 & 3) {
        if ((uintptr_t)s1 & 1) {
            unsigned char c1 = *s1++;
            if (c1 != (unsigned char)*s2) goto diff;
            s2++;
            if (c1 == 0) return 0;
            if (!((uintptr_t)s1 & 2)) goto aligned;
        }
        unsigned short w = *(unsigned short *)s1;
        s1 += 2;
        unsigned char c1 = (unsigned char)w;
        if (c1 != (unsigned char)*s2) goto diff;
        if (c1 == 0) return 0;
        c1 = (unsigned char)(w >> 8);
        if (c1 != (unsigned char)s2[1]) goto diff;
        if (c1 == 0) return 0;
        s2 += 2;
    }

aligned:
    while (1) {
        unsigned int dw = *(unsigned int *)s1;
        unsigned char c;

        c = (unsigned char)dw;
        if (c != (unsigned char)*s2) goto diff;
        if (c == 0) return 0;

        c = (unsigned char)(dw >> 8);
        if (c != (unsigned char)s2[1]) goto diff;
        if (c == 0) return 0;

        c = (unsigned char)(dw >> 16);
        if (c != (unsigned char)s2[2]) goto diff;
        if (c == 0) return 0;

        c = (unsigned char)(dw >> 24);
        if (c != (unsigned char)s2[3]) goto diff;
        if (c == 0) return 0;

        s1 += 4;
        s2 += 4;
    }

diff:
    /* retorna -1 se s1 < s2, +1 se s1 > s2 */
    return (c < (unsigned char)*s2) ? -1 : 1;
}
```