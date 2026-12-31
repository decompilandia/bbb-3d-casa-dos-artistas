# Relatório de decompilação — `FUN_100cac6c`

## Nome provável
`FMUSIC_FreeSong` (inferência) — rotina de liberação/destruição de um módulo de música FMOD, conforme caminho de fonte `F:\dev\fmodsrc372win\src\fmusic...`.

## Assinatura provável
```c
int FMUSIC_FreeSong(FMUSIC_MODULE *song);
```
Retorno: `1` em sucesso, `0` se `song == NULL`.

## Parâmetros
- `param_1` / `song`: ponteiro para a estrutura do módulo/música. Se for `NULL`, a função registra erro e retorna `0`.

## Comportamento passo a passo
1. Salva o ponteiro original em `piVar3`.
2. Obtém um identificador de thread/contexto via `FUN_100ce919()`.
3. Se o contexto atual corresponder ao valor em `PTR_DAT_1011b8c4 + 0x1c`, zera o código de erro global `DAT_101337d8` (inferência).
4. Se `song == NULL`, define `DAT_101337d8 = 0xe` e retorna `0`.
5. Caso contrário, obtém novamente o contexto de thread.
6. Se o contexto atual corresponder ao valor em `PTR_DAT_1011b8c4 + 0x1c`, aguarda enquanto o byte em `PTR_DAT_1011b8c4[0x6d]` for diferente de zero, chamando `FUN_100d6c26(1)` a cada iteração (inferência: espera por mixer/lock).
7. Remove o nó da lista duplamente encadeada:
   - `song->next->prev = song->prev` (inferência de campos de lista);
   - `song->prev->next = song->next`;
   - torna o nó auto-referenciado: `prev = next = song`.
8. Chama `FUN_100cb181(song)` (inferência: parada/limpeza auxiliar do módulo).
9. Se `song[0x4f] != 0`, libera esse bloco.
10. Se `song[0x4e] != 0`:
    - percorre `song[0x57]` entradas;
    - para cada entrada não nula, se o byte em `entrada + 0x144` for não zero ou o tipo em `song[0xc]` for `6`, chama `FUN_100c6028(entrada)` (inferência: liberação/parada de canal associado);
    - libera o array `song[0x4e]`.
11. Se `song[0x50] != 0`, libera e zera.
12. Se `song[0x4d] != 0`:
    - percorre `song[0x55]` entradas;
    - para cada ponteiro em `song[0x4d] + 4 + i*8`, se não nulo, libera;
    - libera `song[0x4d]`.
13. Se o byte `song[0xc] == 5`, chama `FUN_100d38d6(song)` (inferência: limpeza específica de tipo 5).
14. Libera e zera, quando não nulos: `song[0x289]`, `song[0x187]`, `song[0x186]`, `song[0x185]`.
15. Percorre 256 ponteiros a partir de `song + 0x188`, liberando e zerando cada um.
16. Libera e zera `song[0x184]`.
17. Libera e zera `song[0x2cf]`.
18. Libera a própria estrutura `song`.
19. Retorna `1`.

## Globais e estruturas (offsets observados)

### Globais
- `PTR_DAT_1011b8c4`: ponteiro para estado global FMOD (inferência).
  - `+0x1c`: identificador de thread/contexto comparado com `FUN_100ce919()` (inferência).
  - `+0x6d`: byte de estado/lock; enquanto não zero, a função aguarda (inferência).
- `DAT_101337d8`: código de erro global (inferência); recebe `0` ou `0xe`.

### Estrutura apontada por `song` (índices de `int`, offset = índice × 4)
- `+0x00` (`song[0]`): ponteiro de lista, provavelmente `next` (inferência).
- `+0x04` (`song[1]`): ponteiro de lista, provavelmente `prev` (inferência).
- `+0x30` (`song[0xc]`, lido como byte): tipo/formato do módulo; valores observados `5` e `6` (inferência).
- `+0x134` (`song[0x4d]`): ponteiro para estrutura/array de padrões/blocos (inferência); quantidade em `+0x154`.
- `+0x138` (`song[0x4e]`): ponteiro para array de canais/entradas (inferência); quantidade em `+0x15c`.
- `+0x13c` (`song[0x4f]`): ponteiro para bloco auxiliar liberado (inferência).
- `+0x140` (`song[0x50]`): ponteiro liberado e zerado (inferência).
- `+0x154` (`song[0x55]`): quantidade de entradas associadas a `song[0x4d]`.
- `+0x15c` (`song[0x57]`): quantidade de entradas associadas a `song[0x4e]`.
- `+0x610` (`song[0x184]`): ponteiro liberado e zerado (inferência).
- `+0x614` (`song[0x185]`): ponteiro liberado e zerado (inferência).
- `+0x618` (`song[0x186]`): ponteiro liberado e zerado (inferência).
- `+0x61c` (`song[0x187]`): ponteiro liberado e zerado (inferência).
- `+0x620` a `+0xa1c` (`song[0x188]` até `song[0x287]`): array de 256 ponteiros liberados e zerados (inferência).
- `+0xa24` (`song[0x289]`): ponteiro liberado e zerado (inferência).
- `+0xb3c` (`song[0x2cf]`): ponteiro liberado e zerado (inferência).

