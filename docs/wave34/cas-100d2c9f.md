# Relatório de tradução — `FUN_100d2c9f`

## Nome provável (inferência)

`LerBlocoStreamAudio` / leitura de bloco de stream de áudio (ou fonte de samples), com suporte a múltiplos backends de leitura e conversão de endianness.

## Assinatura

```c
int FUN_100d2c9f(uint *destino, int bytesPorAmostra, int quantidade, uint *stream);
```

- `destino`: buffer de saída onde os bytes lidos serão gravados.
- `bytesPorAmostra`: tamanho da amostra em bytes; valores observados no código: `2` e `4`.
- `quantidade`: quantidade inicial de amostras; internamente vira bytes: `quantidade = bytesPorAmostra * quantidade`.
- `stream`: ponteiro para estrutura/descritor do stream.
- Retorno: quantidade de bytes efetivamente lidos; `-1` em erro ou ponteiros nulos.

## Passo a passo

1. Inicializa `bytesLidos = 0`.
2. Valida `stream` e `destino`; se algum for nulo, retorna `-1`.
3. Converte `quantidade` de amostras para bytes: `quantidade = bytesPorAmostra * quantidade`.
4. Lê o modo de operação em `stream[0] & 0x0F`.
5. Executa a leitura conforme o modo:
   - **Modo 0**: leitura direta via `FUN_1009cac9(destino, 1, quantidade, stream[1])`.
   - **Modo 1**: cópia de memória a partir de `stream[2] + stream[3]`, limitada por `stream[5]`; atualiza `stream[3]`.
   - **Modo 2**: chama callback global `DAT_1013a878(destino, quantidade, stream[4])`; atualiza `stream[3]`.
   - **Modo 3**: leitura bufferizada em blocos de `0x800` bytes, usando `stream[2]` como buffer intermediário, `stream[6]` como offset no buffer e `stream[7]` como flag de recarga.
6. Para modos 0 e 3, atualiza `stream[3] += bytesLidos`.
7. Se `bytesPorAmostra == 2`, percorre as amostras de 16 bits e, se `stream[0] & 0x10` estiver ativo, troca a ordem dos bytes.
8. Se `bytesPorAmostra == 4`, percorre as amostras de 32 bits e, se `stream[0] & 0x10` estiver ativo, troca a ordem dos bytes.
9. Define `stream[11] = 1` se `bytesLidos < 0`, senão `0`.
10. Retorna `bytesLidos`.

## Globais e estrutura de `stream` (offsets)

Offsets são em unidades de `uint` (índice de array), conforme o código.

| Offset | Campo inferido | Uso |
|---|---|---|
| `stream[0]` | flags / modo | bits `0..3`: modo de leitura (`0..3`); bit `0x10`: troca de endianness |
| `stream[1]` | handle/fonte | passado para `FUN_1009cac9` como origem de leitura |
| `stream[2]` | buffer intermediário | base usada no modo 1 e modo 3 |
| `stream[3]` | posição atual / bytes consumidos | atualizada conforme leitura |
| `stream[4]` | contexto do callback | passado para `DAT_1013a878` no modo 2 |
| `stream[5]` | limite / tamanho total | usado para clamp no modo 1 e modo 3 |
| `stream[6]` | offset no buffer de `0x800` | usado no modo 3 |
| `stream[7]` | flag de recarga do buffer | usado no modo 3 |
| `stream[11]` | flag de erro | `1` se retorno negativo, senão `0` |

Global:

- `DAT_1013a878`: ponteiro de função global (inferência: callback de leitura/decompressão para modo 2).

Funções chamadas:

- `FUN_1009cac9`: inferência: leitura de arquivo/stream (`fread`-like).
- `FUN_10099c40`: inferência: cópia de memória (`memcpy`-like).

Constantes relevantes:

- `0x800` / `0x7FF`: tamanho de bloco de bufferização no modo 3.
- `0x10`: flag de troca de endianness.

## Pseudocódigo limpo

```c
int LerBlocoStreamAudio(uint *destino, int bytesPorAmostra, int quantidade, uint *stream)
{
    int bytesLidos = 0;
    int erro = 0;

    if (stream == NULL || destino == NULL)
        return -1;

    quantidade = bytesPorAmostra * quantidade;

    switch (stream[0] & 0x0F) {
        case 0:
            bytesLidos = FUN_1009cac9(destino, 1, quantidade, stream[1]);
            break;

        case 1: {
            uint pos = stream[3];
            if ((int)stream[5] <= (int)(pos + quantidade))
                quantidade = stream[5] - pos;

            FUN_10099c40(destino, stream[2] + pos, quantidade);
            stream[3] = pos + quantidade;
            bytesLidos = quantidade;
            break;
        }

        case 2:
            if (DAT_1013a878 != NULL) {
                bytesLidos = DAT_1013a878(destino, quantidade, stream[4]);
                stream[3] += quantidade;
            }
            break;

        case 3: {
            int restante = quantidade;

            if ((int)stream[5] <= (int)(stream[3] + restante))
                restante = stream[5] - stream[3];

            while (restante != 0) {
                int bloco = restante;

                if (restante > 0x7FF) {
                    if (stream[6] != 0) {
                        bloco = 0x800 - stream[6];
                        if (restante < bloco)
                            bloco = restante;
                    } else if (stream[7] == 0) {
                        bloco = 0x800;
                    } else {
                        bloco = FUN_1009cac9(destino + bytesLidos, 1,
                                             restante / 0x800 * 0x800, stream[1]);
                        if (bloco < 0) {
                            erro = 1;
                            bytesLidos = -1;
                            break;
                        }
                    }
                }

                if (bloco != 0) {
                    if (stream[7] != 0) {
                        int r = FUN_1009cac9(stream[2], 1, 0x800, stream[1]);
                        stream[7] = 0;
                        if (r < 0)
                            erro = 1;
                    }

                    if ((int)(0x800 - stream[6]) < bloco)
                        bloco = 0x800 - stream[6];

                    FUN_10099c40(destino + bytesLidos, stream[2] + stream[6], bloco);
                    stream[6] += bloco;

                    if (stream[6] > 0x7FF) {
                        stream[6] = 0;
                        stream[7] = 1;
                    }
                }

                if (erro) {
                    bytesLidos = -1;
                    break;
                }

                if (bloco == 0) {
                    bytesLidos = -1;
                    break;
                }

                bytesLidos += bloco;
                restante -= bloco;
            }
            break;
        }

        default:
            break;
    }

    if (bytesPorAmostra == 2) {
        int n = bytesLidos / 2;
        uint *p = destino;
        while (n-- > 0) {
            if (stream[0] & 0x10)
                *(ushort *)p = (ushort)(((ushort)*p >> 8) | ((ushort)*p << 8));
            p = (uint *)((char *)p + 2);
        }
    } else if (bytesPorAmostra == 4) {
        int n = bytesLidos / 4;
        uint *p = destino;
        while (n-- > 0) {
            if (stream[0] & 0x10) {
                uint v = *p;
                *p = ((v & 0xFF0000 | v >> 16) >> 8) |
                     ((v << 16 | v & 0xFF00) << 8);
            }
            p++;
        }
    }

    stream[11] = (bytesLidos < 0) ? 1 : 0;
    return bytesLidos;
}
```