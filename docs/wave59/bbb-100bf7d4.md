# Relatório de `FUN_100bf7d4`

## Nome provável
`FormatarCodigo4BytesComSufixo` (inferência) — sanitiza 4 bytes de um campo da estrutura e, opcionalmente, anexa `": "` + texto.

## Assinatura provável
```c
void FUN_100bf7d4(void *obj, char *out, const char *suffix);
```

## Parâmetros
- `param_1` (`obj`): ponteiro para estrutura de origem; lê 4 bytes nos offsets `0x11c` a `0x11f` (inferência: campo de 4 bytes em `obj + 0x11b`, indexado de 1 a 4).
- `param_2` (`out`): buffer de saída.
- `param_3` (`suffix`): ponteiro para string opcional a anexar; se `0`, apenas termina a string.

## Passo a passo
1. Inicializa `outPos = 0` e `lastPos = 0`.
2. Executa 4 iterações, com índice `i = 1..4`:
   - Lê `c = *(unsigned char *)(obj + 0x11b + i)`.
   - Considera o byte "permitido" se estiver em um conjunto aproximado de caracteres imprimíveis: `0x29..0x5a` ou `0x61..0x7a`.
   - Se não for permitido, escreve `[XX]`, onde `XX` é a representação hexadecimal de `c` usando `DAT_100d3f4c`; avança 4 posições.
   - Se for permitido, copia `c` diretamente; avança 1 posição.
3. Após as 4 iterações:
   - Se `suffix == NULL`, escreve `'\0'` no fim.
   - Caso contrário:
     - escreve `':'` na posição atual;
     - escreve espaço duas posições depois do último byte escrito;
     - copia `suffix` com `FUN_10076400` para a posição seguinte, com limite `0x40`;
     - força `'\0'` em `dest + 0x3f`.

## Globais / estruturas / offsets
- `obj + 0x11b + i`, com `i = 1..4`: leitura de 4 bytes, efetivamente offsets `0x11c`, `0x11d`, `0x11e`, `0x11f` (inferência: campo de 4 caracteres/código).
- `DAT_100d3f4c`: tabela de 16 caracteres hexadecimais usada para converter um byte em dois dígitos hex (inferência).
- `FUN_10076400(dest, src, 0x40)`: rotina de cópia de string limitada (inferência), provavelmente `strncpy`-like.

## Chamadas importantes
- `FUN_10076400`: copia o sufixo para o buffer de saída com limite de 64 bytes.

## Pseudocódigo limpo
```c
void formatar_codigo4(void *obj, char *out, const char *suffix)
{
    int outPos = 0;
    int lastPos = 0;

    for (int i = 1; i <= 4; i++) {
        unsigned char c = ((unsigned char *)obj)[0x11b + i];

        int allowed = !(c < 0x29 || c > 0x7a || (c > 0x5a && c < 0x61));

        if (!allowed) {
            out[outPos]     = '[';
            out[outPos + 1] = hexDigits[c >> 4];
            out[outPos + 2] = hexDigits[c & 0x0f];
            out[outPos + 3] = ']';
            lastPos = outPos + 3;
            outPos += 4;
        } else {
            out[outPos] = (char)c;
            lastPos = outPos;
            outPos += 1;
        }
    }

    if (suffix == NULL) {
        out[outPos] = '\0';
    } else {
        out[outPos] = ':';
        out[lastPos + 2] = ' ';
        char *dest = out + lastPos + 3;
        FUN_10076400(dest, suffix, 0x40);
        dest[0x3f] = '\0';
    }
}
```