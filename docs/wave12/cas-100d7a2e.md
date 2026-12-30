# Relatório de função decompilada

## Nome provável (inferido)

`ParseRiffWavChunks` / equivalente interno de carregamento de WAV (FMOD 3.72).  
A função percorre os chunks de um arquivo RIFF/WAV e extrai dados PCM, posição/tamanho do chunk `fmt `, valor do chunk `fact`, informações de cue/labels e pontos de loop do chunk `smpl`.

## Assinatura provável

```c
int ParseRiffWavChunks(
    uint   fileHandle,          // handle/arquivo aberto
    int   *outData,             // recebe ponteiro para dados PCM alocados
    int   *outFmtPos,           // recebe posição do chunk "fmt " (-1 se ausente)
    uint  *outFmtSize,          // recebe tamanho do chunk "fmt "
    uint  *outFactSamples,      // recebe valor do chunk "fact"
    void  *cueList,             // estrutura/lista de cue points (pode ser NULL)
    uint  *outLoopStartEnd      // recebe [loopStart, loopEnd] do chunk "smpl"
);
```

## Comportamento passo a passo

1. Salva o handle em `uVar1`.
2. Obtém a posição inicial do arquivo (`iVar2`).
3. Lê 12 bytes do cabeçalho RIFF em `local_34`.
4. Compara os 4 primeiros bytes com `"RIFF"` (`DAT_1011e580`).
   - Se não for RIFF: define erro global `DAT_101337d8 = 10` e retorna falha.
5. Se `outFmtPos != NULL`, inicializa `*outFmtPos = -1`.
6. Posiciona o cursor em `pos = posiçãoInicial + 4`.
7. Entra em loop enquanto `pos` for válido e menor que `local_30` (tamanho RIFF):
   - Vai para `pos + 8`.
   - Lê 8 bytes de cabeçalho de chunk: `chunkId` (4 bytes) + `chunkSize` (`local_8`).
   - Compara `chunkId` com vários FourCCs:
     - `"data"` (`DAT_1011f434`): se `outData != NULL`, aloca `max(chunkSize, 0x28)` bytes, lê `chunkSize` bytes do arquivo para esse buffer e armazena em `*outData`. Se a alocação falhar, define erro `12` e retorna falha.
     - `"cue "` (`DAT_1011f404`): se houver `cueList` e um contador válido, lê `local_10` cue points. Cada cue point tem 24 bytes. Para cada um, procura/cria entrada na lista usando `dwSampleOffset` como chave e armazena `dwName` em `entrada + 0x14`.
     - `"fact"` (`DAT_1011f3fc`): lê 4 bytes e armazena em `*outFactSamples`, se fornecido.
     - `"LIST"` (`DAT_1011f3f4`): lê o tipo da lista. Se for `"adtl"` (`DAT_1011f3ec`) e houver `cueList`, percorre subchunks. Para subchunk `"labl"` (`DAT_1011f3e4`), lê o cue id, encontra a entrada correspondente e lê o texto do label em `entrada + 0x20`.
     - `"smpl"` (`DAT_1011f3dc`): lê 60 bytes. Se completo e `outLoopStartEnd != NULL`, armazena em `outLoopStartEnd[0]` o valor no offset `0x2C` do chunk (loop start) e em `outLoopStartEnd[1]` o valor no offset `0x30` (loop end).
     - `"fmt "` (`DAT_1011f3d4`): se `*outFmtPos == -1`, armazena `*outFmtSize = chunkSize` e `*outFmtPos = posição atual`. Depois pula os dados do chunk.
     - Caso não reconhecido: pula os dados do chunk.
   - Avança `pos += 8 + chunkSize`, com alinhamento de 1 byte se `chunkSize` for ímpar. Se `chunkSize < 0`, marca `pos = -1`.
8. Após o loop:
   - Se `outData != NULL` e `*outData == 0`: define erro `10` e retorna falha.
   - Se `outFmtPos != NULL` e `*outFmtPos == -1`: libera `*outData` se existir, zera `*outData`, define `*outFmtPos = 0` e retorna falha.
9. Retorna sucesso (byte baixo `1`; bytes altos são resíduo de registrador).

## Globais / constantes / offsets relevantes

- `DAT_101337d8`: código de erro global. Valores observados: `10`, `12`.
- `DAT_1011e580`: `"RIFF"`.
- `DAT_1011f434`: `"data"`.
- `DAT_1011f404`: `"cue "`.
- `DAT_1011f3fc`: `"fact"`.
- `DAT_1011f3f4`: `"LIST"`.
- `DAT_1011f3ec`: `"adtl"`.
- `DAT_1011f3e4`: `"labl"`.
- `DAT_1011f3dc`: `"smpl"`.
- `DAT_1011f3d4`: `"fmt "`.
- `DAT_1011f40c`: string de origem usada pelo alocador/liberador (`"F:\\dev\\fmodsrc\\3.72\\win\\src\\format\\..."`, inferido).
- `DAT_1012aca8`: valor/estrutura padrão passado ao criar entrada de cue.

