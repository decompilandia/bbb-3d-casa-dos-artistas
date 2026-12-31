# Relatório de tradução — `FUN_100d5d5b`

## Nome provável (inferência)

`ParseHttpOrIcyStreamHeaders` / parser de cabeçalhos HTTP/SHOUTcast-Icecast para stream de rede do FMOD/BBB3D.

A função lê linhas de resposta HTTP, interpreta o status, processa cabeçalhos comuns (`Content-Length`, `Content-Type`) e metadados ICY/ICE, trata redirecionamentos e ajusta flags da estrutura de stream.

## Assinatura observada

```c
int FUN_100d5d5b(int *param_1, undefined4 param_2)
```

Parâmetros inferidos:

- `param_1`: ponteiro para estrutura/int array do stream de rede. Campos usados: `[0]`, `[3]`, `[4]`, `[10]`, `[11]`, `[12]`, `[13]` e byte em `+0x2a`.
- `param_2`: contexto auxiliar para metadados/saída de cabeçalhos (inferência), passado a rotinas de formatação/armazenamento.
- `unaff_ESI`: valor não formalizado no protótipo; usado como código de status HTTP (`200`, `301`, `302`, `303`, `305`, `307`). Inferência: status vindo do parser de linha de status ou registrador preservado pelo chamador.
- `unaff_EBX`: valor não formalizado; seu byte alto é retornado em `cVar7`. Inferência: flag inicial de sucesso/estado.

## Passo a passo

1. Chama `FUN_100a7530()` (inferência: inicialização/lock).
2. Se `DAT_1013aa4c != 0`, registra/libera estado anterior via `FUN_100d2588()` e zera `DAT_1013aa4c`.
3. Lê uma linha da fonte `*param_1` para buffer local de `0x2000` bytes (`local_2010`) usando `FUN_100ef1ed()`.
4. Se a leitura for bem-sucedida:
   - `DAT_1013aa4c = FUN_100d5a64()` (inferência: parse da linha de status/URL).
   - Valida com `FUN_100d5cb6()`; se falhar, retorna `0`.
   - Se status for `200`:
     - Define `cVar7 = 1`.
     - Entra em loop lendo linhas de cabeçalho.
     - Para cada linha reconhecida, processa o cabeçalho correspondente:
       - `Content-Length:`: converte valor e armazena em `param_1[11]`; se a parte baixa de `param_1[10]` for zero, seta bit `0x4`.
       - `Content-Type:`: verifica `application/ogg` ou `application/x-ogg`; se for OGG, ajusta bits altos de `param_1[10]` para `0x20000`; caso contrário segue sem marcar OGG.
       - `icy-metaint:`: armazena o valor em `param_1[3]` e `param_1[4]`.
       - Vários cabeçalhos ICY/ICE (`icy-br`, `icy-pub`, `icy-notice1`, `icy-notice2`, `icy-name`, `icy-genre`, `icy-url`, `icy-irc`, `icy-icq`, `icy-aim`, `ice-bitrate`, `ice-description`, `ice-public`, `ice-name`, `ice-genre`, `ice-url`, `ice-irc`, `ice-icq`, `ice-aim`, `ice-audio-info`): extrai valor com `FUN_100d5a27()` e repassa para `FUN_100d1c30()`/`FUN_100d9369()` (inferência: formatação/armazenamento de metadados).
     - Após processar um cabeçalho, se a parte baixa de `param_1[10]` for zero, seta bit `0x1` ou `0x2` conforme o ramo.
     - O loop termina quando `FUN_100ef1ed()` não retornar nova linha.
   - Se status for redirecionamento (`301`, `302`, `303`, `305`, `307`):
     - Lê linhas até encontrar `Location:`.
     - Se `param_1[12]` já existir, libera via `FUN_100d2588()`.
     - Duplica/parseia a nova URL em `param_1[12]` via `FUN_100d5a64()`.
     - Retorna `2`.
5. Após o processamento principal:
   - Usa `param_1[13]` como buffer/área associada (inferência).
   - Se seu tamanho for maior que `4`, verifica os últimos 4 bytes contra `DAT_10111cc8` usando `FUN_100d1d33()`; se iguais, seta bit `2` do byte em `param_1 + 0x2a`.
   - Se os 16 bits altos de `param_1[10]` forem zero, seta `0x10000`.
6. Retorna `cVar7`: `1` no caminho HTTP 200, `2` em redirecionamento, `0` em falha.

## Globais e estrutura (offsets observados)

- `DAT_1013aa4c`: ponteiro/estado global de erro ou contexto anterior; zerado após liberação.
- `DAT_10111cc8`: constante comparada aos últimos 4 bytes do buffer de `param_1[13]` (inferência: marcador de fim de cabeçalhos, possivelmente `\r\n\r\n`).
- Buffer local: `local_2010`, tamanho `0x2000` (8192), usado para leitura de linhas.
- `param_1[0]`: handle/fonte de leitura (inferência: socket/arquivo).
- `param_1[3]`, `param_1[4]`: metaintervalo ICY (`icy-metaint`).
- `param_1[10]`: flags de estado:
  - bits baixos: `0x1`, `0x2`, `0x4`.
  - bits altos: `0x10000`, `0x20000`.
