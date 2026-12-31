# Relatório de função `FUN_100db57c`

## Nome provável
Rotina de varredura de links/segmentos OGG Vorbis e cálculo de offsets/tamanhos PCM por link (inferência). Aparece no código-fonte FMOD 3.72 (`ogg_vorbis`), com alocações por número de links.

## Assinatura observada
```c
void FUN_100db57c(int param_1, undefined4 param_2, undefined4 param_3)
```

- `param_1`: ponteiro para estrutura de stream/decoder OGG (inferência).
- `param_2`, `param_3`: valores iniciais usados apenas para o primeiro link, provavelmente limites/offsets iniciais do primeiro segmento (inferência).

## Estrutura acessada em `param_1` (offsets observados)

| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x08` | `int` | valor de fallback para `links[i].first` quando a inicialização do decoder tem sucesso |
| `+0x0c` | `int` | valor de fallback para `links[i].second` quando a inicialização do decoder tem sucesso |
| `+0x34` | `int` | quantidade de links/entradas processadas |
| `+0x38` | `int*` | array de pares de 8 bytes por link; usado para obter offsets/limites de cada link |
| `+0x3c` | `int*` | array alocado com `count << 3` bytes; pares de `uint` por link |
| `+0x40` | `int*` | array alocado com `count << 2` bytes; handles/seriais por link |
| `+0x44` | `int*` | array alocado com `count << 4` bytes; dois `int64` por link |
| `+0x48` | `int*` | array alocado com `count << 5` bytes; blocos de 32 bytes por link |
| `+0x4c` | `int*` | array alocado com `count << 4` bytes; blocos de 16 bytes por link |
| `+0x70` | estado embutido | passado como stream OGG para `FUN_100efeb7`, `FUN_100efb78`, `FUN_100efed1` (inferência) |

## Passo a passo

1. Realoca/cria arrays dimensionados por `count = *(int *)(param_1 + 0x34)`:
   - `+0x48`: `count * 32` bytes.
   - `+0x4c`: `count * 16` bytes.
   - `+0x3c`: `count * 8` bytes, zerado (inferência de calloc).
   - `+0x44`: `count * 16` bytes, zerado (inferência de calloc).

2. Para cada `i` de `0` até `count - 1`:

   2.1. Se `i == 0`:
   - grava `param_2` e `param_3` em `links[0]` (`+0x3c`);
   - chama `FUN_100db346(param_1, param_2, param_3)`.

   2.2. Se `i > 0`:
   - chama `FUN_100db346(param_1, offsets[i].first, offsets[i].second)` usando `+0x38`;
   - chama `FUN_100daf3f(param_1, bufA[i], bufB[i], 0, 0)` para inicializar o decoder do link;
   - se retorno `< 0`, marca `links[i] = (-1, -1)`;
   - caso contrário, marca `links[i] = (struct+0x08, struct+0x0c)`.

   2.3. Se o link não estiver marcado como inválido (`(first & second) != -1`):
   - zera `local_10` (64 bits);
   - usa `param_1` local como `leftover = -1`;
   - reseta o stream OGG embutido em `+0x70` com o handle/serial de `+0x40[i]`;
   - lê páginas OGG até encontrar uma página com granulepos válido:
     - lê página em `local_28`;
     - se leitura falhar (`extraout_EDX < 0`), encerra o bloco;
     - compara o serial da página com `+0x40[i]`; se diferente, encerra;
     - faz pagein no stream;
     - extrai pacotes e decodifica, acumulando amostras em `local_10`;
     - obtém granulepos da página;
   - calcula `granulepos - local_10`, limita a `0` se negativo;
   - grava esse valor como primeiro `int64` de `+0x44[i]`.

   2.4. Em todos os casos:
   - posiciona para o próximo link usando `+0x38[i+1]`;
   - lê páginas até encontrar uma com granulepos válido;
   - se encontrada, calcula a diferença entre esse granulepos e o primeiro `int64` de `+0x44[i]`;
   - grava essa diferença como segundo `int64` de `+0x44[i]`;
   - se a leitura falhar antes de encontrar granulepos, limpa `bufA[i]` e `bufB[i]`.

3. Retorna.

## Chamadas importantes

| Chamada | Papel inferido |
|---|---|
| `FUN_100d262a` | realloc de buffers (`+0x48`, `+0x4c`) |
| `FUN_100d244c` | calloc/alocação zerada (`+0x3c`, `+0x44`) |
| `FUN_100db346` | configura/posiciona stream para um link ou intervalo |
| `FUN_100daf3f` | inicializa decoder do link; `< 0` indica erro |
| `FUN_100db063` | lê próxima página OGG em `local_28` |
| `FUN_100ef795` | obtém serial da página |
| `FUN_100efb78` | pagein da página no stream OGG |
| `FUN_100efed1` | packetout do stream OGG |
| `FUN_100f1861` | decodifica pacote e retorna quantidade de bytes/amostras |
| `FUN_100ef6d6` | obtém granulepos da página |
| `FUN_100db265` | avança/lê próxima página para localizar próximo granulepos |
| `FUN_100efeb7` | reseta stream OGG associado ao serial do link |
| `FUN_100f00e7` | limpa estado do buffer A |
| `FUN_100f0015` | limpa estado do buffer B |

## Pseudocódigo limpo

```c
void FUN_100db57c(Stream *s, uint first_a, uint first_b)
{
    int count = s->count; // +0x34

    s->bufA = realloc(s->bufA, count * 32); // +0x48
    s->bufB = realloc(s->bufB, count * 16); // +0x4c
    s->links = calloc(count * 8);           // +0x3c
    s->lengths = calloc(count * 16);        // +0x44

    for (int i = 0; i < count; i++) {
        if (i == 0) {
            s->links[0].a = first_a;
            s->links[0].b = first_b;
            configure_link(s, first_a, first_b);
        } else {
            configure_link(s, s->offsets[i].a, s->offsets[i].b);

            int init = init_decoder(s, s->bufA[i], s->bufB[i], 0, 0);
            if (init < 0) {
                s->links[i].a = -1;
                s->links[i].b = -1;
            } else {
                s->links[i].a = s->field_08;
                s->links[i].b = s->field_0c;
            }
        }

        if ((s->links[i].a & s->links[i].b) != -1) {
            int64_t decoded = 0;
            int leftover = -1;
            OggStream *os = &s->ogg_state; // +0x70

            reset_ogg_stream(os, s->handles[i]); // +0x40

            do {
                int status = read_ogg_page(s, &page, -1, -1);
                if (status < 0) goto finish_first;

                int serial = ogg_page_serialno(&page);
                if (serial != s->handles[i]) goto finish_first;

                ogg_stream_pagein(os, &page);

                int packet_result = ogg_stream_packetout(os, &packet);
                while (packet_result != 0) {
                    if (packet_result > 0) {
                        int produced = decode_packet(s->bufA[i], &packet);
                        if (leftover != -1) {
                            decoded += (uint)((produced + leftover) >> 2);
                        }
                        leftover = produced;
                    }
                    packet_result = ogg_stream_packetout(os, &packet);
                }
            } while (ogg_page_granulepos(&page) == -1);

            int64_t granule = ogg_page_granulepos(&page);
            granule -= decoded;
            if (granule < 0) granule = 0;
            s->lengths[i].first = granule;
        }

finish_first:
        configure_link(s, s->offsets[i + 1].a, s->offsets[i + 1].b);

        while (1) {
            int64_t next = read_next_page(s, &page);
            if (next < 0) break;

            int64_t granule = ogg_page_granulepos(&page);
            if (granule != -1) {
                uint64_t g = ogg_page_granulepos(&page);
                s->lengths[i].second_low  = (uint)(g - s->lengths[i].first);
                s->lengths[i].second_high = (int)((g - s->lengths[i].first) >> 32);
                goto next_link;
            }
            s->field_08 = next; // observado: *(iVar1+8)=local_18
        }

        clear_bufA(s->bufA[i]);
        clear_bufB(s->bufB[i]);

next_link:
        ;
    }
}
```

Observação: o decompilado reutiliza `param_1` como variável local de trabalho (`leftover`), embora o valor original já tenha sido copiado em `iVar1`; isso é um artefato do compilador/decompilador. A semântica exata de `FUN_100f1861` e dos campos `+0x08/+0x0c` permanece inferência.