## Chamadas importantes
- `FUN_100ce919()`: obtém contexto/thread atual (inferência).
- `FUN_100d6c26(1)`: espera/yield enquanto estado global indica ocupado (inferência).
- `FUN_100cb181(song)`: limpeza/parada auxiliar do módulo (inferência).
- `FUN_100c6028(entrada)`: processa/libera canal associado quando condição de tipo/flag é atendida (inferência).
- `FUN_100d38d6(song)`: limpeza específica para tipo `5` (inferência).
- `FUN_100d2588(0, ptr, arquivo, linha)`: liberador de memória com informação de depuração (inferência).

## Pseudocódigo limpo
```c
int FMUSIC_FreeSong(FMUSIC_MODULE *song)
{
    FMUSIC_MODULE *original = song;
    int ctx = GetCurrentContext(); // inferência

    if (gFmodState->threadId == ctx) { // inferência
        gErrorCode = 0;
    }

    if (song == NULL) {
        gErrorCode = 0x0E;
        return 0;
    }

    ctx = GetCurrentContext(); // inferência
    if (gFmodState->threadId == ctx) { // inferência
        while (gFmodState->busyFlag != 0) { // inferência
            YieldOrSleep(1); // inferência
        }
    }

    // remove da lista duplamente encadeada
    song->next->prev = song->prev;
    song->prev->next = song->next;
    song->prev = song;
    song->next = song;

    FMUSIC_StopOrCleanup(song); // inferência: FUN_100cb181

    if (song->field_4f != 0) {
        FMOD_Free(0, song->field_4f, __FILE__, 0x318);
    }

    if (song->field_4e != 0) {
        for (int i = 0; i < song->count_57; i++) {
            void *entry = song->field_4e[i];
            if (entry != 0 &&
                (entry->flag_144 != 0 || song->type == 6)) { // inferência
                ProcessOrFreeChannel(entry); // inferência
            }
        }
        FMOD_Free(0, song->field_4e, __FILE__, 0x328);
    }

    if (song->field_50 != 0) {
        FMOD_Free(0, song->field_50, __FILE__, 0x331);
        song->field_50 = 0;
    }

    if (song->field_4d != 0) {
        for (int i = 0; i < song->count_55; i++) {
            void *ptr = *(void **)((char *)song->field_4d + 4 + i * 8);
            if (ptr != 0) {
                FMOD_Free(0, ptr, __FILE__, 0x33F);
            }
        }
        if (song->field_4d != 0) {
            FMOD_Free(0, song->field_4d, __FILE__, 0x345);
        }
    }

    if (song->type == 5) { // inferência
        Type5Cleanup(song); // inferência
    }

    if (song->field_289 != 0) {
        FMOD_Free(0, song->field_289, __FILE__, 0x355);
        song->field_289 = 0;
    }
    if (song->field_187 != 0) {
        FMOD_Free(0, song->field_187, __FILE__, 0x35E);
        song->field_187 = 0;
    }
    if (song->field_186 != 0) {
        FMOD_Free(0, song->field_186, __FILE__, 0x363);
        song->field_186 = 0;
    }
    if (song->field_185 != 0) {
        FMOD_Free(0, song->field_185, __FILE__, 0x368);
        song->field_185 = 0;
    }

    for (int i = 0; i < 256; i++) {
        if (song->array_188[i] != 0) {
            FMOD_Free(0, song->array_188[i], __FILE__, 0x36F);
            song->array_188[i] = 0;
        }
    }

    if (original->field_184 != 0) {
        FMOD_Free(0, original->field_184, __FILE__, 0x379);
        original->field_184 = 0;
    }
    if (original->field_2cf != 0) {
        FMOD_Free(0, original->field_2cf, __FILE__, 0x37F);
        original->field_2cf = 0;
    }

    FMOD_Free(0, original, __FILE__, 0x386);
    return 1;
}
```