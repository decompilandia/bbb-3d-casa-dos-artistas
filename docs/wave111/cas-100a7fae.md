# Relatório de função decompilada

## Nome provável (inferência)
`LimparBitsPosterioresEObterBitAnterior` — operação sobre bitset de 96 bits que limpa os bits posteriores a um índice e, em certas condições, retorna o bit ativo anterior.

## Assinatura
```c
uint32_t FUN_100a7fae(void *param_1, int param_2);
```

## Parâmetros
- `param_1`: ponteiro para estrutura/array de 3 palavras de 32 bits (12 bytes), usada como bitset de 96 bits (inferência).
- `param_2`: índice de bit no intervalo 0..95 (inferência).

## Retorno
- `uint32_t`: normalmente `0`; pode retornar o resultado de `FUN_100a7f58` quando o bit `param_2` está ativo e não há bits ativos após ele (inferência).

## Passo a passo
1. Inicializa `local_8 = 0`.
2. Calcula a palavra alvo: `param_1 + (param_2 / 32) * 4`.
3. Calcula a posição do bit dentro da palavra: `31 - (param_2 % 32)`.
4. Testa se o bit `param_2` está ativo.
5. Se estiver ativo e `FUN_100a7f0f(param_1, param_2 + 1)` retornar `0`, então chama `FUN_100a7f58(param_1, param_2 - 1)` e armazena o resultado em `local_8`.
6. Limpa, na palavra alvo, os bits de posição menor que `param_2` (ou seja, os bits posteriores dentro da mesma palavra), mantendo `param_2` e os bits anteriores.
7. Zera todas as palavras após a palavra alvo, se houver.
8. Retorna `local_8`.

## Globais / estruturas e offsets
- `param_1 + 0x00`: primeira palavra de 32 bits do bitset.
- `param_1 + 0x04`: segunda palavra de 32 bits do bitset.
- `param_1 + 0x08`: terceira palavra de 32 bits do bitset.
- Palavra alvo: offset `(param_2 / 32) * 4`.
- Palavras posteriores: offsets `(param_2 / 32 + 1) * 4` até `+0x08`.
- Posição do bit: `31 - (param_2 % 32)`, no intervalo `0..31`.

## Chamadas importantes
- `FUN_100a7f0f(param_1, param_2 + 1)` @ `0x100a7f0f`: provavelmente verifica se existe bit ativo a partir de `param_2 + 1` (inferência).
- `FUN_100a7f58(param_1, param_2 - 1)` @ `0x100a7f58`: provavelmente retorna o índice do bit ativo anterior a `param_2` (inferência).

## Pseudocódigo limpo
```c
uint32_t LimparBitsPosterioresEObterBitAnterior(void *param_1, int param_2)
{
    uint32_t *words = (uint32_t *)param_1;
    uint32_t local_8 = 0;

    uint32_t *palavra = &words[param_2 / 32];
    uint8_t pos_bit = 31 - (param_2 % 32);

    if ((*palavra & (1u << pos_bit)) != 0 &&
        FUN_100a7f0f(param_1, param_2 + 1) == 0) {
        local_8 = FUN_100a7f58(param_1, param_2 - 1);
    }

    *palavra &= (uint32_t)(-1) << pos_bit;

    int proxima_palavra = param_2 / 32 + 1;
    if (proxima_palavra < 3) {
        for (int i = proxima_palavra; i < 3; i++) {
            words[i] = 0;
        }
    }

    return local_8;
}
```