# Relatório de tradução da função `FUN_100cbbe1`

## Nome provável (inferência)
Função de inicialização de stream/buffer de áudio (provavelmente `AudioStream_Create`, `OpenAudioStream` ou equivalente interno do mixer). Os indícios são: criação de stream via callback, alocação de 100 buffers de ~5 ms, registro de buffers e inicialização de estado de reprodução.

## Assinatura inferida
```c
uint Audio_InitOrOpenStream(int param_1, uint flags, int param_3);
```

- `param_1`: validado como `>= 1`; uso posterior não aparece explicitamente no trecho. Inferência: pode ser handle/índice de driver, taxa base ou parâmetro de validação; **não confirmado**.
- `flags`: bits de configuração:
  - `0x10`: amostra de 16 bits (inferência).
  - `0x20`: mono (inferência: `channels = 1` quando setado, senão `2`).
  - `0x40`: dobra o tamanho do chunk (inferência; significado exato não confirmado).
- `param_3`: usado como taxa de amostragem (`sampleRate`) e base para cálculo de buffers (inferência).

## Comportamento passo a passo

1. Se `param_1 < 1`, define `DAT_101337d8 = 0x0E` (código de erro) e retorna sem inicializar.
2. Monta uma estrutura de formato de áudio de 18 bytes:
   - `+0 = 1` (tag/formato).
   - `+2 = channels` (`1` se `flags & 0x20`, senão `2`).
   - `+4 = param_3` (inferência: taxa de amostragem).
   - `+8 = bytesPerSample * param_3` (inferência: bytes por segundo).
   - `+12 = bytesPerSample`.
   - `+14 = bits` (`16` se `flags & 0x10`, senão `8`).
   - `+16 = 0`.
3. Calcula `DAT_1011d240 = bytesPerSample`.
4. Chama função ponteiro `DAT_1010037c` para criar/abrir stream:
   - argumentos: `&DAT_10137b4c`, `*(PTR_DAT_1011b8c4 + 0x1520)`, `&format`, `&LAB_100cbb36`, `0`, `0x30000`.
5. Se o retorno for diferente de `0` (falha):
   - mapeia erro em `DAT_101337d8`:
     - retorno `4` → erro `4`;
     - retorno `0x20` → erro `6`;
     - outro → erro `8`.
   - retorna `PTR_DAT_1011b8c4` mascarado por `0xFFFFFF00`.
6. Se retorno for `0` (sucesso):
   - calcula `DAT_10138974 = (param_3 * 5) / 1000`.
   - dobra se `flags & 0x10`.
   - dobra novamente se `flags & 0x40`.
   - aloca `DAT_10138974 * 100` bytes com `FUN_100d25e1`.
   - inicializa 100 descritores de buffer em `DAT_10137b50`, cada um com:
     - ponteiro de dados;
     - tamanho `DAT_10138974`;
     - restante `DAT_10138974`;
     - índice `0..99`;
     - campos zerados;
     - ponteiro base do bloco alocado.
7. Registra/atualiza cada buffer chamando `DAT_10100368` e, em caso de falha, `DAT_10100364`. Se qualquer chamada falhar:
   - define `DAT_101337d8 = 8`;
   - vai para limpeza.
8. Zera `DAT_1013896c` e `DAT_10138970`.
9. Define `PTR_DAT_1011b8c4[0x1524] = 1`.
10. Chama `FUN_100cea48()`; se retornar `0`:
    - define `DAT_101337d8 = 0x0C`;
    - retorna `0`.
11. Chama `FUN_100ce97b(&LAB_100cba5b, 0, 2, 0)` e armazena em `PTR_DAT_1011b8c4[0x1528]`. Se for `0`:
    - define `DAT_101337d8 = 5`;
    - retorna `PTR_DAT_1011b8c4` mascarado.
12. Chama `DAT_10100378(DAT_10137b4c)` para iniciar stream:
    - se retornar `0`: retorna `1` (sucesso).
    - se falhar: define `DAT_101337d8 = 3`, limpa estado (`PTR_DAT_1011b8c4[0x1524] = 0`) e retorna ponteiro mascarado.

## Globais e estruturas

### Globais importantes
- `DAT_101337d8`: código de erro de áudio.
- `DAT_1011d240`: bytes por amostra.
- `DAT_10137b4c`: handle/objeto do stream.
- `PTR_DAT_1011b8c4`: ponteiro para contexto/módulo de áudio.
  - `+0x1520`: parâmetro passado na criação do stream (inferência: dispositivo/configuração).
  - `+0x1524`: flag de estado ativo.
  - `+0x1528`: handle/objeto criado por `FUN_100ce97b`.
- `DAT_10138974`: tamanho em bytes de cada chunk de buffer.
- `DAT_10138978`: base da memória alocada para os 100 chunks.
- `DAT_10137b50` até `DAT_10138964`: array de 100 descritores de chunk.
- `DAT_1013896c`, `DAT_10138970`: índices/contadores zerados na inicialização.
- `DAT_1013897c`: resultado de `FUN_100cea48`.

### Estrutura de formato (18 bytes, inferência)
| Offset | Campo | Tipo inferido |
|---:|---|---|
| `+0` | tag/formato | `uint16` = `1` |
| `+2` | canais | `uint16` |
| `+4` | taxa de amostragem | `int32` |
| `+8` | bytes por segundo | `int32` |
| `+12` | bytes por amostra | `uint16` |
| `+14` | bits por amostra | `uint16` |
| `+16` | reservado/zero | `uint16` |

