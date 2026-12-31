# Relatório de tradução — `FUN_100efb78`

## Nome provável

`ProcessarChunkDeFrame` / `DecodificarChunkParaEstado` *(inferência)*.  
A função parece validar e integrar um chunk/fonte (`param_2`) em um estado/destino (`param_1`), atualizando buffers de bytes e tabelas paralelas de entradas. Retorna `0` em sucesso e `-1` em falha de validação *(inferência)*.

## Assinatura

```c
undefined4 FUN_100efb78(int *param_1, int *param_2);
```

- `param_1`: ponteiro para estrutura de estado/destino.
- `param_2`: ponteiro para descritor de chunk/fonte.

## Parâmetros e campos usados

### `param_1` — estado/destino

| Índice | Offset (bytes) | Uso observado |
|---|---:|---|
| `[0]` | `0x00` | ponteiro base do buffer de bytes |
| `[2]` | `0x08` | tamanho/posição usada no buffer de bytes |
| `[3]` | `0x0C` | quantidade pendente a remover do início do buffer |
| `[4]` | `0x10` | ponteiro para tabela de entradas `ushort` |
| `[5]` | `0x14` | ponteiro para tabela paralela de valores `uint` |
| `[7]` | `0x1C` | total de entradas usadas na tabela |
| `[8]` | `0x20` | índice/posição atual de escrita na tabela |
| `[9]` | `0x24` | quantidade de entradas antigas a compactar/remover |
| `[0x52]` | `0x148` | flag int, definido para `1` quando `iVar8 != 0` |
| `[0x54]` | `0x150` | valor esperado, comparado com `iVar10` |
| `[0x55]` | `0x154` | último id processado; armazena `iVar11 + 1` |

### `param_2` — descritor de chunk/fonte

| Índice | Offset (bytes) | Uso observado |
|---|---:|---|
| `[0]` | `0x00` | ponteiro para dados do chunk (`iVar3`) |
| `[2]` | `0x08` | ponteiro/origem para cópia de bytes (`local_10`) |
| `[3]` | `0x0C` | tamanho a copiar (`local_c`) |

### Dados do chunk (`iVar3`)

| Offset | Uso |
|---:|---|
| `+0x1a` | byte `uVar12`: quantidade de bytes de tabela/segmentos |
| `+0x1b + k` | bytes da tabela, para `k = 0 .. uVar12-1` |

### Valores extraídos por helpers

| Variável | Helper | Uso |
|---|---|---|
| `iVar6` | `FUN_100ef69e` | deve ser `< 1` para sucesso |
| `iVar7` | `FUN_100ef6a9` | flag para processar skips `0xff` |
| `local_14` | `FUN_100ef6b8` | flag de marcação da primeira entrada |
| `iVar8` | `FUN_100ef6c7` | flag para marcar última entrada com bit 2 |
| `uVar9` | `FUN_100ef6d6` | valor associado à última entrada não `0xff` |
| `iVar10` | `FUN_100ef795` | comparado com `param_1[0x54]` |
| `iVar11` | `FUN_100ef7b6` | id do chunk; comparado com `param_1[0x55]` |

## Passo a passo

1. Salva referências originais: `piVar5 = param_1`, `piVar1 = param_2`.
2. Lê `local_10 = param_2[2]`, `iVar3 = *param_2`, `local_c = param_2[3]`.
3. Extrai campos do chunk via helpers.
4. Lê `iVar14 = param_1[9]`, `uVar12 = (uint)*(byte *)(iVar3 + 0x1a)`, `iVar4 = param_1[3]`.
5. Se `param_1[3] != 0`, compacta o buffer de bytes:
   - reduz `param_1[2]` em `iVar4`;
   - se restar tamanho, move os bytes restantes para o início do buffer;
   - zera `param_1[3]`.
6. Se `param_1[9] != 0`, compacta as tabelas removendo `iVar14` entradas antigas do início:
   - move entradas restantes para o início das tabelas `ushort` e `uint`;
   - reduz `param_1[7]` e `param_1[8]` em `iVar14`;
   - zera `param_1[9]`.
7. Valida:
   - exige `iVar10 == param_1[0x54]`;
   - exige `iVar6 < 1`.
   - Se falhar, retorna `-1`.
8. Reserva capacidade para `uVar12 + 1` entradas: `FUN_100efdfe(param_1, uVar12 + 1)`.
9. Lê `iVar14 = param_1[0x55]` (id anterior).
10. Se `iVar11 != iVar14` (novo id):
    - `iVar4 = param_1[8]`;
    - se `iVar4 < param_1[7]`, para cada entrada entre `iVar4` e `param_1[7]`, subtrai o byte baixo da entrada de `param_1[2]`; depois define `param_1[7] = iVar4`;
    - se id anterior `!= -1`, escreve marcador `0x400` na tabela no índice `iVar4`, incrementa `param_1[7]` e `param_1[8]`;
    - se `iVar7 != 0` e `uVar12 != 0`, consome bytes `0xff` iniciais em `iVar3 + 0x1b`, atualizando `local_10` e `local_c`, até encontrar byte `< 0xff` ou fim.
11. Se `local_c != 0`:
    - reserva capacidade no buffer: `FUN_100efdc4(param_1, local_c)`;
    - copia `local_c` bytes de `local_10` para `param_1[2] + *param_1`;
    - incrementa `param_1[2]` em `local_c`.
