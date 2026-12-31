# Relatório de Tradução — `_strcmp`

## Nome provável
`strcmp` (comparação de strings C padrão), da biblioteca Visual Studio 1998 (CRT). Inferência: nome e assinatura coincidem exatamente com a função padrão `_strcmp` do CRT do MSVC 6.0.

## Parâmetros
- `_Str1` (`char *`): primeira string (ponteiro para bytes terminados em `\0`).
- `_Str2` (`char *`): segunda string.

## Retorno
- `int`: `0` se iguais; negativo se `_Str1 < _Str2`; positivo se `_Str1 > _Str2` (comparação lexicográfica por byte não assinado).

## Passo a passo
1. Alinha `_Str1` para múltiplo de 4 bytes, comparando byte a byte (e 2 bytes por vez) até o alinhamento, atualizando `_Str2` em paralelo. Se encontrar diferença ou `\0`, retorna imediatamente.
2. No laço principal, lê 4 bytes de `_Str1` de uma vez (`uVar2`) e compara com os 4 bytes correspondentes de `_Str2`, byte a byte, do menos significativo ao mais significativo.
3. Se todos os 4 bytes forem iguais e nenhum for `\0`, avança ambos os ponteiros em 4 e repete.
4. Ao encontrar a primeira diferença (ou `\0` em qualquer posição), sai do laço e calcula o sinal do resultado em `LAB_1007cc34`: `(uint)bVar5 * -2 + 1`, onde `bVar5` indica se o byte de `_Str1` era menor que o de `_Str2`. Resultado: `-1` se menor, `+1` se maior.

## Globais / estruturas
Nenhuma global ou estrutura nomeada identificada. Apenas aritmética de ponteiros e leitura direta de memória. Offsets não aplicáveis (função de biblioteca genérica).

## Chamadas importantes
Nenhuma chamada externa. Função folha (leaf) da CRT, usada por código do jogo para comparação de strings (nomes de arquivos, comandos, chaves de configuração, etc. — inferência de uso típico em Blitz3D).

## Pseudocódigo limpo

```c
int strcmp(const char *s1, const char *s2) {
    // Alinhamento de s1 para 4 bytes
    if (((uintptr_t)s1 & 3) != 0) {
        if (((uintptr_t)s1 & 1) != 0) {
            unsigned char c = *s1++;
            if (c != (unsigned char)*s2) return (c < (unsigned char)*s2) ? -1 : 1;
            s2++;
            if (c == 0) return 0;
            if (((uintptr_t)s1 & 2) == 0) goto aligned;
        }
        unsigned short w = *(unsigned short *)s1;
        s1 += 2;
        unsigned char c0 = (unsigned char)w;
        if (c0 != (unsigned char)*s2) return (c0 < (unsigned char)*s2) ? -1 : 1;
        if (c0 == 0) return 0;
        unsigned char c1 = (unsigned char)(w >> 8);
        if (c1 != (unsigned char)s2[1]) return (c1 < (unsigned char)s2[1]) ? -1 : 1;
        if (c1 == 0) return 0;
        s2 += 2;
    }
aligned:
    while (1) {
        unsigned int w = *(unsigned int *)s1;
        unsigned char b0 = (unsigned char)w;
        if (b0 != (unsigned char)*s2) return (b0 < (unsigned char)*s2) ? -1 : 1;
        if (b0 == 0) return 0;
        unsigned char b1 = (unsigned char)(w >> 8);
        if (b1 != (unsigned char)s2[1]) return (b1 < (unsigned char)s2[1]) ? -1 : 1;
        if (b1 == 0) return 0;
        unsigned char b2 = (unsigned char)(w >> 16);
        if (b2 != (unsigned char)s2[2]) return (b2 < (unsigned char)s2[2]) ? -1 : 1;
        unsigned char b3 = (unsigned char)(w >> 24);
        if (b2 == 0) return 0;
        if (b3 != (unsigned char)s2[3]) return (b3 < (unsigned char)s2[3]) ? -1 : 1;
        s1 += 4; s2 += 4;
        if (b3 == 0) return 0;
    }
}
```

> Nota: a implementação original retorna apenas `-1`/`0`/`+1` (não a diferença aritmética), o que é válido para `strcmp` (apenas o sinal é garantido pela especificação). Inferência sobre o uso no jogo: rotina de biblioteca, sem lógica específica do BBB3D.