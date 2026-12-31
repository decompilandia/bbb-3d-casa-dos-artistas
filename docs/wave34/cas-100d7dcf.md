# Relatório de tradução — `FUN_100d7dcf`

## Nome provável
`FormatoWAV_CarregarOuPrepararAmostra` (inferência), possivelmente rotina interna de carregamento/preparação de amostra WAV/PCM/ADPCM no módulo de formatos do FMOD 3.72.

## Assinatura inferida
```c
int FormatoWAV_CarregarOuPrepararAmostra(
    int param_1,                 // handle/fluxo de arquivo já aberto (inferência)
    uint *param_2,               // flags de formato da amostra (entrada/saída)
    int *param_3,                // recebe taxa de amostragem (inferência)
    uint *param_4,               // tamanho em bytes da fonte / entrada; pode ser ajustado (inferência)
    uint *param_5,               // recebe quantidade de amostras ou bytes decodificados (inferência)
    int *param_6,                // recebe ponteiro para estrutura de amostra/codec (inferência)
    uint *param_7,               // recebe block align ou campo equivalente (inferência)
    undefined4 *param_8,         // recebe/usa handle de codec para formatos não triviais (inferência)
    undefined4 param_9,          // parâmetro auxiliar de abertura/leitura (inferência)
    undefined4 param_10          // provável nome de arquivo ou contexto de fechamento (inferência)
);
```

## Visão geral
A função valida um arquivo/fluxo, lê um cabeçalho de formato semelhante a `WAVEFORMATEX`, trata PCM (`0x0001`), IMA ADPCM (`0x0011`), formatos estendidos (`0xFFFE`) e outros formatos via rotinas de codec. Ela aloca uma estrutura de amostra, preenche campos de formato, atualiza flags de bits/canais e libera o cabeçalho temporário. Retorna `1` em sucesso e `0` em falha.

## Passo a passo
1. Inicializa `*param_8 = -1`, `local_8 = NULL` e `local_c = 0`.
2. Se `param_1 == 0`, retorna `0`.
3. Chama `FUN_100d3156(param_1, 0, 0)` (inferência: reposiciona/reinicia leitura do arquivo).
4. Chama `FUN_100d7a2e(...)` para ler o cabeçalho e alocar `local_8`; se falhar, retorna `0`.
5. Lê a tag de formato em `*local_8`; se for `0xFFFE`, usa o byte em `local_8[0xC]` como tag efetiva.
6. Se a tag for `0x0050` ou `0x0055`, segue para o caminho de erro/limpeza (`LAB_100d7f95`), retornando `0` com `DAT_101337d8 = 10`.
7. Zera 18 bytes em `local_34` e define `local_34 = 1`.
8. Aloca 8 bytes para a estrutura de amostra em `*param_6`; se falhar, fecha/libera contexto (`FUN_100c72e6(param_10)`), define `DAT_101337d8 = 0xC` e retorna `0`.
9. Se a tag for PCM (`1`):
   - exige `local_8[7]` igual a `8` ou `0x10` (bits por amostra);
   - define `*param_5 = *param_4`;
   - copia 18 bytes de `local_8` para `local_34`.
10. Se a tag for IMA ADPCM (`0x11`):
    - calcula `*param_5 = (*param_4 / local_8[6]) * local_8[9] * local_8[1] * 2`;
    - copia 18 bytes para `local_34`;
    - força `local_34 = 1`, `local_26 = 0x10`;
    - calcula `local_28 = (local_32 << 4) / 8`;
    - calcula `local_2c = local_28 * local_30`;
    - aloca 20 bytes e armazena em `*piVar4`;
    - se a alocação falhar, libera e retorna `0` com `DAT_101337d8 = 0xC`;
    - copia 20 bytes de `local_8` para essa área.
