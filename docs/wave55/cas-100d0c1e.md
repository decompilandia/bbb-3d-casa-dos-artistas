# Relatório de `FUN_100d0c1e`

## Nome provável (inferência)
`AtualizarFatorDeInterpolacao` / `SetBlendFactor` — atualiza um fator de interpolação `0..255` em um dos dois blocos de uma estrutura iterada por contador global.

## Parâmetros
- `param_1`: `int` — seletor de bloco/canal. Tratado apenas para `0` e `1`; outros valores não alteram campos.
- `param_2`: `int` — fator de interpolação, usado em divisão por `0xff` (`255`).

## Globais e estruturas
- `DAT_1010039c`: ponteiro de função sem argumentos que retorna `int`; usado como contador de estruturas (inferência).
- `DAT_10138c58`: base do array de estruturas. Cada elemento tem `77` ints (`0x4d`), ou seja, `308` bytes (inferência).
- O ponteiro de iteração `piVar3` aponta para o campo de índice `26` de cada elemento. Portanto, os offsets abaixo são relativos a esse ponteiro; os índices entre colchetes são relativos ao início do elemento.

### Layout inferido por elemento (`77` ints)
| Índice no elemento | Acesso no código | Significado provável |
|---|---:|---|
| `0` | `piVar3[-0x1a]` | identificador/handle passado a `FUN_100d0ae6` |
| `1..37` | `piVar3 + -0x19` até `+11` | bloco A, copiado para `aiStack_ac` no caso `0` |
| `26` | `*piVar3` | valor base da interpolação do caso `0` |
| `27` | `piVar3[1]` | valor final da interpolação do caso `0` |
| `38..74` | `piVar3 + 0xc` até `+0x30` | bloco B, copiado para `aiStack_ac` no caso `1` |
| `63` | `piVar3[0x25]` | valor base da interpolação do caso `1` |
| `64` | `piVar3[0x26]` | valor final da interpolação do caso `1` |
| `75` | `piVar3[0x31]` | fator armazenado quando `param_1 == 0` |
| `76` | `piVar3[0x32]` | fator armazenado quando `param_1 == 1` |

## Chamadas importantes
- `(*DAT_1010039c)()`: obtém a quantidade de estruturas a processar.
- `FUN_100d0ae6(iVar1)`: chamada com o campo `0` da estrutura atual, após a cópia do bloco selecionado.

## Passo a passo
1. Obtém `local_8 = (*DAT_1010039c)()`.
2. Inicializa `piVar3 = &DAT_10138c58`.
3. Enquanto `local_8 > 0`:
   - Se `param_1 == 0`:
     1. Calcula `iStack_18 = ((campo_27 - campo_26) * param_2) / 255 + campo_26`.
     2. Obtém `iVar1 = campo_0`.
     3. Copia `37` ints do bloco A para `aiStack_ac`.
     4. Chama `FUN_100d0ae6(iVar1)`.
     5. Define `campo_75 = param_2`.
   - Senão, se `param_1 == 1`:
     1. Calcula `iStack_18 = ((campo_64 - campo_63) * param_2) / 255 + campo_63`.
     2. Obtém `iVar1 = campo_0`.
     3. Copia `37` ints do bloco B para `aiStack_ac`.
     4. Chama `FUN_100d0ae6(iVar1)`.
     5. Define `campo_76 = param_2`.
   - Avança `piVar3` em `77` ints.
   - Decrementa `local_8`.
4. Retorna.

## Observações
- `iStack_18` é calculado, mas não é usado no trecho visível (inferência: variável temporária ou código morto).
- `aiStack_ac` recebe a cópia do bloco selecionado, mas seu endereço não é passado visivelmente a `FUN_100d0ae6` (inferência: pode ser buffer auxiliar, estado implícito ou artefato de decompilação).
- A divisão por `0xff` assume `param_2` no intervalo `0..255` (inferência).

## Pseudocódigo limpo

```c
void FUN_100d0c1e(int param_1, int param_2)
{
    int count = (*DAT_1010039c)();
    int *p = &DAT_10138c58; /* aponta para campo de índice 26 de cada elemento */

    while (count > 0) {
        if (param_1 == 0) {
            int interpolated = ((p[1] - p[0]) * param_2) / 0xff + p[0];
            int id = p[-26];

            /* copia 37 ints: campos 1..37 do elemento */
            int block_a[37];
            for (int i = 0; i < 37; i++) {
                block_a[i] = p[-25 + i];
            }

            FUN_100d0ae6(id);
            p[49] = param_2; /* campo 75 do elemento */
        }
        else if (param_1 == 1) {
            int interpolated = ((p[38] - p[37]) * param_2) / 0xff + p[37];
            int id = p[-26];

            /* copia 37 ints: campos 38..74 do elemento */
            int block_b[37];
            for (int i = 0; i < 37; i++) {
                block_b[i] = p[12 + i];
            }

            FUN_100d0ae6(id);
            p[50] = param_2; /* campo 76 do elemento */
        }

        p += 0x4d; /* próximo elemento: 77 ints */
        count--;
    }
}
```