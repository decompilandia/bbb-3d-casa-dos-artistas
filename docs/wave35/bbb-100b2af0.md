# Relatório de tradução — `FUN_100b2af0`

## Nome provável
`ClassificarOuValidarImagemPorProfundidade` *(inferência)* — função que inspeciona uma imagem/texture conforme sua profundidade de bits e retorna um código de estado/categoria.

## Parâmetros
- `param_1` (`uint`): ponteiro/handle opaco para um objeto de imagem (inferência). É preservado em `uVar2` no início.

## Retorno
`undefined4` / `uint`: código de estado:
- `0`: caso válido específico para imagem de 1 bit (inferência).
- `1`: válido/sem verificação adicional para alguns casos, ou profundidade não tratada.
- `2`: válido para 16/24 bits, ou imagem de 32 bits sem alpha não nulo.
- `3`: inválido (paleta não conforme ou padrão de 1 bit inválido).
- `4`: imagem de 32 bits com pelo menos um byte de alpha não nulo.

## Passo a passo
1. Chama `FUN_100b2d3c(param_1)` para obter a profundidade de bits (`iVar3`).
2. Se a profundidade for `1`:
   - Obtém ponteiro de dados com `FUN_100b2e86(param_1)`.
   - Verifica se os três primeiros bytes são zero.
   - Se forem, avança 4 bytes e exige `pcVar7[6] == 0xFF`; também verifica condições adicionais em `pcVar7[5]` e no byte atual de `pcVar10`.
   - Pode retornar `1` nesse subcaso.
   - Depois verifica padrão oposto: bytes atuais em `-1`/`0xFF` e bytes em `+4,+5,+6` iguais a zero; se válido retorna `0`.
   - Caso contrário retorna `3`.
3. Se a profundidade for `4` ou `8`:
   - Obtém ponteiro de dados/paleta com `FUN_100b2e86(param_1)`.
   - Obtém quantidade de entradas com `FUN_100b2d97(param_1)`.
   - Para cada entrada de 4 bytes, exige:
     - byte no offset `2` == byte no offset `1`;
     - byte no offset `2` == byte no offset `0`;
     - byte no offset `2` == índice da entrada.
   - Se alguma entrada falhar, retorna `3`.
   - Se todas passarem, retorna `1`.
4. Se a profundidade for `0x10` (16) ou `0x18` (24):
   - Não faz validação adicional; retorna `2`.
5. Se a profundidade for `0x20` (32):
   - Obtém quantidade de linhas/frames com `FUN_100b2d26(uVar2)`.
   - Para cada índice de linha:
     - Obtém ponteiro da linha com `FUN_100b2e2f(uVar2, índice)`.
     - Obtém largura com `FUN_100b2d10(uVar2)`.
     - Para cada pixel, verifica o byte no offset `+3` (provável canal alpha).
     - Se algum for diferente de zero, retorna `4`.
   - Se nenhum alpha não nulo for encontrado, retorna `2`.
6. Para qualquer outra profundidade:
   - Retorna `1`.

## Globais / estruturas
Não há acesso direto a globais visíveis no trecho. A função opera sobre estrutura opaca recebida em `param_1`, acessando campos indiretamente por funções auxiliares.

Offsets observados nos buffers retornados:
- Buffer de 1 bit: bytes nos offsets `0, 1, 2, 4, 5, 6` são testados.
- Entrada de paleta de 4/8 bits: estrutura de 4 bytes; offsets `0, 1, 2` dentro de cada entrada são comparados.
- Pixel de 32 bits: offset `+3` dentro de cada pixel de 4 bytes é tratado como alpha (inferência).

## Chamadas importantes
- `FUN_100b2d3c(param_1)`: provável `ObterProfundidadeDeBits` (inferência).
- `FUN_100b2e86(param_1)`: provável `ObterPonteiroDeDados` (inferência).
- `FUN_100b2d97(param_1)`: provável `ObterQuantidadeDeEntradasDePaleta` (inferência).
- `FUN_100b2d26(uVar2)`: provável `ObterQuantidadeDeLinhas` ou `ObterQuantidadeDeFrames` (inferência).
- `FUN_100b2e2f(uVar2, índice)`: provável `ObterPonteiroDaLinha` (inferência).
- `FUN_100b2d10(uVar2)`: provável `ObterLargura` (inferência).

## Pseudocódigo limpo

```c
uint ClassificarOuValidarImagemPorProfundidade(uint imagem)
{
    uint original = imagem;
    uint bpp = ObterProfundidadeDeBits(imagem);

    if (bpp == 1) {
        char *p = (char *)ObterPonteiroDeDados(imagem);
        char c = p[2];

        if (c == 0 && p[1] == 0 && p[0] == 0) {
            char *q = p + 4;

            if (p[6] != (char)0xFF)
                return 3;

            c = (char)0xFF;
            if (p[5] == (char)0xFF && q[0] == (char)0xFF)
                return 1;
        }

        if (c == (char)0xFF && q[1] == (char)0xFF && q[0] == (char)0xFF &&
            q[6] == 0 && q[5] == 0 && q[4] == 0) {
            return 0;
        }

        return 3;
    }

    if (bpp == 4 || bpp == 8) {
        byte *p = (byte *)ObterPonteiroDeDados(imagem);
        uint count = ObterQuantidadeDeEntradasDePaleta(imagem);
        uint i = 0;

        while (i < count) {
            byte v = p[2];

            if (v != p[1] || v != p[0] || v != (byte)i)
                return 3;

            p += 4;
            i++;
        }

        return 1;
    }

    if (bpp == 0x10 || bpp == 0x18)
        return 2;

    if (bpp == 0x20) {
        uint height = ObterQuantidadeDeLinhas(original);
        uint y = 0;

        while (y < height) {
            char *row = (char *)ObterPonteiroDaLinha(original, y);
            uint width = ObterLargura(original);
            uint x = 0;

            while (x < width) {
                if (row[3] != 0)
                    return 4;

                x++;
                row += 4;
            }

            y++;
        }

        return 2;
    }

    return 1;
}
```