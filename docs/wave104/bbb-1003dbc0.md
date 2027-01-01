# Relatório de função decompilada

## Nome provável
`FUN_1003dbc0` — provavelmente uma função de comparação de distância entre um ponto global e posições retornadas por `FUN_10047610` (inferência).

## Assinatura provável
```c
int FUN_1003dbc0(void);
```

## Parâmetros
- Nenhum parâmetro explícito.

## Retorno
- `1` se a distância do ponto global à primeira posição obtida for menor que a distância à segunda posição obtida.
- `0` caso contrário.

## Passo a passo
1. Chama `FUN_10047610()` e obtém um ponteiro/estrutura em `iVar7`.
2. Lê os campos de posição nos offsets `0x24`, `0x28` e `0x2c` dessa estrutura.
3. Calcula a diferença entre o ponto global `_DAT_100fb32c`, `_DAT_100fb330`, `_DAT_100fb334` e essa posição.
4. Chama novamente `FUN_10047610()` e repete a leitura da posição.
5. Calcula a segunda distância.
6. Compara as duas distâncias euclidianas.
7. Retorna `1` se a primeira for menor; caso contrário retorna `0`.

## Globais e estruturas
- `_DAT_100fb32c`, `_DAT_100fb330`, `_DAT_100fb334`: provavelmente componentes X, Y e Z de um ponto/vetor global (inferência).
- Estrutura retornada por `FUN_10047610()`:
  - offset `0x24`: componente X da posição (inferência).
  - offset `0x28`: componente Y da posição (inferência).
  - offset `0x2c`: componente Z da posição (inferência).

## Chamadas importantes
- `FUN_10047610()`: chamada duas vezes; retorna um ponteiro/estrutura cujos offsets `0x24`, `0x28` e `0x2c` são usados como posição. O motivo da chamada duplicada não é claro no código decompilado; pode haver efeito colateral ou dependência de estado global (inferência).

## Observação
A função chama `FUN_10047610()` duas vezes com a mesma assinatura. Se a função for determinística e sem efeitos colaterais, as duas distâncias seriam iguais e o resultado seria sempre `0`. Portanto, é provável que haja estado global alterado entre as chamadas ou que o decompilador tenha simplificado algo (inferência).

## Pseudocódigo limpo
```c
int FUN_1003dbc0(void)
{
    void *obj1 = FUN_10047610();

    float dx1 = _DAT_100fb32c - *(float *)((char *)obj1 + 0x24);
    float dy1 = _DAT_100fb330 - *(float *)((char *)obj1 + 0x28);
    float dz1 = _DAT_100fb334 - *(float *)((char *)obj1 + 0x2c);

    void *obj2 = FUN_10047610();

    float dx2 = _DAT_100fb32c - *(float *)((char *)obj2 + 0x24);
    float dy2 = _DAT_100fb330 - *(float *)((char *)obj2 + 0x28);
    float dz2 = _DAT_100fb334 - *(float *)((char *)obj2 + 0x2c);

    float dist1 = sqrtf(dx1 * dx1 + dy1 * dy1 + dz1 * dz1);
    float dist2 = sqrtf(dx2 * dx2 + dy2 * dy2 + dz2 * dz2);

    if (dist1 < dist2) {
        return 1;
    }

    return 0;
}
```