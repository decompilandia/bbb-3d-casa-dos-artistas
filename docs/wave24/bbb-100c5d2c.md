# Relatório de tradução — `FUN_100c5d2c`

## Nome provável
`Mixar/PreencherBufferDeAudio` (inferência). A função parece processar canais de áudio, decodificar/misturar amostras em blocos e avançar o índice de frame do contexto.

## Parâmetros
- `param_1`: ponteiro para o contexto/dispositivo de áudio (inferência).
- `param_2`: ponteiro para array de ponteiros de buffers de saída, um por canal (inferência).

## Retorno
- `0` se a atualização do driver falhar.
- `4` se não houver mais frames após o incremento.
- `3` se ainda houver frames restantes (inferência, a partir de `4 - (proximo < total)`).

## Passo a passo
1. Obtém a base de estado em `param_1 + 0x188` e calcula o último índice de frame: `local_8c = param_1[0x11c] - 1`.
2. Executa um laço de espera/preparação enquanto o buffer não estiver pronto; chama o método do driver em `param_1 + 0x190`. Se retornar `0`, aborta com `0`.
3. Para cada canal (`0 .. param_1[0x24]-1`):
   - Lê o descritor do canal em `param_1 + 0xc4 + i*0x54`.
   - Se `canal + 0x30` estiver ativo:
     - Define quantos blocos processar neste frame: bloco normal ou resto no último frame.
     - Obtém ponteiro para blocos de amostras via `param_1 + 4`, vtable `+0x20`.
     - Lê parâmetros `ushort` em `canal + 0x4c`.
     - Obtém callback por canal em tabela `param_1 + 0x19c`, offset `4 + i*4`.
     - Para cada bloco:
       - Obtém ponteiros atual, anterior e próximo, com tratamento de borda no primeiro/último bloco.
       - Para cada amostra do bloco:
         - Decodifica uma amostra com `FUN_100c23e7`.
         - Se não for a última amostra do bloco, pre-carrega valores seguintes.
         - Calcula deltas de interpolação/filtro se os campos correspondentes do estado forem não-zero e o delta ainda for zero, com clamp por potência de dois.
         - Chama o callback do canal com a amostra decodificada e o ponteiro de saída.
         - Avança ponteiros de amostra em `0x40` shorts e saída em `canal + 0x24`.
     - Avança o ponteiro de saída por bloco.
4. Incrementa `param_1 + 0x88`.
5. Retorna `4` ou `3` conforme ainda existam frames restantes.

## Globais/estruturas (offsets observados)
### Contexto `param_1`
- `+0x04`: objeto com vtable; método `+0x20` obtém/bloqueia buffer de áudio (inferência).
- `+0x24`: quantidade de canais.
- `+0x7c`, `+0x80`, `+0x84`: posições/tamanhos usados na condição de prontidão do buffer (inferência).
- `+0x88`: índice de frame atual.
- `+0xc4`: base do array de descritores de canal.
- `+0x11c`: quantidade total de frames.
- `+0x16c`: flag usado na condição de prontidão (inferência).
- `+0x188`: base de estado dos canais.
- `+0x190` (`400` decimal): objeto driver; vtable[0] atualiza estado (inferência).
- `+0x19c`: tabela de callbacks por canal.

### Descritor de canal (`param_1 + 0xc4 + i*0x54`)
- `+0x0c`: tamanho de bloco para lock de buffer.
- `+0x1c`: quantidade de amostras por bloco de processamento (`loop count + 1`).
- `+0x20`: quantidade restante de amostras no último frame.
- `+0x24`: stride de saída em bytes.
- `+0x30`: flag de canal ativo.
- `+0x4c`: ponteiro para parâmetros `ushort`.

### Estado por canal (`param_1 + 0x188 + 0x70 + i*0x18`)
- `+0x04`: limite/clamp do delta `local_10a`.
- `+0x08`: limite/clamp do delta `local_fc`.
- `+0x0c`: limite/clamp do delta `local_ec`.
- `+0x10`: limite/clamp do delta `local_fa`.
- `+0x14`: limite/clamp do delta `local_108`.

### Parâmetros `ushort` do canal (`canal + 0x4c`)
- `[0]`: `local_10`
- `[1]`: `local_28`
- `[2]`: `local_38`
- `[8]`: `local_20`
- `[9]`: `local_18`
- `[0x10]`: `local_40`

### Estrutura local de amostra (`local_10c`)
- `local_10c[2]`, `local_10a`, `local_108`, `local_fc`, `local_fa`, `local_ec`: campos usados como deltas/amostra decodificada (inferência).

## Chamadas importantes
- Driver: `(*(code *)**(param_1 + 0x190))(param_1)` — atualização/preparação do buffer (inferência).
- Buffer: `(*(code **)(*(param_1 + 4) + 0x20))(param_1, ..., offset, tamanho, 0)` — obtenção/bloqueio de buffer (inferência).
- `FUN_100c23e7(local_34, local_10c, 1)` — decodificação/leitura de amostra (inferência).
- Callback por canal: `(*local_88)(param_1, canal, local_10c, saida, offset)` — processamento/mixagem da amostra (inferência).

