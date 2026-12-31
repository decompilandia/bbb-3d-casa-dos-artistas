# Relatório de `FUN_100cb3df`

## Nome provável
`FUN_100cb3df` — provável despachante/enfileirador de eventos de canal de áudio (inferência). O trecho não fornece símbolo original.

## Assinatura
```c
undefined4 *FUN_100cb3df(int *param_1, uint param_2, uint param_3)
```

## Parâmetros (inferência)
- `param_1`: ponteiro para objeto/estado que contém canais, campos temporais e arrays de canais.
- `param_2`: seletor de operação/canal. Os ramos explícitos são `0`, `1`, `2` e `3`; outros valores retornam `param_2 - 3`.
- `param_3`: byte armazenado no evento do canal (inferência: prioridade, voz, ID ou parâmetro de comando).

## Retorno
- Modos `0` e `1`: índice antigo do anel de eventos, retornado como ponteiro.
- Modo `2`: ponteiro do canal.
- Modo `3`: último ponteiro de canal correspondente encontrado no laço.
- Outros modos: `param_2 - 3`.

## Global usada
`PTR_DAT_1011b8c4` — provável estado global de áudio/tempo (inferência):
- `+0x08`: byte de flags; bit `0x80` provavelmente indica execução em callback/mixer (inferência).
- `+0x3c`: `int` usado como tempo atual.
- `+0x44`: `float` usado como base/ajuste temporal.

## Estruturas e offsets

### Objeto apontado por `param_1`
- `+0x5dc`: `int`, usado no modo `0`.
- `+0x5e0`: `int`, usado no modo `1`.
- `+0x5f4`: `float`, usado no cálculo de tempo.
- `+0x614`: `undefined4 *`, canal do modo `2`.
- `+0x618`: `int *`, canal do modo `0`.
- `+0x61c`: `int *`, canal do modo `1`.
- `+0x620`: array de `256` ponteiros `undefined4 *`, usado no modo `3`.

### Estrutura de canal (anel de 256 eventos)
- `+0x00`: `code *`, callback/função indireta.
- `+0x08`: `int`, divisor usado em `%` e `/`.
- `+0x0c`: `unsigned char[256]`, parâmetro byte de cada evento.
- `+0x10c`: array de `256` valores temporais (`int` nos modos `0/1`, `float` nos modos `2/3`), acessado como `canal[índice + 0x43]`.
- `+0x50c` (índice `0x143`): `int`, índice de escrita do anel, com wrap em `256`.

## Passo a passo
1. Salva `iVar1 = param_1`.
2. Se `param_2 == 0`:
   - obtém canal em `param_1 + 0x618`;
   - valida canal e callback;
   - se `*(param_1 + 0x5dc) % canal[2] != 0`, retorna o quociente;
   - se o bit `0x80` da flag global estiver limpo, calcula o tempo, grava no anel, grava `param_3` como byte, incrementa o índice com wrap em `256` e retorna o índice antigo;
   - caso contrário, chama o callback indireto.
3. Se `param_2 == 1`:
   - comportamento análogo, usando `param_1 + 0x61c` e `param_1 + 0x5e0`.
4. Se `param_2 == 2`:
   - obtém canal em `param_1 + 0x614`;
   - valida canal e callback;
   - se o bit `0x80` estiver ativo, chama o callback indireto;
   - caso contrário, grava tempo `float`, grava `param_3` como byte, incrementa o índice com wrap e retorna o canal.
5. Se `param_2 == 3`:
   - percorre os `256` ponteiros a partir de `param_1 + 0x620`;
   - age apenas quando o índice do laço for igual a `param_3 & 0xff`, o canal for não nulo e seu callback for não nulo;
   - se o bit `0x80` estiver limpo, grava tempo `float` usando `iVar1` original, grava `param_3` como byte e incrementa o índice;
   - caso contrário, chama o callback indireto;
   - retorna o último canal processado.
6. Para outros valores de `param_2`, retorna `param_2 - 3`.

