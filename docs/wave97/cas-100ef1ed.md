# Relatório de função decompilada

## Nome provável
`ReadLine` / leitura de uma linha de arquivo/stream para buffer (inferência).

## Assinatura observada
```c
int __thiscall FUN_100ef1ed(uint3 param_1, byte *param_2, int param_3, int param_4)
```

## Parâmetros
- `param_1`: valor de 24 bits/`this` aparentemente não usado diretamente; seu armazenamento local fornece o byte temporário de leitura em `uStack_8 + 3` (inferência).
- `param_2`: ponteiro para objeto/stream/arquivo (`byte *`), com flags em `param_2[0]` e `param_2[1]`.
- `param_3`: ponteiro de destino para a string lida (`char *`).
- `param_4`: tamanho máximo do buffer de destino.

## Retorno
- Quantidade de caracteres copiados para `param_3`, excluindo `\r` e parando em `\n`.
- `0` em casos de buffer inválido/tamanho inválido ou leitura sem caracteres úteis.

## Passo a passo
1. Inicializa contador `iVar2 = 0`.
2. Se `param_3 == 0` ou `param_4 < 1`, retorna `0`.
3. Entra em laço enquanto `iVar2 < param_4`.
4. Chama `FUN_100ef0ab(param_2, &uStack_8 + 3, 1)` para ler 1 byte do stream para o byte temporário.
5. Se a leitura retornar `1`:
   - Se o byte lido for `\n`, interrompe o laço.
   - Se o byte lido não for `\r`, copia-o para `param_3[iVar2]` e incrementa `iVar2`.
6. Se a leitura não retornar `1`:
   - Se `*param_2 & 0x20` for zero, interrompe o laço.
   - Caso contrário, chama `FUN_100d6c26(10)`, provavelmente espera/sleep de 10 ms (inferência).
7. Se `param_2[1] & 8` estiver ativo:
   - Define `DAT_1013aa50 = 0`.
   - Interrompe o laço.
8. Após o laço, se `iVar2 >= param_4`, ajusta `iVar2 = param_4 - 1`.
9. Escreve terminador nulo em `param_3[iVar2]`.
10. Retorna `iVar2`.

## Globais / estruturas observadas
- `DAT_1013aa50`: global zerada quando `param_2[1] & 8` está ativo; provável flag de EOF/estado de leitura (inferência).
- `param_2[0]`: byte de flags do stream; bit `0x20` controla se, em falha de leitura, deve aguardar e tentar novamente.
- `param_2[1]`: byte de flags do stream; bit `0x08` indica condição de interrupção/EOF/erro (inferência).
- `uStack_8`: variável local de 4 bytes usada como slot para leitura de 1 byte em seu offset `+3`.

## Chamadas importantes
- `FUN_100ef0ab(param_2, buffer, 1)`: leitura de 1 byte do stream.
- `FUN_100d6c26(10)`: chamada de espera/sleep quando a leitura falha e o bit `0x20` está ativo (inferência).

## Pseudocódigo limpo
```c
int ReadLine(void *thisOrUnused, Stream *stream, char *dst, int maxLen)
{
    int count = 0;
    unsigned char ch;

    if (dst == NULL || maxLen < 1)
        return 0;

    while (count < maxLen) {
        if (ReadByte(stream, &ch, 1) == 1) {
            if (ch == '\n')
                break;

            if (ch != '\r') {
                dst[count] = (char)ch;
                count++;
            }
        } else {
            if ((stream->flags0 & 0x20) == 0)
                break;

            SleepOrWait(10);
        }

        if (stream->flags1 & 0x08) {
            g_someState = 0;
            break;
        }
    }

    if (count >= maxLen)
        count = maxLen - 1;

    dst[count] = '\0';
    return count;
}
```