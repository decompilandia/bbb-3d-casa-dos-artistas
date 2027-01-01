# Relatório de função decompilada

## Nome provável
`EnsureDecodeBufferCapacity` / `GrowPcmBuffers` (inferência)

## Assinatura provável
```c
void EnsureDecodeBufferCapacity(void *decoderState, int additionalCount);
```

## Parâmetros
- `param_1`: ponteiro para uma estrutura de estado/decodificador (inferência).
- `param_2`: quantidade adicional de elementos/amostras que precisa ser acomodada (inferência).

## Campos da estrutura em `param_1`
| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x10` | ponteiro | Buffer A; realocado com tamanho `capacidade * 2` bytes (inferência: amostras de 16 bits) |
| `+0x14` | ponteiro | Buffer B; realocado com tamanho `capacidade * 4` bytes (inferência: valores de 32 bits) |
| `+0x18` | `int` | Capacidade atual do buffer, em número de elementos |
| `+0x1c` | `int` | Quantidade já usada/ocupada, em número de elementos |

## Passo a passo
1. Verifica se a capacidade atual (`+0x18`) é insuficiente para acomodar a quantidade já usada (`+0x1c`) mais `param_2`.
2. Se for insuficiente:
   - Calcula nova capacidade: `capacidade_antiga + 0x20 + param_2`.
   - Atualiza `+0x18` com a nova capacidade.
   - Realoca o buffer em `+0x10` para `nova_capacidade * 2` bytes, usando `FUN_100d262a`.
   - Realoca o buffer em `+0x14` para `nova_capacidade * 4` bytes, usando `FUN_100d262a`.
3. Retorna sem verificar explicitamente falha de alocação (inferência).

## Chamadas importantes
- `FUN_100d262a`: alocador/reallocador com rastreamento de origem, chamado com:
  - primeiro argumento `0`;
  - ponteiro antigo do buffer;
  - novo tamanho em bytes;
  - string de arquivo-fonte `F:\dev\fmodsrc372win\ogg_vorbis...`;
  - linha `0xd9` para o primeiro buffer e `0xda` para o segundo.

## Globais/strings relevantes
- `s_F__dev_fmodsrc372win_ogg_vorbis__1012386c`: caminho/fonte de debug associado ao alocador (inferência: código FMOD/Ogg Vorbis).

## Pseudocódigo limpo
```c
void EnsureDecodeBufferCapacity(void *state, int additionalCount)
{
    int used = *(int *)((char *)state + 0x1c);
    int capacity = *(int *)((char *)state + 0x18);

    if (capacity <= used + additionalCount) {
        int newCapacity = capacity + 0x20 + additionalCount;

        *(int *)((char *)state + 0x18) = newCapacity;

        void *buf16 = FUN_100d262a(
            0,
            *(void **)((char *)state + 0x10),
            newCapacity * 2,
            "F:\\dev\\fmodsrc372win\\ogg_vorbis...",
            0xd9
        );
        *(void **)((char *)state + 0x10) = buf16;

        void *buf32 = FUN_100d262a(
            0,
            *(void **)((char *)state + 0x14),
            newCapacity * 4,
            "F:\\dev\\fmodsrc372win\\ogg_vorbis...",
            0xda
        );
        *(void **)((char *)state + 0x14) = buf32;
    }
}
```