## Chamadas importantes
- Callback indireto `*canal[0]`, chamado quando a flag global tem bit `0x80` ativo ou conforme os ramos específicos.
- Não há chamadas nomeadas adicionais no trecho; o acesso é feito diretamente a globais e campos.

## Pseudocódigo limpo
```c
undefined4 *FUN_100cb3df(int *param_1, uint param_2, uint param_3)
{
    int *obj = param_1;
    int iVar1 = (int)param_1;

    if (param_2 == 0) {
        int *canal = *(int **)(obj + 0x618);
        if (!canal) return NULL;
        code *cb = (code *)*canal;
        if (!cb) return NULL;

        if (*(int *)(obj + 0x5dc) % canal[2] != 0)
            return (undefined4 *)(*(int *)(obj + 0x5dc) / canal[2]);

        if (!(global_flags & 0x80)) {
            int idx = canal[0x143];
            canal[idx + 0x43] = (int)(
                (float)global_time_int + *(float *)(obj + 0x5f4) - global_time_base
            );
            undefined4 *ret = (undefined4 *)idx;
            ((unsigned char *)(canal + 3))[idx] = (unsigned char)param_3;

            canal[0x143] = idx + 1;
            if (canal[0x143] >= 0x100)
                canal[0x143] = 0;
            return ret;
        }
        return (undefined4 *)cb(param_1, param_3);
    }

    if (param_2 == 1) {
        int *canal = *(int **)(obj + 0x61c);
        if (!canal) return NULL;
        code *cb = (code *)*canal;
        if (!cb) return NULL;

        if (*(int *)(obj + 0x5e0) % canal[2] != 0)
            return (undefined4 *)(*(int *)(obj + 0x5e0) / canal[2]);

        if (!(global_flags & 0x80)) {
            int idx = canal[0x143];
            canal[idx + 0x43] = (int)(
                (float)global_time_int + *(float *)(obj + 0x5f4) - global_time_base
            );
            undefined4 *ret = (undefined4 *)idx;
            ((unsigned char *)(canal + 3))[idx] = (unsigned char)param_3;

            canal[0x143] = idx + 1;
            if (canal[0x143] >= 0x100)
                canal[0x143] = 0;
            return ret;
        }
        return (undefined4 *)cb(param_1, param_3);
    }

    if (param_2 == 2) {
        undefined4 *canal = *(undefined4 **)(obj + 0x614);
        if (!canal) return NULL;
        code *cb = (code *)*canal;
        if (!cb) return canal;

        if (global_flags & 0x80)
            return (undefined4 *)cb(param_1, param_3);

        int idx = canal[0x143];
        canal[idx + 0x43] =
            (float)global_time_int + *(float *)(obj + 0x5f4) - global_time_base;
        ((unsigned char *)canal)[idx + 0x0c] = (unsigned char)param_3;

        canal[0x143] = idx + 1;
        if (canal[0x143] >= 0x100)
            canal[0x143] = 0;
        return canal;
    }

    if (param_2 != 3)
        return (undefined4 *)(param_2 - 3);

    undefined4 **arr = (undefined4 **)(obj + 0x620);
    undefined4 *ultimo = NULL;
    uint i = 0;

    do {
        undefined4 *canal = arr[i];
        if (canal && i == (param_3 & 0xff) && *canal) {
            code *cb = (code *)*canal;

            if (!(global_flags & 0x80)) {
                int idx = canal[0x143];
                canal[idx + 0x43] =
                    (float)global_time_int + *(float *)(iVar1 + 0x5f4) - global_time_base;
                ((unsigned char *)canal)[idx + 0x0c] = (unsigned char)param_3;

                canal[0x143] = idx + 1;
                if (canal[0x143] > 0xff)
                    canal[0x143] = 0;
            } else {
                canal = (undefined4 *)cb(iVar1, param_3);
            }
            ultimo = canal;
        }

        i++;
        arr++;
    } while (i < 0x100);

    return ultimo;
}
```