Offsets em estruturas (inferidos):

- Entrada de cue:
  - `entrada + 0x14`: cue id (`dwName`), usado para associar `labl`.
  - `entrada + 0x20`: buffer do texto do label.
- Chunk `smpl`:
  - offset `0x2C` (`44`): `dwStart` do primeiro loop.
  - offset `0x30` (`48`): `dwEnd` do primeiro loop.

## Chamadas importantes

- `FUN_100d3235`: obtém posição atual do arquivo (`ftell`).
- `FUN_100d2ed8`: leitura de arquivo (`fread`).
- `FUN_100d3156`: busca no arquivo (`fseek`).
- `FUN_100d1d07`: comparação de memória (`memcmp`).
- `FUN_100d25e1`: alocação de memória com informação de origem/linha.
- `FUN_100d2588`: liberação de memória.
- `FUN_100c7270`: reinicializa lista de cue points.
- `FUN_100c7312`: procura/cria entrada de cue por chave.
- `FUN_100c73a8`: obtém entrada de cue por índice.

## Pseudocódigo limpo

```c
int ParseRiffWavChunks(FILE *f, int **outData, int *outFmtPos, uint *outFmtSize,
                       uint *outFactSamples, CueList *cueList, uint *outLoop)
{
    uint handle = f;
    int startPos = ftell(f);
    RiffHeader hdr;

    fread(&hdr, 1, 12, f);

    if (memcmp(hdr.id, "RIFF", 4) != 0) {
        g_lastError = 10;
        return 0;
    }

    if (outFmtPos)
        *outFmtPos = -1;

    int pos = startPos + 4;

    while (pos > 0 && pos < hdr.size) {
        fseek(f, pos + 8, SEEK_SET);
        ChunkHeader ch;
        fread(&ch, 1, 8, f);          // id + size

        if (!memcmp(ch.id, "data", 4) && outData) {
            uint sz = ch.size < 0x28 ? 0x28 : ch.size;
            int *buf = Alloc(0, sz, SRC_FILE, 99);
            *outData = buf;
            if (!buf) {
                g_lastError = 12;
                return 0;
            }
            fread(buf, 1, ch.size, f);
        }
        else if (!memcmp(ch.id, "cue ", 4) && cueList) {
            uint count;
            if (fread(&count, 4, 1, f) && count != 0) {
                ResetCueList(cueList);
                for (uint i = 0; i < count; i++) {
                    CuePoint cp;
                    fread(&cp, 1, 24, f);
                    CueEntry *e = FindOrCreateCue(cueList, cp.sampleOffset, &DAT_1012aca8);
                    if (e)
                        e->cueId = cp.name;
                }
            }
        }
        else if (!memcmp(ch.id, "fact", 4)) {
            uint fact;
            fread(&fact, 4, 1, f);
            if (outFactSamples)
                *outFactSamples = fact;
        }
        else if (!memcmp(ch.id, "LIST", 4)) {
            uint listType;
            fread(&listType, 4, 1, f);
            if (!memcmp(&listType, "adtl", 4) && cueList) {
                int listStart = ftell(f);
                uint off = 0;
                while ((int)(off + 4) < (int)ch.size && off > 0) {
                    fseek(f, listStart + off, SEEK_SET);
                    SubChunkHeader sch;
                    fread(&sch, 1, 8, f);   // id + size
                    if (!memcmp(sch.id, "labl", 4)) {
                        uint cueId;
                        fread(&cueId, 4, 1, f);
                        for (uint i = 1; i <= count; i++) {
                            CueEntry *e = GetCueByIndex(cueList, i);
                            if (e && e->cueId == cueId) {
                                fread(e->label, 1, sch.size - 4, f);
                                break;
                            }
                        }
                    }
                    off += 8 + sch.size;
                    if (off & 1) off++;
                    if (sch.size < 0) off = (uint)-1;
                }
            }
        }
        else if (!memcmp(ch.id, "smpl", 4)) {
            char smpl[60];
            if (fread(smpl, 1, 60, f) == 60 && outLoop) {
                outLoop[0] = *(uint *)(smpl + 0x2C); // loop start
                outLoop[1] = *(uint *)(smpl + 0x30); // loop end
            }
        }
        else if (!memcmp(ch.id, "fmt ", 4)) {
            if (outFmtPos && *outFmtPos == -1) {
                if (outFmtSize) *outFmtSize = ch.size;
                *outFmtPos = ftell(f);
            }
            fseek(f, ch.size, SEEK_CUR);
        }
        else {
            fseek(f, ch.size, SEEK_CUR);
        }

        pos += 8 + ch.size;
        if (ch.size & 1) pos++;
        if (ch.size < 0) pos = -1;
    }

    if (outData && *outData == 0) {
        g_lastError = 10;
        return 0;
    }

    if (outFmtPos && *outFmtPos == -1) {
        if (outData && *outData) {
            Free(0, *outData, SRC_FILE, 0x144);
            *outData = 0;
        }
        *outFmtPos = 0;
        return 0;
    }

    return 1;
}
```