# Relatório de decompilação — `FUN_1007af3a`

## Nome provável (inferência)
`CharType` / `bbCharType` / consulta de propriedades de caractere: retorna bits de classificação de um caractere mascarados por `param_3`.

## Assinatura observada
```c
uint __thiscall FUN_1007af3a(undefined4 param_1, int param_2, uint param_3)
```

- `param_1`: valor de 32 bits usado como base para montar um buffer temporário local; em `__thiscall` corresponde ao `this` segundo o Ghidra, mas aqui é tratado como valor inteiro (inferência).
- `param_2`: código de entrada; também é usado como saída parcial, pois sua metade alta (`param_2._2_2_`) recebe o resultado da conversão/consulta no caminho de caracteres não diretos.
- `param_3`: máscara de bits aplicada ao resultado final.

## Passo a passo
1. Se `param_2 + 1 < 0x101`, ou seja, `param_2` está no intervalo `0..255`, faz lookup direto:
   - lê `ushort` em `PTR_DAT_100e549c + param_2 * 2`;
   - armazena esse valor na metade alta de `param_2` (`param_2._2_2_`).
2. Caso contrário (`param_2 >= 256`):
   - consulta o byte em `PTR_DAT_100e549c[(param_2 >> 8 & 0xff) * 2 + 1]`;
   - testa o bit `0x80` desse byte:
     - se zero: monta `local_8` com 1 byte útil, derivado do byte baixo de `param_2`, preservando bytes altos de `param_1`; define comprimento `1`;
     - se não zero: monta `local_8` com 2 bytes, com os bytes de `param_2` invertidos, preservando o byte mais alto de `param_1`; define comprimento `2`;
   - chama `FUN_1008433f(1, &local_8, comprimento, (int)&param_2 + 2, 0, 0, 1)`;
   - se essa chamada retornar `0`, a função retorna `0`;
   - caso contrário, o resultado fica na metade alta de `param_2`.
3. Retorna `param_2._2_2_ & param_3`.

## Globais e estruturas
- `PTR_DAT_100e549c`: ponteiro global para tabela de propriedades de caracteres.
  - Para `0..255`: array de `ushort`, acesso em `PTR_DAT_100e549c + param_2 * 2`.
  - Para bytes altos: acesso a byte em `PTR_DAT_100e549c[(param_2 >> 8 & 0xff) * 2 + 1]`; o bit `0x80` indica se o byte alto é tratado como lead byte de sequência de 2 bytes (inferência).
- `FUN_1008433f`: função auxiliar de conversão/consulta; recebe buffer local, comprimento e escreve resultado na metade alta de `param_2`.
- `param_2._2_2_`: notação Ghidra para campo de 16 bits no offset `+2` de `param_2`, ou seja, a metade alta do `int` em little-endian.
- `local_8`: `undefined4` temporário usado como buffer de entrada para `FUN_1008433f`.

## Chamadas importantes
- `FUN_1008433f(1, &local_8, uVar2, (int)&param_2 + 2, 0, 0, 1)`: conversão/consulta do caractere não diretamente tabelado; retorno `0` indica falha.

## Pseudocódigo limpo
```c
uint FUN_1007af3a(uint param_1, int param_2, uint param_3)
{
    uint resultado;

    if ((uint)(param_2 + 1) < 0x101) {          // param_2 em 0..255
        resultado = *(ushort *)(PTR_DAT_100e549c + param_2 * 2);
        param_2 = (param_2 & 0x0000ffff) | (resultado << 16);
    } else {
        uint comprimento;
        uint temp;

        if ((PTR_DAT_100e549c[((param_2 >> 8) & 0xff) * 2 + 1] & 0x80) == 0) {
            temp = (param_1 & 0xffff0000) | (param_2 & 0xff);
            comprimento = 1;
        } else {
            ushort invertido = (ushort)(((param_2 & 0xff) << 8) |
                                       ((param_2 >> 8) & 0xff));
            temp = (param_1 & 0xff000000) | invertido;
            comprimento = 2;
        }

        if (FUN_1008433f(1, &temp, comprimento,
                          (int)&param_2 + 2, 0, 0, 1) == 0) {
            return 0;
        }

        resultado = (ushort)(param_2 >> 16); // param_2._2_2_
    }

    return resultado & param_3;
}
```