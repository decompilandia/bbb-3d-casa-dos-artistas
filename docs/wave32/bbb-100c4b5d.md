# Relatório de tradução — `FUN_100c4b5d`

## Nome provável (inferência)
`AdicionarChunksDeTextoPNG` / `png_append_text_entries` — função que anexa entradas de texto (provavelmente tEXt/zTXt) a uma estrutura de imagem/PNG.

## Parâmetros (inferência)
- `param_1`: contexto/allocator do runtime (usado por `FUN_100b8d4f`, `FUN_100b8d85`, `FUN_100bf773`).
- `param_2`: ponteiro para estrutura de imagem/PNG que armazena a lista de textos.
- `param_3`: ponteiro para array de descritores de texto de entrada; cada descritor tem 16 bytes (4 `int`/ponteiros).
- `param_4`: quantidade de descritores em `param_3`. Observação: dentro do loop esse valor é reutilizado como comprimento do texto atual.

## Estrutura de `param_2` (offsets observados)
- `+0x30`: `int count` — quantidade atual de entradas armazenadas.
- `+0x34`: `int capacity` — capacidade atual do array de entradas.
- `+0x38`: `void* entries` — ponteiro para array de entradas de 16 bytes.
- `+0xb9`: `byte flags` — ao realocar a partir de buffer nulo, faz `flags |= 0x40`.

## Estrutura de cada entrada armazenada (16 bytes)
- `+0`: `int` — valor `-1` se o texto for vazio/nulo; caso contrário, copia `field0` do descritor de entrada.
- `+4`: `char* keyword` — ponteiro para buffer alocado contendo a palavra-chave.
- `+8`: `char* text` — ponteiro para buffer alocado contendo o texto.
- `+12`: `size_t textLen` — comprimento do texto.

## Estrutura de cada descritor de entrada em `param_3` (16 bytes)
- `+0`: `int field0` — usado apenas se `< 1`; caso contrário, entrada é tratada como não suportada.
- `+4`: `char* keyword` — palavra-chave; entrada é ignorada se for nula.
- `+8`: `char* text` — texto.
- `+12`: campo não utilizado nesta função (inferência).

## Passo a passo
1. Valida `param_1`, `param_2` e `param_4` não nulos/zero.
2. Lê `count = param_2[0x30]` e calcula `needed = count + param_4`.
3. Se `capacity < needed`:
   - Se não existe buffer (`entries == 0`):
     - zera `count`;
     - define `capacity = param_4 + 8`;
     - aloca `(param_4 + 8) * 16` bytes;
     - marca `flags |= 0x40`.
   - Se já existe buffer:
     - define `capacity = needed + 8`;
     - aloca `capacity * 16` bytes;
     - copia `oldCapacity * 16` bytes do buffer antigo;
     - libera o buffer antigo.
4. Para cada descritor de entrada (`local_8 = param_4` inicialmente):
   - Se `keyword != NULL`:
     - calcula `keywordLen = strlen(keyword)`.
     - Se `field0 < 1`:
       - Se `text` for nulo ou vazio:
         - define comprimento do texto como `0`;
         - `entry[0] = -1`.
       - Senão:
         - define comprimento do texto como `strlen(text)`;
         - `entry[0] = field0`.
       - Aloca `textLen + 4 + keywordLen` bytes.
       - Copia a palavra-chave para o buffer alocado e termina com `\0`.
       - Define `entry[1]` para o início do buffer de palavra-chave.
       - Define `entry[2]` para o início do buffer de texto, após palavra-chave e terminador.
       - Copia o texto se não for vazio e termina com `\0`.
       - Define `entry[3] = textLen`.
       - Incrementa `count`.
     - Senão:
       - chama `FUN_100bf773(param_1, "iTXt chunk not supported...")` (inferência: erro/log).
   - Avança para o próximo descritor de 16 bytes.
5. Retorna.

## Chamadas importantes
- `FUN_100b8d4f(param_1, size)` — alocação de memória (inferência).
- `FUN_100b8d85(param_1, ptr)` — liberação de memória (inferência).
- `FUN_10076400(dest, src, size)` — cópia de memória, equivalente a `memcpy` (inferência).
- `FUN_100bf773(param_1, msg)` — reporta/registra erro, aqui para chunk iTXt não suportado (inferência).
- `_strlen` — cálculo de comprimento de string C.

## Pseudocódigo limpo

```c
void AddPngTextEntries(void *ctx, PngImage *img, TextDesc *input, size_t count)
{
    if (!ctx || !img || count == 0)
        return;

    int currentCount = img->textCount;          // +0x30
    int needed = currentCount + (int)count;

    if (img->textCapacity < needed) {           // +0x34
        if (img->textEntries == NULL) {         // +0x38
            img->textCount = 0;
            img->textCapacity = (int)count + 8;
            img->textEntries = Alloc(ctx, ((int)count + 8) * 16);
            img->flags |= 0x40;                 // +0xb9
        } else {
            int newCapacity = needed + 8;
            img->textCapacity = newCapacity;
            void *newEntries = Alloc(ctx, newCapacity * 16);
            memcpy(newEntries, img->textEntries, img->textCapacity_old * 16);
            Free(ctx, img->textEntries);
            img->textEntries = newEntries;
        }
    }

    TextDesc *p = input;
    int remaining = (int)count;

    while (remaining > 0) {
        if (p->keyword != NULL) {
            size_t keywordLen = strlen(p->keyword);

            if (p->field0 < 1) {
                TextEntry *e = &img->textEntries[img->textCount];

                size_t textLen;
                if (p->text == NULL || p->text[0] == '\0') {
                    textLen = 0;
                    e->typeOrCompression = -1;
                } else {
                    textLen = strlen(p->text);
                    e->typeOrCompression = p->field0;
                }

                char *buffer = Alloc(ctx, textLen + 4 + keywordLen);
                e->keyword = buffer;
                memcpy(buffer, p->keyword, keywordLen);
                buffer[keywordLen] = '\0';

                e->text = buffer + keywordLen + 1;
                if (textLen != 0)
                    memcpy(e->text, p->text, textLen);
                e->text[textLen] = '\0';

                e->textLen = textLen;

                img->textCount++;
            } else {
                ReportError(ctx, "iTXt chunk not supported...");
            }
        }

        p++;
        remaining--;
    }
}
```