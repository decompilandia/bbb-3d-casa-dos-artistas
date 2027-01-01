# Relatório de tradução — `FUN_100af2e7`

## Nome provável
`ExtrairBitsSemConsumo` / leitura de `param_2` bits do fluxo de bits na posição atual (inferência). A função não altera o estado do fluxo (não há escritas em `param_1`), portanto parece uma extração/peek, não um consumo.

## Parâmetros
- `param_1`: ponteiro para estrutura de fluxo de bits (inferência).
- `param_2`: quantidade de bits a extrair (`n`).

## Retorno
- `uint`: valor extraído e mascarado com `param_2` bits.
- `0xffffffff`: quando não há dados suficientes (caso de erro/EOF, inferência).

## Passo a passo
1. Lê `iVar1 = param_1[1]`, interpretado como deslocamento de bits dentro do byte atual (inferência).
2. Calcula `iVar5 = param_2 + iVar1`, ou seja, bits solicitados mais deslocamento inicial.
3. Verifica limites:
   - Se `param_1[0] + 4 < param_1[4]`, considera que há bytes suficientes para leitura segura de até 4/5 bytes.
   - Caso contrário, exige `iVar5 + param_1[0] * 8 <= param_1[4] * 8`, ou seja, bits necessários dentro do tamanho total em bits.
   - Se nenhuma condição for atendida, retorna `0xffffffff`.
4. Obtém `pbVar2 = (byte *)param_1[3]`, usado como ponteiro para o byte atual (inferência).
5. Extrai o primeiro byte deslocado por `param_1[1] & 0x1f`.
6. Se `iVar5 > 8`, combina o próximo byte com deslocamento `8 - bitOffset`.
7. Se `iVar5 > 16`, combina o terceiro byte com deslocamento `16 - bitOffset`.
8. Se `iVar5 > 24`, combina o quarto byte com deslocamento `24 - bitOffset`.
9. Se `iVar5 > 32` e `iVar1 != 0`, combina o quinto byte com deslocamento `32 - bitOffset`.
10. Aplica máscara `DAT_100f5b50[param_2]`, provavelmente `(1 << param_2) - 1` (inferência).
11. Retorna o valor mascarado.

## Globais / estruturas (offsets observados)
Estrutura apontada por `param_1` (campos observados):
- `param_1[0]` (`*param_1`): posição atual em bytes / índice do byte atual (inferência).
- `param_1[1]`: deslocamento de bits dentro do byte atual, 0..7 (inferência).
- `param_1[3]`: ponteiro para byte atual do fluxo (inferência; usado diretamente, sem soma com `param_1[0]`).
- `param_1[4]`: tamanho total do buffer em bytes (inferência).

Global:
- `DAT_100f5b50`: tabela de máscaras `uint`, indexada por `param_2` (quantidade de bits), provavelmente `(1u << param_2) - 1` (inferência).

Observação: `*(byte *)(param_1 + 1)` acessa o byte baixo de `param_1[1]`, equivalente ao deslocamento de bits em arquitetura little-endian (inferência).

## Chamadas importantes
- Nenhuma chamada de função explícita.
- Acesso à tabela global `DAT_100f5b50`.

## Pseudocódigo limpo

```c
uint ExtrairBitsSemConsumo(int *stream, int nBits)
{
    int byteOffset = stream[1];          // deslocamento de bits no byte atual
    int totalBits = nBits + byteOffset;  // bits necessários incluindo offset
    uint value;

    // Verificação de limites
    if (!(stream[0] + 4 < stream[4]) &&
        !(totalBits + stream[0] * 8 <= stream[4] * 8)) {
        return 0xffffffffu; // dados insuficientes (inferência)
    }

    {
        byte *p = (byte *)stream[3]; // ponteiro para byte atual (inferência)

        value = (uint)(*p >> (byteOffset & 0x1f));

        if (totalBits > 8) {
            signed char c = (signed char)byteOffset;
            value |= (uint)p[1] << (8u - c & 0x1f);

            if (totalBits > 16) {
                value |= (uint)p[2] << (16u - c & 0x1f);

                if (totalBits > 24) {
                    value |= (uint)p[3] << (24u - c & 0x1f);

                    if (totalBits > 32 && byteOffset != 0) {
                        value |= (uint)p[4] << (32u - c & 0x1f);
                    }
                }
            }
        }
    }

    value &= ((uint *)DAT_100f5b50)[nBits]; // máscara para nBits bits (inferência)
    return value;
}
```