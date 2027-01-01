# Relatório de função decompilada

## Nome provável
`TraduzirCodigoDeTecla` / `MapearTeclaParaCodigoInterno` (inferência)

## Parâmetros
- `param_1` (`uint`): código de tecla/entrada recebido; é armazenado bruto e depois traduzido para um código interno.

## Passo a passo
1. Obtém um ponteiro para uma global via `FUN_1007ab4a()` e armazena `param_1` nela (código bruto).
2. Percorre uma tabela de mapeamento em `DAT_100e5220`, com limite exclusivo `0x100e5388`.
   - Cada entrada ocupa 8 bytes: chave em `+0`, valor em `+4`.
   - Se `param_1` for igual à chave da entrada atual, obtém ponteiro via `FUN_1007ab41()` e grava o valor mapeado correspondente; retorna.
3. Se não houver correspondência exata, aplica regras por faixa:
   - Se `18 < param_1 < 37` (`0x12 < param_1 < 0x25`), grava `13` (`0xd`).
   - Senão, se `187 < param_1 < 203` (`0xbb < param_1 < 0xcb`), grava `8`.
   - Senão, grava `22` (`0x16`).

## Globais / estruturas / offsets
- `FUN_1007ab4a()` retorna `uint *`: ponteiro para global que recebe o código bruto (`param_1`).
- `FUN_1007ab41()` retorna `undefined4 *`: ponteiro para global que recebe o código traduzido.
- Tabela de mapeamento:
  - Base: `DAT_100e5220`
  - Limite de percurso: `< 0x100e5388`
  - Tamanho percorrido: `0x168` bytes = 45 entradas de 8 bytes
  - Chave da entrada: offset `+0` dentro da entrada
  - Valor da entrada: offset `+4` dentro da entrada, acessado como `(&DAT_100e5224)[iVar3 * 2]`
- Constantes de faixa:
  - `0x12` = 18, `0x25` = 37
  - `0xbb` = 187, `0xcb` = 203
- Valores gravados por padrão:
  - `0xd` = 13
  - `8`
  - `0x16` = 22

## Chamadas importantes
- `FUN_1007ab4a()`: obtém destino do código bruto.
- `FUN_1007ab41()`: obtém destino do código traduzido.
- Acesso direto à tabela estática `DAT_100e5220` até `DAT_100e5388`.

## Pseudocódigo limpo
```c
void TraduzirCodigoDeTecla(uint codigoBruto)
{
    uint *destinoBruto = FUN_1007ab4a();
    int indice = 0;

    *destinoBruto = codigoBruto;

    uint *entrada = &DAT_100e5220;
    while ((int)entrada < 0x100e5388) {
        if (codigoBruto == *entrada) {
            undefined4 *destinoTraduzido = FUN_1007ab41();
            *destinoTraduzido = (&DAT_100e5224)[indice * 2];
            return;
        }

        entrada += 2; // avança 8 bytes: próxima entrada
        indice++;
    }

    undefined4 *destinoTraduzido = FUN_1007ab41();

    if (codigoBruto > 0x12 && codigoBruto < 0x25) {
        *destinoTraduzido = 0xd;
        return;
    }

    if (codigoBruto > 0xbb && codigoBruto < 0xcb) {
        *destinoTraduzido = 8;
        return;
    }

    *destinoTraduzido = 0x16;
}
```