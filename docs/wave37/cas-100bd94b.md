# Função `FUN_100bd94b` — provável acréscimo/normalização de chunks de texto PNG

**Inferência:** a função parece anexar descritores de texto (provavelmente chunks `tEXt`/equivalentes) a uma estrutura de imagem/PNG, alocando um array interno de registros de 16 bytes e copiando `keyword` + texto para buffers combinados.

## Parâmetros

- `param_1`: contexto de memória/runtime Blitz3D usado pelos alocadores/liberadores (inferência).
- `param_2`: objeto/estrutura de destino que contém o array de chunks de texto e contadores (inferência).
- `param_3`: ponteiro para array de descritores de texto de entrada; cada descritor tem 16 bytes / 4 dwords (inferência).
- `param_4`: quantidade de descritores em `param_3`.

## Passo a passo

1. Valida se `param_1`, `param_2` e `param_4` são não nulos/zero.
2. Lê o contador atual em `param_2 + 0x30` e a capacidade em `param_2 + 0x34`.
3. Se a capacidade for insuficiente para `contador + param_4`:
   - Se o array em `param_2 + 0x38` for nulo:
     - zera o contador (`+0x30 = 0`);
     - define capacidade para `param_4 + 8`;
     - aloca `(param_4 + 8) * 16` bytes;
     - ativa o bit `0x40` em `param_2 + 0xb9`;
     - armazena o ponteiro do array em `param_2 + 0x38`.
   - Caso contrário:
     - define nova capacidade para `contador + param_4 + 8`;
     - aloca novo array;
     - copia o array antigo (`capacidade_antiga << 4` bytes);
     - libera o array antigo;
     - armazena o novo array.
4. Se `param_4 > 0`, percorre os descritores:
   - calcula o slot atual como `contador * 16 + array`;
   - se o `keyword` do descritor for não nulo:
     - calcula `strlen(keyword)`;
     - se o primeiro campo do descritor for `< 1`:
       - obtém o texto do terceiro campo;
       - se o texto for nulo ou vazio:
         - define comprimento de texto como `0`;
         - grava `0xffffffff` no primeiro campo do registro;
       - caso contrário:
         - calcula `strlen(texto)`;
         - grava o primeiro campo do descritor no registro;
       - aloca `comprimento_texto + 4 + comprimento_keyword`;
       - grava o ponteiro do buffer no segundo campo do registro;
       - copia `keyword` para o buffer e adiciona terminador nulo;
       - define o terceiro campo do registro como ponteiro para o texto dentro do buffer;
       - se houver texto, copia o texto;
       - adiciona terminador nulo ao final do texto;
       - grava o comprimento do texto no quarto campo;
       - incrementa o contador em `param_2 + 0x30`;
     - caso contrário:
       - chama a rotina de erro/log com a mensagem `"iTXt chunk not supported"`.
   - avança para o próximo descritor (16 bytes).

## Globais/estruturas e offsets

### Objeto em `param_2`

- `+0x30`: `int` — quantidade atual de registros armazenados.
- `+0x34`: `int` — capacidade alocada do array.
- `+0x38`: ponteiro para array de registros de 16 bytes.
- `+0xb9`: byte de flags; bit `0x40` é ativado na alocação inicial.

### Registro de 16 bytes no array (`param_2 + 0x38`)

- `+0x00`: `int` — valor do primeiro campo do descritor, ou `0xffffffff` quando o texto é vazio (inferência).
- `+0x04`: `char *` — buffer combinado contendo `keyword\0texto\0` (inferência).
- `+0x08`: `char *` — ponteiro para o texto dentro do buffer combinado (inferência).
- `+0x0C`: `size_t` — comprimento do texto (inferência).

### Descritor de entrada em `param_3` (16 bytes)

- `+0x00`: `int` — primeiro campo/tipo/flag/compressão; valores `>= 1` disparam o erro de `iTXt` (inferência).
- `+0x04`: `char *` — keyword.
- `+0x08`: `char *` — texto.
- `+0x0C`: campo não utilizado nesta função (inferência).

## Chamadas importantes

- `FUN_100b1aa8(param_1, tamanho)`: alocação de memória (inferência).
- `FUN_100b1ade(param_1, ponteiro)`: liberação de memória (inferência).
- `FUN_10099c40(destino, origem, tamanho)`: cópia de memória/`memcpy` (inferência pela assinatura).
- `_strlen`: cálculo de comprimento de string C.
- `FUN_100b8557(param_1, "iTXt chunk not supported")`: log/erro para chunks não suportados (inferência).

## Pseudocódigo limpo

```c
typedef struct TextDesc {
    int typeOrFlag;      /* +0x00 */
    char *keyword;       /* +0x04 */
    char *text;          /* +0x08 */
    int unused;          /* +0x0C */
} TextDesc;

typedef struct TextRecord {
    int typeOrFlag;      /* +0x00 */
    char *buffer;        /* +0x04: keyword\0texto\0 */
    char *textPtr;       /* +0x08 */
    size_t textLen;      /* +0x0C */
} TextRecord;

typedef struct PngTextInfo {
    int count;           /* +0x30 */
    int capacity;        /* +0x34 */
    TextRecord *records; /* +0x38 */
    unsigned char flags; /* +0xb9 */
} PngTextInfo;

void AppendPngTextChunks(void *ctx, PngTextInfo *info,
                         TextDesc *descs, size_t count)
{
    if (!ctx || !info || count == 0)
        return;

    int oldCount = info->count;
    int needed = oldCount + (int)count;

    if (info->capacity < needed) {
        if (info->records == NULL) {
            info->count = 0;
            info->capacity = (int)count + 8;
            info->records = alloc(ctx, (count + 8) * sizeof(TextRecord));
            info->flags |= 0x40;
        } else {
            int oldCapacity = info->capacity;
            int newCapacity = needed + 8;

            info->capacity = newCapacity;
            TextRecord *newArray = alloc(ctx, newCapacity * sizeof(TextRecord));
            memcpy(newArray, info->records, oldCapacity * sizeof(TextRecord));
            info->records = newArray;
            free(ctx, /* array antigo */);
        }
    }

    if (count > 0) {
        TextDesc *d = descs;

        for (size_t i = 0; i < count; i++, d++) {
            if (d->keyword != NULL) {
                size_t keyLen = strlen(d->keyword);

                if (d->typeOrFlag < 1) {
                    char *text = d->text;
                    size_t textLen;
                    int storedType;

                    if (text == NULL || text[0] == '\0') {
                        textLen = 0;
                        storedType = -1;
                    } else {
                        textLen = strlen(text);
                        storedType = d->typeOrFlag;
                    }

                    char *buffer = alloc(ctx, textLen + keyLen + 4);

                    TextRecord *rec = &info->records[info->count];
                    rec->typeOrFlag = storedType;
                    rec->buffer = buffer;

                    memcpy(buffer, d->keyword, keyLen);
                    buffer[keyLen] = '\0';

                    rec->textPtr = buffer + keyLen + 1;
                    if (textLen != 0)
                        memcpy(rec->textPtr, text, textLen);
                    rec->textPtr[textLen] = '\0';

                    rec->textLen = textLen;

                    info->count++;
                } else {
                    logError(ctx, "iTXt chunk not supported");
                }
            }
        }
    }
}
```

**Observação:** a cópia redundante `puVar8 = puVar6` presente no código original foi omitida no pseudocódigo, pois ambos apontam para o mesmo slot. A interpretação exata do primeiro campo do descritor como tipo/compressão é uma inferência.