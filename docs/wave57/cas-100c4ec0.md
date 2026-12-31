# Relatório de decompilação — `FUN_100c4ec0`

## Nome provável
`FUN_100c4ec0` — provavelmente uma rotina de processamento/atualização de uma faixa ou lista de nós/entidades do mundo (inferência), possivelmente ligada a atualização/renderização de objetos.

## Parâmetros
- `int param_1`: índice/faixa inicial ou código especial. O valor `-3` é tratado como caso especial para processar uma faixa completa (inferência).

## Retorno
- `undefined1` / byte: resultado da última chamada de método virtual processada; `0` se não houver nó válido ou se a rotina estiver desabilitada.

## Passo a passo
1. Inicializa `uVar2 = 0`.
2. Chama `FUN_100ce919()` e compara o resultado com `*(int *)(PTR_DAT_1011b8c4 + 0x1c)`.
   - Se forem iguais, zera `DAT_101337d8`.
3. Verifica o byte em `PTR_DAT_1011b8c4[0x20]`.
   - Se for zero:
     - define `DAT_101337d8 = 2`;
     - retorna `0`.
4. Caso contrário, processa a faixa:
   - Se `param_1 == -3`:
     - redefine `param_1 = 0`;
     - define limite `iVar3 = *(PTR_DAT_1011b8c4 + 0xad4) + *(PTR_DAT_1011b8c4 + 0xaec)`.
   - Senão:
     - define limite `iVar3 = param_1 + 1`.
   - Executa loop `for (param_1; param_1 < iVar3; param_1++)`:
     - obtém nó inicial com `iVar4 = FUN_100c46a2(param_1)`;
     - se `iVar4 == 0`, define `uVar2 = 0`;
     - senão percorre a lista ligada começando em `iVar4`:
       - seta bit `0x20` em `*(byte *)(iVar4 + 0x3d)`;
       - chama `FUN_100c4644(*(undefined4 *)(iVar4 + 0x10))`;
       - chama o método virtual em `*(iVar4 + 400)` e armazena retorno em `uVar2`;
       - limpa bit `0x20` em `*(byte *)(iVar4 + 0x3d)`;
       - zera `*(iVar4 + 0x5c)`, `*(iVar4 + 0x38)` e `*(iVar4 + 0x68)`;
       - avança para o próximo nó via `*(int *)(iVar4 + 0x64)`;
       - zera `*(int *)(iVar4 + 0x64)` (desvincula o nó processado);
       - repete enquanto o próximo nó não for `0`.
5. Retorna `uVar2`.

## Globais e estruturas

### Contexto global principal (`PTR_DAT_1011b8c4`)
Ponteiro para estrutura/contexto global (inferência). Offsets usados:
- `+0x1c`: `int`, comparado com retorno de `FUN_100ce919()`.
- `+0x20`: `byte`, flag de habilitação/processamento.
- `+0xad4`: `int`, usado no cálculo do limite quando `param_1 == -3`.
- `+0xaec`: `int`, usado no cálculo do limite quando `param_1 == -3`.

### Estado global
- `DAT_101337d8`: estado global (byte/int), recebe `0` ou `2`.

### Estrutura de nó/entidade retornada por `FUN_100c46a2`
Offsets usados:
- `+0x10`: ponteiro/valor passado para `FUN_100c4644`.
- `+0x38` (`56`): campo zerado após processamento.
- `+0x3d` (`61`): byte de flags; bit `0x20` é setado e depois limpo.
- `+0x5c` (`92`): campo zerado após processamento.
- `+0x64` (`100`): ponteiro `next` da lista ligada; zerado após avanço.
- `+0x68` (`104`): campo zerado após processamento.
- `+400` (`0x190`): ponteiro de função/método virtual chamado com o próprio nó como argumento.

## Chamadas importantes
- `FUN_100ce919()`: função auxiliar cujo retorno é comparado com `*(PTR_DAT_1011b8c4 + 0x1c)` (inferência: obtém contexto/câmera/renderizador atual).
- `FUN_100c46a2(param_1)`: obtém a cabeça da lista/nó associado ao índice `param_1` (inferência).
- `FUN_100c4644(*(iVar4 + 0x10))`: processa o campo `+0x10` do nó (inferência).
- `(**(code **)(iVar4 + 400))(iVar4)`: chama método virtual do nó e retorna byte/bool.

## Pseudocódigo limpo

```c
undefined1 FUN_100c4ec0(int param_1)
{
    undefined1 resultado = 0;
    int contexto = FUN_100ce919();

    if (*(int *)(PTR_DAT_1011b8c4 + 0x1c) == contexto) {
        DAT_101337d8 = 0;
    }

    if (PTR_DAT_1011b8c4[0x20] == '\0') {
        DAT_101337d8 = 2;
        return 0;
    }

    int limite;
    if (param_1 == -3) {
        param_1 = 0;
        limite = *(int *)(PTR_DAT_1011b8c4 + 0xad4)
               + *(int *)(PTR_DAT_1011b8c4 + 0xaec);
    } else {
        limite = param_1 + 1;
    }

    for (; param_1 < limite; param_1++) {
        int no = FUN_100c46a2(param_1);

        if (no == 0) {
            resultado = 0;
        } else {
            do {
                *(byte *)(no + 0x3d) |= 0x20;

                FUN_100c4644(*(undefined4 *)(no + 0x10));

                resultado = ((undefined1 (*)(int))(*(void **)(no + 400)))(no);

                *(byte *)(no + 0x3d) &= 0xdf;

                *(undefined4 *)(no + 0x5c) = 0;
                *(undefined4 *)(no + 0x38) = 0;
                *(undefined4 *)(no + 0x68) = 0;

                int proximo = *(int *)(no + 0x64);
                *(int *)(no + 0x64) = 0;
                no = proximo;
            } while (no != 0);
        }
    }

    return resultado;
}
```