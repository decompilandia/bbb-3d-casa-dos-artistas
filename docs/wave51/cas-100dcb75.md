# Relatório de tradução — `FUN_100dcb75`

## Nome provável
`LerDecodificarAmostrasAudio` (inferência): função que copia amostras decodificadas para buffers de saída por canal, tentando preencher `param_5` amostras.

## Assinatura observada
```c
void FUN_100dcb75(int param_1, int param_2, undefined4 param_3, int param_4, int param_5)
```

## Parâmetros (inferência)
- `param_1`: objeto/estrutura principal de áudio ou stream associado.
- `param_2`: estrutura inicial com metadados do áudio; preservada em `iVar1`. O campo em `+4` parece ser o número de canais.
- `param_3`: fonte/decodificador de onde são obtidas as amostras.
- `param_4`: array de ponteiros para buffers de saída, um por canal.
- `param_5`: quantidade desejada de amostras a copiar.

## Passo a passo
1. Guarda o valor original de `param_2` em `iVar1`.
2. Inicializa `local_8 = 0`, contador de amostras já copiadas.
3. Enquanto `local_8 < param_5`:
   - Chama `FUN_100f1425(param_3, &param_2)` para obter um bloco de amostras.
   - Se o retorno for `0`:
     - Chama `FUN_100dc41e(param_1, 0, 1, 0)`.
     - Se retornar `-2`, encerra o laço.
   - Caso contrário:
     - Limita o bloco ao restante necessário: `iVar2 = min(iVar2, param_5 - local_8)`.
     - Para cada canal de `0` até `*(iVar1 + 4) - 1`:
       - Copia `iVar2 * 4` bytes da fonte decodificada para o buffer de saída do canal, no offset `local_8 * 4`.
     - Incrementa `local_8` por `iVar2`.
     - Chama `FUN_100f1475(param_3, iVar2)` para consumir/avançar a fonte.
4. Se ainda faltarem amostras (`local_8 < param_5`):
   - Chama `FUN_100f1497(param_1 + 0x1d8, &param_2)` para obter amostras restantes de uma fonte secundária.
   - Limita ao restante necessário.
   - Para cada canal, copia as amostras restantes para os buffers de saída, usando `local_8 << 2` como offset em bytes.
5. Retorna.

## Globais / estruturas e offsets
- `iVar1 = param_2` original: estrutura de metadados do áudio.
  - `+4`: número de canais (inferência).
- `param_4`: array de ponteiros para buffers de saída; acesso por `param_4 + canal * 4`.
- `param_2` após chamadas de leitura: passa a apontar para array de ponteiros de buffers decodificados; acesso por `param_2 + canal * 4`.
- `param_1 + 0x1d8`: ponteiro/estrutura secundária usada para obter amostras restantes (inferência).
- `local_8`: contador de amostras já processadas.
- No bloco final, `param_5` é reutilizado como offset em bytes (`local_8 << 2`) (observação do código).

## Chamadas importantes
- `FUN_100f1425(param_3, &param_2)`: obtém bloco de amostras decodificadas; retorna quantidade de amostras (inferência).
- `FUN_100dc41e(param_1, 0, 1, 0)`: provável recarga/preenchimento da fonte; `-2` indica fim/erro (inferência).
- `FUN_10099c40(dest, src, bytes)`: provável cópia de memória (`memcpy`) (inferência).
- `FUN_100f1475(param_3, iVar2)`: provável avanço/consumo da fonte pelo número de amostras (inferência).
- `FUN_100f1497(param_1 + 0x1d8, &param_2)`: provável leitura de amostras restantes de buffer secundário (inferência).

## Pseudocódigo limpo
```c
void FUN_100dcb75(int param_1, int param_2, void *param_3, int *param_4, int param_5)
{
    int *audioInfo = (int *)param_2;
    int copied = 0;

    if (param_5 > 0) {
        do {
            int blockSamples = FUN_100f1425(param_3, &param_2);

            if (blockSamples == 0) {
                int status = FUN_100dc41e(param_1, 0, 1, 0);
                if (status == -2) {
                    break;
                }
            } else {
                if (param_5 - copied < blockSamples) {
                    blockSamples = param_5 - copied;
                }

                int channels = audioInfo[1]; // offset +4
                for (int ch = 0; ch < channels; ch++) {
                    FUN_10099c40(
                        param_4[ch] + copied * 4,
                        ((int **)param_2)[ch],
                        blockSamples * 4
                    );
                }

                copied += blockSamples;
                FUN_100f1475(param_3, blockSamples);
            }
        } while (copied < param_5);

        if (copied < param_5) {
            int remaining = FUN_100f1497((void *)(param_1 + 0x1d8), &param_2);

            if (param_5 - copied < remaining) {
                remaining = param_5 - copied;
            }

            int channels = audioInfo[1]; // offset +4
            int byteOffset = copied * 4;

            for (int ch = 0; ch < channels; ch++) {
                FUN_10099c40(
                    param_4[ch] + byteOffset,
                    ((int **)param_2)[ch],
                    remaining * 4
                );
            }
        }
    }
}
```