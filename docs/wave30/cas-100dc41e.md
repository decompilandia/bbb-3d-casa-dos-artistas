# Relatório de tradução — `FUN_100dc41e`

## Nome provável (inferência)

`ProcessarProximoBlocoDeStream` / `DecodificarChunkDeMidia` — função de máquina de estados que lê chunks de um stream de mídia, acumula dados em buffer de saída e atualiza posição/progresso.

## Assinatura provável

```c
int ProcessarProximoBlocoDeStream(
    void *obj,            // param_1: objeto/stream
    unsigned char *chunkBuf, // param_2: buffer de chunk opcional; se NULL usa buffer local
    int wantMore,         // param_3: se 0, não tenta buscar mais dados quando state > 1
    int allowReset        // param_4: se 0, não permite reset/reabertura em mudança de id
);
```

Retorno: `1` sucesso com chunk processado; `0` sem mais dados no momento; valores negativos são erros (`-3`, `-2`, `-0x81`, `-0x89`).

## Parâmetros

| Parâmetro | Uso observado |
|---|---|
| `param_1` | Ponteiro para estrutura principal do stream/decoder. |
| `param_2` | Buffer de chunk fornecido pelo chamador; pode ser `NULL`, caso em que a função usa `local_3c`. |
| `param_3` | Flag de continuação/busca: se `0` e `state > 1`, retorna `0` sem buscar mais. |
| `param_4` | Flag de permissão de reset: se `0` e houver mudança de id de chunk, retorna `-2`. |

## Campos da estrutura em `param_1` (offsets observados)

| Offset | Tipo provável | Uso |
|---|---|---|
| `+0x04` | `int` | Flag/modo: `0` indica caminho sem tabela de streams; `!=0` indica uso de tabela. |
| `+0x34` | `int` | Quantidade de entradas na tabela em `+0x40`. |
| `+0x40` | `int *` | Tabela de ids de stream/chunk. |
| `+0x44` | `uint *` | Tabela de entradas de 16 bytes (`4 uints`), usada para ajuste de posição. |
| `+0x48` | `void *` / handle | Passado para rotinas auxiliares de abertura/fechamento. |
| `+0x4c` | `void *` / handle | Passado para rotinas auxiliares de abertura/fechamento. |
| `+0x50` | `uint` | Parte baixa de posição 64-bit. |
| `+0x54` | `int` | Parte alta de posição 64-bit. |
| `+0x58` | `int` | Estado da máquina de estados (`4` = processamento ativo de chunks). |
| `+0x5c` | `int` | Id do chunk/stream atual. |
| `+0x60` | `int` | Índice atual na tabela `+0x44` / contador em modo sem tabela. |
| `+0x68` | `float` | Acumulador de quantidade processada/disponível. |
| `+0x64` (`100`) | `float` | Acumulador de tamanho em bits (`<< 3`). |
| `+0x70` | struct | Leitor de stream/chunks. |
| `+0x1d8` | struct | Buffer de saída. |
| `+0x248` | struct | Buffer temporário de chunk. |

## Passo a passo

1. Entra em loop infinito.
2. Se `state == 4`:
   - Lê chunks em loop interno.
   - Usa `param_2` se não for `NULL`, senão usa `local_3c`.
   - Chama `FUN_100efed1(reader, buf)` para obter próximo chunk.
   - Zera `param_2` após a primeira leitura.
   - Se retorno `-1`, retorna `-3`.
   - Se retorno `< 1`, sai do loop interno (sem mais dados agora).
   - Extrai `uVar6 = buf[0x10]` e `local_8 = buf[0x14]`.
   - Chama `FUN_100f165f(temp, buf)`; se não for `0`, tenta próximo chunk.
   - Verifica espaço no buffer de saída com `FUN_100f1425(out, 0)`; se não estiver pronto, retorna `-0x81`.
   - Anexa chunk temporário ao buffer de saída com `FUN_100f0ed1(out, temp)`.
   - Atualiza `+0x68` com quantidade disponível no buffer de saída.
   - Atualiza `+0x64` com `buf[4] << 3`.
   - Se `(uVar6 & local_8) != 0xFFFFFFFF` e `buf[0x0c] == 0`, atualiza posição 64-bit em `+0x50/+0x54`.
   - Retorna `1`.
3. Se `state > 1`:
   - Se `wantMore == 0`, retorna `0`.
   - Chama `FUN_100db063(obj, local_1c, -1, -1)`.
   - Se erro, retorna `-2`.
   - Atualiza `+0x64` com `local_18 << 3`.
   - Se `state == 4` e o id obtido de `local_1c` difere de `+0x5c`:
     - Se `allowReset == 0`, retorna `-2`.
     - Chama `FUN_100dbc15(obj)`.
     - Se `+0x04 == 0`, libera/fecha handles `+0x48` e `+0x4c`.
4. Se `state != 4`:
   - Se `state < 3`:
     - Se `+0x04 == 0`: chama `FUN_100daf3f(...)`; se erro retorna; incrementa `+0x60`.
     - Senão: obtém id, procura na tabela `+0x40`; se não encontrar retorna `-0x89`; define `+0x60` como índice; seleciona stream com `FUN_100efeb7`; define `state = 3`.
   - Chama `FUN_100dc3cc(obj)`.
