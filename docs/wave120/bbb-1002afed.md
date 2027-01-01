# Relatório de tradução — `FUN_1002afed`

## Nome provável
`FUN_1002afed` — provável construtor/inicializador de um subsistema/objeto do runtime (inferência), possivelmente ligado a inicialização de estado global e registro de um objeto auxiliar.

## Assinatura inferida
```c
undefined4 * __thiscall FUN_1002afed(undefined4 *this, undefined4 *param_2)
```

- `this` (`param_1`): ponteiro para o objeto sendo construído/inicializado.
- `param_2`: ponteiro/argumento de entrada, armazenado em `*this`.

## Passo a passo
1. Salva o valor original de `param_2` em `uVar1`.
2. Zera a variável local `param_2`.
3. Armazena o valor original de `param_2` em `*this`.
4. Zera o global `DAT_100faf40`.
5. Chama `FUN_1002b9b1(0x1000, &param_2)`, provavelmente para alocar ou inicializar um bloco de tamanho `0x1000` (inferência).
6. Zera, em passos de 4 bytes, a região de `0x4000` bytes começando em `DAT_100faf34`.
7. Aloca 4 bytes com `operator_new(4)` e armazena o resultado em `DAT_100faf44`.
8. Se a alocação falhar, mantém `DAT_100faf44 = NULL`.
9. Caso contrário, inicializa o objeto com a vtable `PTR_FUN_100d1548`.
10. Faz `param_2 = DAT_100faf44`.
11. Chama `FUN_1001ab7c(&param_2)`, provavelmente para registrar/inserir o objeto criado em alguma estrutura global (inferência).
12. Retorna `this`.

## Globais / estruturas (offsets)
- `DAT_100faf40`: global zerado; provável contador, flag ou estado (inferência).
- `DAT_100faf34`: base de um buffer/array global de `0x4000` bytes (`0x1000` dwords), zerado pela função.
- `DAT_100faf44`: ponteiro global para um objeto de 4 bytes, inicializado com vtable `PTR_FUN_100d1548`.
- `PTR_FUN_100d1548`: vtable associada ao objeto alocado em `DAT_100faf44`.

## Chamadas importantes
- `FUN_1002b9b1(0x1000, &param_2)`: provável alocação/inicialização de bloco de tamanho `0x1000` (inferência).
- `operator_new(4)`: aloca objeto pequeno de 4 bytes.
- `FUN_1001ab7c(&param_2)`: provável registro/inserção do objeto criado em uma lista/estrutura (inferência).

## Pseudocódigo limpo
```c
undefined4 * __thiscall FUN_1002afed(undefined4 *this, undefined4 *input)
{
    undefined4 *originalInput = input;

    input = NULL;
    *this = originalInput;

    DAT_100faf40 = 0;

    FUN_1002b9b1(0x1000, &input);

    for (int offset = 0; offset < 0x4000; offset += 4) {
        *(undefined4 *)(offset + DAT_100faf34) = 0;
    }

    DAT_100faf44 = (undefined4 *)operator_new(4);
    if (DAT_100faf44 == NULL) {
        DAT_100faf44 = NULL;
    } else {
        *DAT_100faf44 = &PTR_FUN_100d1548;
    }

    input = DAT_100faf44;
    FUN_1001ab7c(&input);

    return this;
}
```