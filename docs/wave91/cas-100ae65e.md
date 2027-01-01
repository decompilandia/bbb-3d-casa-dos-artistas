# Relatório de função decompilada

## Nome provável
`ReadOrRleDecodeBytes` (inferência): lê bytes de uma fonte via callback e, opcionalmente, decodifica um fluxo RLE simples para um buffer de destino.

## Assinatura observada
```c
ushort __thiscall FUN_100ae65e(
    uint3 param_1,          // provavelmente `this`/ponteiro não usado diretamente, exceto como armazenamento temporário
    undefined4 *param_2,    // ponteiro para estrutura/objeto cujo campo 0 é função de leitura
    undefined4 param_3,     // contexto/stream passado à função de leitura
    int param_4,            // buffer de destino
    short param_5,          // quantidade de bytes a produzir/ler
    int param_6             // modo: 0 = leitura direta; !=0 = decodificação RLE
);
```

## Parâmetros
- `param_1`: valor armazenado em `uStack_8`; usado apenas como espaço temporário de 4 bytes, com leitura no byte de offset `+3`. Pode ser `this` devido a `__thiscall` (inferência).
- `param_2`: ponteiro para estrutura cujo primeiro membro (`offset 0`) é um ponteiro de função de leitura.
- `param_3`: argumento repassado à função de leitura, provavelmente stream/arquivo/contexto.
- `param_4`: buffer de saída.
- `param_5`: quantidade de bytes a processar.
- `param_6`: se zero, faz leitura direta; caso contrário, decodifica RLE.

## Passo a passo
1. Inicializa `uVar1 = 0` (contador de bytes produzidos) e `bVar3 = 0` (contador de repetição RLE restante).
2. Armazena `param_1` em `uStack_8`.
3. Se `param_6 == 0`:
   - Chama indiretamente `(*param_2)(param_4, param_5, 1, param_3)`.
   - Interpretação provável: leitura direta de `param_5` bytes para `param_4`.
   - Retorna o valor retornado por essa chamada como `ushort`.
4. Se `param_6 != 0` e `param_5 != 0`:
   - Cria/usa contador `_param_5`, inicialmente equivalente a `param_5`.
   - Entra em loop até `_param_5 == 0`.
   - Se `bVar3 == 0`, precisa obter novo token RLE:
     - Lê 1 byte em `uStack_8 + 3`.
     - Se os dois bits mais significativos do byte forem `11` (`& 0xC0 == 0xC0`):
       - `bVar3 = byte & 0x3F` (quantidade de repetições, 0..63).
       - Lê mais 1 byte em `uStack_8 + 3`; esse byte será o valor repetido.
     - Caso contrário:
       - `bVar3 = 1`, e o byte lido é tratado como literal único.
   - Decrementa `bVar3`.
   - Incrementa `uVar1`.
   - Decrementa `_param_5`.
   - Escreve o byte atual em `param_4[uVar1_anterior]`.
5. Retorna `uVar1`, quantidade de bytes escritos/produzidos.

## Globais / estruturas / offsets
- Nenhum global claramente referenciado, exceto possível contador `_param_5` (inferência: pode ser cópia local de `param_5`, não global confirmado).
- `param_2` aponta para estrutura/objeto com função de leitura no offset `0`: `*(code *)*param_2`.
- Buffer temporário de 1 byte localizado em `(int)&uStack_8 + 3`, ou seja, o byte mais significativo de `uStack_8`.
- Destino de escrita: `param_4 + uVar2`, onde `uVar2` é o valor anterior de `uVar1`.
- Bits do token RLE:
  - `0xC0`: máscara dos dois bits superiores.
  - `0x3F`: máscara da contagem de repetição.

## Chamadas importantes
- Chamada indireta via `*param_2`, com assinatura observada:
  ```c
  (*param_2)(ponteiro_destino, tamanho, quantidade, param_3)
  ```
  Provável função de leitura estilo `fread`/callback de stream (inferência).
- No modo direto: `(*param_2)(param_4, param_5, 1, param_3)`.
- No modo RLE: duas chamadas de 1 byte:
  - `(*param_2)(&uStack_8 + 3, 1, 1, param_3)` para ler token/valor.

## Pseudocódigo limpo
```c
ushort ReadOrRleDecodeBytes(void *thisOrTemp,
                           ReadFn **readerObj,
                           void *stream,
                           unsigned char *dst,
                           short count,
                           int useRle)
{
    ushort produced = 0;
    unsigned char repeatLeft = 0;
    uint temp = (uint)thisOrTemp;

    if (useRle == 0) {
        return (ushort)((*readerObj)->read)(dst, count, 1, stream);
    }

    if (count != 0) {
        ushort remaining = (ushort)(count - 1) + 1; // equivalente a count, conforme código

        while (remaining != 0) {
            if (repeatLeft == 0) {
                (*readerObj)->read((unsigned char *)&temp + 3, 1, 1, stream);

                if ((((unsigned char)(temp >> 24)) & 0xC0) == 0xC0) {
                    repeatLeft = ((unsigned char)(temp >> 24)) & 0x3F;
                    (*readerObj)->read((unsigned char *)&temp + 3, 1, 1, stream);
                } else {
                    repeatLeft = 1;
                }
            }

            unsigned int index = produced;
            repeatLeft--;
            produced++;
            remaining--;

            dst[index] = (unsigned char)(temp >> 24);
        }
    }

    return produced;
}
```