# Relatório de Função Decompilada

## Nome provável
`strrchr` (biblioteca padrão C — Visual Studio 1998). Busca a **última ocorrência** de um caractere em uma string terminada em `'\0'`.

## Parâmetros
| Nome | Tipo | Descrição |
|------|------|-----------|
| `_Str` | `char *` | Ponteiro para a string de entrada (C-string). |
| `_Ch` | `int` | Caractere a ser buscado (passado como `int`, convertido internamente para `char`). |

## Retorno
- `char *`: ponteiro para a última ocorrência de `_Ch` em `_Str`, ou `NULL` se o caractere não for encontrado (incluindo o caso em que `_Ch == '\0'`? — ver observação abaixo).

## Passo a passo
1. **Primeiro laço (cálculo do comprimento):** percorre `_Str` até encontrar o terminador `'\0'`, contando caracteres. A variável `iVar2` é inicializada em `-1` e incrementada a cada iteração; ao final, `iVar2 = -(iVar2 + 1)` resulta no comprimento da string (incluindo o `'\0'`). `pcVar4` aponta para o byte após o terminador.
2. **Segundo laço (busca reversa):** caminha de trás para frente (`pcVar4` decrementado) comparando cada byte com `(char)_Ch`. Para quando encontra igualdade ou quando `iVar2` chega a zero.
3. **Ajuste final:** `pcVar3` é incrementado em 1; se o byte apontado não for igual a `(char)_Ch`, retorna `NULL` (caso em que o laço terminou por esgotamento sem encontrar o caractere).

> Observação: a implementação trata o terminador `'\0'` como parte da string (comprimento inclui o `'\0'`), de modo que buscar `'\0'` retorna ponteiro para o terminador (comportamento padrão do `strrchr`).

## Globais / estruturas (offsets)
Nenhuma. Função de biblioteca padrão, sem acesso a globais do jogo. Apenas variáveis locais (`cVar1`, `iVar2`, `pcVar3`, `pcVar4`).

## Chamadas importantes
Nenhuma chamada externa. Função folha (leaf) — implementação inline de rotina de biblioteca.

## Pseudocódigo limpo

```c
char *strrchr(const char *str, int ch)
{
    const char *p = str;
    int len = -1;

    /* calcula comprimento (incluindo '\0') */
    do {
        if (len == 0) break;
        len++;
        p++;
    } while (*(p - 1) != '\0');   /* (inferência: equivalente ao laço original) */
    /* forma mais direta: */
    /* ... */

    /* busca reversa */
    /* ... */

    return NULL; /* se não encontrado */
}
```

Versão mais fiel ao decompilado:

```c
char *strrchr(char *str, int ch)
{
    char  c;
    int   n;
    char *p, *q;

    n = -1;
    do {
        q = str;
        if (n == 0) break;
        n--;
        q = str + 1;
        c = *str;
        str = q;
    } while (c != '\0');

    n = -(n + 1);          /* comprimento incluindo '\0' */
    q = q - 1;             /* aponta para o '\0' */

    do {
        p = q;
        if (n == 0) break;
        n--;
        p = q - 1;
        c = *q;
        q = p;
    } while ((char)ch != c);

    p = p + 1;
    if (*p != (char)ch)
        p = NULL;

    return p;
}
```

## Contexto no jogo (inferência)
Como função de biblioteca padrão, é usada pelo código do jogo (BBB3D/Casa dos Artistas) para manipulação de strings — por exemplo, extrair extensão de arquivo a partir de um caminho (busca do último `'.'`), ou localizar último separador de diretório (`'/'` ou `'\\'`). A presença de `_strrchr` no binário é esperada em qualquer programa C/C++ compilado com MSVC 1998.