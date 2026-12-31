# Relatório de decompilação — `FUN_100daa54`

## Nome provável
`Stream_ReadOrDecodeBlock` / leitor-decodificador de bloco de stream (inferência; o nome original não é recuperável do binário).

## Assinatura observada
```c
undefined4 __thiscall FUN_100daa54(
    int param_1,   // this / objeto atual
    int param_2,   // objeto contendo o stream
    int param_3,   // base do buffer de trabalho/entrada
    undefined4 param_4, // não usado no trecho analisado (inferência)
    void *param_5, // buffer de saída
    size_t *param_6 // tamanho de entrada/saída
);
```
Retorno: `1` em caso de processamento/leitura bem-sucedida ou preenchimento com zeros; `0` em caso de fim/erro/indisponibilidade.

## Parâmetros
- `param_1`: identificador/objeto atual; salvo em `local_c` e comparado com o resultado de `FUN_100c5008`.
- `param_2`: objeto contendo ponteiro para o stream em `+0x30`, além dos campos `+0x2e0` e `+0x2f0`.
- `param_3`: base do buffer onde são lidos cabeçalho e payload.
- `param_4`: não referenciado no código mostrado.
- `param_5`: buffer de saída preenchido por `FUN_100dd030` ou zerado por `memset`.
- `param_6`: ponteiro para `size_t`; entrada com tamanho esperado, saída com tamanho produzido.

## Estruturas e offsets relevantes

### Objeto `param_2`
- `+0x30`: ponteiro para objeto intermediário `A`.
- `+0x2e0`: campo de saída, preenchido a partir de tabela global.
- `+0x2f0`: inteiro; valor `-1` indica ausência de atualização de objeto.

### Objeto intermediário `A`
- `+0x164`: ponteiro para estado de stream `S`.

### Estado de stream `S` (`puVar1`, tratado como `uint *`)
- `S[0]` (`+0x00`): ponteiro para flags `F` (`uint`).
- `S[9]` (`+0x24`): ponteiro para contexto/decodificador `D`.
- byte em `S + 10` (`+0x28`): flags de estado; bit `0x04` usado.
- `S[11]` (`+0x2c`): inteiro usado na condição inicial.
- `S[12]` (`+0x30`): inteiro usado na condição inicial.
- `S[13]` (`+0x34`): código de estado (`2`, `3` ou `4`).
- `S[14]` (`+0x38`): bytes do cabeçalho já lidos (`0..4`).
- `S[15]` (`+0x3c`): posição atual no payload.
- `S[16]` (`+0x40`): tamanho total do payload.
- `S[17]` (`+0x44`): contador; quando não zero, saída é zerada após decodificação.

### Flags `F` (`*(uint *)S[0]`)
- bit `0x02`: condição de fim/especial.
- bits `0x44`: tratamento especial de fim.
- bit `0x04`: define estado `4` no tratamento especial.

### Contexto `D` (`S[9]`)
- `D + 0x365c`: flags usadas para escolher entrada em tabela global.
- método `FUN_100dd030(D, param_3, param_5, param_6)`: decodifica/processa bloco.
- método `FUN_100dcdc0(D, param_3, &local_c, 0, &local_8)`: interpreta cabeçalho e retorna tamanho em `local_8`.
- método `FUN_100de3ab(S, 0, 0, &local_8)`: operação de salto/avanço (inferência).

### Global
- `DAT_1011f60c`: tabela de `undefined4`, indexada por `((flags >> 12 & 0x0f) + uVar6 * 0x30) * 4`.

## Passo a passo

1. Inicializa `local_8 = 0`.
2. Obtém `S = param_2->objetoA->streamState`.
3. Se `(S_byte_0x28 & 4) == 0` ou `S[12] < S[11]`:
   - Obtém flags `F = *S[0]`.
   - Salva `local_c = param_1`.
   - Se `(F & 2) == 0`:
     - Define `S[13] = 3`.
     - Se ainda há payload não consumido (`S[15] < S[16]`):
       - Calcula `restante = S[16] - S[15]`.
       - Lê até `restante` bytes para `param_3 + 4 + S[15]` via `FUN_100de736`.
       - Se leitura positiva e consumiu todo o restante:
         - Atualiza `S[15] += bytesLidos`.
         - Calcula `uVar6` a partir de `D + 0x365c`.
         - Define `param_2->+0x2e0` usando `DAT_1011f60c`.
         - Chama `FUN_100dd030(D, param_3, param_5, param_6)`.
         - Se `S[17] != 0`, decrementa e zera `param_5` com `*param_6` bytes.
         - Se `param_2->+0x2f0 != -1` e o objeto retornado por `FUN_100c5008` difere de `local_c`, chama `FUN_100c4f6b(..., local_c)`.
         - Retorna `1`.
       - Caso contrário, zera `param_5` com `*param_6` bytes e retorna `1`.
     - Caso não haja payload pendente (`S[15] >= S[16]`):
       - Tenta completar cabeçalho de 4 bytes em `param_3 + S[14]`.
       - Se os 4 bytes foram lidos:
         - Zera `S[14]`.
         - Chama `FUN_100dcdc0(D, param_3, &local_c, 0, &local_8)`.
         - Se sucesso:
           - Define `S[16] = local_8`, `S[15] = 0`.
           - Vai para leitura do payload.
         - Se falha:
           - Zera `S[14]`, `S[15]`, `S[16]`.
           - Chama `FUN_100de3ab(S, 0, 0, &local_8)`.
           - Se falhar:
             - Se `(F & 2) == 0`: define `*param_6 = 0` e retorna `0`.
             - Caso contrário, segue para zerar saída.
           - Se sucesso, tenta ler 4 bytes; se positivo, define tamanho e lê payload.
       - Se cabeçalho incompleto, zera saída e retorna `1`.
   - Se `(F & 2) != 0`:
     - Se `(F & 0x44) != 0`:
       - Se `(F & 4) != 0`, define `S[13] = 4`.
       - Define `*param_6 = 0` e retorna `0`.
     - Caso contrário:
       - Zera `param_5` com `*param_6` bytes.
       - Define `S[13] = 2`.
       - Retorna `1`.
