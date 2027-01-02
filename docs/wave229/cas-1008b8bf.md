# Relatório de função

## Nome provável
`FUN_1008b8bf` — função sem nome simbólico disponível; possível wrapper/registrador de rotina (inferência).

## Assinatura
```c
void FUN_1008b8bf(void);
```

## Parâmetros
- Nenhum parâmetro visível no decompilado.

## Passo a passo
1. Chama `FUN_10099434`, passando o endereço do rótulo/código `LAB_1008b8cb` (`&LAB_1008b8cb`).
2. Retorna sem valor adicional.

## Globais / estruturas (offsets)
- Nenhuma global ou estrutura identificável diretamente no trecho fornecido.
- Endereço de rótulo usado como argumento: `0x1008b8cb` (`LAB_1008b8cb`).

## Chamadas importantes
- `FUN_10099434` — chamada com ponteiro para `LAB_1008b8cb`.

## Pseudocódigo limpo
```c
void FUN_1008b8bf(void)
{
    FUN_10099434(&LAB_1008b8cb);
}
```