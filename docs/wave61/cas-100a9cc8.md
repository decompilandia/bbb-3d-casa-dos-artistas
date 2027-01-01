# Relatório de tradução — `FUN_100a9cc8`

## Nome provável (inferência)
`AppendOctalDigitsToBuffer` / `FormatIntegerAsOctalGlyphs` — converte um inteiro sem sinal/sinalizado em dígitos octais (base 8), do menos significativo para o mais significativo, e acrescenta ao buffer apontado por `param_1` um registro de 12 bytes para cada dígito não zero. Tabelas diferentes são usadas para valores positivos e negativos.

## Parâmetros
- `param_1`: `undefined2 *` — ponteiro para buffer/estrutura de saída; `*param_1` parece ser contador/tamanho atual, zerado quando `param_3 == 0`.
- `param_2`: `uint` — valor a converter. Se negativo, é negado e usa tabela alternativa.
- `param_3`: `int` — flag de reinício: se `0`, zera `*param_1` antes da conversão.

## Passo a passo
1. Inicializa `iVar3 = 0x101176b0` como base da tabela para valores positivos.
2. Se `param_2 == 0`, não faz nada.
3. Se `param_2 < 0`:
   - `param_2 = -param_2`;
   - `iVar3 = 0x10117810` (tabela para caso negativo, inferência).
4. Se `param_3 == 0`, zera `*param_1`.
5. Enquanto `param_2 != 0`:
   - Avança a tabela da posição atual: `iVar3 += 0x54`.
   - Extrai o próximo dígito octal:
     - `uVar1 = param_2 >> 3`;
     - `uVar2 = param_2 & 7`;
     - `param_2 = uVar1`.
   - Se o dígito `uVar2 != 0`:
     - Calcula ponteiro para o registro do dígito: `puVar4 = iVar3 + uVar2 * 0x0c`.
     - Se a primeira word do registro for maior que `0x7fff`:
       - Copia os 12 bytes para variáveis locais;
       - Decrementa em 1 o campo dword localizado no offset `+2` do registro;
       - Usa o endereço da cópia local.
     - Chama `FUN_100a9aa8(param_1, puVar4)` para acrescentar o registro ao buffer.
6. Retorna.

## Globais / estruturas (offsets observados)
- `0x101176b0`: base da tabela para valores positivos.
- `0x10117810`: base da tabela para valores negativos.
- Stride por posição decimal/octal: `0x54` bytes.
- Registros por dígito: `0x0c` bytes (12 bytes), indexados por `dígito * 0x0c`, para dígitos `1..7`; dígito `0` é ignorado.
- Limiar de ajuste: `0x7fff` na primeira word do registro.
- Campo ajustado quando o limiar é excedido: dword no offset `+2` do registro de 12 bytes, decrementado em 1.
- `FUN_100a9aa8`: função de acréscimo/append ao buffer `param_1`.

## Chamadas importantes
- `FUN_100a9aa8(param_1, puVar4)`: acrescenta o registro de 12 bytes selecionado ao buffer de saída.

## Pseudocódigo limpo
```c
void FUN_100a9cc8(uint16 *outBuffer, uint value, int resetFlag)
{
    int tableBase = 0x101176b0;

    if (value != 0) {
        if ((int)value < 0) {
            value = -value;
            tableBase = 0x10117810;
        }

        if (resetFlag == 0) {
            *outBuffer = 0;
        }

        while (value != 0) {
            tableBase += 0x54;

            uint nextValue = value >> 3;
            uint digit = value & 7;
            value = nextValue;

            if (digit != 0) {
                Record12 *record = (Record12 *)(tableBase + digit * 0x0c);

                if (record->word0 > 0x7fff) {
                    Record12 temp = *record;
                    temp.dwordAtOffset2 -= 1;
                    record = &temp;
                }

                FUN_100a9aa8(outBuffer, record);
            }
        }
    }
}
```