12. Para cada byte restante de `iVar3 + 0x1b` (do índice atual até `uVar12 - 1`):
    - escreve o byte como `ushort` na tabela;
    - inicializa o valor associado com `0xffffffff`;
    - se `local_14 != 0`, marca bit 0 do byte alto da entrada recém-escrita e zera `local_14`;
    - se o byte `!= 0xff`, registra seu índice em `iVar14`;
    - incrementa `param_1[7]`;
    - se o byte `!= 0xff`, atualiza `param_1[8] = param_1[7]`.
13. Se houve entrada não `0xff` (`iVar14 != -1`), armazena `uVar9` na tabela paralela no índice `iVar14`.
14. Se `iVar8 != 0`:
    - define `param_1[0x52] = 1`;
    - se `param_1[7] > 0`, marca bit 1 do byte alto da última entrada da tabela.
15. Define `param_1[0x55] = iVar11 + 1`.
16. Retorna `0`.

## Chamadas importantes

| Chamada | Papel inferido |
|---|---|
| `FUN_1009a1d0(dest, src, size)` | `memmove`/cópia com sobreposição para compactar buffer e tabelas |
| `FUN_100efdfe(param_1, uVar12 + 1)` | reserva/assegura capacidade para entradas |
| `FUN_100efdc4(param_1, local_c)` | reserva/assegura capacidade no buffer de bytes |
| `FUN_10099c40(dest, src, size)` | `memcpy` de bloco de bytes para o buffer |
| `FUN_100ef69e`, `FUN_100ef6a9`, `FUN_100ef6b8`, `FUN_100ef6c7`, `FUN_100ef6d6`, `FUN_100ef795`, `FUN_100ef7b6` | accessors do descritor `param_2` |

## Pseudocódigo limpo

```c
uint ProcessarChunkDeFrame(Estado *st, Chunk *ck)
{
    byte *dados = ck->dados;
    int origem = ck->origem;
    int tamanho = ck->tamanho;

    int status = ck_status(ck);          // FUN_100ef69e
    int flagSkip = ck_flagSkip(ck);       // FUN_100ef6a9
    int flagMarcaPrimeira = ck_flagMarca(ck); // FUN_100ef6b8
    int flagMarcaUltima = ck_flagUltima(ck);  // FUN_100ef6c7
    uint valorAssociado = ck_valor(ck);   // FUN_100ef6d6
    int tipo = ck_tipo(ck);              // FUN_100ef795
    int id = ck_id(ck);                  // FUN_100ef7b6

    uint qtd = (uint)dados[0x1a];

    // compacta buffer pendente
    if (st->pendenteBuffer != 0) {
        int n = st->pendenteBuffer;
        st->usadoBuffer -= n;
        if (st->usadoBuffer != 0)
            memmove(st->buffer, st->buffer + n, st->usadoBuffer);
        st->pendenteBuffer = 0;
    }

    // compacta tabelas pendentes
    if (st->pendenteTabela != 0) {
        int n = st->pendenteTabela;
        memmove(st->tabelaU16, st->tabelaU16 + n, (st->totalTabela - n) * 2);
        memmove(st->tabelaU32, st->tabelaU32 + n, (st->totalTabela - n) * 4);
        st->totalTabela -= n;
        st->indiceTabela -= n;
        st->pendenteTabela = 0;
    }

    if (tipo != st->tipoEsperado || status >= 1)
        return 0xFFFFFFFF;

    ReservarEntradas(st, qtd + 1);

    int idAnterior = st->ultimoId;

    if (id != idAnterior) {
        int idx = st->indiceTabela;

        if (idx < st->totalTabela) {
            for (int i = idx; i < st->totalTabela; i++)
                st->usadoBuffer -= st->tabelaU16[i] & 0xFF;
            st->totalTabela = idx;
        }

        if (idAnterior != -1) {
            st->tabelaU16[idx] = 0x400;
            st->totalTabela++;
            st->indiceTabela++;
        }

        if (flagSkip != 0 && qtd != 0) {
            int i = 0;
            while (i < (int)qtd) {
                uint salto = dados[0x1b + i];
                origem += salto;
                tamanho -= salto;
                i++;
                if (salto < 0xFF)
                    break;
            }
        }
    }

    if (tamanho != 0) {
        ReservarBuffer(st, tamanho);
        memcpy(st->buffer + st->usadoBuffer, (void *)origem, tamanho);
        st->usadoBuffer += tamanho;
    }

    int ultimoNaoFF = -1;
    int i = /* índice local após skips */ 0; // inferência: posição corrente em dados[0x1b]
    while (i < (int)qtd) {
        byte b = dados[0x1b + i];

        st->tabelaU16[st->totalTabela] = b;
        st->tabelaU32[st->totalTabela] = 0xFFFFFFFF;

        if (flagMarcaPrimeira != 0) {
            ((byte *)&st->tabelaU16[st->totalTabela])[1] |= 1;
            flagMarcaPrimeira = 0;
        }

        if (b != 0xFF)
            ultimoNaoFF = st->totalTabela;

        st->totalTabela++;

        i++;

        if (b != 0xFF)
            st->indiceTabela = st->totalTabela;
    }

    if (ultimoNaoFF != -1)
        st->tabelaU32[ultimoNaoFF] = valorAssociado;

    if (flagMarcaUltima != 0) {
        st->flag0x52 = 1;
        if (st->totalTabela > 0) {
            byte *p = (byte *)&st->tabelaU16[st->totalTabela - 1];
            p[1] |= 2;
        }
    }

    st->ultimoId = id + 1;
    return 0;
}
```