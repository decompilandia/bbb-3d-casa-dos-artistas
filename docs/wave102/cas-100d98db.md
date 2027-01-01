# Relatório de função `FUN_100d98db`

## Nome provável
`Ler cabeçalho de chunk e despachar leitura` (inferência), com base no padrão de leitura de bytes, decodificação de tamanho em base 128 e chamadas de posicionamento/processamento.

## Assinatura observada
```c
undefined4 FUN_100d98db(uint param_1, undefined4 param_2)
```

## Parâmetros
- `param_1`: provável identificador/handle de arquivo ou stream (inferência).
- `param_2`: provável destino/objeto/contexto de saída passado para `FUN_100d9619` (inferência).

## Variáveis locais relevantes
- `uVar1`: cópia original de `param_1`, preservada após sobrescrita parcial de `param_1`.
- `iVar2`: tamanho/posição calculada a partir dos 4 bytes lidos em `local_c`.
- `local_6[2]`: buffer de 2 bytes usado na primeira leitura; seu conteúdo não é usado depois da verificação de quantidade lida.
- `local_c`: buffer de 4 bytes usado para decodificar um valor em base 128.

## Passo a passo
1. Salva `param_1` em `uVar1`.
2. Lê 2 bytes do stream `uVar1` para `local_6`; exige que exatamente 2 bytes sejam lidos.
3. Lê 1 byte do stream para o byte alto de `param_1` (endereço `&param_1 + 3`); exige exatamente 1 byte.
4. Lê 4 bytes do stream para `local_c`; exige exatamente 4 bytes.
5. Se qualquer leitura falhar, define `DAT_101337d8 = 0xb` e retorna `0`.
6. Decodifica `local_c` como valor base 128:
   ```text
   iVar2 = (((byte0 * 128 + byte1) * 128 + byte2) * 128 + byte3)
   ```
7. Se o byte lido no passo 3 tiver o bit `0x10` no byte alto de `param_1` (`param_1 & 0x10000000 != 0`), soma `10` a `iVar2`.
8. Chama `FUN_100d3156(uVar1, 3 - iVar2, 1)`, provável seek/posicionamento relativo (inferência).
9. Obtém uma posição com `iVar2 = FUN_100d3235(uVar1)`, provável `ftell`/posição atual (inferência).
10. Chama `FUN_100d9619(uVar1, param_2)`, provável processamento/leitura do bloco associado (inferência).
11. Chama `FUN_100d3156(uVar1, iVar2 - 3, 0)`, provável seek/posicionamento absoluto para a posição salva menos 3 (inferência).
12. Retorna `1` em sucesso.

## Globais e estruturas observadas
- `DAT_101337d8`: global usada como código de erro; recebe `0xb` (`11`) em caso de falha de leitura (inferência).
- `param_1` é parcialmente sobrescrita no byte alto para testar o bit `0x10` (`0x10000000` no inteiro), enquanto o handle original é preservado em `uVar1`.
- `local_6`: buffer temporário de 2 bytes.
- `local_c`: buffer temporário de 4 bytes usado na decodificação base 128.

## Chamadas importantes
- `FUN_100d2ed8(buffer, tamanho, quantidade, handle)`: provável função de leitura do stream (inferência), usada para ler 2, 1 e 4 bytes.
- `FUN_100d3156(handle, deslocamento, modo)`: provável função de seek/posicionamento no stream (inferência).
- `FUN_100d3235(handle)`: provável função de obtenção da posição atual no stream (inferência).
- `FUN_100d9619(handle, param_2)`: provável função de processamento/leitura do chunk ou objeto associado (inferência).

## Pseudocódigo limpo
```c
uint FUN_100d98db(uint handle, void *destino)
{
    uint handle_original = handle;
    unsigned char cabecalho2[2];
    unsigned char byte_flags;
    unsigned int valor_codificado;
    int tamanho;
    int posicao;

    if (ler_stream(cabecalho2, 1, 2, handle_original) != 2)
        goto erro;

    if (ler_stream((unsigned char *)&handle + 3, 1, 1, handle_original) != 1)
        goto erro;

    if (ler_stream(&valor_codificado, 1, 4, handle_original) != 4)
        goto erro;

    tamanho = decodificar_base128(valor_codificado);

    if (handle & 0x10000000)
        tamanho += 10;

    seek_stream(handle_original, 3 - tamanho, 1);   // modo relativo (inferência)
    posicao = tell_stream(handle_original);
    processar_bloco(handle_original, destino);
    seek_stream(handle_original, posicao - 3, 0);  // modo absoluto (inferência)

    return 1;

erro:
    DAT_101337d8 = 0xb;
    return 0;
}
```