11. Para outras tags:
    - chama `FUN_100ef680(...)` para validar/converter formato; se falhar, libera e retorna `0` com `DAT_101337d8 = 10`;
    - chama `FUN_100ef67a(&param_8, ...)` para abrir/preparar codec; se falhar, libera estruturas e retorna `0` com `DAT_101337d8 = 10`;
    - armazena o handle de codec em `*(*param_6 + 4)`;
    - chama `FUN_100ef674(param_8, *param_4, param_5, 0)` para decodificar/preparar dados.
12. Atualiza flags em `*param_2`:
    - limpa bits com `&= 0xFE07`;
    - se `local_26 == 8`, adiciona `0x88`;
    - se `local_26 == 0x10`, adiciona `0x110`;
    - adiciona `0x20`, mais `0x20` se `local_32 != 1`.
13. Define `*param_3 = local_30`.
14. Define `*param_7 = (uint)local_8[6]`.
15. Libera `local_8` se não for `NULL`.
16. Retorna `1`.

## Globais e estruturas

### Global
- `DAT_101337d8`: código de erro global (inferência). Valores observados: `0xC` para falha de alocação, `10` para formato não suportado/erro de codec.

### Estrutura apontada por `*param_6` (inferência)
- offset `+0`: ponteiro para área de formato/codec específica (20 bytes no caso ADPCM) (inferência).
- offset `+4`: handle/ponteiro de codec (`param_8`) para formatos não triviais.

### Cabeçalho temporário `local_8` (semelhante a `WAVEFORMATEX`, inferência)
- `[0]`: tag de formato (`ushort`).
- `[1]`: número de canais (`ushort`).
- `[2..3]`: taxa de amostragem (`uint`).
- `[4..5]`: bytes médios por segundo (`uint`).
- `[6]`: block align (`ushort`).
- `[7]`: bits por amostra (`ushort`).
- `[8]`: tamanho extra `cbSize` (`ushort`, inferência).
- `[9]`: amostras por bloco, usado em IMA ADPCM (`ushort`, inferência).
- `[0xC]`: byte de tag efetiva quando o formato é `0xFFFE` (inferência).

### Estrutura local `local_34` (18 bytes, semelhante a `WAVEFORMATEX`, inferência)
- `+0`: `wFormatTag` (`local_34`).
- `+2`: `nChannels` (`local_32`).
- `+4`: `nSamplesPerSec` (`local_30`).
- `+8`: `nAvgBytesPerSec` (`local_2c`).
- `+12`: `nBlockAlign` (`local_28`).
- `+14`: `wBitsPerSample` (`local_26`).
- `+16`: `cbSize` (não referenciado diretamente, inferência).

### Flags em `*param_2` (inferência)
- `&= 0xFE07`: limpa bits de formato anteriores.
- `|= 0x88`: formato de 8 bits (inferência).
- `|= 0x110`: formato de 16 bits (inferência).
- `|= 0x20`: base de canais/mono (inferência).
- `|= 0x40` adicional quando `local_32 != 1` (stereo/multicanal, inferência).

## Chamadas importantes
- `FUN_100d3156(param_1, 0, 0)`: preparação/reposicionamento do fluxo (inferência).
- `FUN_100d7a2e(...)`: leitura e validação do cabeçalho WAV, alocação de `local_8` (inferência).
- `FUN_100d25e1(...)` / `FUN_100d244c(...)`: alocadores com arquivo/linha de depuração.
- `FUN_10099c40(dest, src, tamanho)`: cópia de estrutura de formato (inferência: memcpy).
- `FUN_100ef680(...)`: validação/conversão de formato (inferência).
- `FUN_100ef67a(...)`: abertura/preparação de codec (inferência).
- `FUN_100ef674(...)`: decodificação/preparação de dados (inferência).
- `FUN_100c72e6(param_10)`: fechamento/liberação de contexto de arquivo (inferência).
- `FUN_100d2588(...)`: liberação de memória alocada.

