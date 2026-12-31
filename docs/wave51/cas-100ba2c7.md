# Relatório de tradução — `FUN_100ba2c7`

## Nome provável
`ProcessChunk` / `ProcessarEDespacharChunkAtual` (**inferência**): processa o chunk atual do carregador, lê seus dados quando habilitado, despacha para callback ou processador padrão e finaliza/pula o chunk.

## Assinatura observada
```c
void FUN_100ba2c7(int param_1, undefined4 param_2, undefined4 param_3)
```

## Parâmetros
- `param_1`: ponteiro para o estado/contexto do carregador (**inferência**).
- `param_2`: contexto/objeto pai ou handle auxiliar repassado ao processador padrão (**inferência**).
- `param_3`: tamanho em bytes dos dados do chunk atual (**inferência**).

## Passo a passo
1. Inicializa `local_8 = 0`.
2. Se a flag no byte em `param_1 + 0x68` tiver bit `4` (`0x04`) e a tag atual em `param_1 + 0x11c` for diferente da constante `DAT_1010288c`, ativa o bit `8` (`0x08`) em `param_1 + 0x68`.
3. Obtém `pbVar1 = &tag` em `param_1 + 0x11c`.
4. Chama `FUN_100ba3cc(param_1, pbVar1)`, provavelmente para preparar/ler o cabeçalho do chunk (**inferência**).
5. Se a tag começar com letra maiúscula (bit `0x20` limpo, chunk crítico), `FUN_100b6173(param_1, pbVar1) != 3` e não houver callback em `param_1 + 0x21c`, reporta chunk crítico desconhecido via `FUN_100b8592`.
6. Se o byte em `param_1 + 0x6d` tiver bit `0x80`:
   - Preenche descritor local com `FUN_100a41f0(local_1c, pbVar1)`.
   - Aloca/lê buffer com `local_14 = FUN_100b1aa8(param_1, param_3)`.
   - Armazena `local_10 = param_3`.
   - Lê dados com `FUN_100b86f5(param_1, local_14, param_3)`.
   - Se existir callback em `param_1 + 0x21c`, chama-o com `(param_1, local_1c)`:
     - Se retornar `< 1`, e o chunk for crítico desconhecido, reporta erro e chama o processador padrão.
   - Se não existir callback, chama o processador padrão `FUN_100bdc6e(param_1, param_2, local_1c, 1)`.
   - Libera buffer com `FUN_100b1ade(param_1, local_14)`.
   - Define `param_3 = 0`.
7. Chama `FUN_100b8719(param_1, param_3)` para finalizar ou pular o chunk (**inferência**).

## Globais / estruturas / offsets
- `DAT_1010288c`: constante de 4 bytes comparada à tag atual (**inferência**: assinatura/identificador esperado).
- `s_unknown_critical_chunk_1011a308`: mensagem de erro para chunk crítico desconhecido.
- `param_1 + 0x68`: flags do carregador; bits observados `0x04` e `0x08`.
- `param_1 + 0x6d`: byte de flags; bit `0x80` controla se os dados do chunk são lidos/processados (**inferência**).
- `param_1 + 0x11c`: tag/id atual do chunk, 4 bytes.
- `param_1 + 0x21c`: ponteiro opcional para callback/custom handler.
- `local_1c[8]`: descritor local do chunk (**inferência**), preenchido a partir da tag.
- `local_14`: ponteiro para buffer de dados do chunk (**inferência**).
- `local_10`: tamanho dos dados do chunk (**inferência**).
- `local_8`: valor final usado para zerar `param_3` antes da finalização.

## Chamadas importantes
- `_memcmp`: compara a tag atual com `DAT_1010288c`.
- `FUN_100ba3cc`: preparação/leitura do cabeçalho do chunk (**inferência**).
- `FUN_100b6173`: classificador/validador de chunk; retorno `3` parece indicar caso conhecido/aceito (**inferência**).
- `FUN_100b8592`: reporta chunk crítico desconhecido.
- `FUN_100a41f0`: preenche descritor local a partir da tag (**inferência**).
- `FUN_100b1aa8`: aloca/obtém buffer de `param_3` bytes (**inferência**).
- `FUN_100b86f5`: lê `param_3` bytes para o buffer (**inferência**).
- Callback em `param_1 + 0x21c`: handler customizado do chunk.
- `FUN_100bdc6e`: processador padrão do chunk.
- `FUN_100b1ade`: libera buffer (**inferência**).
- `FUN_100b8719`: finaliza ou pula o chunk (**inferência**).

## Pseudocódigo limpo
```c
void ProcessChunk(void *loader, void *parentOrHandle, int chunkSize)
{
    int unused = 0;

    if ((loader->flags68 & 0x04) != 0 &&
        memcmp(loader->chunkTag, EXPECTED_TAG_OR_CONSTANT, 4) != 0) {
        loader->flags68 |= 0x08;
    }

    byte *tag = loader->chunkTag;
    PrepareChunkHeader(loader, tag);

    if (((tag[0] & 0x20) == 0) &&
        (ClassifyChunk(loader, tag) != 3) &&
        (loader->customHandler == NULL)) {
        ReportUnknownCriticalChunk(loader, "unknown critical chunk");
    }

    if ((loader->flags6d & 0x80) == 0) {
        goto finalize;
    }

    ChunkDescriptor desc;
    FillChunkDescriptor(&desc, tag);

    void *buffer = AllocateOrReadChunk(loader, chunkSize);
    desc.size = chunkSize;
    ReadChunkData(loader, buffer, chunkSize);

    if (loader->customHandler != NULL) {
        int result = loader->customHandler(loader, &desc);
        if (result < 1) {
            if (((tag[0] & 0x20) == 0) &&
                (ClassifyChunk(loader, tag) != 3)) {
                ReportUnknownCriticalChunk(loader, "unknown critical chunk");
            }
            ProcessChunkDefault(loader, parentOrHandle, &desc, 1);
        }
    } else {
        ProcessChunkDefault(loader, parentOrHandle, &desc, 1);
    }

    FreeChunkBuffer(loader, buffer);
    chunkSize = 0;

finalize:
    FinalizeOrSkipChunk(loader, chunkSize);
}
```