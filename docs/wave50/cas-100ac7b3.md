# Relatório de tradução — `FUN_100ac7b3`

## Nome provável
`FindLoaderIndexByExtension` (inferência): procura, entre os carregadores/tipos registrados, o índice cuja extensão (ou lista de extensões) corresponde à extensão do nome de arquivo informado.

## Parâmetros
- `param_1` (`char *`): nome/caminho de arquivo de entrada. Se for `NULL`, a função retorna `-1`.

## Retorno
- `int`: índice do carregador/tipo correspondente, se encontrado e ativo; caso contrário `-1`.

## Passo a passo
1. Se `param_1 == NULL`, retorna `-1`.
2. Obtém a última ocorrência de `'.'` em `param_1` com `_strrchr`.
3. Define `pcVar5` como o caractere após o ponto; se não houver ponto, usa o próprio `param_1` (inferência: trata o nome inteiro como extensão/código).
4. Obtém a quantidade de entradas com `FUN_100ac745()`.
5. Para cada índice `iVar6` de `0` até `quantidade - 1`:
   1. Chama `FUN_100ac758(iVar6, pcVar5)` e testa o resultado com `FUN_100ac0d0`.
   2. Se o teste retornar `0`, considera correspondência direta:
      - Obtém a estrutura/objeto do índice com `FUN_100ac230(iVar6)`.
      - Se o campo em offset `+0x10` for `0`, retorna `-1`.
      - Caso contrário, retorna `iVar6`.
   3. Caso não haja correspondência direta:
      - Obtém uma string associada ao índice com `FUN_100ac782(iVar6)`.
      - Calcula seu tamanho com `_strlen`.
      - Aloca buffer de `tamanho + 1` bytes com `_malloc`.
      - Zera o buffer com `_memset`.
      - Obtém novamente a string e seu tamanho.
      - Chama `FUN_100ac782(iVar6, tamanho)` e copia o resultado para o buffer com `FUN_10099c40`.
      - Procura o primeiro token/separador em `_Dst` usando `FUN_100f8823(_Dst, &DAT_10112c10)`.
      - Enquanto houver token encontrado:
        - Testa o token contra `pcVar5` com `FUN_100ac0d0`.
        - Se retornar `0`, libera `_Dst` com `FUN_1009a7ab` e segue para o mesmo retorno do caso direto: obtém `FUN_100ac230(iVar6)`, verifica campo `+0x10`; se for `0` retorna `-1`, senão retorna `iVar6`.
        - Caso contrário, busca o próximo token com `FUN_100f8823(0, &DAT_10112c10)`.
      - Libera `_Dst` com `FUN_1009a7ab`.
      - Incrementa `iVar6` e reobtém a quantidade com `FUN_100ac745()`.
6. Se nenhum índice corresponder, retorna `-1`.

## Globais / estruturas observadas
- `DAT_10112c10`: global usada como separador/needle por `FUN_100f8823` (inferência: string de separação de extensões, ex.: `;`, `,` ou espaço; valor exato não determinado pelo trecho).
- Estrutura/objeto retornado por `FUN_100ac230(i)`: possui campo em offset `+0x10` (4 bytes) usado como flag de validade/atividade (inferência).
- `FUN_100ac745()`: retorna a quantidade de entradas processadas.
- `FUN_100ac758(i, ext)`: obtém um valor associado ao índice e à extensão candidata.
- `FUN_100ac0d0(valor, ext?)`: testa correspondência; retorno `0` indica sucesso (inferência).
- `FUN_100ac782(i)` / `FUN_100ac782(i, tamanho)`: obtém string/lista de extensões associada ao índice (inferência).
- `FUN_10099c40(dst, src)`: copia string para o buffer (inferência).
- `FUN_100f8823(str, sep)`: busca token/separador na string (inferência).
- `FUN_1009a7ab(ptr)`: libera memória alocada (inferência).

## Chamadas importantes
- `_strrchr`
- `FUN_100ac745`
- `FUN_100ac758`
- `FUN_100ac0d0`
- `FUN_100ac230`
- `FUN_100ac782`
- `_strlen`
- `_malloc`
- `_memset`
- `FUN_10099c40`
- `FUN_100f8823`
- `FUN_1009a7ab`

## Pseudocódigo limpo

```c
int FindLoaderIndexByExtension(char *filename)
{
    char *dot;
    char *ext;
    int count;
    int i;
    void *value;
    int match;
    void *loader;
    char *text;
    size_t len;
    void *buffer;
    void *token;

    if (filename == NULL) {
        return -1;
    }

    dot = strrchr(filename, '.');
    ext = (dot != NULL) ? dot + 1 : filename;

    count = FUN_100ac745();
    for (i = 0; i < count; i++) {
        value = FUN_100ac758(i, ext);
        match = FUN_100ac0d0(value);

        if (match == 0) {
            loader = FUN_100ac230(i);
            if (*(int *)((char *)loader + 0x10) == 0) {
                return -1;
            }
            return i;
        }

        text = (char *)FUN_100ac782(i);
        len = strlen(text);
        buffer = malloc(len + 1);
        memset(buffer, 0, len + 1);

        text = (char *)FUN_100ac782(i);
        len = strlen(text);
        value = FUN_100ac782(i, len);
        FUN_10099c40(buffer, value);

        token = FUN_100f8823(buffer, &DAT_10112c10);
        while (token != NULL) {
            match = FUN_100ac0d0(token, ext);
            if (match == 0) {
                FUN_1009a7ab(buffer);
                loader = FUN_100ac230(i);
                if (*(int *)((char *)loader + 0x10) == 0) {
                    return -1;
                }
                return i;
            }
            token = FUN_100f8823(NULL, &DAT_10112c10);
        }

        FUN_1009a7ab(buffer);
        i++;
        count = FUN_100ac745();
    }

    return -1;
}
```