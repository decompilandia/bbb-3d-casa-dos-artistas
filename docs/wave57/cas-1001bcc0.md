# Relatório de função `FUN_1001bcc0`

## Nome provável
Método de **busca reversa de substring** em um buffer/string (equivalente a `rfind`), provavelmente algo como `RFind`/`FindLast`/`rfind` (inferência).

## Assinatura observada
```c
uint __thiscall FUN_1001bcc0(
    int this,          // objeto string/buffer
    char *param_2,     // agulha/substring procurada
    uint param_3,      // posição inicial máxima de busca (pos)
    uint param_4       // comprimento da agulha (n)
);
```

## Parâmetros
- `this` (`param_1`): objeto contendo buffer e tamanho.
- `param_2`: ponteiro para os bytes da substring a procurar.
- `param_3`: posição de início da busca reversa, posteriormente limitada ao último índice válido.
- `param_4`: tamanho da substring procurada.

## Estrutura/offsets inferidos
- `this + 0x04`: ponteiro para os dados do buffer (`char *`).
- `this + 0x08`: tamanho/comprimento do buffer (`uint`).
- `DAT_10100440`: sentinela de “não encontrado”, provavelmente `(uint)-1` / `npos` (inferência).

## Comportamento passo a passo
1. Se `param_4 == 0`:
   - Retorna `param_3`, exceto se `param_3 >= tamanho`, caso em que retorna o tamanho.
   - Ou seja, limita a posição ao tamanho do buffer (inferência: caso de agulha vazia).
2. Se `param_4 != 0`:
   - Se `param_4 > tamanho`, retorna a sentinela `DAT_10100440`.
   - Calcula a última posição inicial possível: `tamanho - param_4`.
   - Se `param_3` for menor que essa posição, usa `param_3` como ponto de partida.
   - Percorre o buffer de trás para frente.
   - Quando o primeiro byte coincide com `*param_2`, compara os `param_4` bytes seguintes.
   - Se todos coincidirem, retorna o índice da ocorrência.
   - Se chegar ao início do buffer sem encontrar, retorna `DAT_10100440`.

## Chamadas importantes
- Nenhuma chamada de função externa observada.
- Operações relevantes: comparação de bytes, aritmética de ponteiros e retorno de índice.

## Pseudocódigo limpo
```c
uint RFind(void *self, const char *needle, uint pos, uint needleLen)
{
    uint size = self->size;          // offset +0x08
    char *data = self->data;         // offset +0x04

    if (needleLen == 0) {
        if (size <= pos)
            return size;
        return pos;
    }

    if (needleLen > size)
        return NPOS;                 // DAT_10100440, provavelmente (uint)-1

    uint lastStart = size - needleLen;
    if (pos < lastStart)
        lastStart = pos;

    char *p = data + lastStart;

    while (true) {
        if (*p == *needle) {
            bool ok = true;
            uint n = needleLen;
            char *a = p;
            char *b = needle;

            while (n != 0) {
                n--;
                ok = (*a == *b);
                a++;
                b++;
                if (!ok)
                    break;
            }

            if (ok)
                return (uint)(p - data);
        }

        if (p == data)
            return NPOS;

        p--;
    }
}
```