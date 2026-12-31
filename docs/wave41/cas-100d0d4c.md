# Relatório de tradução – `FUN_100d0d4c`

## Nome provável
Rotina interna de abertura/validação de formato de áudio do FMOD 3.72 (inferência), possivelmente parte de carregamento/abertura de sample ou stream. O caminho de fonte embutido (`F:/dev/fmodsrc372win/src/format/...`) indica módulo de formatos.

## Assinatura observada
```c
undefined4 FUN_100d0d4c(
    int param_1,                 // handle/arquivo de entrada (inferência)
    uint *param_2,               // flags de modo (entrada/saída)
    undefined4 *param_3,         // saída: valor do formato em +8 (inferência: canais/taxa)
    undefined4 *param_4,         // saída: tamanho do arquivo
    int *param_5,                // saída: quantidade de samples
    int *param_6,                // saída: handle/objeto de formato alocado
    undefined4 *param_7,         // saída: inicializado com 0
    undefined4 *param_8,         // saída: valor retornado por FUN_100dc688
    undefined4 *param_9,         // saída: valor convertido de float para int
    undefined4 param_10          // parâmetro repassado a FUN_100d9deb
);
```

Retorno: `1` em sucesso, `0` em falha.

## Passo a passo
1. Zera `*param_4` e `*param_8`.
2. Se `param_1 == 0`, retorna `0`.
3. Posiciona o arquivo em offset `0`, modo `0` (`FUN_100d3156`).
4. Lê 4 bytes para `local_8` (`FUN_100d2ed8`).
5. Compara os 4 bytes com a constante global `DAT_1011db10` (`FUN_100d1d07`).
   - Se não for igual, define `DAT_101337d8 = 10` e retorna `0`.
6. Aloca uma estrutura de `0x2c8` bytes (`FUN_100d25e1`).
   - Se a alocação falhar, define `DAT_101337d8 = 0xc` e retorna `0`.
7. Posiciona o arquivo no fim (`FUN_100d3156(param_1, 0, 2)`).
8. Obtém o tamanho do arquivo e armazena em `*param_4` (`FUN_100d3235`).
9. Reposiciona o arquivo no início (`FUN_100d3156(param_1, 0, 0)`).
10. Chama `FUN_100dae16` para parsear/ler o container, passando callbacks ponteiros.
    - Se retornar `< 0`, define erro `10`, libera a estrutura (`FUN_100d2588`) e retorna `0`.
11. Obtém ponteiro para informações do formato via `FUN_100dc6a2(iVar1, -1)`.
12. Verifica se o campo em `offset +4` da estrutura de informações é `< 3`.
    - Se for falso (valor `>= 3`), define erro `10`, libera com `FUN_100d0ef5` e retorna `0`.
13. Se a versão/tipo for aceito:
    - Obtém valor via `FUN_100dc6d9(iVar1, -1)` e passa para `FUN_100d9deb(valor, param_10)`.
    - Atualiza `*param_2` com máscara e bits de flags.
    - Copia o campo em `offset +8` da estrutura de informações para `*param_3`.
    - Obtém quantidade de samples via `FUN_100db878(iVar1, 0)`.
    - Se for `> 0`:
      - `*param_5 = quantidade`;
      - `*param_7 = 0`;
      - `*param_8 = FUN_100dc688(iVar1)`;
      - Chama `FUN_100db8df(iVar1, -1)`;
      - Converte resultado float para int com `__ftol()` e armazena em `*param_9`;
      - `*param_6 = iVar1`;
      - Retorna `1`.
14. Se a quantidade de samples não for positiva, define erro `10`, libera com `FUN_100d0ef5` e retorna `0`.

## Globais e estruturas
- `DAT_1011db10`: constante de 4 bytes comparada ao início do arquivo; provável magic do container (inferência: pode ser `"RIFF"` ou equivalente).
- `DAT_101337d8`: código de erro global; valores observados: `10`, `0xc`.
- Estrutura alocada de `0x2c8` bytes (`iVar1`): objeto de formato (inferência).
- Estrutura retornada por `FUN_100dc6a2(iVar1, -1)` (`iVar3`):
  - `offset +0x04`: inteiro comparado com `1` e `< 3` (inferência: versão/tipo do formato).
  - `offset +0x08`: inteiro copiado para `*param_3`.
