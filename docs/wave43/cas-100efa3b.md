# Relatório de decompilação — `FUN_100efa3b`

## Nome provável (inferência)

`ParseNextOggPage` / extrator e validador de próxima página Ogg em um buffer de fluxo.  
A estrutura do cabeçalho (magic de 4 bytes, 27 bytes fixos, tabela de segmentos e soma dos tamanhos) corresponde a uma página Ogg.

## Assinatura

```c
int FUN_100efa3b(int *state, int *pageOut);
```

- `state`: ponteiro para estrutura/estado do buffer de leitura.
- `pageOut`: ponteiro para estrutura de saída com informações da página encontrada; pode ser `NULL`.

## Estrutura inferida de `state` (`int *`)

| Offset/índice | Nome provável | Uso observado |
|---|---|---|
| `[0]` | `base` | ponteiro base dos dados |
| `[1]` | não usado nesta função | — |
| `[2]` | `size` | tamanho total do buffer |
| `[3]` | `pos` | posição atual de leitura |
| `[4]` | `status`/código | zerado em sucesso |
| `[5]` | `headerLen` | cache do tamanho do cabeçalho; `0` significa “ainda não parseado” |
| `[6]` | `bodyLen` | cache da soma dos tamanhos dos segmentos/payload |

## Estrutura inferida de `pageOut` (`int *`)

| Índice | Nome provável | Valor em sucesso |
|---|---|---|
| `[0]` | `pageStart` | `base + pos` antigo |
| `[1]` | `headerSize` | `state[5]` |
| `[2]` | `bodyStart` | `base + pos + headerSize` |
| `[3]` | `bodySize` | `state[6]` |

## Globais e funções importantes

- `DAT_1011db10`: constante de 4 bytes comparada no início da página; inferência: magic `"OggS"`.
- `FUN_10099c40`: usada como cópia de memória (`memcpy`-like), inferência a partir do padrão salvar/restaurar CRC.
- `FUN_100ef8c0`: função chamada com ponteiro para a página; inferência: cálculo/escrita do CRC Ogg.
- `_memcmp`, `_memset`, `_memchr`: funções de biblioteca C.

## Passo a passo

1. Calcula o ponteiro atual:
   - `_Buf1 = base + pos`
   - `remaining = size - pos`
2. Se `state[5] == 0`, o cabeçalho ainda não foi parseado:
   - exige `remaining >= 0x1b` (27 bytes); senão retorna `0`;
   - compara os 4 primeiros bytes com `DAT_1011db10`; se diferente, vai para ressincronização;
   - calcula `headerLen = byte[26] + 0x1b`;
   - exige `remaining >= headerLen`; senão retorna `0`;
   - soma os bytes da tabela de segmentos, de `+0x1b` até `+0x1a + count`, em `state[6]`;
   - armazena `headerLen` em `state[5]`.
3. Exige `remaining >= state[5] + state[6]`; senão retorna `0`.
4. Salva os 4 bytes do CRC original, em offset `+0x16`, em variável temporária.
5. Zera os 4 bytes do CRC no buffer.
6. Prepara variáveis locais:
   - `headerLen = state[5]`
   - `bodyStart = pageStart + headerLen`
   - `bodySize = state[6]`
   - `pageStart = base + pos`
7. Chama `FUN_100ef8c0` sobre a página; inferência: calcula CRC e escreve em `+0x16`.
8. Compara o CRC calculado com o CRC original salvo:
   - Se iguais:
     - se `pageOut != NULL`, preenche `pageStart`, `headerSize`, `bodyStart`, `bodySize`;
     - `state[4] = 0`;
     - `state[3] += headerLen + bodySize`;
     - `state[5] = 0`;
     - `state[6] = 0`;
     - retorna `headerLen + bodySize`.
   - Se diferentes:
     - restaura o CRC original em `+0x16`;
     - `state[5] = 0`;
     - `state[6] = 0`;
     - procura o próximo byte `'O'` (`0x4f`) a partir de `pageStart + 1`, em `remaining - 1` bytes;
     - se não encontrar, usa o fim do buffer (`base + size`);
     - atualiza `state[3] = foundPos - base`;
     - retorna `oldPageStart - foundPos` (valor negativo ou zero, inferência: quantidade/deslocamento de ressincronização).

## Pseudocódigo limpo

```c
int ParseNextOggPage(StreamState *s, PageOut *out)
{
    unsigned char *page = (unsigned char *)(s->base + s->pos);
    int remaining = s->size - s->pos;

    if (s->headerLen == 0) {
        if (remaining < 0x1b)
            return 0;

        if (memcmp(page, MAGIC_OGGS, 4) != 0)
            goto resync;

        int headerLen = page[0x1a] + 0x1b;
        if (remaining < headerLen)
            return 0;

        s->bodyLen = 0;
        for (int i = 0; i < page[0x1a]; i++)
            s->bodyLen += page[0x1b + i];

        s->headerLen = headerLen;
    }

    if (remaining < s->headerLen + s->bodyLen)
        return 0;

    unsigned int savedCrc;
    memcpy(&savedCrc, page + 0x16, 4);
    memset(page + 0x16, 0, 4);

    int headerLen = s->headerLen;
    unsigned char *body = page + headerLen;
    int bodySize = s->bodyLen;
    unsigned char *pageStart = page;

    ComputeOggCrc(&page); /* inferência */

    if (memcmp(&savedCrc, page + 0x16, 4) == 0) {
        if (out != NULL) {
            out->pageStart = (int)pageStart;
            out->headerSize = headerLen;
            out->bodyStart = (int)body;
            out->bodySize = bodySize;
        }

        s->status = 0;
        s->pos += headerLen + bodySize;
        s->headerLen = 0;
        s->bodyLen = 0;

        return headerLen + bodySize;
    }

    memcpy(page + 0x16, &savedCrc, 4);
    s->headerLen = 0;
    s->bodyLen = 0;

resync:
    {
        unsigned char *found = memchr(page + 1, 'O', remaining - 1);
        if (found == NULL)
            found = (unsigned char *)(s->base + s->size);

        s->pos = (int)(found - s->base);
        return (int)page - (int)found;
    }
}
```