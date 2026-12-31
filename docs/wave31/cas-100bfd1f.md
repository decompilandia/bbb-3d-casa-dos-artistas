# Relatório de tradução — `FUN_100bfd1f`

## Nome provável (inferência)
`DecodificarBlocoComprimido` / `DecodeCompressedBlock` — rotina que consome um bitstream comprimido e preenche saídas `short`, atualizando preditores/estado.

## Assinatura inferida
```c
unsigned int DecodeCompressedBlock(void *estadoPrincipal, void **ponteiroSaidas);
```
- `param_1` (`estadoPrincipal`): estrutura principal do decodificador/objeto.
- `param_2` (`ponteiroSaidas`): ponteiro para array de ponteiros; cada entrada aponta para um `short` de saída.

## Retorno
- `1`: bloco processado com sucesso.
- `0`: não foi possível processar (condição inicial falsa ou falha de leitura/decodificação).

## Condição inicial
A decodificação só ocorre se for verdadeira ao menos uma das condições:
- `*(int *)(param_1 + 0xfc) == 0`
- `*(int *)(*(int *)(param_1 + 0x198) + 0x28) != 0`
- `FUN_100bff15(param_1) != 0`

Caso contrário, retorna `0`.

## Estruturas e offsets observados

### Estrutura principal (`param_1`)
| Offset | Uso inferido |
|---|---|
| `+0x18` | ponteiro para array/estrutura com pelo menos 2 `undefined4` do bitstream; salvo/restaurado em `local_34`/`local_30` |
| `+0xfc` | flag/condição de disponibilidade |
| `+0x128` | base de array de ponteiros/índices; acesso `*(param_1 + 0x128 + indice*4)` |
| `+0x140` | quantidade de elementos a decodificar |
| `+0x144` | array de índices usados para selecionar preditores/tabelas |
| `+0x178` | deslocamento de bits aplicado na saída (`local_1c`) |
| `+0x198` | ponteiro para estado de bitstream (`local_8`) |

### Estado de bitstream (`local_8 = *(param_1 + 0x198)`)
| Offset | Uso inferido |
|---|---|
| `+0x08` | flag de habilitação; se diferente de `0`, pula decodificação mas ainda decrementa `+0x28` |
| `+0x0c` | buffer de bits (`iVar8`/`param_1` reutilizado) |
| `+0x10` | quantidade de bits válidos no buffer (`iVar7`) |
| `+0x14` a `+0x24` | 5 inteiros de estado/preditores copiados para `local_48[5]` |
| `+0x28` | contador decrementado ao final |
| `+0x2c` | base para seleção de tabela de Huffman, indexada por valor obtido indiretamente |

### Tabela de Huffman (`iVar8`)
| Offset | Uso inferido |
|---|---|
| `+0x90` | tabela de 256 entradas com comprimentos de código |
| `+0x490` | tabela de 256 bytes com símbodos correspondentes |

### Globais
| Símbodo | Uso inferido |
|---|---|
| `DAT_10103280` | tabela de base/limite para conversão de bits extras, indexada por `uVar3 * 4` |
| `DAT_101032c0` | tabela de offset para conversão de bits extras, indexada por `uVar3 * 4` |

## Passo a passo

1. Salva `param_1` original em `iVar6`.
2. Obtém estado de bitstream em `local_8 = *(param_1 + 0x198)`.
3. Obtém deslocamento de saída em `local_1c = *(param_1 + 0x178)`.
4. Verifica condição inicial; se falsa, retorna `0`.
5. Se `*(char *)(local_8 + 0x08) == 0`, executa decodificação:
   - `local_14 = 0`.
   - `iVar1 = *(int *)(param_1 + 0x140)` (quantidade de elementos).
   - Copia duas palavras do bitstream de `*(param_1 + 0x18)` para `local_34`/`local_30`.
   - Copia buffer de bits e contador de `local_8 + 0x0c`/`+0x10`.
   - Copia 5 inteiros de `local_8 + 0x14` para `local_48`.
   - Se `iVar1 > 0`:
     - `local_c = param_2` (cursor de saída).
     - `local_10 = param_1 + 0x144` (cursor de índices).
     - Reutiliza `param_1` como buffer de bits.
     - Para cada elemento:
       - `local_20 = (short *)*local_c` (ponteiro de saída atual).
       - `local_18 = *local_10` (índice atual).
       - Seleciona tabela de Huffman indiretamente via `param_1 + 0x128`, `+0x14` e `local_8 + 0x2c`.
       - Se houver menos de 8 bits, chama `FUN_100bf30f` para recarregar; se falhar, retorna `0`.
       - Se ainda houver menos de 8 bits, chama `FUN_100bf40f` com parâmetro `1`.
       - Caso contrário, usa decodificação rápida por 8 bits:
         - extrai byte superior;
         - consulta comprimento em `tabela + 0x90`;
         - se comprimento for `0`, chama `FUN_100bf40f` com parâmetro `9`;
         - senão obtém símbodo em `tabela + 0x490` e consome bits.
       - Se o símbodo for diferente de `0`, trata-o como quantidade de bits extras:
         - recarrega bits se necessário via `FUN_100bf30f`;
         - lê bits extras;
         - aplica ajuste usando `DAT_10103280` e `DAT_101032c0`.
       - Obtém preditor anterior em `local_48[local_18 + 1]`.
       - Avança cursores de saída e índices.
       - Atualiza preditor: `local_48[local_18 + 1] += valorDecodificado`.
       - Escreve saída: `*local_20 = (short)((valorDecodificado + preditorAnterior) << local_1c)`.
   - Restaura as duas palavras do bitstream em `*(param_1_original + 0x18)`.
   - Restaura buffer de bits e contador em `local_8 + 0x0c`/`+0x10`.
   - Copia os 5 inteiros de `local_48` de volta para `local_8 + 0x14`.
