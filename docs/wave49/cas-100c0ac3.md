# Relatório de decompilação — `FUN_100c0ac3`

## Nome provável (inferência)
`MixarCanaisEmBloco` / `PreencherBufferDeMixagem`: preenche parte de um buffer de saída a partir dos canais de um mixer/stream de áudio.

## Assinatura observada
```c
void FUN_100c0ac3(
    int *param_1,   // objeto mixer/stream (this)
    int *param_2,   // array de buffers fonte, um por canal
    int *param_3,   // índice do bloco atual (entrada/saída)
    undefined4 param_4, // não usado no corpo observado
    int param_5,    // buffer de saída
    int *param_6,   // cursor/posição atual na saída (entrada/saída)
    int param_7     // total de amostras a preencher
);
```

## Parâmetros
- `param_1`: ponteiro para o objeto principal do mixer/stream.
- `param_2`: ponteiro para array de ponteiros/buffers de entrada, com `obj->numCanais` elementos.
- `param_3`: ponteiro para o índice do bloco atual; é incrementado quando o bloco termina.
- `param_4`: parâmetro presente na assinatura, mas não referenciado no corpo decompilado.
- `param_5`: base do buffer de saída.
- `param_6`: ponteiro para a posição atual no buffer de saída, em amostras; é atualizado.
- `param_7`: quantidade total de amostras esperadas no buffer de saída.

## Passo a passo
1. Obtém o estado de stream em `obj + 0x1a0`.
2. Se o bloco atual já foi totalmente consumido (`obj->tamanhoBloco <= estado->consumido`):
   - Reinicia o processamento do bloco.
   - Para cada canal, de `0` até `obj->numCanais - 1`:
     - Chama um callback de conversão/preparação por canal.
     - A fonte do canal é `param_2[i] + estado->offsetCanal[i] * (*param_3) * 4`.
     - O estado do canal está em `obj + 0xc4 + i * 0x54`.
     - Passa também um slot do estado (`estado + 0xc + i * 4`) como argumento.
   - Zera `estado->consumido` (`+0x5c`).
3. Calcula quantas amostras ainda restam no bloco atual:
   - `restanteBloco = obj->tamanhoBloco - estado->consumido`.
4. Limita essa quantidade ao disponível no estado:
   - `uVar5 = min(restanteBloco, estado->disponivel)`.
5. Limita também ao espaço restante no buffer de saída:
   - `uVar5 = min(uVar5, param_7 - *param_6)`.
6. Chama o callback de mixagem em `obj->ops + 4`, passando:
   - objeto;
   - base `estado + 0xc`;
   - offset consumido;
   - `param_5 + *param_6 * 4`;
   - quantidade `uVar5`.
7. Atualiza:
   - `*param_6 += uVar5`;
   - `estado->disponivel -= uVar5`;
   - `estado->consumido += uVar5`.
8. Se o bloco foi totalmente consumido, incrementa `*param_3`.

## Globais / estruturas e offsets

### Objeto principal (`param_1`)
| Offset | Uso inferido |
|---|---|
| `+0x24` | número de canais |
| `+0xc4` | base do array de estados de canal, stride `0x54` |
| `+0x114` | tamanho do bloco em amostras |
| `+0x1a0` | ponteiro para estado de stream |
| `+0x1a4` | ponteiro para tabela de operações; `+4` é função de mixagem |

### Estado de stream (`iVar2 = *(obj + 0x1a0)`)
| Offset | Uso inferido |
|---|---|
| `+0x0c` | base de slots/arrays usados pelos callbacks e pela mixagem |
| `+0x34` | início de array de ponteiros de função de conversão por canal, stride 4 (inferência) |
| `+0x58` | início de array de multiplicadores/offsets por canal, stride 4 (inferência) |
| `+0x5c` | quantidade já consumida do bloco atual |
| `+0x60` | quantidade disponível para mixagem |
| `+0x64` | início alternativo do array de multiplicadores/offsets por canal, stride 4 (inferência) |

Observação: os acessos `iVar4 + 0x28` e `iVar4 + 0x58`, com `iVar4` avançando de 4 em 4, sugerem arrays paralelos dentro do estado, não campos de uma estrutura por canal.

### Estado de canal
| Base | Stride | Uso inferido |
|---|---|---|
| `obj + 0xc4` | `0x54` | estado individual de cada canal |

## Chamadas importantes
1. **Callback por canal** (inferência: conversão/preparação de buffer):
   ```c
   funcConversao[i](
       obj,
       estadoCanal_i,
       fonte_i + offsetCanal_i * blocoAtual * 4,
       estado + 0x0c + i * 4
   );
   ```
2. **Callback de mixagem** (inferência: copia/mixa para saída):
   ```c
   funcMixagem(
       obj,
       estado + 0x0c,
       estado->consumido,
       saida + cursor * 4,
       quantidade
   );
   ```

## Pseudocódigo limpo
```c
void MixarCanaisEmBloco(
    Mixer *obj,
    int **fontes,
    int *blocoAtual,
    void *naoUsado,
    int *saida,
    int *cursor,
    int totalSaida
) {
    StreamState *st = obj->stream; // obj + 0x1a0

    if (obj->tamanhoBloco <= st->consumido) { // obj + 0x114, st + 0x5c
        int *estadoCanal = (int *)((char *)obj + 0xc4);
        int **pFonte = fontes;
        int *slot = (int *)((char *)st + 0x0c);

        for (int i = 0; i < obj->numCanais; i++) { // obj + 0x24
            FuncConversao fn = (FuncConversao)slot[0x28 / 4 + i]; // inferência
            int offsetCanal = slot[0x58 / 4 + i]; // inferência
            int *fonteCanal = pFonte[i];

            fn(
                obj,
                estadoCanal,
                fonteCanal + offsetCanal * (*blocoAtual) * 4,
                slot + i
            );

            pFonte++;
            estadoCanal = (int *)((char *)estadoCanal + 0x54);
            slot++; // avança 4 bytes
        }

        st->consumido = 0; // st + 0x5c
    }

    uint restanteBloco = obj->tamanhoBloco - st->consumido;
    uint quantidade = (st->disponivel < restanteBloco)
                      ? st->disponivel
                      : restanteBloco; // st + 0x60

    uint restanteSaida = totalSaida - *cursor;
    if (restanteSaida < quantidade) {
        quantidade = restanteSaida;
    }

    FuncMixagem mix = (FuncMixagem)(((int **)obj->ops)[1]); // obj + 0x1a4, +4
    mix(
        obj,
        (int *)((char *)st + 0x0c),
        st->consumido,
        saida + *cursor * 4,
        quantidade
    );

    *cursor += quantidade;
    st->disponivel -= quantidade; // st + 0x60
    st->consumido += quantidade;  // st + 0x5c

    if (obj->tamanhoBloco <= st->consumido) {
        (*blocoAtual)++;
    }
}
```