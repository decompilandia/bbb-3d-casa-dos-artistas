# Relatório de tradução — `FUN_100cf0e2`

## Nome provável

`FUN_100cf0e2` — provável rotina de cópia/transferência de dados para um buffer ou superfície bloqueada (inferência). O corpo não usa `param_1`, retorna `param_2` e chama uma função de bloqueio, um callback de cópia e uma função de liberação.

## Parâmetros

| Parâmetro | Tipo | Uso observado |
|---|---|---|
| `param_1` | `undefined4` | Não referenciado no corpo visível; pode ser contexto/`this` implícito ou parâmetro legado (inferência). |
| `param_2` | `undefined4` | Passado como origem para o callback de cópia; também é o valor retornado. Provável ponteiro para buffer de origem (inferência). |
| `param_3` | `uint` | Usado no cálculo do deslocamento e passado por endereço para `FUN_100c6baa`, podendo ser alterado por essa chamada. Provável índice, linha, quantidade ou offset de entrada/saída (inferência). |

## Globais e estruturas (offsets observados)

- `PTR_DAT_1011b8c4`: ponteiro global para uma estrutura principal, possivelmente contexto gráfico/dispositivo (inferência).
  - `+0x30`: ponteiro para `iVar1`, provável objeto de superfície/textura/fonte (inferência).
  - `+0x48`: `int` usado no cálculo do tamanho total.
  - `+0xaac`: ponteiro para `iVar2`, provável objeto que contém um handle em `+0x5c`.

- `iVar1` (obtido de `global + 0x30`):
  - `+0x14`: ponteiro de função, provável callback de cópia/blit/memcpy (inferência).
  - `+0x1c`: `int` usado como fator de cálculo; aparece em divisões e multiplicações.
  - `+0x28`: `int` usado no cálculo do tamanho total.

- `iVar2` (obtido de `global + 0xaac`):
  - `+0x5c`: handle/ponteiro passado para as funções de bloqueio e liberação.

## Chamadas importantes

1. `FUN_100c6baa(handle, tamanho_total, deslocamento, &local_8, &local_10, &param_3, &local_c)`  
   Provável função de bloqueio/obtenção de ponteiro para memória acessível (inferência).

2. `(**(code **)(iVar1 + 0x14))(local_8, param_2, param_3 / *(uint *)(iVar1 + 0x1c) >> 1)`  
   Callback de cópia: destino `local_8`, origem `param_2`, quantidade calculada a partir do `param_3` possivelmente atualizado (inferência).

3. `FUN_100c6c47(handle, local_8, local_10, param_3, local_c)`  
   Provável função de liberação/desbloqueio (inferência).

## Passo a passo

1. Lê `iVar1` de `PTR_DAT_1011b8c4 + 0x30`.
2. Lê `iVar2` de `PTR_DAT_1011b8c4 + 0xaac`.
3. Calcula `tamanho_total = *(global + 0x48) * *(iVar1 + 0x28) * *(iVar1 + 0x1c) * 2`.
4. Calcula `deslocamento = *(iVar1 + 0x1c) * param_3 * 2`.
5. Chama `FUN_100c6baa` com o handle `*(iVar2 + 0x5c)`, o tamanho total e o deslocamento, recebendo ponteiros/valores em `local_8`, `local_10`, `param_3` e `local_c`.
6. Chama o callback em `*(iVar1 + 0x14)` com:
   - destino: `local_8`;
   - origem: `param_2`;
   - quantidade: `param_3 / *(iVar1 + 0x1c) >> 1`, usando o `param_3` possivelmente modificado pela chamada anterior.
7. Chama `FUN_100c6c47` para liberar/desbloquear, passando handle, `local_8`, `local_10`, `param_3` e `local_c`.
8. Retorna `param_2`.

## Pseudocódigo limpo

```c
undefined4 FUN_100cf0e2(undefined4 param_1, undefined4 param_2, uint param_3)
{
    int *global = (int *)PTR_DAT_1011b8c4;          // inferência
    int *iVar1 = (int *)global[0x30 / sizeof(int)]; // offset +0x30
    int *iVar2 = (int *)global[0xaac / sizeof(int)]; // offset +0xaac

    undefined4 local_8;
    undefined4 local_10;
    undefined4 local_c;

    int tamanho_total = global[0x48 / sizeof(int)] *
                        iVar1[0x28 / sizeof(int)] *
                        iVar1[0x1c / sizeof(int)] *
                        2;

    int deslocamento = iVar1[0x1c / sizeof(int)] * param_3 * 2;

    FUN_100c6baa(
        iVar2[0x5c / sizeof(int)],   // handle (inferência)
        tamanho_total,
        deslocamento,
        &local_8,
        &local_10,
        &param_3,
        &local_c
    );

    // callback de cópia (inferência)
    ((void (*)(undefined4, undefined4, uint))(iVar1[0x14 / sizeof(int)]))(
        local_8,
        param_2,
        param_3 / (uint)iVar1[0x1c / sizeof(int)] >> 1
    );

    FUN_100c6c47(
        iVar2[0x5c / sizeof(int)],
        local_8,
        local_10,
        param_3,
        local_c
    );

    return param_2;
}
```