- `param_1[11]`: valor de `Content-Length`.
- `param_1[12]`: URL de redirecionamento (`Location`).
- `param_1[13]`: buffer/área final associada ao corpo ou cabeçalhos (inferência).
- `(byte)param_1 + 0x2a`: byte de flags; bit `2` pode ser setado no pós-processamento.

## Chamadas importantes

- `FUN_100a7530()`: inicialização/lock (inferência).
- `FUN_100d2588()`: liberação/log de recurso (inferência).
- `FUN_100ef1ed()`: leitura de linha da fonte (inferência).
- `FUN_100d5a64()`: parse de status/URL (inferência).
- `FUN_100d5cb6()`: validação da resposta (inferência).
- `FUN_100d1d07()`: comparação de prefixo de cabeçalho, provavelmente `strnicmp`/`strncmp` (inferência).
- `FUN_100d5a27()`: extração do valor do cabeçalho (inferência).
- `FUN_100d1c30()`: rotina auxiliar de string/formatação, possivelmente `sprintf`/`strlen` conforme contexto (inferência).
- `FUN_100d9369()`: armazenamento/notificação de metadados (inferência).
- `FUN_100d1d33()`: comparação final de bytes, provavelmente `memcmp`/`strcmp` (inferência).

## Pseudocódigo limpo

```c
int ParseHttpOrIcyStreamHeaders(Stream *s, void *metaCtx)
{
    char line[0x2000];
    int successFlag = (char)((uint)ebx >> 24); // inferência: estado inicial

    InitOrLock();

    if (g_previousError != 0) {
        ReleaseOrLog(g_previousError);
        g_previousError = 0;
    }

    if (ReadLine(s->source, line, 0x1fff) != 0) {
        g_statusInfo = ParseStatusOrUrl(s, line); // inferência
        if (!ValidateResponse(s, line)) {
            return 0;
        }

        if (httpStatus == 200) {
            successFlag = 1;

            while (ReadLine(s->source, line, 0x1fff) != 0) {
                if (HeaderEquals(line, "Content-Length:", 14)) { // tamanho inferido do uso
                    s->contentLength = Atoi(HeaderValue(line));
                    if ((s->flags & 0xFFFF) == 0) {
                        s->flags |= 0x0004;
                    }
                } else if (HeaderEquals(line, "Content-Type:", 13)) {
                    char *value = HeaderValue(line);
                    if (StrCaseCmpN(value, "application/ogg", 15) == 0 ||
                        StrCaseCmpN(value, "application/x-ogg", 17) == 0) {
                        s->flags = (s->flags & 0xFFFF0000) | 0x00020000;
                    }
                    if ((s->flags & 0xFFFF) == 0) {
                        s->flags |= 0x0001;
                    }
                } else if (HeaderEquals(line, "icy-metaint:", 12)) {
                    int v = Atoi(HeaderValue(line));
                    s->metaInterval = v;
                    s->metaCounter = v;
                } else if (IsIcyOrIceHeader(line)) {
                    char *value = HeaderValue(line);
                    FormatOrStoreMetadata(metaCtx, value, headerName); // inferência
                    if ((s->flags & 0xFFFF) == 0) {
                        s->flags |= 0x0002;
                    }
                }

                // leitura/avanço auxiliar observado no código
                ConsumeOrLog(line);
            }
        } else if (httpStatus == 301 || httpStatus == 302 ||
                   httpStatus == 303 || httpStatus == 305 ||
                   httpStatus == 307) {
            while (1) {
                if (ReadLine(s->source, line, 0x1fff) == 0) {
                    return 0;
                }
                if (HeaderEquals(line, "Location:", 10)) {
                    break;
                }
                ConsumeOrLog(line);
            }

            if (s->redirectUrl != NULL) {
                Free(s->redirectUrl);
                s->redirectUrl = 0;
            }
            s->redirectUrl = ParseOrDupUrl(HeaderValue(line)); // inferência
            return 2;
        }
    }

    // pós-processamento
    if (s->tailBuffer != NULL) { // inferência para param_1[13]
        int len = StringLength(s->tailBuffer);
        if (len > 4) {
            char *tail = s->tailBuffer + len - 4;
            if (MemCmp(tail, END_MARKER, 4) == 0) { // DAT_10111cc8
                ((unsigned char *)s)[0x2a] |= 0x02;
            }
        }
    }

    if ((s->flags & 0xFFFF0000) == 0) {
        s->flags |= 0x00010000;
    }

    return successFlag;
}
```

Observação: os nomes de funções auxiliares, o significado exato de `param_2` e o conteúdo de `DAT_10111cc8` são inferências; os offsets e constantes acima correspondem ao código decompilado fornecido.