## Pseudocódigo limpo
```c
int MixarPreencherBufferAudio(int *ctx, int **saidas) {
    void *estadoBase = *(void **)(ctx + 0x188);
    uint ultimoFrame = ctx[0x11c] - 1;

    // espera/prepara buffer
    while (ctx[0x84] >= ctx[0x7c] &&
           driverAtivo(ctx + 0x190) &&
           !(ctx[0x7c] == ctx[0x84] &&
             ((ctx[0x16c] == 0) ? 1 : 0) + ctx[0x88] < (uint)ctx[0x80])) {
        if (chamarDriver(ctx) == 0) return 0;
    }

    void *canal = (void *)ctx[0xc4];
    int *estadoCanal = (int *)((char *)estadoBase + 0x70);
    undefined4 **tabelaCb = (undefined4 **)(ctx + 0x19c);

    for (int i = 0; i < ctx[0x24]; i++, canal += 0x54, estadoCanal += 0x18 / sizeof(int), saidas++) {
        if (!((char *)canal)[0x30]) continue;

        uint frame = ctx[0x88];
        uint bloco = ((uint *)canal)[3];          // +0x0c
        uint qtdBlocos;
        int ultimo = 0;

        if (frame < ultimoFrame) {
            qtdBlocos = bloco;
        } else {
            qtdBlocos = ((uint *)canal)[8] % bloco; // +0x20
            if (qtdBlocos == 0) qtdBlocos = bloco;
            ultimo = 1;
        }

        uint tamanhoLock = ultimo ? qtdBlocos : bloco * 2;
        void **blocos = lockBuffer(ctx, ((undefined4 *)estadoBase)[i + 0x48 / 4],
                                   frame == 0 ? 0 : (frame - 1) * bloco,
                                   tamanhoLock + bloco, 0);
        if (frame != 0) blocos = (void **)((char *)blocos + bloco * 4);

        ushort *params = *(ushort **)((char *)canal + 0x4c);
        code *cb = (code *)tabelaCb[1 + i]; // inferência: +4 bytes por canal

        char *saida = (char *)*saidas;
        for (uint j = 0; j < qtdBlocos; j++) {
            short *atual = (short *)blocos[j];
            short *anterior = atual;
            short *proximo = atual;

            if (frame != 0 || j != 0) anterior = (short *)blocos[j - 1];
            if (!ultimo || j != qtdBlocos - 1) proximo = (short *)blocos[j + 1];

            short vAnterior0 = anterior[0];
            short vAtual0 = atual[0];
            short vProximo0 = proximo[0];

            uint amostrasPorBloco = ((uint *)canal)[7] - 1; // +0x1c
            short *pAnterior = anterior + 0x40;
            short *pAtual = atual + 0x40;
            short *pProximo = proximo + 0x40;

            short d1 = vAnterior0, d2 = vProximo0, d3 = vAtual0;
            uint k = 0;
            do {
                short amostraDecodificada[?];
                FUN_100c23e7(atual, amostraDecodificada, 1);

                short futuroAtual = vAtual0;
                short futuroSaida = vProximo0;
                short futuroAnterior = vAnterior0;

                if (k < amostrasPorBloco) {
                    futuroAnterior = *pAnterior;
                    futuroAtual = atual[0x40];
                    futuroSaida = *pProximo;
                }

                // deltas de interpolação, calculados apenas se campo != 0 e delta == 0
                if (estadoCanal[1] != 0 && amostraDecodificada.campo1 == 0) { ... clamp ... }
                if (estadoCanal[2] != 0 && amostraDecodificada.campo2 == 0) { ... clamp ... }
                if (estadoCanal[3] != 0 && amostraDecodificada.campo3 == 0) { ... clamp ... }
                if (estadoCanal[4] != 0 && amostraDecodificada.campo4 == 0) { ... clamp ... }
                if (estadoCanal[5] != 0 && amostraDecodificada.campo5 == 0) { ... clamp ... }

                cb(ctx, canal, amostraDecodificada, saida, offsetSaida);

                // avança janela deslizante
                vAnterior0 = d1; d1 = futuroAnterior;
                vAtual0 = d3; d3 = futuroAtual;
                vProximo0 = d2; d2 = futuroSaida;

                atual += 0x40;
                pAnterior += 0x40;
                pProximo += 0x40;
                offsetSaida += ((uint *)canal)[9]; // +0x24
                k++;
            } while (k <= amostrasPorBloco);

            saida += ((uint *)canal)[9] * 4;
        }
    }

    ctx[0x88]++;
    return 4 - (ctx[0x88] < (uint)ctx[0x11c]);
}
```