# Relatório de tradução — `FUN_1008a3fe`

## Nome provável
`SetEntityFlagBit3` / alternador de flag de entidade (inferência): define ou limpa o bit `0x8` nas flags de uma ou mais entidades.

## Assinatura observada
```c
undefined1 FUN_1008a3fe(int param_1, char param_2)
```

- `param_1`: índice/handle de entidade, ou valor especial `-3` para processar todas as entidades (inferência).
- `param_2`: booleano de modo: `0` limpa o bit `0x8`; valor diferente de `0` define o bit `0x8`.
- Retorno: `undefined1`/byte indicando se a última entidade processada foi válida (`1`) ou não (`0`) (inferência).

## Passo a passo
1. Inicializa o retorno `uVar3 = 0`.
2. Chama `FUN_1008f084()` e compara o resultado com o inteiro em `PTR_DAT_100e885c + 0x1c`.
3. Se forem iguais, zera o global `DAT_100feaf4`.
4. Verifica o byte em `PTR_DAT_100e885c + 0x20`.
   - Se for `0`, define `DAT_100feaf4 = 2`, mantém retorno `0` e encerra.
   - Caso contrário, segue para o processamento.
5. Determina o intervalo de iteração:
   - Se `param_1 == -3`, usa `iVar1 = *(int *)(PTR_DAT_100e885c + 0xabc)` e reinicia `param_1 = 0`.
   - Caso contrário, usa `iVar1 = param_1 + 1`, processando apenas o índice informado.
6. Para cada índice de `param_1` até `iVar1 - 1`:
   - Obtém o ponteiro da entidade via `FUN_10089832(param_1)`.
   - Se o ponteiro for `0`, define retorno `0`.
   - Se for válido:
     - Atualiza o bit `0x8` em `entidade + 0x34` conforme `param_2`.
     - Se `entidade + 0x5c` for não nulo, aplica a mesma atualização de bit nesse objeto vinculado.
     - Define retorno `1`.
7. Retorna `uVar3`.

## Globais e estruturas (offsets observados)

### Contexto global apontado por `PTR_DAT_100e885c`
- `+0x1c`: `int` comparado com retorno de `FUN_1008f084()` (inferência: identificador/estado atual de renderização ou câmera).
- `+0x20`: `char` flag de habilitação; se `0`, a operação é abortada.
- `+0xabc`: `int` quantidade/limite de entidades usada no modo `-3`.

### Global
- `DAT_100feaf4`: valor de status global; pode ser zerado ou definido como `2`.

### Estrutura de entidade/objeto (`iVar2`)
- `+0x34`: `uint` flags; bit `0x8` é limpo ou definido.
- `+0x5c`: `int`/ponteiro para objeto vinculado/secundário; se não nulo, recebe a mesma alteração de flags.

## Chamadas importantes
- `FUN_1008f084()`: sem argumentos; retorna `int` usado na comparação com `PTR_DAT_100e885c + 0x1c`.
- `FUN_10089832(int)`: retorna ponteiro para entidade/objeto a partir de um índice; retorna `0` se inválido.

## Pseudocódigo limpo
```c
unsigned char SetEntityFlagBit3(int entityIndexOrAll, char enableFlag)
{
    unsigned char result = 0;
    int currentId = FUN_1008f084();

    if (*(int *)(g_context + 0x1c) == currentId) {
        g_status = 0;
    }

    if (g_context[0x20] == 0) {
        g_status = 2;
        return 0;
    }

    int end;
    if (entityIndexOrAll == -3) {
        end = *(int *)(g_context + 0xabc);
        entityIndexOrAll = 0;
    } else {
        end = entityIndexOrAll + 1;
    }

    for (int i = entityIndexOrAll; i < end; i++) {
        Entity *entity = FUN_10089832(i);

        if (entity == NULL) {
            result = 0;
        } else {
            if (enableFlag == 0) {
                entity->flags &= ~0x8;
            } else {
                entity->flags |= 0x8;
            }

            Entity *linked = entity->linkedObject; // offset +0x5c, inferência
            if (linked != NULL) {
                if (enableFlag == 0) {
                    linked->flags &= ~0x8;
                } else {
                    linked->flags |= 0x8;
                }
            }

            result = 1;
        }
    }

    return result;
}
```