5. Chama `FUN_100efb78(reader, local_1c)` e repete o loop.

## Chamadas importantes

| Chamada | Papel inferido |
|---|---|
| `FUN_100efed1` | Lê próximo chunk do leitor. |
| `FUN_100f165f` | Valida/copia chunk para buffer temporário. |
| `FUN_100f1425` | Consulta disponibilidade/estado do buffer de saída. |
| `FUN_100f0ed1` | Anexa chunk temporário ao buffer de saída. |
| `FUN_100ef795` | Obtém id do chunk/stream. |
| `FUN_100db063` | Lê/avança para próximo bloco quando `state > 1`. |
| `FUN_100dbc15` | Reset/reabertura do stream. |
| `FUN_100daf3f` | Abertura/preparação em modo sem tabela. |
| `FUN_100dc3cc` | Preparação do próximo estado/chunk. |
| `FUN_100efb78` | Leitura/avanço auxiliar do leitor. |
| `FUN_100efeb7` | Seleção de stream por id. |
| `FUN_100f00e7`, `FUN_100f0015` | Liberação/fechamento de handles. |

## Pseudocódigo limpo

```c
int ProcessarProximoBlocoDeStream(StreamObj *o, unsigned char *chunkBuf,
                                 int wantMore, int allowReset)
{
    unsigned char localChunk[32];
    unsigned char localHdr[4];
    int local18;
    uint posLow = 0, posHighAdj = 0;

    for (;;) {
        if (o->state == 4) {
            for (;;) {
                unsigned char *buf = chunkBuf ? chunkBuf : localChunk;
                int n = LerProximoChunk(&o->reader, buf);
                chunkBuf = NULL;

                if (n == -1) return -3;
                if (n < 1) break; // sem mais dados agora

                uint u6 = *(uint *)(buf + 0x10);
                uint u8 = *(uint *)(buf + 0x14);

                if (ValidarOuCopiarChunk(&o->temp, buf) != 0)
                    continue;

                if (BufferSaidaPronto(&o->out, 0) != 0)
                    return -0x81;

                AnexarChunk(&o->out, &o->temp);

                int avail = BufferSaidaDisponivel(&o->out, 0);
                o->acc68 += (float)avail;
                o->accBits += (float)((*(int *)(buf + 4)) << 3);

                if (((u6 & u8) != 0xFFFFFFFF) && (*(int *)(buf + 0x0c) == 0)) {
                    int idx = 0;

                    if (o->field4 != 0) {
                        idx = o->index;
                        if (idx > 0) {
                            uint *e = (uint *)(o->table44 + idx * 16);
                            uint e0 = e[0];
                            int borrow = (u6 < e0);
                            u6 -= e0;
                            u8 = (u8 - e[1]) - borrow;
                        }
                    }

                    if ((int)u8 < 0) {
                        u6 = 0;
                        u8 = 0;
                    }

                    uint outAvail = BufferSaidaDisponivel(&o->out, 0);
                    uint newLow = u6 - outAvail;
                    int newHigh = (int)u8 - ((int)outAvail >> 31)
                                 - (u6 < outAvail ? 1 : 0);

                    if (idx > 0) {
                        uint *p = (uint *)(o->table44 + 8);
                        for (int i = 0; i < idx; i++) {
                            int carry = (newLow + p[0] < newLow) ? 1 : 0; // CARRY4
                            newLow += p[0];
                            newHigh += p[1] + carry;
                            p += 4;
                        }
                    }

                    o->posLow = newLow;
                    o->posHigh = newHigh;
                }

                return 1;
            }
        }

        if (o->state > 1) {
            if (!wantMore) return 0;

            int r = LerOuAvancarBloco(o, localHdr, -1, -1);
            if (r < 0) return -2;

            o->accBits += (float)(local18 << 3);

            if (o->state == 4) {
                int id = ObterIdChunk(localHdr);
                if (id != o->currentId) {
                    if (!allowReset) return -2;
                    ResetarStream(o);
                    if (o->field4 == 0) {
                        FecharHandle(o->h48);
                        FecharHandle(o->h4c);
                    }
                }
            }
        }

        if (o->state != 4) {
            if (o->state < 3) {
                if (o->field4 == 0) {
                    int r = PrepararSemTabela(o, o->h48, o->h4c,
                                             &o->currentId, localHdr);
                    if (r != 0) return r;
                    o->index++;
                } else {
                    int id = ObterIdChunkAtual(); // inferência
                    int count = o->count40;
                    int idx = 0;
                    o->currentId = id;

                    if (count > 0) {
                        int *t = o->table40;
                        for (; idx < count; idx++, t++)
                            if (*t == id) break;
                    }

                    if (idx == count) return -0x89;
                    o->index = idx;
                    SelecionarStream(&o->reader, id);
                    o->state = 3;
                }
            }
            PrepararProximoEstado(o);
        }

        AvancarLeitor(&o->reader, localHdr);
    }
}
```

Observação: nomes de funções auxiliares e estruturas são inferências; offsets e fluxo seguem estritamente o código decompilado.