- `local_8[4]`: buffer temporário para leitura do magic.

## Chamadas importantes
- `FUN_100d3156`: seek/posicionamento no arquivo.
- `FUN_100d2ed8`: leitura de bytes do arquivo.
- `FUN_100d1d07`: comparação de bytes (provável `memcmp`).
- `FUN_100d25e1`: alocação de memória com rastreamento de arquivo/linha.
- `FUN_100d3235`: obtenção do tamanho do arquivo.
- `FUN_100dae16`: parse do container, com callbacks.
- `FUN_100dc6a2`: obtenção de informações do formato.
- `FUN_100dc6d9`: obtenção de valor adicional do formato.
- `FUN_100d9deb`: configuração usando valor obtido e `param_10`.
- `FUN_100db878`: obtenção da quantidade de samples.
- `FUN_100dc688`: obtenção de valor armazenado em `*param_8`.
- `FUN_100db8df`: operação de posicionamento/seek no objeto de formato.
- `__ftol`: conversão de float para inteiro.
- `FUN_100d2588`, `FUN_100d0ef5`: liberação/fechamento em caminhos de erro.

## Pseudocódigo limpo
```c
int FUN_100d0d4c(
    int file,
    uint *flags,
    uint *out_format_value,
    uint *out_file_size,
    int *out_samples,
    int *out_format_obj,
    uint *out_zero,
    uint *out_value_8,
    uint *out_ftol_value,
    uint param_10)
{
    int format_obj;
    int info;
    int samples;
    uint tmp_flags;
    char magic[4];

    *out_file_size = 0;
    *out_value_8 = 0;

    if (file == 0)
        return 0;

    seek_file(file, 0, 0);
    read_file(magic, 1, 4, file);

    if (memcmp(magic, &DAT_1011db10, 4) != 0) {
        DAT_101337d8 = 10;
        return 0;
    }

    format_obj = alloc_zeroed(0, 0x2c8, "F:/dev/fmodsrc372win/src/format/...", 0xa1);
    if (format_obj == 0) {
        DAT_101337d8 = 0xc;
        return 0;
    }

    seek_file(file, 0, 2);
    *out_file_size = get_file_size(file);
    seek_file(file, 0, 0);

    if (parse_container(file, format_obj, 0, 0,
                       &PTR_Rsrc_RC_Data_457_409_893287__100d0d13,
                       &LAB_100d0d2c, 0, &LAB_100d0d41) < 0) {
        DAT_101337d8 = 10;
        free_tracked(0, format_obj, "F:/dev/fmodsrc372win/src/format/...", 0xb4);
        return 0;
    }

    info = get_format_info(format_obj, -1);

    if (*(int *)(info + 4) >= 3) {
        DAT_101337d8 = 10;
        close_format(format_obj);
        return 0;
    }

    {
        uint value = get_format_value(format_obj, -1);
        configure_format(value, param_10);

        tmp_flags = (*flags & 0xffffff17) | 0x110;
        *flags = tmp_flags;

        if (*(int *)(info + 4) != 1)
            *flags = tmp_flags | 0x40;
        else
            *flags = tmp_flags | 0x20;

        *out_format_value = *(uint *)(info + 8);

        samples = get_sample_count(format_obj, 0);
        if (samples <= 0) {
            DAT_101337d8 = 10;
            close_format(format_obj);
            return 0;
        }

        *out_samples = samples;
        *out_zero = 0;
        *out_value_8 = get_value_8(format_obj);
        seek_format(format_obj, -1);
        *out_ftol_value = (int)__ftol(); // resultado da operação float anterior (inferência)
        *out_format_obj = format_obj;
        return 1;
    }
}
```