6. Decrementa `*(int *)(local_8 + 0x28)`.
7. Retorna `1`.

Se qualquer recarga/decodificação falhar, desvia para retorno `0`.

## Chamadas importantes
- `FUN_100bff15(param_1)`: verificação inicial de disponibilidade/continuidade do fluxo (inferência).
- `FUN_100bf30f(&local_34, bitbuf, bitcount, n)`: recarrega bits do bitstream; retorna sucesso/falha (inferência).
- `FUN_100bf40f(&local_34, bitbuf, bitcount, tabela, maxBits)`: decodificação de símbodo Huffman com fallback, atualizando buffer/contador (inferência).

## Pseudocódigo limpo

```c
unsigned int DecodeCompressedBlock(void *s, void **outPtrs)
{
    void *bs = *(void **)((char *)s + 0x198);          // estado de bitstream
    int outShift = *(int *)((char *)s + 0x178);

    if (*(int *)((char *)s + 0xfc) == 0 ||
        *(int *)((char *)bs + 0x28) != 0 ||
        FUN_100bff15(s) != 0)
    {
        if (*(char *)((char *)bs + 0x08) == 0)
        {
            int count = *(int *)((char *)s + 0x140);
            unsigned int w0 = **(unsigned int **)((char *)s + 0x18);
            unsigned int w1 = (*(unsigned int **)((char *)s + 0x18))[1];

            unsigned int bitbuf = *(unsigned int *)((char *)bs + 0x0c);
            int bitcount = *(int *)((char *)bs + 0x10);

            int pred[5];
            for (int i = 0; i < 5; i++)
                pred[i] = *(int *)((char *)bs + 0x14 + i * 4);

            if (count > 0)
            {
                void **outCursor = outPtrs;
                int *idxCursor = (int *)((char *)s + 0x144);

                for (int i = 0; i < count; i++)
                {
                    short *out = (short *)*outCursor++;
                    int idx = *idxCursor++;

                    int *tableBase = *(int **)((char *)s + 0x128 + idx * 4);
                    void *huffTable = (void *)((char *)bs + 0x2c +
                        *(int *)((char *)tableBase + 0x14) * 4);

                    unsigned int symbol;

                    if (bitcount < 8)
                    {
                        if (!FUN_100bf30f(&w0, bitbuf, bitcount, 0))
                            return 0;

                        bitbuf = /* local_2c */ bitbuf;
                        bs = /* local_8 */ bs;
                        bitcount = /* local_28 */ bitcount;

                        if (bitcount < 8)
                        {
                            symbol = FUN_100bf40f(&w0, bitbuf, bitcount, huffTable, 1);
                            if ((int)symbol < 0)
                                return 0;

                            bitbuf = /* local_2c */ bitbuf;
                            bs = /* local_8 */ bs;
                            bitcount = /* local_28 */ bitcount;
                        }
                        else
                        {
                            goto fast_decode;
                        }
                    }
                    else
                    {
                    fast_decode:
                        unsigned int byte = (bitbuf >> (bitcount - 8)) & 0xff;
                        int codeLen = *(int *)((char *)huffTable + 0x90 + byte * 4);

                        if (codeLen == 0)
                        {
                            symbol = FUN_100bf40f(&w0, bitbuf, bitcount, huffTable, 9);
                            if ((int)symbol < 0)
                                return 0;

                            bitbuf = /* local_2c */ bitbuf;
                            bs = /* local_8 */ bs;
                            bitcount = /* local_28 */ bitcount;
                        }
                        else
                        {
                            symbol = *(unsigned char *)((char *)huffTable + 0x490 + byte);
                            bitcount -= codeLen;
                        }
                    }

                    if (symbol != 0)
                    {
                        if (bitcount < (int)symbol)
                        {
                            if (!FUN_100bf30f(&w0, bitbuf, bitcount, symbol))
                                return 0;

                            bitbuf = /* local_2c */ bitbuf;
                            bs = /* local_8 */ bs;
                            bitcount = /* local_28 */ bitcount;
                        }

                        bitcount -= symbol;
                        unsigned int extra = ((1u << symbol) - 1u) &
                            (bitbuf >> bitcount);

                        int base = *(int *)(&DAT_10103280 + symbol * 4);
                        int offset = *(int *)(&DAT_101032c0 + symbol * 4);

                        if ((int)extra < base)
                            extra += offset;

                        symbol = extra;
                    }

                    int previous = pred[idx + 1];
                    pred[idx + 1] = symbol + previous;
                    *out = (short)((symbol + previous) << outShift);
                }
            }

            **(unsigned int **)((char *)s + 0x18) = w0;
            (*(unsigned int **)((char *)s + 0x18))[1] = w1;

            *(unsigned int *)((char *)bs + 0x0c) = bitbuf;
            *(int *)((char *)bs + 0x10) = bitcount;

            for (int i = 0; i < 5; i++)
                *(int *)((char *)bs + 0x14 + i * 4) = pred[i];
        }

        *(int *)((char *)bs + 0x28) -= 1;
        return 1;
    }

    return 0;
}
```