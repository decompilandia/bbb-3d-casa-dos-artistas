# Relatório de tradução

## Nome provável (inferência)
`RegistrarTeclaEClassificar` — armazena um código de tecla e classifica/mapeia esse código em uma categoria/valor derivado.

## Parâmetros
- `param_1` (`uint`): provavelmente código de tecla (key code) a ser processado.

## Passo a passo
1. Obtém um ponteiro para uma variável global via `FUN_1009dd26()`.
2. Armazena `param_1` nessa variável global.
3. Percorre uma tabela de pares em `DAT_101143f0`, do início até antes de `0x10114558`.
   - Cada entrada tem 8 bytes: chave em `+0` e valor em `+4`.
   - Se `param_1` for igual à chave da entrada atual, obtém outro ponteiro via `FUN_1009dd1d()`, armazena o valor correspondente e retorna.
4. Se não encontrou na tabela:
   - Se `param_1` estiver no intervalo `0x13..0x24` (exclusivo nas bordas `0x12` e `0x25`), armazena `0x0D` (13) e retorna.
   - Se `param_1` estiver no intervalo `0xBC..0xCA` (exclusivo nas bordas `0xBB` e `0xCB`), armazena `0x08` (8) e retorna.
   - Caso contrário, armazena `0x16` (22) e retorna.

## Globais / estruturas (offsets)
- `DAT_101143f0`: início de tabela de mapeamento.
- `0x10114558`: limite exclusivo da tabela.
- Estrutura da tabela: pares de 8 bytes:
  - offset `+0`: código de tecla (`uint`)
  - offset `+4`: valor/categoria mapeado (`uint`/`undefined4`)
- Tamanho aproximado da tabela: `0x10114558 - 0x101143f0 = 0x168` bytes = 45 entradas de 8 bytes.
- `FUN_1009dd26()`: acessor para uma variável global onde o código de tecla é armazenado (endereço exato não fornecido).
- `FUN_1009dd1d()`: acessor para uma variável global onde o valor/categoria mapeado é armazenado (endereço exato não fornecido).

## Chamadas importantes
- `FUN_1009dd26()`: retorna ponteiro para global de código de tecla.
- `FUN_1009dd1d()`: retorna ponteiro para global de valor/categoria mapeado.

## Pseudocódigo limpo

```c
void RegistrarTeclaEClassificar(uint codigoTecla)
{
    uint *pCodigoTecla = FUN_1009dd26();
    *pCodigoTecla = codigoTecla;

    uint *pEntrada = &DAT_101143f0;
    int indice = 0;

    while ((int)pEntrada < 0x10114558) {
        if (codigoTecla == *pEntrada) {
            undefined4 *pCategoria = FUN_1009dd1d();
            *pCategoria = (&DAT_101143f4)[indice * 2];
            return;
        }

        pEntrada += 2; // avança 8 bytes: próximo par
        indice++;
    }

    undefined4 *pCategoria = FUN_1009dd1d();

    if (codigoTecla > 0x12 && codigoTecla < 0x25) {
        *pCategoria = 0x0D;
        return;
    }

    if (codigoTecla > 0xBB && codigoTecla < 0xCB) {
        *pCategoria = 0x08;
        return;
    }

    *pCategoria = 0x16;
}
```