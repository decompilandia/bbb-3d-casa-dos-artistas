# Relatório de tradução da função `FUN_100b1cdd`

## Nome provável (inferência)
`ObterDadosDeSuperficieBloqueada` / wrapper interno de acesso a dados de vértices de superfície.

## Assinatura observada
```c
undefined4 FUN_100b1cdd(
    int param_1,
    int param_2,
    undefined4 *param_3,
    uint *param_4,
    int *param_5
);
```

## Parâmetros
- `param_1`: provável handle/objeto de malha ou contexto associado; é validado como não nulo, mas não é dereferenciado no corpo (inferência).
- `param_2`: provável ponteiro para estrutura de superfície/malha; contém flags, contagem e ponteiros de dados (inferência).
- `param_3`: ponteiro de saída para um dado principal da superfície; no caso `param_2+0x19 == 3`, recebe o ponteiro em `param_2+0x4c`; caso contrário, recebe `0` (inferência).
- `param_4`: ponteiro de saída para a quantidade de vértices, lida como `ushort` em `param_2+0x16` (inferência).
- `param_5`: ponteiro de saída para um ponteiro de dados de vértices, calculado como `param_2 + 0x50` (inferência de endereço de campo/estrutura).

## Retorno
- `0` se a validação inicial falhar.
- `0x10` (16) quando pelo menos uma saída válida é preenchida (inferência de constante de status/tamanho).

## Passo a passo
1. Inicializa o resultado como `0`.
2. Verifica se `param_1 != 0`, `param_2 != 0` e se o byte em `param_2 + 0x08` possui o bit `0x10` ativo.
3. Se a validação falhar, retorna `0`.
4. Se `*(char *)(param_2 + 0x19) == 3`:
   - Se `param_3 != NULL`, escreve `*(param_2 + 0x4c)` em `*param_3` e define resultado como `0x10`.
   - Se `param_5 != NULL`, escreve `param_2 + 0x50` em `*param_5`.
5. Caso contrário:
   - Se `param_5 != NULL`, escreve `param_2 + 0x50` em `*param_5` e define resultado como `0x10`.
   - Se `param_3 != NULL`, escreve `0` em `*param_3`.
6. Se `param_4 != NULL`, escreve `(uint)*(ushort *)(param_2 + 0x16)` em `*param_4` e define resultado como `0x10`.
7. Retorna o resultado.

## Estrutura/offsets inferidos
- `param_2 + 0x08`: byte de flags; o bit `0x10` indica elegibilidade/estado válido para a operação (inferência).
- `param_2 + 0x16`: `ushort` com a quantidade de vértices (inferência).
- `param_2 + 0x19`: `char` com modo/tipo/estado da superfície (inferência).
- `param_2 + 0x4c`: ponteiro para dados associados, possivelmente cores de vértices, usado quando o modo é `3` (inferência).
- `param_2 + 0x50`: ponteiro/base de dados de vértices (inferência).

## Chamadas importantes
- Nenhuma chamada de função é realizada no corpo observado.

## Pseudocódigo limpo
```c
uint ObterDadosDeSuperficieBloqueada(
    int meshOuContexto,
    int superficie,
    uint *saidaPrincipal,
    uint *saidaQuantidadeVertices,
    int *saidaPonteiroVertices
)
{
    uint resultado = 0;

    if (meshOuContexto != 0 &&
        superficie != 0 &&
        (*(unsigned char *)(superficie + 0x08) & 0x10) != 0)
    {
        if (*(signed char *)(superficie + 0x19) == 3)
        {
            if (saidaPrincipal != NULL)
            {
                *saidaPrincipal = *(uint *)(superficie + 0x4c);
                resultado = 0x10;
            }

            if (saidaPonteiroVertices != NULL)
            {
                *saidaPonteiroVertices = superficie + 0x50;
            }
        }
        else
        {
            if (saidaPonteiroVertices != NULL)
            {
                *saidaPonteiroVertices = superficie + 0x50;
                resultado = 0x10;
            }

            if (saidaPrincipal != NULL)
            {
                *saidaPrincipal = 0;
            }
        }

        if (saidaQuantidadeVertices != NULL)
        {
            *saidaQuantidadeVertices = (uint)*(unsigned short *)(superficie + 0x16);
            resultado = 0x10;
        }
    }

    return resultado;
}
```