4. Caso a condição inicial seja falsa:
   - Define `S[13] = 3`.
   - Define `*param_6 = 0`.
   - Retorna `0`.

## Chamadas importantes
- `FUN_100de736(S, destino, tamanho)`: leitura de bytes do stream para buffer; retorna quantidade lida.
- `FUN_100dcdc0(D, param_3, &local_c, 0, &local_8)`: interpreta cabeçalho e informa tamanho do payload.
- `FUN_100de3ab(S, 0, 0, &local_8)`: avanço/busca no stream (inferência).
- `FUN_100dd030(D, param_3, param_5, param_6)`: decodificação/processamento do bloco para saída.
- `FUN_100c5008(int)`: resolve objeto a partir de identificador.
- `FUN_100c4f6b(obj, local_c)`: atualiza objeto associado.
- `memset`: zera buffer de saída em casos de ausência de dados.

## Pseudocódigo limpo

```c
int Stream_ReadOrDecodeBlock(void *self, Obj *obj, void *workBuf,
                            unused, void *outBuf, size_t *outSize)
{
    StreamState *S = obj->intermediate->streamState;
    uint F;

    if (!((S->stateFlagsByte & 4) == 0) && !(S->field_0x30 < S->field_0x2c)) {
        S->stateCode = 3;
        *outSize = 0;
        return 0;
    }

    F = *S->flagsPtr;
    int currentId = (int)self;

    if ((F & 2) == 0) {
        S->stateCode = 3;

        if (S->payloadPos < S->payloadSize) {
            int remaining = S->payloadSize - S->payloadPos;
            int read = readStream(S, workBuf + 4 + S->payloadPos, remaining);

            if (read > 0 && (S->payloadPos += read, remaining <= read)) {
                uint dflags = S->decoder->flags_0x365c;
                uint uVar6 = (dflags & 0x100000) ? ((~dflags >> 0x13) & 1) : 1;

                obj->field_0x2e0 = DAT_1011f60c[
                    ((dflags >> 12) & 0x0f) + uVar6 * 0x30
                ];

                decodeBlock(S->decoder, workBuf, outBuf, outSize);

                if (S->blankCounter != 0) {
                    S->blankCounter--;
                    memset(outBuf, 0, *outSize);
                }

                if (obj->field_0x2f0 != -1) {
                    int resolved = resolveObject(obj->field_0x2f0);
                    if (currentId != resolved)
                        updateObject(obj->field_0x2f0, currentId);
                }
                return 1;
            }

            memset(outBuf, 0, *outSize);
            return 1;
        }

        int need = 4 - S->headerBytesRead;
        int read = readStream(S, workBuf + S->headerBytesRead, need);

        if (read < 1 || (S->headerBytesRead += read, read < need)) {
            memset(outBuf, 0, *outSize);
            return 1;
        }

        S->headerBytesRead = 0;
        int ok = parseHeader(S->decoder, workBuf, &currentId, 0, &S->payloadSize);

        if (ok) {
            S->payloadPos = 0;
            goto read_payload; // equivalente ao bloco de leitura acima
        }

        S->headerBytesRead = 0;
        S->payloadPos = 0;
        S->payloadSize = 0;

        int skipped = skipOrAdvance(S, 0, 0, &S->payloadSize);
        if (!skipped) {
            if ((F & 2) == 0) {
                *outSize = 0;
                return 0;
            }
        } else {
            int read4 = readStream(S, workBuf, 4);
            if (read4 > 0)
                goto read_payload;
        }

        memset(outBuf, 0, *outSize);
        return 1;
    } else {
        if ((F & 0x44) != 0) {
            if (F & 4)
                S->stateCode = 4;
            *outSize = 0;
            return 0;
        }

        memset(outBuf, 0, *outSize);
        S->stateCode = 2;
        return 1;
    }
}
```