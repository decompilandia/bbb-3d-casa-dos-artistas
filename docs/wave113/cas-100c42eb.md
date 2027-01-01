# Relatório de decompilação — `FUN_100c42eb`

## Nome provável
`CD_PreencherComprimentosFaixas` (inferência): preenche o array de durações das faixas de um CD/dispositivo MCI.

## Assinatura provável
```c
int FUN_100c42eb(struct CD_MCI *objeto_cd);
```
Retorno: `1` em sucesso, `0` se alguma chamada MCI falhar.

## Parâmetros
- `param_1`: ponteiro para estrutura associada ao CD/dispositivo MCI (inferência).

## Passo a passo
1. Guarda o endereço base da estrutura em `iVar1`.
2. Se `*(int *)(base + 0x10)` for `<= 0`, retorna `1` sem fazer nada.
3. Aponta `param_1` para o array de inteiros em `base + 0xe8`.
4. Para cada faixa, de `1` até `*(int *)(base + 0x10)`:
   - Zera `local_14` e `local_10`.
   - Define `local_c = 1` (inferência: `MCI_STATUS_LENGTH`).
   - Define `local_8 = faixa_atual` (inferência: número da faixa).
   - Chama `(*DAT_10100338)(*(int *)(base + 4), 0x814, 0x110, &local_14)`.
   - Se o retorno for diferente de `0`, retorna `0`.
   - Incrementa o número da faixa.
   - Converte `local_10` do formato MSF para milissegundos:
     - byte baixo = minutos (inferência)
     - byte seguinte = segundos (inferência)
     - `*destino = ((segundos + minutos * 60) * 1000)`
   - Avança para o próximo inteiro do array.
5. Retorna `1`.

## Globais / estruturas / offsets
- `DAT_10100338`: ponteiro de função para `mciSendCommand` (inferência).
- Estrutura apontada por `param_1`:
  - `+0x04`: ID do dispositivo MCI (inferência).
  - `+0x10`: quantidade de faixas (inferência).
  - `+0xe8`: array de `int`, durações das faixas em milissegundos (inferência).
- Estrutura local `MCI_STATUS_PARMS` (inferência), mapeada como:
  - `local_14`: `dwCallback`
  - `local_10`: `dwReturn`
  - `local_c`: `dwItem`
  - `local_8`: `dwTrack`
- Constantes MCI (inferência):
  - `0x814`: `MCI_STATUS`
  - `0x110`: `MCI_STATUS_ITEM | MCI_TRACK`
  - `local_c = 1`: `MCI_STATUS_LENGTH`

## Chamadas importantes
- `mciSendCommand` via `DAT_10100338`, com mensagem `MCI_STATUS` e flags `MCI_STATUS_ITEM | MCI_TRACK`.

## Pseudocódigo limpo
```c
int preencher_comprimentos_faixas(CD_MCI *cd)
{
    if (cd->num_faixas <= 0)
        return 1;

    int *destino = cd->comprimentos_ms; /* +0xe8 */

    for (int faixa = 1; faixa <= cd->num_faixas; faixa++) {
        MCI_STATUS_PARMS st;
        st.dwCallback = 0;
        st.dwReturn   = 0;
        st.dwItem     = 1;   /* MCI_STATUS_LENGTH (inferência) */
        st.dwTrack    = faixa;

        if (mciSendCommand(cd->mci_device_id,
                           0x814,   /* MCI_STATUS */
                           0x110,   /* MCI_STATUS_ITEM | MCI_TRACK */
                           &st) != 0) {
            return 0;
        }

        uint msf = st.dwReturn;
        int minutos  = msf & 0xFF;
        int segundos = (msf >> 8) & 0xFF;

        /* frames, se presentes, são ignorados */
        *destino++ = (segundos + minutos * 60) * 1000;
    }

    return 1;
}
```