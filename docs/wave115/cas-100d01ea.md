# Relatório de função decompilada

## Nome provável
`AtualizarVolumeCanalAudio` / equivalente interno de `ChannelVolume` (inferência).

## Assinatura observada
```c
undefined4 FUN_100d01ea(int param_1, int param_2)
```

- `param_1`: ponteiro para estrutura de canal/instância de áudio (inferência).
- `param_2`: volume solicitado, aparentemente na escala `0..255` (inferência).
- Retorno: `1`, indicando sucesso/verdadeiro (observado).

## Passo a passo
1. Lê o campo `+0x2c` da estrutura em `param_1`; esse valor é tratado como índice de pan (inferência).
2. Verifica o bit `2` (`& 2`) do byte de flags em `+0x3c`. Se estiver ativo, força `param_2 = 0` (inferência: silenciamento/pausa).
3. Armazena `param_2` em `+0x28` como volume solicitado/base.
4. Se o pan for `-1`, não usa tabela de pan:
   - armazena `param_2` em `+0x74`;
   - define `iVar3 = param_2`;
   - mantém `param_2` como volume direito.
5. Caso contrário:
   - calcula `iVar2 = (+0x78 * param_2) / 255`, combinando o volume solicitado com outro fator de volume armazenado (inferência: volume do som de origem ou volume base);
   - calcula o volume esquerdo `iVar3 = tabela[255 - pan] * iVar2 / 255`;
   - recalcula `param_2` como volume direito `= tabela[pan] * iVar2 / 255`;
   - armazena em `+0x74` a média inteira `(iVar3 + param_2) >> 1`.
6. Armazena o volume esquerdo calculado em `+0x6c`.
7. Armazena o volume direito calculado em `+0x70`.
8. Retorna `1`.

## Globais e estrutura (offsets observados)
- `param_1 + 0x28`: volume solicitado/armazenado (inferência).
- `param_1 + 0x2c`: pan, índice usado nas tabelas; `-1` indica caso especial sem tabela (inferência).
- `param_1 + 0x3c`: byte de flags; bit `2` (`& 2`) força volume zero (observado; semântica exata é inferência).
- `param_1 + 0x6c`: volume esquerdo calculado (inferência).
- `param_1 + 0x70`: volume direito calculado (inferência).
- `param_1 + 0x74`: volume médio/geral calculado (inferência).
- `param_1 + 0x78`: fator de volume adicional usado na multiplicação (inferência).
- `DAT_1011d984` e `DAT_1011da83`: tabela global de 256 bytes usada como lei de pan, acessada simetricamente por `pan` e `255 - pan` (inferência).

## Chamadas importantes
- Nenhuma chamada de função observada.
- Acesso a tabelas globais de pan: `DAT_1011d984` e `DAT_1011da83`.

## Pseudocódigo limpo
```c
int AtualizarVolumeCanalAudio(void *canal, int volumeSolicitado)
{
    int pan = canal->pan; // +0x2c

    if (canal->flags & 2) { // +0x3c
        volumeSolicitado = 0;
    }

    canal->volumeSolicitado = volumeSolicitado; // +0x28

    int volumeEsquerdo;
    int volumeDireito = volumeSolicitado;

    if (pan == -1) {
        canal->volumeMedio = volumeSolicitado; // +0x74
        volumeEsquerdo = volumeSolicitado;
    } else {
        int volumeCombinado = (canal->fatorVolume * volumeSolicitado) / 255; // +0x78

        volumeEsquerdo = (panTable[255 - pan] * volumeCombinado) / 255;
        volumeDireito  = (panTable[pan] * volumeCombinado) / 255;

        canal->volumeMedio = (volumeEsquerdo + volumeDireito) >> 1; // +0x74
    }

    canal->volumeEsquerdo = volumeEsquerdo; // +0x6c
    canal->volumeDireito  = volumeDireito;  // +0x70

    return 1;
}
```