# Relatório de função decompilada

## Nome provável
`bbChannelPosition` / posição atual de reprodução do canal (inferência).

## Assinatura provável
```c
int ChannelPosition(int channelHandle);
```

## Parâmetros
- `param_1` (`int`): handle/ponteiro para estrutura de canal de áudio. Se for `0`, a função registra erro e retorna `0`.

## Retorno
- `int`: posição atual de reprodução do canal, em unidades derivadas do som/canal (inferência: amostras, milissegundos ou ticks, conforme os campos usados).
- Retorna `0` quando `param_1 == 0`.

## Passo a passo
1. Chama `FUN_100ce919()` e compara o resultado com o valor em `*(PTR_DAT_1011b8c4 + 0x1c)`.
2. Se forem iguais, zera o código de erro global `DAT_101337d8`.
3. Se `param_1 == 0`:
   - define `DAT_101337d8 = 0xe` (inferência: erro de handle de canal inválido);
   - retorna `0`.
4. Se o ponteiro de função em `param_1 + 0x2bc` (`700`) for nulo:
   - obtém o tamanho/comprimento do som associado via `FUN_100d3235(*(param_1 + 0x34))`;
   - subtrai `*(param_1 + 0x4c8)` do resultado;
   - retorna essa diferença (inferência: posição atual = comprimento total - restante).
5. Caso exista callback em `param_1 + 0x2bc`:
   - chama o callback passando `*( *(param_1 + 0x30) + 0x164 )`;
   - multiplica o valor retornado por `*(param_1 + 0x4c4)`;
   - divide o resultado 64-bit por `*(param_1 + 0x370)`;
   - retorna o quociente.
6. Retorna `iVar1`.

## Globais / estruturas
- `PTR_DAT_1011b8c4`: ponteiro global para estrutura/contexto de áudio ou runtime (inferência).
  - offset `+0x1c`: campo comparado com o retorno de `FUN_100ce919()`.
- `DAT_101337d8`: código de erro global do runtime (inferência).
  - `0`: sem erro.
  - `0xe`: erro associado a canal inválido/nulo (inferência).
- Estrutura de canal em `param_1`:
  - `+0x30` (`48`): ponteiro para objeto associado, possivelmente stream/música/CD (inferência).
    - `+0x164` (`356`) dentro desse objeto: argumento passado ao callback.
  - `+0x34` (`52`): handle/ponteiro do som associado ao canal.
  - `+0x2bc` (`700`): ponteiro de função/callback opcional para obtenção de posição (inferência).
  - `+0x370` (`880`): divisor usado na conversão do valor do callback (inferência: taxa, frequência ou bytes por segundo).
  - `+0x4c4` (`1220`): multiplicador usado na conversão do valor do callback (inferência).
  - `+0x4c8` (`1224`): valor subtraído do comprimento do som no caminho sem callback (inferência: restante/offset interno).

## Chamadas importantes
- `FUN_100ce919()`: função auxiliar de contexto/estado; usada para decidir se o erro global deve ser zerado (inferência).
- `FUN_100d3235(...)`: obtém comprimento/tamanho do som associado ao canal (inferência).
- Callback em `param_1 + 0x2bc`: obtém valor base de posição para canais com backend especial (inferência: stream, música ou CD).
- `__aulldiv(...)`: divisão 64-bit usada para converter o valor do callback.

## Pseudocódigo limpo
```c
int ChannelPosition(int channel)
{
    int result;

    if (*(int *)(PTR_DAT_1011b8c4 + 0x1c) == FUN_100ce919()) {
        DAT_101337d8 = 0;
    }

    if (channel == 0) {
        DAT_101337d8 = 0xe;
        return 0;
    }

    if (*(code **)(channel + 0x2bc) == NULL) {
        result = SoundLength(*(int *)(channel + 0x34));
        result -= *(int *)(channel + 0x4c8);
    } else {
        unsigned int base = (*(code **)(channel + 0x2bc))(
            *(int *)(*(int *)(channel + 0x30) + 0x164)
        );

        result = (int)(((unsigned long long)base *
                        (unsigned long long)*(unsigned int *)(channel + 0x4c4)) /
                       (unsigned long long)*(int *)(channel + 0x370));
    }

    return result;
}
```