### Descritor de chunk (36 bytes, inferência)
Base: `DAT_10137b50 + i * 36`.

| Offset | Campo | Descrição inferida |
|---:|---|---|
| `+0` | `currentData` | ponteiro atual de dados |
| `+4` | `size` | tamanho do chunk |
| `+8` | `remaining` | bytes restantes |
| `+12` | `index` | índice do chunk |
| `+16` | `flags/status` | zerado na inicialização |
| `+20` | campo não confirmado | zerado na inicialização |
| `+24` | campo não confirmado | não inicializado explicitamente |
| `+28` | campo não confirmado | não inicializado explicitamente |
| `+32` | `baseData` | base do bloco alocado |

## Chamadas importantes
- `DAT_1010037c`: criação/abertura do stream de áudio.
- `FUN_100d25e1`: alocador de memória para os buffers.
- `DAT_10100368`: registro de chunk no stream.
- `DAT_10100364`: atualização/registro alternativo de chunk, usado em fallback.
- `FUN_100cea48`: inicialização de recurso secundário; falha gera erro `0x0C`.
- `FUN_100ce97b`: criação de thread/timer/callback; argumentos incluem `&LAB_100cba5b`.
- `DAT_10100378`: inicia o stream.
- `LAB_100cbb36`: callback do stream (referenciado na criação).
- `LAB_100cba5b`: rotina associada à thread/timer (inferência).

## Pseudocódigo limpo

```c
uint Audio_InitOrOpenStream(int param_1, uint flags, int param_3)
{
    if (param_1 < 1) {
        g_audioError = 0x0E;
        return /* valor residual/não confiável; inferência */;
    }

    AudioFormat fmt;
    memset(&fmt, 0, sizeof(fmt));
    fmt.tag = 1;
    fmt.channels = (flags & 0x20) ? 1 : 2;
    fmt.sampleRate = param_3;
    fmt.bitsPerSample = (flags & 0x10) ? 16 : 8;
    fmt.bytesPerSample = (fmt.bitsPerSample * fmt.channels) / 8;
    fmt.bufferBytesPerSecond = fmt.bytesPerSample * param_3;

    g_bytesPerSample = fmt.bytesPerSample;

    int rc = CreateAudioStream(
        &g_streamHandle,
        g_context->field_0x1520,
        &fmt,
        StreamCallback,
        0,
        0x30000
    );

    if (rc != 0) {
        if (rc == 4)        g_audioError = 4;
        else if (rc == 0x20) g_audioError = 6;
        else                g_audioError = 8;
        return (uint)g_context & 0xFFFFFF00;
    }

    g_chunkSize = (param_3 * 5) / 1000;
    if (flags & 0x10) g_chunkSize <<= 1;
    if (flags & 0x40) g_chunkSize <<= 1;

    void *mem = Alloc(0, g_chunkSize * 100, "source", 0x3BA);
    g_bufferBase = mem;

    for (int i = 0; i < 100; i++) {
        g_chunks[i].currentData = mem;
        g_chunks[i].size = g_chunkSize;
        g_chunks[i].remaining = g_chunkSize;
        g_chunks[i].index = i;
        g_chunks[i].flags = 0;
        g_chunks[i].field_0x14 = 0;
        g_chunks[i].baseData = mem;
        mem = (char *)mem + g_chunkSize;
    }

    for (int i = 0; i < 99; i++) { // limite exato conforme código original
        if (RegisterChunk(g_streamHandle, &g_chunks[i], 0x20) != 0 ||
            UpdateChunk(g_streamHandle, &g_chunks[i], 0x20) != 0) {
            g_audioError = 8;
            goto cleanup;
        }
    }

    g_indexA = 0;
    g_indexB = 0;
    g_context->field_0x1524 = 1;

    g_resource = InitSecondaryResource();
    if (g_resource == 0) {
        g_audioError = 0x0C;
        return 0;
    }

    g_threadOrTimer = CreateThreadOrTimer(StreamThreadProc, 0, 2, 0);
    if (g_threadOrTimer == 0) {
        g_audioError = 5;
        return (uint)g_context & 0xFFFFFF00;
    }

    if (StartAudioStream(g_streamHandle) != 0) {
        g_audioError = 3;
        goto cleanup;
    }

    return 1;

cleanup:
    g_context->field_0x1524 = 0;
    return (uint)g_context & 0xFFFFFF00;
}
```

## Observações e incertezas
- O significado exato de `param_1` não é confirmado; ele só é validado, mas não usado no trecho.
- Os nomes de `DAT_1010037c`, `DAT_10100368`, `DAT_10100364` e `DAT_10100378` são inferidos como funções de API de áudio (possivelmente FMOD/Blitz3D).
- O significado preciso do bit `0x40` é inferido apenas como fator de dobra do chunk.
- O retorno em caminhos de erro usa `PTR_DAT_1011b8c4` mascarado por `0xFFFFFF00`; isso pode ser comportamento de compilador/API e não necessariamente um ponteiro lógico.
- Alguns campos do descritor de chunk não são inicializados no trecho e permanecem não confirmados.