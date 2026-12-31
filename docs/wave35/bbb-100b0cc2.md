# FUN_100b0cc2 — provável `vorbis_mapping_unpack` (inferência)

## Assinatura inferida

```c
int *FUN_100b0cc2(vorbis_info *vi, oggpack_buffer *opb)
```

- `param_1` (`vi`): ponteiro para estrutura de informações do Vorbis (inferência).
- `param_2` (`opb`): leitor de bits do fluxo Ogg (inferência).
- Retorno: ponteiro para estrutura de mapeamento alocada, ou `NULL` em caso de erro/validação falha.

## Passo a passo

1. Aloca uma estrutura de `0xC88` bytes e zera com `memset`.
2. Obtém `codec_setup = *(vi + 0x1c)`.
3. Lê 1 bit para definir o número de submapas:
   - `0` → `submaps = 1`;
   - `1` → lê 4 bits e define `submaps = valor + 1`.
4. Lê 1 bit; se for `1`, lê 8 bits e define `coupling_count = valor + 1`.
   - Para cada passo de acoplamento, lê dois índices de canal usando `ilog(channels)` bits.
   - Armazena magnitude e ângulo em arrays separados.
   - Valida: índices não negativos, diferentes entre si e menores que `channels`.
5. Lê 2 bits; o valor deve ser `0`, caso contrário erro.
6. Se `submaps > 1` e `channels > 0`, para cada canal lê 4 bits em `mux[canal]` e valida `< submaps`.
7. Para cada submapa:
   - lê 8 bits descartados (reservado);
   - lê 8 bits para número de floor e valida `< codec_setup->floor_count`;
   - lê 8 bits para número de residue e valida `< codec_setup->residue_count`.
8. Em qualquer falha, libera a estrutura e retorna `NULL`.

## Globais/estruturas (offsets)

### Estrutura alocada (`_Dst`, tamanho `0xC88`)

| Offset (bytes) | Índice int | Campo inferido |
|---|---:|---|
| `+0x000` | `0` | `submaps` |
| `+0x004` | `1` | `mux[]` por canal |
| `+0x404` | `0x101` | `floor[]` por submapa |
| `+0x444` | `0x111` | `residue[]` por submapa |
| `+0x484` | `0x121` | `coupling_count` |
| `+0x488` | `0x122` | `coupling_mag[]` |
| `+0x888` | `0x222` | `coupling_ang[]` |

### `vi` (`param_1`)

| Offset (bytes) | Campo inferido |
|---|---|
| `+0x04` | `channels` |
| `+0x1c` | `codec_setup` |

### `codec_setup` (`*(vi + 0x1c)`)

| Offset (bytes) | Campo inferido |
|---|---|
| `+0x10` | quantidade de floors |
| `+0x14` | quantidade de residues |

## Chamadas importantes

- `FUN_10091c33(0, 0xc88, ...)` — alocação da estrutura de mapeamento.
- `_memset(..., 0, 0xc88)` — inicialização.
- `FUN_100af39e(bitreader, n)` — leitura de `n` bits do fluxo.
- `FUN_100b0e63(channels)` — cálculo de bits para índice de canal (`ilog`, inferência).
- `FUN_100b0c98(ptr)` — liberação em caminho de erro.

## Pseudocódigo limpo

```c
mapping *unpack_mapping(vorbis_info *vi, oggpack_buffer *opb)
{
    codec_setup *ci = vi->codec_setup;          // vi + 0x1c
    mapping *m = calloc(1, 0xC88);

    /* número de submapas */
    if (read_bits(opb, 1) == 0)
        m->submaps = 1;
    else
        m->submaps = read_bits(opb, 4) + 1;

    /* passos de acoplamento opcionais */
    if (read_bits(opb, 1) != 0) {
        m->coupling_count = read_bits(opb, 8) + 1;   // +0x484

        for (i = 0; i < m->coupling_count; i++) {
            int mag = read_bits(opb, ilog(vi->channels));
            int ang = read_bits(opb, ilog(vi->channels));

            m->coupling_mag[i] = mag;                // +0x488
            m->coupling_ang[i] = ang;                // +0x888

            if (mag < 0 || ang < 0 || mag == ang ||
                mag >= vi->channels || ang >= vi->channels)
                goto error;
        }
    }

    /* campo reservado de 2 bits */
    if (read_bits(opb, 2) != 0)
        goto error;

    /* atribuição de submapa por canal */
    if (m->submaps > 1 && vi->channels > 0) {
        for (i = 0; i < vi->channels; i++) {
            m->mux[i] = read_bits(opb, 4);          // +0x004

            if (m->mux[i] >= m->submaps)
                goto error;
        }
    }

    /* floors e residues por submapa */
    if (m->submaps > 0) {
        for (i = 0; i < m->submaps; i++) {
            read_bits(opb, 8);                      // reservado

            int floor = read_bits(opb, 8);
            m->floor[i] = floor;                    // +0x404
            if (floor >= ci->floor_count)           // ci + 0x10
                goto error;

            int residue = read_bits(opb, 8);
            m->residue[i] = residue;                // +0x444
            if (residue >= ci->residue_count)       // ci + 0x14
                goto error;
        }
    }

    return m;

error:
    free_mapping(m);
    return NULL;
}
```