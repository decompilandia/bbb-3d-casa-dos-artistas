# Relatório de tradução — `FUN_100c3ce8`

## Nome provável (inferência)

Função de consulta de tempo restante/posição em mídia CD via MCI, provavelmente algo como `CDTrackRemaining`, `CDPosRemaining` ou equivalente interno do runtime Blitz3D. A evidência é o uso de `MCI_STATUS` (`0x814`) e conversão de formatos de tempo MCI (MSF/TMSF).

## Assinatura provável

```c
int FUN_100c3ce8(void *objetoCanalOuCD);
```

- `param_1`: ponteiro para estrutura/objeto de canal ou dispositivo de CD.
- Retorno: inteiro em milissegundos, ou `0` em caso de falha.

## Estruturas e offsets observados

| Offset | Uso inferido |
|---|---|
| `param_1 + 0x04` | ID/dispositivo MCI (`MCIDEVICEID`), passado como primeiro argumento à função de envio de comando MCI. |
| `param_1 + 0x0C` | Número da faixa (`dwTrack`) usado na segunda consulta MCI com flag de faixa. |

A estrutura local de 16 bytes corresponde a `MCI_STATUS_PARMS` (inferência), com campos na ordem observada:

| Campo local | Campo MCI provável |
|---|---|
| `local_14` | `dwCallback` |
| `local_10` | `dwReturn` |
| `local_c` | `dwItem` |
| `local_8` | `dwTrack` |

## Passo a passo

1. Inicializa a estrutura MCI com `dwCallback = 0`, `dwReturn = 0`, `dwItem = 2`, `dwTrack = 0`.
2. Chama `DAT_10100338` (provável `mciSendCommand`) com:
   - dispositivo = `*(param_1 + 4)`;
   - comando = `0x814` (`MCI_STATUS`);
   - flags = `0x101` (`MCI_STATUS_ITEM` + flag adicional, inferência);
   - parâmetro = endereço da estrutura.
3. Se a chamada falhar, retorna `0`.
4. Salva `dwReturn` da primeira chamada em `uVar2`; essa consulta parece obter a posição atual em formato TMSF (inferência).
5. Reinicializa a estrutura com `dwCallback = 0`, `dwReturn = 0`, `dwItem = 1`, `dwTrack = *(param_1 + 0xC)`.
6. Chama novamente `DAT_10100338` com flags `0x110` (`MCI_STATUS_ITEM` + `MCI_TRACK`, inferência).
7. Se a chamada falhar, retorna `0`.
8. Converte o resultado da segunda chamada de MSF para milissegundos.
9. Converte o resultado da primeira chamada de TMSF para milissegundos.
10. Retorna a diferença: duração da faixa menos posição atual, em milissegundos.

## Chamadas importantes

- `DAT_10100338`: ponteiro de função global, provavelmente `mciSendCommand` ou wrapper equivalente (inferência).
- Comando MCI: `0x814` = `MCI_STATUS`.
- Flags observadas:
  - `0x101`: provável `MCI_STATUS_ITEM` + flag adicional (inferência).
  - `0x110`: provável `MCI_STATUS_ITEM` + `MCI_TRACK` (inferência).
- Itens consultados:
  - `dwItem = 2`: provável posição atual (`MCI_STATUS_POSITION`, inferência).
  - `dwItem = 1`: provável duração (`MCI_STATUS_LENGTH`, inferência).

## Pseudocódigo limpo

```c
int FUN_100c3ce8(void *obj)
{
    MCI_STATUS_PARMS st;
    uint posicaoAtual;   // retorno da primeira consulta, formato TMSF (inferência)
    int resultado;

    // Consulta posição atual
    st.dwCallback = 0;
    st.dwReturn   = 0;
    st.dwItem     = 2;   // provável MCI_STATUS_POSITION
    st.dwTrack    = 0;

    resultado = mciSendCommand(*(uint *)(obj + 4), 0x814, 0x101, &st);
    posicaoAtual = st.dwReturn;

    if (resultado != 0)
        return 0;

    // Consulta duração da faixa
    st.dwCallback = 0;
    st.dwReturn   = 0;
    st.dwItem     = 1;   // provável MCI_STATUS_LENGTH
    st.dwTrack    = *(uint *)(obj + 0xC);

    resultado = mciSendCommand(*(uint *)(obj + 4), 0x814, 0x110, &st);

    if (resultado != 0)
        return 0;

    // st.dwReturn: MSF -> (segundos + minutos*60) * 1000
    // posicaoAtual: TMSF -> (minutos*60 + segundos) * 1000
    return ((st.dwReturn >> 8 & 0xFF) + (st.dwReturn & 0xFF) * 60) * 1000
         - ((posicaoAtual >> 8 & 0xFF) * 60 + (posicaoAtual >> 16 & 0xFF)) * 1000;
}
```