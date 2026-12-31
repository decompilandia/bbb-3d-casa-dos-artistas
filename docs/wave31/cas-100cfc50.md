# Relatório de tradução — `FUN_100cfc50`

## Nome provável (inferência)

Rotina interna de **cópia/deinterleaving de PCM para sample multicanal** (`FSOUND_MULTICHANNEL`, inferência), possivelmente parte de upload/unlock de sample no FMOD 3.72. Não é possível confirmar o nome exportado apenas pelo decompilado.

## Assinatura

```c
uint FUN_100cfc50(
    void *sample,          // param_1: objeto/estrutura de sample
    void *ptr1,            // param_2: primeiro bloco PCM de origem (interleaved)
    void *ptr2,            // param_3: segundo bloco PCM de origem / wrap (interleaved)
    uint len1,             // param_4: tamanho em bytes do primeiro bloco
    uint len2              // param_5: tamanho em bytes do segundo bloco
);
```

Retorno: `1` em sucesso; `0` se `sample+0x178 == 0` dentro do caminho multicanal.

## Parâmetros

- `sample` (`param_1`): estrutura de sample/objeto de som.
- `ptr1` (`param_2`): ponteiro para dados PCM de origem, primeiro segmento.
- `ptr2` (`param_3`): ponteiro para dados PCM de origem, segundo segmento (wrap), pode ser `NULL`.
- `len1` (`param_4`): quantidade de bytes do primeiro segmento.
- `len2` (`param_5`): quantidade de bytes do segundo segmento.

## Passo a passo

1. Verifica se `sample.flags` tem o bit `0x04000000` (`FSOUND_MULTICHANNEL`, inferência).
   - Se não tiver, pula toda a cópia.
2. Se `sample+0x178 == 0`, retorna `0`.
3. Lê `channels = sample+0x120`.
4. Se o bit `0x10` de `flags` estiver limpo, trata como **8 bits**:
   - Se `ptr1 != NULL`:
     - `per_channel_len = len1 / channels`;
     - destino inicial = `sample+0x104 + sample+0x180 / channels`;
     - para cada canal `ch`:
       - origem inicial = `ptr1 + ch`;
       - copia `per_channel_len` bytes, avançando origem de `channels` em `channels`;
       - avança destino de `8 + sample+0x10c` bytes.
   - Se `ptr2 != NULL` e `len2 != 0`:
     - `len2 = len2 / channels`;
     - destino inicial = `sample+0x104`;
     - para cada canal, copia de forma deinterleaved para o segundo segmento, com o mesmo avanço de destino.
5. Se o bit `0x10` estiver setado, trata como **16 bits**:
   - Mesma lógica, mas copia `uint16`, com `len/2/channels` amostras por canal.
   - Avanço de destino em amostras: `(sample+0x10c * 2 + 8) >> 1`.
6. Se o bit `0x4000` de `flags` estiver limpo (inferência: não streamable), chama `FUN_100d2588(0, sample+0x178, arquivo, 0x534)` e zera `sample+0x178`.
7. Chama `FUN_100c6e6a(sample)`.
8. Retorna `1`.

## Globais / estruturas (offsets observados)

| Offset | Tipo | Uso inferido |
|---|---:|---|
| `+0x104` | ponteiro | buffer base de destino do sample |
| `+0x10c` | int | stride/comprimento por canal usado no avanço de destino (`8 + valor`) |
| `+0x120` | uint | número de canais |
| `+0x124` | uint | flags do sample; bit `0x04000000` = multicanal (inferência) |
| `+0x125` | byte | parte alta das flags; bit `0x40` nesse byte = bit `0x4000` das flags (inferência: streamable) |
| `+0x178` | uint/ptr | handle/buffer associado; zerado após chamada condicional |
| `+0x180` | int | offset em bytes do primeiro segmento, convertido para por canal |

Flags observadas:

- `0x04000000`: `FSOUND_MULTICHANNEL` (inferência).
- `0x00000010`: `FSOUND_16BITS` (inferência).
- `0x00004000`: `FSOUND_STREAMABLE` (inferência).

## Chamadas importantes

- `FUN_100d2588(0, sample+0x178, "F:\\dev\\fmodsrc372win\\src\\sound_...", 0x534)`  
  Chamada condicional, provavelmente liberação/fechamento do handle associado (inferência).
- `FUN_100c6e6a(sample)`  
  Chamada final de atualização/finalização do sample (inferência).

## Pseudocódigo limpo

```c
uint FUN_100cfc50(Sample *s, void *ptr1, void *ptr2, uint len1, uint len2)
{
    if ((s->flags & 0x04000000) != 0) {          // multicanal
        if (s->handle_178 == 0)
            return 0;

        uint channels = s->channels;

        if ((s->flags & 0x10) == 0) {             // 8 bits
            if (ptr1 != NULL) {
                uint perChan = len1 / channels;
                uint8 *dst = (uint8 *)s->buffer + s->offset / channels;

                for (uint ch = 0; ch < channels; ch++) {
                    uint8 *src = (uint8 *)ptr1 + ch;
                    for (uint i = 0; i < perChan; i++) {
                        dst[i] = *src;
                        src += channels;
                    }
                    dst += 8 + s->field_10c;
                }
            }

            if (ptr2 != NULL && len2 != 0) {
                len2 /= channels;
                uint8 *dst = (uint8 *)s->buffer;

                for (uint ch = 0; ch < channels; ch++) {
                    uint8 *src = (uint8 *)ptr2 + ch;
                    for (uint i = 0; i < len2; i++) {
                        dst[i] = *src;
                        src += channels;
                    }
                    dst += 8 + s->field_10c;
                }
            }
        } else {                                  // 16 bits
            if (ptr1 != NULL) {
                uint perChan = (len1 >> 1) / channels;
                uint16 *dst = (uint16 *)((uint8 *)s->buffer + s->offset / channels);

                for (uint ch = 0; ch < channels; ch++) {
                    uint16 *src = (uint16 *)ptr1 + ch;
                    for (uint i = 0; i < perChan; i++) {
                        *dst++ = *src;
                        src += channels;
                    }
                    dst = (uint16 *)((uint8 *)dst + (s->field_10c * 2 + 8) / 2 * sizeof(uint16)?);
                    // equivalente ao código: dst = base_canal + ((field_10c*2+8) >> 1)
                }
            }

            if (ptr2 != NULL && len2 != 0) {
                uint perChan = (len2 >> 1) / channels;
                uint16 *dst = (uint16 *)s->buffer;

                for (uint ch = 0; ch < channels; ch++) {
                    uint16 *src = (uint16 *)ptr2 + ch;
                    for (uint i = 0; i < perChan; i++) {
                        *dst++ = *src;
                        src += channels;
                    }
                    dst = (uint16 *)((uint8 *)dst + ((s->field_10c * 2 + 8) >> 1) * sizeof(uint16)?);
                    // equivalente ao código original
                }
            }
        }

        if ((s->flags & 0x4000) == 0) {          // não streamable (inferência)
            FUN_100d2588(0, s->handle_178, "F:\\dev\\fmodsrc372win\\src\\sound_...", 0x534);
            s->handle_178 = 0;
        }
    }

    FUN_100c6e6a(s);
    return 1;
}
```

Observação: no pseudocódigo acima, os avanços de ponteiro 16-bit devem ser lidos como no decompilado original: `puVar7 = puVar8 + ((iVar1 * 2 + 8) >> 1)`, onde `puVar7` é `undefined2 *`. Portanto o incremento é em unidades de `uint16`, não em bytes.