## Pseudocódigo limpo
```c
int FormatoWAV_CarregarOuPrepararAmostra(
    int arquivo, uint *flags, int *taxa, uint *tamanhoFonte,
    uint *quantidadeSaida, int *amostra, uint *blockAlignSaida,
    undefined4 *codec, undefined4 arg9, undefined4 arg10)
{
    ushort *cabecalho = NULL;
    undefined4 local_c = 0;
    WAVEFORMATEX-like formatoLocal;
    memset(&formatoLocal, 0, 0x12);
    formatoLocal.wFormatTag = 1;

    *codec = -1;
    if (arquivo == 0) return 0;

    FUN_100d3156(arquivo, 0, 0);

    if (!FUN_100d7a2e(arquivo, &cabecalho, codec, tamanhoFonte, &local_c, arg10, arg9))
        return 0;

    ushort tag = cabecalho[0];
    if (tag == 0xFFFE)
        tag = (byte)cabecalho[0xC];

    if (tag == 0x0050 || tag == 0x0055) {
        FUN_100c72e6(arg10);
        DAT_101337d8 = 10;
        return 0;
    }

    void *estruturaAmostra = FUN_100d25e1(0, 8, "format_wav.cpp", 0x192);
    *amostra = (int)estruturaAmostra;
    if (!estruturaAmostra) {
        FUN_100c72e6(arg10);
        DAT_101337d8 = 0xC;
        return 0;
    }

    if (tag == 1) { // PCM
        if (cabecalho[7] != 8 && cabecalho[7] != 0x10) goto formato_nao_suportado;
        *quantidadeSaida = *tamanhoFonte;
        memcpy(&formatoLocal, cabecalho, 0x12);
    } else if (tag == 0x11) { // IMA ADPCM
        *quantidadeSaida = (*tamanhoFonte / cabecalho[6]) * cabecalho[9] * cabecalho[1] * 2;
        memcpy(&formatoLocal, cabecalho, 0x12);
        formatoLocal.wFormatTag = 1;
        formatoLocal.wBitsPerSample = 0x10;
        formatoLocal.nBlockAlign = (formatoLocal.nChannels << 4) / 8;
        formatoLocal.nAvgBytesPerSec = formatoLocal.nBlockAlign * formatoLocal.nSamplesPerSec;

        void *areaFormato = FUN_100d244c(0, 0x14, "format_wav.cpp", 0x1B5);
        estruturaAmostra[0] = areaFormato;
        if (!areaFormato) {
            FUN_100d2588(0, estruturaAmostra, "format_wav.cpp", 0x1B8);
            DAT_101337d8 = 0xC;
            return 0;
        }
        memcpy(areaFormato, cabecalho, 0x14);
    } else {
        if (FUN_100ef680(0, cabecalho, &formatoLocal, 0x12, 0x10000) != 0)
            goto formato_nao_suportado;

        if (FUN_100ef67a(&codec, 0, cabecalho, &formatoLocal, 0, 0, 0, 4) != 0) {
            FUN_100d2588(0, cabecalho, "format_wav.cpp", 0x1DD);
            FUN_100d2588(0, estruturaAmostra, "format_wav.cpp", 0x1E1);
            FUN_100c72e6(arg10);
            DAT_101337d8 = 10;
            return 0;
        }

        estruturaAmostra[1] = codec; // offset +4
        FUN_100ef674(codec, *tamanhoFonte, quantidadeSaida, 0);
    }

    *flags &= 0xFE07;
    if (formatoLocal.wBitsPerSample == 8)
        *flags |= 0x88;
    else if (formatoLocal.wBitsPerSample == 0x10)
        *flags |= 0x110;

    *flags |= 0x20;
    if (formatoLocal.nChannels != 1)
        *flags |= 0x20; // resultado observado: +0x20 adicional

    *taxa = formatoLocal.nSamplesPerSec;
    *blockAlignSaida = (uint)cabecalho[6];

    if (cabecalho != NULL)
        FUN_100d2588(0, cabecalho, "format_wav.cpp", 0x22A);

    return 1;

formato_nao_suportado:
    if (cabecalho != NULL)
        FUN_100d2588(0, cabecalho, "format_wav.cpp", 0x1CA);
    FUN_100c72e6(arg10);
    DAT_101337d8 = 10;
    return 0;
}
```